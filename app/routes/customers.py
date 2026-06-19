from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.db import get_db
from app.schema.schema import CustomerResponse, CustomerUpdate
from app.auth.auth import get_current_user, admin_required, customer_required
from app.models import User
from app.services.customer_service import get_customer_by_id_service, get_customers_service, update_customer_service, activate_customer_service, deactivate_customer_service, get_my_customer_service

router = APIRouter(prefix="/api/v1/customers", tags=["Customers"])


# admin get all customers

@router.get("/", status_code=status.HTTP_200_OK)
def get_customers(page: int = Query(1, ge=1), limit: int = Query(10, ge=1, le=100), db: Session = Depends(get_db), current_user: User = Depends(admin_required)):
    return get_customers_service(page, limit, db)


# admin get customer by id

@router.get("/{customer_id}", response_model=CustomerResponse, status_code=status.HTTP_200_OK)
def get_customer(customer_id: int, db: Session = Depends(get_db), current_user: User = Depends(admin_required)):
    return get_customer_by_id_service(customer_id, db)


# customer profile

@router.get("/me/profile", response_model=CustomerResponse, status_code=status.HTTP_200_OK)
def my_profile(db: Session = Depends(get_db), current_user: User = Depends(customer_required)):
    return get_my_customer_service(current_user.id, db)


# admin update customer

@router.put("/{customer_id}", response_model=CustomerResponse, status_code=status.HTTP_200_OK)
def update_customer(customer_id: int, payload: CustomerUpdate, db: Session = Depends(get_db), current_user: User = Depends(admin_required)):
    return update_customer_service(customer_id, payload, db)


# admin deactivate customer

@router.patch("/{customer_id}/deactivate", response_model=CustomerResponse, status_code=status.HTTP_200_OK)
def deactivate_customer(customer_id: int, db: Session = Depends(get_db), current_user: User = Depends(admin_required)):
    return deactivate_customer_service(customer_id, db)


# admin activate customer

@router.patch("/{customer_id}/activate", response_model=CustomerResponse, status_code=status.HTTP_200_OK)
def activate_customer(customer_id: int, db: Session = Depends(get_db), current_user: User = Depends(admin_required)):
    return activate_customer_service(customer_id, db)