from datetime import datetime
from pydantic import BaseModel, ConfigDict


class DeliveryResponse(BaseModel):
    delivery_id: int
    order_id: int
    status: str
    assigned_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


from pydantic import BaseModel, ConfigDict, Field

class DeliveryStatusUpdate(BaseModel):
    status: str = Field(
        pattern="^(assigned|picked_up|out_for_delivery|delivered|failed)$"
    )