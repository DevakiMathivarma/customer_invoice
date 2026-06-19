from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

admin_token = None
customer_token = None
invoice_id = None
payment_id = None


# register customer

def test_register_customer():
    response = client.post(
        "/api/v1/auth/register",
        json={
            "name": "Devaki",
            "email": "devaki_test@gmail.com",
            "password": "devaki123",
            "phone": "9876543210",
            "address": "Madurai"
        }
    )

    assert response.status_code in [200, 201]


# admin login

def test_admin_login():
    global admin_token

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "admin@gmail.com",
            "password": "admin123"
        }
    )

    assert response.status_code == 200

    admin_token = response.json()["access_token"]

    assert admin_token is not None


# customer login

def test_customer_login():
    global customer_token

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "devaki_test@gmail.com",
            "password": "devaki123"
        }
    )

    assert response.status_code == 200

    customer_token = response.json()["access_token"]

    assert customer_token is not None


# create invoice

def test_create_invoice():
    global invoice_id

    response = client.post(
        "/api/v1/invoices",
        headers={
            "Authorization": f"Bearer {admin_token}"
        },
        json={
            "customer_id": 1,
            "tax": 100,
            "discount": 50,
            "due_date": "2026-12-31",
            "items": [
                {
                    "product_name": "Laptop",
                    "quantity": 1,
                    "price": 50000
                }
            ]
        }
    )

    assert response.status_code == 201

    invoice_id = response.json()["id"]

    assert invoice_id is not None


# get invoice

def test_get_invoice():
    response = client.get(
        f"/api/v1/invoices/{invoice_id}",
        headers={
            "Authorization": f"Bearer {customer_token}"
        }
    )

    assert response.status_code == 200


# make payment

def test_make_payment():
    global payment_id

    response = client.post(
        f"/api/v1/payments/pay/{invoice_id}",
        headers={
            "Authorization": f"Bearer {customer_token}"
        },
        json={
            "amount": 50050,
            "payment_method": "upi"
        }
    )

    assert response.status_code == 201

    payment_id = response.json()["id"]

    assert payment_id is not None


# duplicate payment prevention

def test_duplicate_payment():
    response = client.post(
        f"/api/v1/payments/pay/{invoice_id}",
        headers={
            "Authorization": f"Bearer {customer_token}"
        },
        json={
            "amount": 100,
            "payment_method": "upi"
        }
    )

    assert response.status_code == 400


# get payment

def test_get_payment():
    response = client.get(
        f"/api/v1/payments/{payment_id}",
        headers={
            "Authorization": f"Bearer {customer_token}"
        }
    )

    assert response.status_code == 200


# payment summary

def test_invoice_payment_summary():
    response = client.get(
        f"/api/v1/payments/invoice/{invoice_id}/summary",
        headers={
            "Authorization": f"Bearer {customer_token}"
        }
    )

    assert response.status_code == 200


# invoice filters

def test_invoice_filter():
    response = client.get(
        "/api/v1/invoices?status=paid",
        headers={
            "Authorization": f"Bearer {admin_token}"
        }
    )

    assert response.status_code == 200


# payment filters

def test_payment_filter():
    response = client.get(
        "/api/v1/payments?method=upi",
        headers={
            "Authorization": f"Bearer {admin_token}"
        }
    )

    assert response.status_code == 200


# pagination invoices

def test_invoice_pagination():
    response = client.get(
        "/api/v1/invoices?page=1&limit=10",
        headers={
            "Authorization": f"Bearer {admin_token}"
        }
    )

    assert response.status_code == 200


# pagination payments

def test_payment_pagination():
    response = client.get(
        "/api/v1/payments?page=1&limit=10",
        headers={
            "Authorization": f"Bearer {admin_token}"
        }
    )

    assert response.status_code == 200