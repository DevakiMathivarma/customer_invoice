from datetime import date
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import User
from app.schema.schema import InvoiceCreate, InvoiceResponse, InvoiceDetailResponse
from app.auth.auth import admin_required, get_current_user
from app.services.invoice_service import create_invoice_service, get_invoice_by_id_service, get_invoices_service, get_customer_invoices_service

router = APIRouter(prefix="/api/v1", tags=["Invoices"])


# create invoice

@router.post("/invoices", response_model=InvoiceResponse, status_code=status.HTTP_201_CREATED)
def create_invoice(payload: InvoiceCreate, db: Session = Depends(get_db), current_user: User = Depends(admin_required)):
    return create_invoice_service(payload, db)


# get invoice by id

@router.get("/invoices/{invoice_id}")
def get_invoice(invoice_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return get_invoice_by_id_service(invoice_id, current_user, db)


# get all invoices

@router.get("/invoices", status_code=status.HTTP_200_OK)
def get_invoices(status_filter: str | None = Query(None, alias="status"), due_date_before: date | None = Query(None), page: int = Query(1, ge=1), limit: int = Query(10, ge=1, le=100), db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return get_invoices_service(status_filter, due_date_before, page, limit, db)


# get customer invoices

@router.get("/customers/{customer_id}/invoices", status_code=status.HTTP_200_OK)
def get_customer_invoices(customer_id: int, page: int = Query(1, ge=1), limit: int = Query(10, ge=1, le=100), db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return get_customer_invoices_service(customer_id, page, limit, db)