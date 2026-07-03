from sqlalchemy import Integer, Boolean, String, ForeignKey, DateTime, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship, DeclarativeBase
from app.database import Base
from datetime import datetime
from decimal import Decimal

class Category(Base):
    __tablename__ = "categories"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    parent_id: Mapped[int | None] = mapped_column(ForeignKey("categories.id"), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    products: Mapped[list["Product"]] = relationship("Product",
                                                     back_populates="category",
                                                     cascade="all, delete-orphan",
                                                     )
    parent: Mapped["Category | None"] = relationship("Category",
                                             back_populates="children",
                                             remote_side="Category.id",)
    children: Mapped[list["Category"]] = relationship("Category",
                                                back_populates="parent",)

