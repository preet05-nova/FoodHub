from sqlalchemy import Integer,String, DateTime, ForeignKey, func,Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import TYPE_CHECKING
from decimal import Decimal
from app.db.base import Base

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.order import Order
    
class Payment(Base):
    __tablename__ = "payments"

    payment_id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )

    order_id: Mapped[int] = mapped_column(
        ForeignKey("orders.order_id"),
        nullable=False
    )

    amount:Mapped[Decimal]=mapped_column(Numeric(10,2),nullable=False)

    payment_method:Mapped[str]=mapped_column(String(30),nullable=False)

    status:Mapped[str]=mapped_column(String(30),default="pending",nullable=False)

    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    gateway_order_id: Mapped[str | None] = mapped_column(
            String(100),
            unique=True,
            nullable=True )
    
    order: Mapped["Order"] = relationship(
        "Order",
        back_populates="payments"
    )
    
    