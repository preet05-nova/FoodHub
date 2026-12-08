from sqlalchemy import String, Integer
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.orm import relationship
from app.db.base import Base

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.menu_item import MenuItem


class Category(Base):
    __tablename__ = "categories"

    category_id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )

    category_name: Mapped[str] = mapped_column(
        String(100),unique=True, nullable=False
    )
    menu_items = relationship(
    "MenuItem",
    back_populates="category"
)