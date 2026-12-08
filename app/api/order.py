from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.customer import Customer
from app.core.dependencies import require_role,get_current_customer
from app.services.order_service import create_order,cancel_order,get_all_orders,get_order_by_id
from app.services.order_service import get_orders as get_orders_service
from app.services.order_service import update_order_status as update_order_status_service

from app.schemas.order import OrderResponse,OrderStatusUpdate,OrderCheckout


router = APIRouter(prefix="/orders", tags=["Orders"])

@router.post("/checkout")
def cart_checkout(
    data: OrderCheckout,
    db: Session = Depends(get_db),
    customer: Customer = Depends(require_role("customer"))
):
    order_checkout = create_order(data, customer, db)

    if order_checkout is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cart is empty or a menu item is unavailable"
        )

    return order_checkout

@router.get(
    "/my",
    response_model=list[OrderResponse]
)
def get_my_orders(
    db: Session = Depends(get_db),
    customer: Customer = Depends(require_role("customer"))
):
    my_orders = get_orders_service(customer, db)

    return my_orders

@router.get("/{order_id}",response_model=OrderResponse)
def get_order_details(
    order_id: int,
    db: Session = Depends(get_db),
    customer: Customer = Depends(require_role("customer"))
):
    order = get_order_by_id(order_id, customer, db)

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    return order

@router.patch(
    "/{order_id}/cancel",
    response_model=OrderResponse
)
def customer_cancel_order(
    order_id:int,
    db: Session = Depends(get_db),
    customer: Customer = Depends(require_role("customer"))
):
    order= cancel_order(order_id,customer,db)

    if order is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Order not found"
            )
    
    if order is False:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Only pending orders can be cancelled"
                )

    return order

admin_router = APIRouter(prefix="/admin/orders", tags=["Admin Orders"])

@admin_router.patch(
    "/{order_id}/status",
    response_model=OrderResponse
)
def change_order_status(
    order_id:int,
    data:OrderStatusUpdate,
    db: Session = Depends(get_db),
    customer: Customer = Depends(require_role("admin"))
):
    updated_order = update_order_status_service(order_id,data,db)

    if updated_order is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Order not found"
            )
    if updated_order is False:
          raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid order transition"
          )

    return updated_order

@admin_router.get("/",
    response_model=list[OrderResponse]
)
def get_all_orders_admin(
    db: Session = Depends(get_db),
    admin: Customer = Depends(require_role("admin"))
):
    orders = get_all_orders(db)
    return orders


