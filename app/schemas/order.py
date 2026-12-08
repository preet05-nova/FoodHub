from decimal import Decimal
from datetime import datetime
from pydantic import BaseModel, ConfigDict,Field
from .delivery import DeliveryResponse


class OrderCheckout(BaseModel):
    recipient_name: str = Field(min_length=2, max_length=100)
    recipient_phone: str = Field(
    pattern=r"^[6-9]\d{9}$"
)
    delivery_address: str = Field(min_length=5, max_length=255)
    city: str
    state: str
    pincode: str = Field(min_length=6, max_length=10)


class OrderResponse(BaseModel):
    order_id: int
    customer_id: int
    total_amount: Decimal
    status: str
    created_at: datetime
    recipient_name: str | None = None
    recipient_phone: str | None = None
    delivery_address: str | None = None
    city: str | None = None
    state: str | None = None
    pincode: str | None = None

    delivery: DeliveryResponse | None = None

    model_config = ConfigDict(from_attributes=True)


class OrderStatusUpdate(BaseModel):
    status: str = Field(
        pattern="^(confirmed|processing|ready|out_for_delivery|delivered)$"
    )