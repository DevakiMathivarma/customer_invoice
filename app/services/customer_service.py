import logging
from fastapi import HTTPException
from sqlalchemy.orm import Session, joinedload
from app.models import User, Customer, UserRole
from app.schema.schema import CustomerCreate, CustomerUpdate
from app.auth.auth import hash_password

logger = logging.getLogger(__name__)


# create customer

def create_customer_service(payload: CustomerCreate, db: Session):
    existing_email = db.query(User).filter(User.email == payload.email).first()
    if existing_email:
        logger.warning(f"Customer registration failed. Email already exists: {payload.email}")
        raise HTTPException(status_code=400, detail="Email already registered")

    existing_phone = db.query(Customer).filter(Customer.phone == payload.phone).first()
    if existing_phone:
        logger.warning(f"Customer registration failed. Phone already exists: {payload.phone}")
        raise HTTPException(status_code=400, detail="Phone already registered")

    user = User(username=payload.name, email=payload.email, password=hash_password(payload.password), role=UserRole.CUSTOMER)
    db.add(user)
    """SQLAlchemy only keeps the user in memory.
    It has not yet inserted the row into the database.
    So:
    print(user.id)
    may be: None  -->because the database hasn't generated the ID yet."""
    db.flush()
    """Because immediately after creating the User, you need:
    user_id=user.id
    for the Customer.
    customer = Customer(
    ...
    user_id=user.id )Without flush(), user.id may not exist yet."""

    customer = Customer(name=payload.name, phone=payload.phone, address=payload.address, user_id=user.id)
    db.add(customer)
    db.commit()
    db.refresh(customer)

    logger.info(f"Customer created successfully. Customer ID: {customer.id}")

    return customer


# get customer by id

def get_customer_by_id_service(customer_id: int, db: Session):
    customer = db.query(Customer).options(joinedload(Customer.user)).filter(Customer.id == customer_id).first()

    if not customer:
        logger.warning(f"Customer not found. Customer ID: {customer_id}")
        raise HTTPException(status_code=404, detail="Customer not found")

    logger.info(f"Customer fetched successfully. Customer ID: {customer.id}")

    return customer


# get active customer by id

def get_active_customer_service(customer_id: int, db: Session):
    customer = db.query(Customer).options(joinedload(Customer.user)).filter(Customer.id == customer_id).first()

    if not customer:
        logger.warning(f"Customer not found. Customer ID: {customer_id}")
        raise HTTPException(status_code=404, detail="Customer not found")

    if not customer.is_active:
        logger.warning(f"Inactive customer access attempted. Customer ID: {customer_id}")
        raise HTTPException(status_code=400, detail="Customer is inactive")

    logger.info(f"Active customer validated. Customer ID: {customer.id}")

    return customer


# get all customers

def get_customers_service(page: int, limit: int, db: Session):
    total_records = db.query(Customer).count()

    customers = db.query(Customer).options(joinedload(Customer.user)).offset((page - 1) * limit).limit(limit).all()

    logger.info(f"Customer list fetched. Page: {page}, Limit: {limit}")

    return {
        "total_records": total_records,
        "current_page": page,
        "limit": limit,
        "data": customers
    }


# update customer

def update_customer_service(customer_id: int, payload: CustomerUpdate, db: Session):
    customer = db.query(Customer).filter(Customer.id == customer_id).first()

    if not customer:
        logger.warning(f"Customer not found during update. Customer ID: {customer_id}")
        raise HTTPException(status_code=404, detail="Customer not found")

    if payload.phone:
        phone_exists = db.query(Customer).filter(Customer.phone == payload.phone, Customer.id != customer_id).first()

        if phone_exists:
            logger.warning(f"Phone already exists during update. Customer ID: {customer_id}")
            raise HTTPException(status_code=400, detail="Phone already registered")

    update_data = payload.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(customer, key, value)

    db.commit()
    db.refresh(customer)

    logger.info(f"Customer updated successfully. Customer ID: {customer.id}")

    return customer


# activate customer

def activate_customer_service(customer_id: int, db: Session):
    customer = db.query(Customer).filter(Customer.id == customer_id).first()

    if not customer:
        logger.warning(f"Customer not found during activation. Customer ID: {customer_id}")
        raise HTTPException(status_code=404, detail="Customer not found")

    customer.is_active = True

    db.commit()
    db.refresh(customer)

    logger.info(f"Customer activated. Customer ID: {customer.id}")

    return customer


# deactivate customer

def deactivate_customer_service(customer_id: int, db: Session):
    customer = db.query(Customer).filter(Customer.id == customer_id).first()

    if not customer:
        logger.warning(f"Customer not found during deactivation. Customer ID: {customer_id}")
        raise HTTPException(status_code=404, detail="Customer not found")

    customer.is_active = False

    db.commit()
    db.refresh(customer)

    logger.info(f"Customer deactivated. Customer ID: {customer.id}")

    return customer


# get current logged customer

def get_my_customer_service(user_id: int, db: Session):
    customer = db.query(Customer).options(joinedload(Customer.user)).filter(Customer.user_id == user_id).first()

    if not customer:
        logger.warning(f"Customer profile not found. User ID: {user_id}")
        raise HTTPException(status_code=404, detail="Customer not found")

    logger.info(f"Customer profile fetched. User ID: {user_id}")

    return customer