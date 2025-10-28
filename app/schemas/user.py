from pydantic import BaseModel, EmailStr, conint, constr

class SendOtpRequest(BaseModel):
    email: EmailStr

class SendOtpResponse(BaseModel):
    message: str

class ValidateOtpRequest(BaseModel):
    email: EmailStr
    otp: conint(ge=100000, le=999999)

class ValidateOtpResponse(BaseModel):
    auth_token: str
    role: str


class AddUserRequest(BaseModel):
    email: EmailStr         # admin’s email
    auth_token: constr(min_length=32, max_length=32)
    name: constr(max_length=50)
    new_email: EmailStr
    role: constr(max_length=7)  # must be "admin" or "cashier"

class AddUserResponse(BaseModel):
    message: str
    user_id: int
