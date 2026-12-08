from sqlalchemy import Integer,String, DateTime, ForeignKey, func,Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import TYPE_CHECKING
from decimal import Decimal
from app.db.base import Base

if TYPE_CHECKING:
    from app.models.customer import Customer
    from app.models.cart_item import CartItem
    from app.models.order_item import OrderItem
    from app.models.payment import Payment

class Order(Base):
    __tablename__ = "orders"

    order_id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )

    customer_id: Mapped[int] = mapped_column(
        ForeignKey("customers.customer_id"),
        nullable=False
    )

    total_amount:Mapped[Decimal]=mapped_column(Numeric(10,2),nullable=False)

    status:Mapped[str]=mapped_column(String(30),default="pending",nullable=False)

    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )
    recipient_name: Mapped[str] = mapped_column(String(100), nullable=True)
    recipient_phone: Mapped[str] = mapped_column(String(15), nullable=True)
    delivery_address: Mapped[str] = mapped_column(String(255), nullable=True)
    city: Mapped[str] = mapped_column(String(100), nullable=True)
    state: Mapped[str] = mapped_column(String(100), nullable=True)
    pincode: Mapped[str] = mapped_column(String(10), nullable=True)

    customer_notes: Mapped[str | None] = mapped_column(
    String(255),
    nullable=True
)

    customer: Mapped["Customer"] = relationship(
        "Customer",
        back_populates="orders"
    )
    items: Mapped[list["OrderItem"]] = relationship(
    "OrderItem",
    back_populates="order",
    cascade="all, delete-orphan"
)

    payments: Mapped[list["Payment"]] = relationship(
    "Payment",
    back_populates="order"
)
    delivery = relationship(
    "Delivery",
    back_populates="order",
    uselist=False
)