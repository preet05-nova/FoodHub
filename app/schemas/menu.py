from decimal import Decimal
from pydantic import BaseModel, Field, ConfigDict


class MenuItemCreate(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    description: str | None = Field(default=None, max_length=500)
    price: Decimal = Field(gt=0)
    category_id: int = Field(gt=0)

class MenuItemResponse(BaseModel):
    item_id: int
    name: str
    description: str | None
    price: Decimal
    available: bool
    category_id: int

    model_config = ConfigDict(from_attributes=True)

class MenuItemUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=150)
    description: str | None = Field(default=None, max_length=500)
    price: Decimal | None = Field(default=None, gt=0)
    available: bool | None = None
    category_id: int | None = Field(default=None, gt=0)

class CategoryCreate(BaseModel):
    category_name: str = Field(min_length=2, max_length=100)


class CategoryResponse(BaseModel):
    category_id: int
    category_name: str

    model_config = ConfigDict(from_attributes=True)

