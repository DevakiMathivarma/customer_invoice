import logging

logger = logging.getLogger(__name__)


# payment success email

def send_payment_success_email(email: str, invoice_id: int, amount: float):
    logger.info(f"Payment Success Email Sent To {email} For Invoice {invoice_id} Amount {amount}")
    print(f"Payment Success Email Sent To {email} For Invoice {invoice_id} Amount {amount}")