import datetime
import uuid

from sqlalchemy import UUID, DateTime, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.entities.base import Base


class BarcodeEntity(Base):
    """
    An entity representing a barcode.

    Attributes:
        id (UUID): The unique id for the entity.
        product_sku (str): The product sku for the entity.
        code (str): The barcode's code.
        type (str): The barcode's type.
        notes (str): Additional notes about the barcode.
        created_at (datetime): Date and time when the barcode was created.
        product (ProductEntity): A reference to the product entity.
    """

    __tablename__ = "barcodes"

    id: Mapped[uuid.UUID] = mapped_column(UUID, primary_key=True)

    product_sku: Mapped[str] = mapped_column(
        String,
        ForeignKey("products.sku"),
        nullable=False,
        index=True,
    )

    code: Mapped[str] = mapped_column(String, nullable=False)

    type: Mapped[str] = mapped_column(String, nullable=False)

    notes: Mapped[str] = mapped_column(String, nullable=True)

    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    product: Mapped["ProductEntity"] = relationship(back_populates="barcodes", lazy="selectin")

    __table_args__ = (UniqueConstraint("code", "type", name="barcode_unique_key"),)
