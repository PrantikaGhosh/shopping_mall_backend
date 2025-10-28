from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import random, smtplib
from email.mime.text import MIMEText

from app.schemas.user import AddUserRequest, AddUserResponse
from app.schemas.user import SendOtpRequest, SendOtpResponse
from app.schemas.user import ValidateOtpRequest, ValidateOtpResponse
from app.core.config import OUTLOOK_EMAIL, OUTLOOK_PASSWORD, OUTLOOK_HOST, OUTLOOK_PORT
from app.core.database import SessionLocal
from app.models.user import User

import secrets

router = APIRouter(tags=["User"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def authenticate_admin(email: str, token: str, db: Session) -> User:
    user = db.query(User).filter(User.email == email).first()
    if not user or user.auth_token != token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail="Invalid credentials")
    if user.auth_token_expires_at < datetime.utcnow():
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail="Auth token expired")
    if user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Admin privileges required")
    return user

@router.post("/send-otp", response_model=SendOtpResponse)
def send_otp(payload: SendOtpRequest, db: Session = Depends(get_db)):
    # 1. Lookup user
    user = db.query(User).filter(User.email == payload.email).first()
    if not user:
        raise HTTPException(status_code=404, detail="Email not registered")

    # 2. Generate & store OTP + expiry
    otp = random.randint(100000, 999999)
    user.otp = otp
    user.otp_expires_at = datetime.utcnow() + timedelta(minutes=5)
    db.commit()

    # 3. Send via SMTP
    subject = "Your Shopping Mall OTP"
    body = (
        f"Hello {user.name},\n\n"
        f"Your one-time code is: {otp}\n"
        f"Role: {user.role}\n\n"
        f"This code will expire in 5 minutes."
    )
    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"]    = OUTLOOK_EMAIL
    msg["To"]      = user.email

    try:
        with smtplib.SMTP(OUTLOOK_HOST, OUTLOOK_PORT) as server:
            server.starttls()
            server.login(OUTLOOK_EMAIL, OUTLOOK_PASSWORD)
            server.send_message(msg)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to send email: {e}")

    # 4. Return
    return SendOtpResponse(message="OTP sent successfully")

@router.post("/validate-otp", response_model=ValidateOtpResponse)
def validate_otp(payload: ValidateOtpRequest, db: Session = Depends(get_db)):
    # 1. Lookup user
    user = db.query(User).filter(User.email == payload.email).first()
    if not user:
        raise HTTPException(404, "Email not registered")

    # 2. Ensure an OTP was generated
    if user.otp is None or user.otp_expires_at is None:
        raise HTTPException(400, "No OTP found—please request one first")

    # 3. Check expiry
    if datetime.utcnow() > user.otp_expires_at:
        # clear out expired OTP
        user.otp = None
        user.otp_expires_at = None
        db.commit()
        raise HTTPException(400, "OTP expired—please request a new one")

    # 4. Validate value
    if payload.otp != user.otp:
        raise HTTPException(400, "Invalid OTP")

    # 5. Generate auth token & set expiry (30 days)
    token = secrets.token_hex(16)  # 32 hex chars
    user.auth_token = token
    user.auth_token_expires_at = datetime.utcnow() + timedelta(days=30)

    # 6. Clear out OTP so it can’t be reused
    user.otp = None
    user.otp_expires_at = None

    db.commit()

    return ValidateOtpResponse(auth_token=token, role=user.role)

@router.post("/add-user", response_model=AddUserResponse)
def add_user(req: AddUserRequest, db: Session = Depends(get_db)):
    # 1. Authenticate caller as admin
    authenticate_admin(req.email, req.auth_token, db)

    # 2. Validate role
    if req.role not in ("admin", "cashier"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Role must be 'admin' or 'cashier'"
        )

    # 3. Create new user
    new_user = User(
        name=req.name,
        email=req.new_email,
        role=req.role,
        otp=None,
        otp_expires_at=None,
        auth_token=None,
        auth_token_expires_at=None
    )
    db.add(new_user)
    try:
        db.commit()
        db.refresh(new_user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A user with that email already exists"
        )

    return AddUserResponse(
        message="User added successfully",
        user_id=new_user.user_id
    )
