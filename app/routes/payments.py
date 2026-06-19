from fastapi import APIRouter, Depends, Query, BackgroundTasks, status
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import User
from app.schema.schema import PaymentCreate, PaymentResponse
from app.auth.auth import get_current_user, customer_required
from app.services.payment_service import create_payment_service, get_payment_by_id_service, get_payments_service, get_invoice_payment_summary_service
from app.utils.email import send_payment_success_email

router = APIRouter(prefix="/api/v1/payments", tags=["Payments"])


# pay invoice
@router.post("/pay/{invoice_id}")
def pay_invoice(invoice_id: int, payload: PaymentCreate, background_tasks: BackgroundTasks, db: Session = Depends(get_db), current_user: User = Depends(customer_required)):
    payment = create_payment_service(invoice_id, payload, current_user, db)

    background_tasks.add_task(
        send_payment_success_email,
        current_user.email,
        invoice_id,
        payment.amount
    )

    return payment


# get payment by id

@router.get("/{payment_id}", response_model=PaymentResponse, status_code=status.HTTP_200_OK)
def get_payment(payment_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return get_payment_by_id_service(payment_id, db)


# get payments

@router.get("/", status_code=status.HTTP_200_OK)
def get_payments(method: str | None = Query(None), status_filter: str | None = Query(None, alias="status"), page: int = Query(1, ge=1), limit: int = Query(10, ge=1, le=100), db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return get_payments_service(method, status_filter, page, limit, db)


# invoice payment summary

@router.get("/invoice/{invoice_id}/summary", status_code=status.HTTP_200_OK)
def get_invoice_payment_summary(invoice_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return get_invoice_payment_summary_service(invoice_id, db)