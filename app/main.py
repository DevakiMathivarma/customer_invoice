import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.db import Base, engine, SessionLocal
from app.models import User, UserRole
from app.auth.auth import hash_password

from app.routes.auth import router as auth_router
from app.routes.customers import router as customer_router
from app.routes.invoices import router as invoice_router
from app.routes.payments import router as payment_router


# logging configuration
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
    filename="app.log",
    filemode="a"
)

logger = logging.getLogger(__name__)


# create tables

Base.metadata.create_all(bind=engine)


# create app

app = FastAPI(
    title="Billing and Payment Management System",
    version="1.0.0"
)


# cors configuration

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# create default admin

def create_admin():
    db: Session = SessionLocal()

    try:
        existing_admin = db.query(User).filter(User.role == UserRole.ADMIN).first()

        if not existing_admin:
            admin = User(
                username="admin",
                email="admin@gmail.com",
                password=hash_password("admin123"),
                role=UserRole.ADMIN
            )

            db.add(admin)
            db.commit()

            logger.info("Default admin created successfully")

        else:
            logger.info("Admin already exists")

    finally:
        db.close()


# startup event

@app.on_event("startup")
def startup():
    logger.info("Application Started")
    create_admin()


# root endpoint

@app.get("/")
def home():
    return {
        "message": "Billing and Payment Management System API Running"
    }


# include routers

app.include_router(auth_router)
app.include_router(customer_router)
app.include_router(invoice_router)
app.include_router(payment_router)