import datetime
import uuid

from sqlalchemy import UUID, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.entities.base import Base


class ReservationEntity(Base):
    """
    An entity representing a product.

    Attributes:
        id (UUID): Mapped barcode id.
        product_sku (str): The SKU of the product.
        quantity (int): The number of reserved units.
        ttl_seconds (int): The amount of time the product in reservation.
        status (str): The status of the reservation.
        created_at (datetime): The date and time when the reservation was created.
        expires_at (datetime): The date and time when the reservation expires.
        product (ProductEntity): A reference to the product entity.
    """

    __tablename__ = "reservations"

    id: Mapped[uuid.UUID] = mapped_column(UUID, primary_key=True)

    product_sku: Mapped[str] = mapped_column(
        String,
        ForeignKey("products.sku"),
        nullable=False,
        index=True,
    )

    quantity: Mapped[int] = mapped_column(Integer, nullable=False)

    ttl_seconds: Mapped[int] = mapped_column(Integer, nullable=False)

    status: Mapped[str] = mapped_column(String, nullable=False, index=True)

    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    expires_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    product: Mapped["ProductEntity"] = relationship(back_populates="reservations", lazy="selectin")
