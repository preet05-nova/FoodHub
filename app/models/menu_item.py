
from decimal import Decimal

from sqlalchemy import String, Integer, Boolean, Numeric, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.category import Category

class MenuItem(Base):
    __tablename__ = "menu_items"

    item_id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )

    name: Mapped[str] = mapped_column(
        String(150), nullable=False
    )

    description: Mapped[str | None] = mapped_column(
        String(500), nullable=True
    )

    price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2), nullable=False
    )

    available: Mapped[bool] = mapped_column(
        Boolean, default=True
    )

    category_id: Mapped[int] = mapped_column(
        ForeignKey("categories.category_id"),
        nullable=False
    )

    category: Mapped["Category"] = relationship(
        "Category",
        back_populates="menu_items"
    )
