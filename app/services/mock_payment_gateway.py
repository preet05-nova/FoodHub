import uuid
import hmac
import hashlib
import os
from dotenv import load_dotenv


load_dotenv()

MOCK_WEBHOOK_SECRET = os.getenv("MOCK_WEBHOOK_SECRET")

def create_gateway_order(amount):
    gateway_order_id = f"mock_order_{uuid.uuid4().hex[:12]}"

    return {
        "id": gateway_order_id,
        "amount": int(amount * 100),
        "currency": "INR",
        "status": "created"
    }

MOCK_GATEWAY_SECRET = os.getenv(
    "MOCK_GATEWAY_SECRET",
    "local-mock-secret"
)


def simulate_checkout(gateway_order_id: str):
    gateway_payment_id = f"mock_pay_{uuid.uuid4().hex[:12]}"

    message = f"{gateway_order_id}|{gateway_payment_id}"

    signature = hmac.new(
        MOCK_GATEWAY_SECRET.encode(),
        message.encode(),
        hashlib.sha256
    ).hexdigest()

    return {
        "gateway_order_id": gateway_order_id,
        "gateway_payment_id": gateway_payment_id,
        "signature": signature
    }

def verify_payment_signature(
    gateway_order_id: str,
    gateway_payment_id: str,
    received_signature: str
) -> bool:

    message = f"{gateway_order_id}|{gateway_payment_id}"

    expected_signature = hmac.new(
        MOCK_GATEWAY_SECRET.encode(),
        message.encode(),
        hashlib.sha256
    ).hexdigest()

    return hmac.compare_digest(
        expected_signature,
        received_signature
    )

def generate_webhook_signature(payload: bytes) -> str:
    return hmac.new(
        MOCK_WEBHOOK_SECRET.encode(),
        payload,
        hashlib.sha256
    ).hexdigest()


def verify_webhook_signature(
    payload: bytes,
    received_signature: str
) -> bool:
    expected_signature = generate_webhook_signature(payload)

    return hmac.compare_digest(
        expected_signature,
        received_signature
    )
