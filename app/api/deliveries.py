from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.dependencies import require_role
from app.models.customer import Customer
from app.services.delivery_service import assign_delivery,update_delivery_status
from app.schemas.delivery import DeliveryResponse,DeliveryStatusUpdate

router = APIRouter(prefix="/admin/deliveries", tags=["Admin Deliveries"])


@router.post("/assign/{order_id}", response_model=DeliveryResponse)
def admin_assign_delivery(
    order_id: int,
    db: Session = Depends(get_db),
    admin: Customer = Depends(require_role("admin"))
):
    result = assign_delivery(order_id, db)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    if result is False:
        raise HTTPException(
            status_code=400,
            detail="Order must be confirmed and must not have an existing delivery"
        )

    return result

@router.patch("/{delivery_id}", response_model=DeliveryResponse)
def update_delivery(delivery_id:int,
        data:DeliveryStatusUpdate,
        db:Session=Depends(get_db),
        admin:Customer=Depends(require_role("admin"))):
    
    delivery= update_delivery_status(delivery_id,data,db)

    if delivery is None:
        raise HTTPException(
            status_code=404,
            detail="order not found"
        )

    if delivery is False:
        raise HTTPException(
        status_code=400,
        detail="Invalid delivery status transition"
    )
    return delivery

    