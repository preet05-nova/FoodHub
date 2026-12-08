from sqlalchemy.orm import Session

from app.models.cart import Cart
from app.models.cart_item import CartItem
from app.models.menu_item import MenuItem
from app.models.customer import Customer
from app.schemas.cart import CartItemCreate,CartItemUpdate


def add_to_cart(
    data: CartItemCreate,
    customer: Customer,
    db: Session
):
    # 1. Find customer's cart
    cart = db.query(Cart).filter(
        Cart.customer_id == customer.customer_id
    ).first()

    # 2. Create cart if it doesn't exist
    if not cart:
        cart = Cart(customer_id=customer.customer_id)
        db.add(cart)
        db.flush()

    # 3. Check whether menu item exists and is available
    menu_item = db.query(MenuItem).filter(
        MenuItem.item_id == data.item_id,
        MenuItem.available == True
    ).first()

    if not menu_item:
        return None

    # 4. Check whether item already exists in cart
    cart_item = db.query(CartItem).filter(
        CartItem.cart_id == cart.cart_id,
        CartItem.item_id == data.item_id
    ).first()

    # 5. Increase quantity or create new cart item
    if cart_item:
        cart_item.quantity += data.quantity
    else:
        cart_item = CartItem(
            cart_id=cart.cart_id,
            item_id=data.item_id,
            quantity=data.quantity
        )
        db.add(cart_item)

    # 6. Save changes
    db.commit()
    db.refresh(cart_item)

    return cart_item

from decimal import Decimal

def get_cart(customer: Customer, db: Session):
    cart = db.query(Cart).filter(
        Cart.customer_id == customer.customer_id
    ).first()

    if not cart:
        return {
            "items": [],
            "total_amount": Decimal("0.00")
        }

    cart_items = db.query(CartItem).filter(
        CartItem.cart_id == cart.cart_id
    ).all()

    items = []
    total_amount = Decimal("0.00")

    for cart_item in cart_items:
        menu_item = db.query(MenuItem).filter(
            MenuItem.item_id == cart_item.item_id
        ).first()

        if not menu_item:
            continue

        subtotal = menu_item.price * cart_item.quantity
        total_amount += subtotal

        items.append({
            "cart_item_id": cart_item.cart_item_id,
            "item_id": menu_item.item_id,
            "name": menu_item.name,
            "price": menu_item.price,
            "quantity": cart_item.quantity,
            "subtotal": subtotal
        })

    return {
        "items": items,
        "total_amount": total_amount
    }

def update_cart_item(
    cart_item_id: int,
    data: CartItemUpdate,
    customer: Customer,
    db: Session
):
    cart = db.query(Cart).filter(
        Cart.customer_id == customer.customer_id
    ).first()

    if not cart:
        return None

    cart_item = db.query(CartItem).filter(
        CartItem.cart_item_id == cart_item_id,
        CartItem.cart_id == cart.cart_id
    ).first()

    if not cart_item:
        return None

    cart_item.quantity = data.quantity

    db.commit()
    db.refresh(cart_item)

    return cart_item

def remove_cart_item(
    cart_item_id: int,
    customer: Customer,
    db: Session
):
    cart = db.query(Cart).filter(
        Cart.customer_id == customer.customer_id
    ).first()

    if not cart:
        return None

    cart_item = db.query(CartItem).filter(
        CartItem.cart_item_id == cart_item_id,
        CartItem.cart_id == cart.cart_id
    ).first()

    if not cart_item:
        return None

    db.delete(cart_item)
    db.commit()

    return True