from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import get_current_customer
from app.models.customer import Customer
from app.schemas.cart import CartItemCreate,CartItemResponse,CartResponse,CartItemUpdate
from app.services.cart_service import add_to_cart,get_cart,remove_cart_item
from app.services.cart_service import update_cart_item as update_cart_item_service
from app.core.dependencies import require_role


router = APIRouter(prefix="/cart", tags=["Cart"])


@router.post("/items", status_code=status.HTTP_201_CREATED)
def add_cart_item(
    data: CartItemCreate,
    db: Session = Depends(get_db),
    customer: Customer = Depends(require_role("customer"))
):
    cart_item = add_to_cart(data, customer, db)

    if cart_item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Menu item not found or unavailable"
        )

    return {
        "message": "Item added to cart successfully",
        "cart_item_id": cart_item.cart_item_id,
        "item_id": cart_item.item_id,
        "quantity": cart_item.quantity
    }



@router.get("/items", response_model=CartResponse)
def get_cart_items(
    db: Session = Depends(get_db),
    customer: Customer = Depends(require_role("customer"))
):
    cart = get_cart(customer, db)
    return cart

@router.patch("/items/{cart_item_id}")
def update_cart_item(cart_item_id:int,
    data:CartItemUpdate,
    db: Session = Depends(get_db),
    customer: Customer = Depends(require_role("customer"))
):
    updated_cart = update_cart_item_service(
        cart_item_id, data, customer, db
    )

    if updated_cart is None:
        raise HTTPException(
            status_code=404,
            detail="Cart item not found"
        )

    return {
        "message": "Cart item updated successfully",
        "cart_item_id": updated_cart.cart_item_id,
        "quantity": updated_cart.quantity
    }

@router.delete("/items/{cart_item_id}")
def delete_cart_item(
    cart_item_id: int,
    db: Session = Depends(get_db),
    customer: Customer = Depends(require_role("customer"))
):
    result = remove_cart_item(cart_item_id, customer, db)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Cart item not found"
        )

    return {"message": "Cart item removed successfully"}

    