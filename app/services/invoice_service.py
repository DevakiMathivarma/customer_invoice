import logging
from datetime import date
from fastapi import HTTPException
from sqlalchemy.orm import Session, joinedload

from app.models import Customer, Invoice, InvoiceItem, InvoiceStatus,UserRole
from app.schema.schema import InvoiceCreate

logger = logging.getLogger(__name__)


# create invoice

def create_invoice_service(payload: InvoiceCreate, db: Session):
    customer = db.query(Customer).filter(Customer.id == payload.customer_id).first()

    if not customer:
        logger.warning(f"Invoice creation failed. Customer not found: {payload.customer_id}")
        raise HTTPException(status_code=404, detail="Customer not found")

    if not customer.is_active:
        logger.warning(f"Invoice creation failed. Customer inactive: {payload.customer_id}")
        raise HTTPException(status_code=400, detail="Customer is inactive")

    amount = sum(item.quantity * item.price for item in payload.items)

    total_amount = amount + payload.tax - payload.discount

    if total_amount <= 0:
        logger.warning(f"Invoice creation failed. Invalid total amount for customer: {payload.customer_id}")
        raise HTTPException(status_code=400, detail="Total amount must be greater than 0")

    invoice = Invoice(customer_id=payload.customer_id, amount=amount, tax=payload.tax, discount=payload.discount, total_amount=total_amount, due_date=payload.due_date, status=InvoiceStatus.PENDING)

    db.add(invoice)
    db.flush()

    invoice_items = [InvoiceItem(invoice_id=invoice.id, product_name=item.product_name, quantity=item.quantity, price=item.price) for item in payload.items]

    db.add_all(invoice_items)

    db.commit()
    db.refresh(invoice)

    logger.info(f"Invoice created successfully. Invoice ID: {invoice.id}")

    return invoice


# update overdue status

def update_overdue_invoice_status(invoice):
    if invoice.status != InvoiceStatus.PAID and invoice.due_date < date.today():
        invoice.status = InvoiceStatus.OVERDUE

# get invoice by id 
def get_invoice_by_id_service(invoice_id: int, current_user, db: Session):
    invoice = db.query(Invoice).options(joinedload(Invoice.customer), joinedload(Invoice.items), joinedload(Invoice.payments)).filter(Invoice.id == invoice_id).first()

    if not invoice:
        logger.warning(f"Invoice not found. Invoice ID: {invoice_id}")
        raise HTTPException(status_code=404, detail="Invoice not found")

    if current_user.role == UserRole.CUSTOMER:

        customer = db.query(Customer).filter(Customer.user_id == current_user.id).first()

        if not customer:
            raise HTTPException(status_code=404, detail="Customer profile not found")

        if invoice.customer_id != customer.id:
            logger.warning(f"Unauthorized invoice access. User ID: {current_user.id} Invoice ID: {invoice.id}")
            raise HTTPException(status_code=403, detail="Access denied")

    update_overdue_invoice_status(invoice)

    db.commit()

    logger.info(f"Invoice fetched successfully. Invoice ID: {invoice.id}")

    return invoice


# get all invoices

def get_invoices_service(status=None, due_date_before=None, page: int = 1, limit: int = 10, db: Session = None):
    query = db.query(Invoice).options(joinedload(Invoice.customer), joinedload(Invoice.items), joinedload(Invoice.payments))

    if status:
        query = query.filter(Invoice.status == status)

    if due_date_before:
        query = query.filter(Invoice.due_date <= due_date_before)

    total_records = query.count()

    invoices = query.offset((page - 1) * limit).limit(limit).all()

    for invoice in invoices:
        update_overdue_invoice_status(invoice)

    db.commit()

    logger.info(f"Invoice list fetched. Page: {page}, Limit: {limit}")

    return {
        "total_records": total_records,
        "current_page": page,
        "limit": limit,
        "data": invoices
    }


# get customer invoices

def get_customer_invoices_service(customer_id: int, page: int, limit: int, db: Session):
    customer = db.query(Customer).filter(Customer.id == customer_id).first()

    if not customer:
        logger.warning(f"Customer invoice fetch failed. Customer not found: {customer_id}")
        raise HTTPException(status_code=404, detail="Customer not found")

    if not customer.is_active:
        logger.warning(f"Customer invoice fetch failed. Customer inactive: {customer_id}")
        raise HTTPException(status_code=400, detail="Customer is inactive")

    query = db.query(Invoice).options(joinedload(Invoice.customer), joinedload(Invoice.items), joinedload(Invoice.payments)).filter(Invoice.customer_id == customer_id)

    total_records = query.count()

    invoices = query.offset((page - 1) * limit).limit(limit).all()

    for invoice in invoices:
        update_overdue_invoice_status(invoice)

    db.commit()

    logger.info(f"Customer invoices fetched. Customer ID: {customer_id}")

    return {
        "total_records": total_records,
        "current_page": page,
        "limit": limit,
        "data": invoices
    }