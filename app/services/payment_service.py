import logging
from datetime import date
from fastapi import HTTPException
from sqlalchemy.orm import Session, joinedload

from app.models import Invoice, Payment, Customer, InvoiceStatus, PaymentStatus
from app.schema.schema import PaymentCreate

logger = logging.getLogger(__name__)


# update overdue invoice

def update_overdue_invoice(invoice):
    if invoice.status != InvoiceStatus.PAID and invoice.due_date < date.today():
        invoice.status = InvoiceStatus.OVERDUE


# create payment

def create_payment_service(invoice_id: int, payload: PaymentCreate,current_user, db: Session):
    invoice = db.query(Invoice).options(joinedload(Invoice.customer), joinedload(Invoice.payments)).filter(Invoice.id == invoice_id).first()

    if not invoice:
        logger.warning(f"Payment failed. Invoice not found: {invoice_id}")
        raise HTTPException(status_code=404, detail="Invoice not found")

    customer = invoice.customer

    if not customer.is_active:
        logger.warning(f"Payment failed. Customer inactive: {customer.id}")
        raise HTTPException(status_code=400, detail="Customer is inactive")
    
        # validate payment amount again

    if payload.amount <= 0:
        logger.warning(f"Invalid payment amount attempt. Invoice: {invoice_id}")
        raise HTTPException(status_code=400, detail="Invalid payment amount")


    # customer can pay only their own invoice

    logged_customer = db.query(Customer).filter(Customer.user_id == current_user.id).first()
    if not logged_customer.is_active:
        raise HTTPException(
        status_code=400,
        detail="Customer account is inactive"
    )

    if not logged_customer:
        logger.warning(f"Customer profile not found. User ID: {current_user.id}")
        raise HTTPException(status_code=404, detail="Customer profile not found")

    if invoice.customer_id != logged_customer.id:
        logger.warning(f"Unauthorized payment attempt. User ID: {current_user.id} Invoice ID: {invoice.id}")
        raise HTTPException(status_code=403, detail="You cannot pay another customer's invoice")

    update_overdue_invoice(invoice)

    total_paid = sum(payment.amount for payment in invoice.payments if payment.status == PaymentStatus.SUCCESS)

    if total_paid >= invoice.total_amount:
        logger.warning(f"Duplicate payment attempt. Invoice already paid: {invoice.id}")
        raise HTTPException(status_code=400, detail="Invoice already paid")

    if total_paid + payload.amount > invoice.total_amount:
        logger.warning(f"Overpayment attempt. Invoice: {invoice.id}")
        raise HTTPException(status_code=400, detail="Payment exceeds invoice amount")

    payment = Payment(invoice_id=invoice.id, amount=payload.amount, payment_method=payload.payment_method, status=PaymentStatus.SUCCESS)

    db.add(payment)
    db.flush()

    new_total_paid = total_paid + payload.amount

    if new_total_paid >= invoice.total_amount:
        invoice.status = InvoiceStatus.PAID
    elif invoice.due_date < date.today():
        invoice.status = InvoiceStatus.OVERDUE
    else:
        invoice.status = InvoiceStatus.PENDING

    db.commit()
    db.refresh(payment)

    logger.info(f"Payment successful. Payment ID: {payment.id}")

    return payment


# get payment by id

def get_payment_by_id_service(payment_id: int, db: Session):
    payment = db.query(Payment).options(joinedload(Payment.invoice)).filter(Payment.id == payment_id).first()

    if not payment:
        logger.warning(f"Payment not found. Payment ID: {payment_id}")
        raise HTTPException(status_code=404, detail="Payment not found")

    logger.info(f"Payment fetched. Payment ID: {payment.id}")

    return payment


# get payments

def get_payments_service(method=None, status=None, page: int = 1, limit: int = 10, db: Session = None):
    query = db.query(Payment).options(joinedload(Payment.invoice))

    if method:
        query = query.filter(Payment.payment_method == method)

    if status:
        query = query.filter(Payment.status == status)

    total_records = query.count()

    payments = query.offset((page - 1) * limit).limit(limit).all()

    logger.info(f"Payment list fetched. Page: {page} Limit: {limit}")

    return {
        "total_records": total_records,
        "current_page": page,
        "limit": limit,
        "data": payments
    }


# get invoice payment summary

def get_invoice_payment_summary_service(invoice_id: int, db: Session):
    invoice = db.query(Invoice).options(joinedload(Invoice.payments)).filter(Invoice.id == invoice_id).first()

    if not invoice:
        logger.warning(f"Invoice not found. Invoice ID: {invoice_id}")
        raise HTTPException(status_code=404, detail="Invoice not found")

    total_paid = sum(payment.amount for payment in invoice.payments if payment.status == PaymentStatus.SUCCESS)

    remaining_amount = invoice.total_amount - total_paid

    logger.info(f"Invoice payment summary fetched. Invoice ID: {invoice.id}")

    return {
        "invoice_id": invoice.id,
        "invoice_total": invoice.total_amount,
        "paid_amount": total_paid,
        "remaining_amount": remaining_amount,
        "status": invoice.status
    }