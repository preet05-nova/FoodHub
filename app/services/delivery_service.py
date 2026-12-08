from sqlalchemy.orm import Session

from app.models.order import Order
from app.models.delivery import Delivery
from app.schemas.delivery import DeliveryStatusUpdate

def assign_delivery(order_id: int, db: Session):
    order = db.query(Order).filter(
        Order.order_id == order_id
    ).first()

    if not order:
        return None

    if order.status != "confirmed":
        return False

    existing_delivery = db.query(Delivery).filter(
        Delivery.order_id == order_id
    ).first()

    if existing_delivery:
        return False

    delivery = Delivery(
        order_id=order_id,
        status="assigned"
    )

    db.add(delivery)
    db.commit()
    db.refresh(delivery)

    return delivery

ALLOWED_TRANSITIONS = {
    "assigned": ["picked_up", "failed"],
    "picked_up": ["out_for_delivery", "failed"],
    "out_for_delivery": ["delivered", "failed"],
    "delivered": [],
    "failed": []
}

def update_delivery_status(delivery_id: int,data:DeliveryStatusUpdate, db: Session):

    delivery = db.query(Delivery).filter(
        Delivery.delivery_id == delivery_id
    ).first()

    if not delivery:
        return None

    allowed = ALLOWED_TRANSITIONS.get(delivery.status, [])

    if data.status not in allowed:
       return False

    delivery.status=data.status

    if data.status == "out_for_delivery":
      delivery.order.status = "out_for_delivery"

    elif data.status == "delivered":
      delivery.order.status = "delivered"

    db.commit()
    db.refresh(delivery)

    return delivery
