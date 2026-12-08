from decimal import Decimal
from datetime import datetime
from pydantic import BaseModel, ConfigDict
from typing import Literal


class PaymentCreate(BaseModel):
    order_id: int
    payment_method:Literal["upi","card"]

from decimal import Decimal
from datetime import datetime
from pydantic import BaseModel, ConfigDict


class PaymentResponse(BaseModel):
    payment_id: int
    order_id: int
    amount: Decimal
    payment_method: str
    status: str
    gateway_order_id: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class GatewayOrderResponse(BaseModel):
    id: str
    amount: int
    currency: str
    status: str


class PaymentInitiationResponse(BaseModel):
    payment: PaymentResponse
    gateway_order: GatewayOrderResponse

class PaymentVerify(BaseModel):
    gateway_order_id: str
    gateway_payment_id: str
    signature: str

    model_config = ConfigDict(from_attributes=True)