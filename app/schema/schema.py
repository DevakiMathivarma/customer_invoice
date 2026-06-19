from pydantic import BaseModel, EmailStr, Field, field_validator, ConfigDict
from datetime import date, datetime
from typing import List, Optional
from app.models import UserRole, InvoiceStatus, PaymentStatus, PaymentMethod


# base schema

class BaseSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# auth schemas

class LoginRequest(BaseSchema):
    email: EmailStr
    password: str = Field(..., min_length=6)


class TokenResponse(BaseSchema):
    access_token: str
    token_type: str


# customer schemas

class CustomerBase(BaseSchema):
    name: str = Field(..., min_length=2, max_length=100)
    phone: str = Field(..., min_length=10, max_length=20)
    address: Optional[str] = None


class CustomerCreate(CustomerBase):
    email: EmailStr
    password: str = Field(..., min_length=6)


class CustomerUpdate(BaseSchema):
    name: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    is_active: Optional[bool] = None


class CustomerResponse(CustomerBase):
    id: int
    is_active: bool
    user_id: int


# user schemas

class UserResponse(BaseSchema):
    id: int
    username: str
    email: str
    role: UserRole


# invoice item schemas

class InvoiceItemBase(BaseSchema):
    product_name: str = Field(..., min_length=1)
    quantity: int
    price: float

    @field_validator("quantity")
    @classmethod
    def validate_quantity(cls, value):
        if value <= 0:
            raise ValueError("quantity must be greater than 0")
        return value

    @field_validator("price")
    @classmethod
    def validate_price(cls, value):
        if value <= 0:
            raise ValueError("price must be greater than 0")
        return value


class InvoiceItemCreate(InvoiceItemBase):
    pass


class InvoiceItemResponse(InvoiceItemBase):
    id: int
    invoice_id: int


# invoice schemas

class InvoiceBase(BaseSchema):
    tax: float = 0
    discount: float = 0
    due_date: date

    @field_validator("tax")
    @classmethod
    def validate_tax(cls, value):
        if value < 0:
            raise ValueError("tax cannot be negative")
        return value

    @field_validator("discount")
    @classmethod
    def validate_discount(cls, value):
        if value < 0:
            raise ValueError("discount cannot be negative")
        return value

    @field_validator("due_date")
    @classmethod
    def validate_due_date(cls, value):
        if value <= date.today():
            raise ValueError("due date must be a future date")
        return value


class InvoiceCreate(InvoiceBase):
    customer_id: int
    items: List[InvoiceItemCreate]

    @field_validator("items")
    @classmethod
    def validate_items(cls, value):
        if not value:
            raise ValueError("invoice must contain at least one item")
        return value


class InvoiceUpdate(BaseSchema):
    tax: Optional[float] = None
    discount: Optional[float] = None
    due_date: Optional[date] = None
    status: Optional[InvoiceStatus] = None


class InvoiceResponse(InvoiceBase):
    id: int
    customer_id: int
    amount: float
    total_amount: float
    status: InvoiceStatus
    created_at: datetime
    items: List[InvoiceItemResponse]


# payment schemas

class PaymentBase(BaseSchema):
    amount: float
    payment_method: PaymentMethod

    @field_validator("amount")
    @classmethod
    def validate_amount(cls, value):
        if value <= 0:
            raise ValueError("amount must be greater than 0")
        return value


class PaymentCreate(PaymentBase):
    pass


class PaymentResponse(PaymentBase):
    id: int
    invoice_id: int
    status: PaymentStatus
    created_at: datetime


# invoice with payments

class InvoiceDetailResponse(InvoiceResponse):
    payments: List[PaymentResponse]


# filtering schemas

class InvoiceFilter(BaseSchema):
    status: Optional[InvoiceStatus] = None
    due_date_before: Optional[date] = None


class PaymentFilter(BaseSchema):
    method: Optional[PaymentMethod] = None
    status: Optional[PaymentStatus] = None


# pagination schemas

class PaginationResponse(BaseSchema):
    total_records: int
    current_page: int
    limit: int


class PaginatedInvoices(PaginationResponse):
    data: List[InvoiceResponse]


class PaginatedPayments(PaginationResponse):
    data: List[PaymentResponse]