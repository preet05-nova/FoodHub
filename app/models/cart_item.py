from sqlalchemy import Integer, ForeignKey, UniqueConstraint, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import TYPE_CHECKING

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.cart import Cart
    from app.models.menu_item import MenuItem


class CartItem(Base):
    __tablename__ = "cart_items"

    __table_args__ = (
        UniqueConstraint("cart_id", "item_id", name="uq_cart_item"),
        CheckConstraint("quantity > 0", name="ck_cart_item_quantity"),
    )

    cart_item_id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )

    cart_id: Mapped[int] = mapped_column(
        ForeignKey("carts.cart_id"), nullable=False
    )

    item_id: Mapped[int] = mapped_column(
        ForeignKey("menu_items.item_id"), nullable=False
    )

    quantity: Mapped[int] = mapped_column(
        Integer, default=1, nullable=False
    )

    cart: Mapped["Cart"] = relationship(
        "Cart", back_populates="items"
    )

    menu_item: Mapped["MenuItem"] = relationship("MenuItem")