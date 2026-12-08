from sqlalchemy.orm import Session
from decimal import Decimal

from app.models.cart import Cart
from app.models.cart_item import CartItem
from app.models.menu_item import MenuItem
from app.models.customer import Customer
from app.models.order import Order
from app.models.order_item import OrderItem
from app.schemas.order import OrderStatusUpdate,OrderCheckout


def create_order(data: OrderCheckout, customer: Customer, db: Session):
    cart = db.query(Cart).filter(
        Cart.customer_id == customer.customer_id
    ).first()

    if not cart:
        return None

    cart_items = db.query(CartItem).filter(
        CartItem.cart_id == cart.cart_id
    ).all()

    if not cart_items:
        return None

    total_amount = Decimal("0.00")
    validated_items = []

    # Validate items and calculate total
    for cart_item in cart_items:
        menu_item = db.query(MenuItem).filter(
            MenuItem.item_id == cart_item.item_id,
            MenuItem.available == True
        ).first()

        if not menu_item:
            return None

        subtotal = menu_item.price * cart_item.quantity
        total_amount += subtotal

        validated_items.append((cart_item, menu_item))

    try:
        # Create order with delivery details
        order = Order(
            customer_id=customer.customer_id,
            total_amount=total_amount,
            status="pending",
            recipient_name=data.recipient_name,
            recipient_phone=data.recipient_phone,
            delivery_address=data.delivery_address,
            city=data.city,
            state=data.state,
            pincode=data.pincode
        )

        db.add(order)
        db.flush()

        # Create order items
        for cart_item, menu_item in validated_items:
            order_item = OrderItem(
                order_id=order.order_id,
                item_id=cart_item.item_id,
                quantity=cart_item.quantity,
                price_at_purchase=menu_item.price
            )
            db.add(order_item)

        # Clear cart
        for cart_item in cart_items:
            db.delete(cart_item)

        db.commit()
        db.refresh(order)

        return order

    except Exception:
        db.rollback()
        raise


def get_orders(customer: Customer, db: Session):

    orders=db.query(Order).filter(
        Order.customer_id==customer.customer_id
        ).order_by(Order.created_at.desc()).all()

    return orders

def get_order_by_id(order_id: int, customer: Customer, db: Session):

    order = db.query(Order).filter(
        Order.order_id == order_id,
        Order.customer_id == customer.customer_id
    ).first()

    return order

ALLOWED_ORDER_TRANSITIONS = {
    "pending": ["confirmed", "cancelled"],
    "confirmed": ["processing"],
    "processing": ["ready"],
    "ready": ["out_for_delivery"],
    "out_for_delivery": ["delivered"],
    "delivered": [],
    "cancelled": []
}

def update_order_status(order_id:int,
        data:OrderStatusUpdate,
        db:Session):

    order=db.query(Order).filter(Order.order_id==order_id).first()

    if not order:
        return None

    allowed_statuses = ALLOWED_ORDER_TRANSITIONS.get(order.status, [])

    if data.status not in allowed_statuses:
        return False

    order.status = data.status

    db.commit()
    db.refresh(order)

    return order  

def cancel_order(order_id:int,customer:Customer,db:Session):
    order=db.query(Order).filter(
        Order.customer_id==customer.customer_id,
        Order.order_id==order_id).first()

    if not order:
        return None

    if order.status!="pending":
        return False
    
    order.status="cancelled"

    db.commit()
    db.refresh(order)

    return order

    
def get_all_orders(db: Session):
    orders = db.query(Order).order_by(
        Order.created_at.desc()
    ).all()

    return orders