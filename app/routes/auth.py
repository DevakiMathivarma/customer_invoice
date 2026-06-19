from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.services.customer_service import create_customer_service

from app.db import get_db
from app.models import User, Customer, UserRole
from app.schema.schema import LoginRequest, TokenResponse, CustomerCreate, CustomerResponse
from app.auth.auth import hash_password, verify_password, create_access_token




router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])


# customer register

@router.post("/register")
def register_customer(
    payload: CustomerCreate,
    db: Session = Depends(get_db)
):
    return create_customer_service(payload, db)


# login

@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):

    user = db.query(User).filter(User.email == payload.email).first()

    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password")

    if not verify_password(payload.password, user.password):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_access_token(
        {
            "user_id": user.id,
            "email": user.email,
            "role": user.role.value
        }
    )

    return {
        "access_token": token,
        "token_type": "bearer"
    }