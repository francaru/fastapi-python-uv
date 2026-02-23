import datetime
import uuid

from sqlalchemy import UUID, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.entities.base import Base


class StockAdjustmentEntity(Base):
    """
    An entity representing a stock adjustment.

    Attributes:
        id (UUID): The unique id for the entity.
        product_sku (str): The product sku for the entity.
        delta (int): The quantity adjustment for the product.
        reason (str): The reason for the stock adjustment.
        created_at (datetime): Date and time when the stock adjustment was created.
        product (ProductEntity): A reference to the product entity.
    """

    __tablename__ = "stock_adjustments"

    id: Mapped[uuid.UUID] = mapped_column(UUID, primary_key=True)

    product_sku: Mapped[str] = mapped_column(
        String,
        ForeignKey("products.sku"),
        nullable=False,
        index=True,
    )

    delta: Mapped[int] = mapped_column(Integer, nullable=False)

    reason: Mapped[str] = mapped_column(String, nullable=False)

    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    product: Mapped["ProductEntity"] = relationship(
        back_populates="stock_adjustments", lazy="selectin"
    )
