from sqlalchemy import String, Integer, Boolean, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from typing import TYPE_CHECKING
from sqlalchemy.orm import relationship

if TYPE_CHECKING:
    from app.models.cart import Cart
    from app.models.order import Order

class Customer(Base):
    __tablename__ = "customers"

    customer_id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    name: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    email: Mapped[str] = mapped_column(
        String(255), unique=True, nullable=False
    )

    password_hash: Mapped[str] = mapped_column(
        String(255), nullable=False
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True
    )

    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


    role: Mapped[str] = mapped_column(
    String(20),
    default="customer",
    nullable=False
)
    phone_number: Mapped[str | None] = mapped_column(
    String(15),
    unique=True,
    nullable=True
)

    cart: Mapped["Cart | None"] = relationship(
    "Cart",
    back_populates="customer"
)
    orders: Mapped[list["Order"]] = relationship(
    "Order",
    back_populates="customer"
)