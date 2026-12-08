from decimal import Decimal
from pydantic import BaseModel, Field


class CartItemCreate(BaseModel):
    item_id: int = Field(gt=0)
    quantity: int = Field(default=1, gt=0)


class CartItemResponse(BaseModel):
    cart_item_id:int
    item_id: int
    name: str
    price: Decimal
    quantity: int
    subtotal: Decimal


class CartResponse(BaseModel):
    items: list[CartItemResponse]
    total_amount: Decimal

class CartItemUpdate(BaseModel):
    quantity: int = Field(gt=0)