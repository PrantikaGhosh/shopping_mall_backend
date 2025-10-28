from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime
from typing import List

from app.core.database import SessionLocal
from app.models.user import User
from app.models.inventory_transaction import Inventory, Transaction
from app.endpoints.user import authenticate_admin, get_db

from app.schemas.inventory import (
    AddProductRequest, AddProductResponse,
    RefillRequest, RefillResponse,
    FetchProductsRequest,
    FetchProductsResponse,
    ProductItem, SellProductRequest,
    SellProductResponse
)

from app.schemas.inventory import (
    RefillSuggestionRequest,
    RefillSuggestionResponse,
    RefillItem,
)

router = APIRouter(tags=["Inventory"])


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

def authenticate_user(email: str, token: str, db: Session) -> User:
    user = db.query(User).filter(User.email == email).first()
    if not user or user.auth_token != token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail="Invalid credentials")
    if user.auth_token_expires_at < datetime.utcnow():
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail="Auth token expired")
    return user


@router.post("/add-product", response_model=AddProductResponse)
def add_product(req: AddProductRequest, db: Session = Depends(get_db)):
    # 1. Authenticate
    authenticate_admin(req.email, req.auth_token, db)

    # 2. Check uniqueness
    if db.query(Inventory).filter(Inventory.product_name == req.product_name).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Product can be added only once"
        )

    # 3. Insert into inventory
    new_item = Inventory(
        product_name=req.product_name,
        available_quantity=req.quantity,
        cost_price=req.cost_price,
        selling_price=req.selling_price
    )
    db.add(new_item)
    db.commit()
    db.refresh(new_item)

    # 4. Log transaction (money out)
    txn = Transaction(
        product_id=new_item.product_id,
        money_status="out",
        quantity=req.quantity,
        amount=req.cost_price,                  # unit cost
        timestamp=datetime.utcnow()
    )
    db.add(txn)
    db.commit()

    return AddProductResponse(
        message="Product added successfully",
        product_id=new_item.product_id
    )


@router.post("/refill", response_model=RefillResponse)
def refill(req: RefillRequest, db: Session = Depends(get_db)):
    # 1. Authenticate
    authenticate_admin(req.email, req.auth_token, db)

    # 2. Lookup product
    item = db.query(Inventory).filter(Inventory.product_id == req.product_id).first()
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )

    # 3. Update quantity
    item.available_quantity += req.refill_quantity
    db.commit()

    # 4. Log transaction (money out)
    txn = Transaction(
        product_id=item.product_id,
        money_status="out",
        quantity=req.refill_quantity,
        amount=item.cost_price,           # store per-item cost
        timestamp=datetime.utcnow()
    )
    db.add(txn)
    db.commit()

    return RefillResponse(message="Inventory refilled successfully")

@router.post(
    "/fetch-products",
    response_model=FetchProductsResponse,
    response_model_exclude_none=True
)
def fetch_products(
    req: FetchProductsRequest,
    db: Session = Depends(get_db)
):
    # 1. Authenticate user
    user = authenticate_user(req.email, req.auth_token, db)

    # 2. Fetch all inventory items
    items = db.query(Inventory).all()

    # 3. Build response, omitting cost_price for cashiers
    products: List[ProductItem] = []
    for item in items:
        prod = ProductItem(
            product_id=item.product_id,
            product_name=item.product_name,
            available_quantity=item.available_quantity,
            selling_price=item.selling_price,
            cost_price=item.cost_price if user.role == "admin" else None
        )
        products.append(prod)

    return FetchProductsResponse(products=products)

@router.post("/sell", response_model=SellProductResponse)
def sell_product(req: SellProductRequest, db: Session = Depends(get_db)):
    # 1. Authenticate & authorize cashier
    user = authenticate_user(req.email, req.auth_token, db)
    if user.role != "cashier":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only cashiers can perform sales"
        )

    # 2. Validate request body
    if not req.items:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail="No items provided to sell")

    # 3. Pre-check all products for existence and sufficient stock
    inventory_rows = {}
    for it in req.items:
        item = db.query(Inventory).filter(Inventory.product_id == it.product_id).first()
        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Product ID {it.product_id} not found"
            )
        if item.available_quantity < it.quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=(
                    f"Insufficient stock for product ID {it.product_id}: "
                    f"requested {it.quantity}, available {item.available_quantity}"
                )
            )
        inventory_rows[it.product_id] = (item, it.quantity)

    # 4. All checks passed → perform sale
    total_bill = 0
    for pid, (item, qty) in inventory_rows.items():
        # deduct from inventory
        item.available_quantity -= qty

        # log transaction (money in; unit selling price)
        txn = Transaction(
            product_id=pid,
            money_status="in",
            quantity=qty,
            amount=item.selling_price,
            timestamp=datetime.utcnow()
        )
        db.add(txn)

        # accumulate bill: unit_price * qty
        total_bill += item.selling_price * qty

    db.commit()

    return SellProductResponse(bill_amount=total_bill)

@router.post(
    "/refill-suggestions",
    response_model=RefillSuggestionResponse
)
def refill_suggestions(
    req: RefillSuggestionRequest,
    db: Session = Depends(get_db)
):
    # 1. Admin-only
    user = authenticate_admin(req.email, req.auth_token, db)

    # 2. Query low-stock items
    rows = (
        db.query(Inventory)
          .filter(Inventory.available_quantity <= req.threshold)
          .all()
    )

    # 3. Build response list
    suggestions = [
        RefillItem(
            product_id=item.product_id,
            product_name=item.product_name,
            available_quantity=item.available_quantity
        )
        for item in rows
    ]

    return RefillSuggestionResponse(suggestions=suggestions)