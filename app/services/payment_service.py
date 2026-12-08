from sqlalchemy.orm import Session
from decimal import Decimal

from app.models.cart import Cart
from app.models.cart_item import CartItem
from app.models.menu_item import MenuItem
from app.models.customer import Customer
from app.models.order import Order
from app.models.payment import Payment
from app.services.mock_payment_gateway import create_gateway_order,verify_payment_signature
from app.schemas.payment import PaymentCreate

def create_payment(
    data: PaymentCreate,
    customer: Customer,
    db: Session
):
    order = db.query(Order).filter(
        Order.customer_id == customer.customer_id,
        Order.order_id == data.order_id
    ).first()

    if not order:
        return None

    gateway_order = create_gateway_order(order.total_amount)

    payment = Payment(
    order_id=order.order_id,
    amount=order.total_amount,
    payment_method=data.payment_method,
    status="pending",
    gateway_order_id=gateway_order["id"]
)

    db.add(payment)
    db.commit()
    db.refresh(payment)

    return {
    "payment": payment,
    "gateway_order": gateway_order
}

def verify_payment(
    gateway_order_id: str,
    gateway_payment_id: str,
    signature: str,
    customer: Customer,
    db: Session
):
    payment = db.query(Payment).join(Order).filter(
        Payment.gateway_order_id == gateway_order_id,
        Order.customer_id == customer.customer_id
    ).first()

    if not payment:
        return None

    is_valid = verify_payment_signature(
        gateway_order_id,
        gateway_payment_id,
        signature
    )

    if not is_valid:
        return False
    try:
       payment.status = "successful"
       payment.order.status = "confirmed"

       db.commit()
       db.refresh(payment)

    except Exception:
       db.rollback()
       raise

    return payment