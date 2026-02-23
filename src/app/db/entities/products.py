from __future__ import annotations

import datetime
from typing import List

from sqlalchemy import DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.entities.base import Base


class ProductEntity(Base):
    """
    An entity representing a product.

    Attributes:
        sku (str): The sku of the product.
        external_ref (str): The external reference of the product.
        name (str): The name of the product.
        on_hand_stock (int): The stock amount on hand for the product.
        created_at (datetime): The date and time when the product was created.
        barcodes (List[BarcodeEntity]): The barcodes associated with the product.
        stock_adjustments (List[StockAdjustmentEntity]): The stock adjustments associated with
            the product.
        reservations (List[ReservationEntity]): The reservations associated with the product.
    """

    __tablename__ = "products"

    sku: Mapped[str] = mapped_column(String, primary_key=True)

    external_ref: Mapped[str] = mapped_column(String, unique=True, nullable=False)

    name: Mapped[str] = mapped_column(String, nullable=False)

    on_hand_stock: Mapped[int] = mapped_column(Integer, nullable=False)

    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    barcodes: Mapped[List["BarcodeEntity"]] = relationship(
        back_populates="product", lazy="selectin"
    )

    stock_adjustments: Mapped[List["StockAdjustmentEntity"]] = relationship(
        back_populates="product", lazy="selectin"
    )

    reservations: Mapped[List["ReservationEntity"]] = relationship(
        back_populates="product",
        lazy="selectin",
    )
