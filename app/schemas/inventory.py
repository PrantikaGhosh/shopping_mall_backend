from pydantic import BaseModel, EmailStr, conint, constr
from typing import List, Optional

class AddProductRequest(BaseModel):
    email: EmailStr
    auth_token: constr(min_length=32, max_length=32)
    product_name: constr(max_length=50)
    quantity: conint(gt=0)
    cost_price: conint(gt=0)
    selling_price: conint(gt=0)


class AddProductResponse(BaseModel):
    message: str
    product_id: int


class RefillRequest(BaseModel):
    email: EmailStr
    auth_token: constr(min_length=32, max_length=32)
    product_id: int
    refill_quantity: conint(gt=0)


class RefillResponse(BaseModel):
    message: str

class FetchProductsRequest(BaseModel):
    email: EmailStr
    auth_token: constr(min_length=32, max_length=32)

class ProductItem(BaseModel):
    product_id: int
    product_name: str
    available_quantity: int
    selling_price: int
    cost_price: Optional[int] = None    # will be omitted for cashiers

class FetchProductsResponse(BaseModel):
    products: List[ProductItem]

class SellItem(BaseModel):
    product_id: int
    quantity: conint(gt=0)

class SellProductRequest(BaseModel):
    email: EmailStr
    auth_token: constr(min_length=32, max_length=32)
    items: List[SellItem]

class SellProductResponse(BaseModel):
    bill_amount: int

class RefillSuggestionRequest(BaseModel):
    email: EmailStr
    auth_token: constr(min_length=32, max_length=32)
    threshold: conint(ge=0)   # suggest products with qty ≤ this

class RefillItem(BaseModel):
    product_id: int
    product_name: str
    available_quantity: int

class RefillSuggestionResponse(BaseModel):
    suggestions: List[RefillItem]
