from pydantic import BaseModel, EmailStr, constr, conint
from datetime import date, datetime
from typing import List

class DateRangeRequest(BaseModel):
    email: EmailStr
    auth_token: constr(min_length=32, max_length=32)
    start_date: date
    end_date: date

class DataPoint(BaseModel):
    date: date
    value: int

class GraphResponse(BaseModel):
    data: List[DataPoint]

class AssociationRequest(BaseModel):
    email: EmailStr
    auth_token: constr(min_length=32, max_length=32)
    start_date: date
    end_date: date
    product_id: int
    confidence: conint(gt=0, le=100)   # ← percentage 1–100

class AssociationItem(BaseModel):
    product_id: int
    product_name: str     # ← new
    confidence: float

class AssociationResponse(BaseModel):
    recommendations: List[AssociationItem]

class TransactionDateRangeRequest(BaseModel):
    email: EmailStr
    auth_token: constr(min_length=32, max_length=32)

class TransactionDateRangeResponse(BaseModel):
    start_date: date
    end_date: date


# class TransactionDateRangeRequest(BaseModel):
#     email: EmailStr
#     auth_token: constr(min_length=32, max_length=32)
#     start_date: date
#     end_date: date

class ViewTransactionsRequest(BaseModel):
    email: EmailStr
    auth_token: constr(min_length=32, max_length=32)
    start_date: date
    end_date: date


class TransactionDetail(BaseModel):
    product_id: int
    product_name: str
    money_status: str
    quantity: int
    amount: int
    timestamp: datetime

class ViewTransactionsResponse(BaseModel):
    transactions: List[TransactionDetail]

class TransactionItem(BaseModel):
    product_id: int
    product_name: str
    money_status: str
    quantity: int
    amount: int

class TransactionGroup(BaseModel):
    timestamp: datetime
    items: List[TransactionItem]

class ViewTransactionsResponse(BaseModel):
    transactions: List[TransactionGroup]
