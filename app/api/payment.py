from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.customer import Customer
from app.core.dependencies import require_role
from app.schemas.payment import PaymentCreate, PaymentInitiationResponse
from app.services.payment_service import create_payment
from app.schemas.payment import PaymentVerify
from app.services.payment_service import verify_payment
from app.services.mock_payment_gateway import simulate_checkout
from app.models.payment import Payment
from app.models.order import Order
from fastapi import Request
from app.services.mock_payment_gateway import verify_webhook_signature

router = APIRouter(prefix="/payments", tags=["Payments"])


@router.post(
    "",
    response_model=PaymentInitiationResponse,
    status_code=status.HTTP_201_CREATED
)
def make_payment(
    data: PaymentCreate,
    db: Session = Depends(get_db),
    customer: Customer = Depends(require_role("customer"))
):
    payment = create_payment(data, customer, db)

    if payment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )

    return payment

@router.post("/verify")
def verify_payment_api(
    data: PaymentVerify,
    db: Session = Depends(get_db),
    customer: Customer = Depends(require_role("customer"))
):
    result = verify_payment(
        data.gateway_order_id,
        data.gateway_payment_id,
        data.signature,
        customer,
        db
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Payment not found"
        )

    if result is False:
        raise HTTPException(
            status_code=400,
            detail="Invalid payment signature"
        )

    return {
        "message": "Payment verified successfully",
        "payment_id": result.payment_id,
        "status": result.status
    }

@router.post("/mock-checkout")
def mock_checkout(
    gateway_order_id: str,
    db: Session = Depends(get_db),
    customer: Customer = Depends(require_role("customer"))
):
    payment = db.query(Payment).join(Order).filter(
        Payment.gateway_order_id == gateway_order_id,
        Order.customer_id == customer.customer_id
    ).first()

    if not payment:
        raise HTTPException(
            status_code=404,
            detail="Payment not found"
        )

    if payment.status != "pending":
        raise HTTPException(
            status_code=400,
            detail="Payment is not pending"
        )

    return simulate_checkout(gateway_order_id)

@router.post("/webhook")
async def payment_webhook(request: Request):
    payload = await request.body()

    received_signature = request.headers.get(
        "X-Mock-Signature"
    )

    if not received_signature:
        raise HTTPException(
            status_code=400,
            detail="Missing webhook signature"
        )

    is_valid = verify_webhook_signature(
        payload,
        received_signature
    )

    if not is_valid:
        raise HTTPException(
            status_code=400,
            detail="Invalid webhook signature"
        )

    return {
        "message": "Webhook signature verified successfully"
    }