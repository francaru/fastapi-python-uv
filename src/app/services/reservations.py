import datetime
import uuid
from typing import List

from sqlalchemy import desc, func, select
from sqlalchemy.exc import IntegrityError, NoResultFound
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.entities import ReservationEntity
from app.exceptions import (
    HttpConflictException,
    HttpInternalServerErrorException,
    HttpNotFoundException,
)
from app.exceptions.error_codes import ConflictErrorCodes, NotFoundErrorCodes
from app.services import ProductsService
from app.services.base import BaseService
from app.services.biz_objects import Reservation


class ReservationsService(BaseService):
    """
    A business logic service for reservations.

    Attributes:
        db (AsyncSession): The database session.
    """

    def __init__(self, db: AsyncSession):
        super().__init__(db)

    @classmethod
    def reservation_entity_to_object(cls, reservation_entity: ReservationEntity) -> Reservation:
        """
        Converts a reservation entity to a reservation domain object.

        Args:
            reservation_entity (ReservationEntity): A reservation entity.

        Returns:
            Reservation: A reservation domain object.
        """

        return Reservation(
            id_=reservation_entity.id,
            product_sku=reservation_entity.product_sku,
            quantity=reservation_entity.quantity,
            status=reservation_entity.status,
            ttl_seconds=reservation_entity.ttl_seconds,
            created_at=reservation_entity.created_at,
            expires_at=reservation_entity.expires_at,
        )

    async def count(self) -> int:
        """
        Count the number of reservations.

        Returns:
            int: The number of reservations.
        """

        return await self.db.scalar(select(func.count()).select_from(ReservationEntity))

    async def collect(self, page: int, size: int) -> List[Reservation]:
        """
        Get a paginated list of reservations.

        Args:
            page (int): The page number.
            size (int): The page size.

        Returns:
            List[Reservation]: A list of reservations.
        """

        result = await self.db.execute(
            select(ReservationEntity)
            .order_by(desc(ReservationEntity.created_at))
            .offset((page - 1) * size)
            .limit(size)
        )

        return [
            self.reservation_entity_to_object(reservation_entity)
            for reservation_entity in result.scalars().all()
        ]

    async def fetch(self, id_: uuid.UUID) -> Reservation:
        """
        Get a reservation.

        Args:
            id_ (uuid.UUID): The ID of the reservation.

        Returns:
            Reservation: The fetched reservation.
        """

        result = await self.db.execute(select(ReservationEntity).where(ReservationEntity.id == id_))

        try:
            reservation_entity = result.scalar_one()
        except NoResultFound:
            raise HttpNotFoundException(NotFoundErrorCodes.PRODUCT_NOT_FOUND)

        return self.reservation_entity_to_object(reservation_entity)

    async def create(self, reservation: Reservation) -> Reservation:
        """
        Create a new reservation.

        Args:
            reservation (Reservation): A reservation domain object with the reservation
                creation information.

        Returns:
            Reservation: A reservation domain object with the created reservation information.
        """

        reservation_entity = ReservationEntity(
            id=uuid.uuid4(),
            product_sku=reservation.product_sku,
            quantity=reservation.quantity,
            ttl_seconds=reservation.ttl_seconds,
            status=reservation.status,
            created_at=reservation.created_at,
            expires_at=reservation.expires_at,
        )

        try:
            async with self.db.begin():
                products_service = ProductsService(self.db)
                product = await products_service.fetch_for_update(reservation_entity.product_sku)

                available_stock = product.on_hand_stock - sum(
                    product_res.quantity
                    for product_res in product.reservations
                    if product_res.status == "active"
                    and product_res.expires_at
                    > datetime.datetime.now().astimezone(datetime.timezone.utc)
                )

                if available_stock < reservation_entity.quantity:
                    raise HttpConflictException(ConflictErrorCodes.INSUFFICIENT_STOCK)

                self.db.add(reservation_entity)

        except IntegrityError as exc:
            pg_code = getattr(getattr(exc, "orig", None), "pgcode", None)

            match pg_code:
                case "23503":
                    raise HttpNotFoundException(NotFoundErrorCodes.PRODUCT_NOT_FOUND)
                case _:
                    raise HttpInternalServerErrorException(uuid.uuid4())

        await self.db.refresh(reservation_entity)
        return self.reservation_entity_to_object(reservation_entity)

    async def confirm_reservation(self, id_: uuid.UUID) -> Reservation:
        """
        Confirm a reservation.

        Args:
            id_ (uuid.UUID): The ID of the reservation.

        Returns:
            Reservation: The confirmed reservation.
        """

        async with self.db.begin():
            try:
                reservation_entity = (
                    await self.db.execute(
                        select(ReservationEntity)
                        .where(ReservationEntity.id == id_)
                        .with_for_update()
                    )
                ).scalar_one()
            except NoResultFound:
                raise HttpNotFoundException(NotFoundErrorCodes.RESERVATION_NOT_FOUND)

            if reservation_entity.status != "active":
                raise HttpConflictException(ConflictErrorCodes.RESERVATION_NOT_ACTIVE)

            if reservation_entity.expires_at <= datetime.datetime.now().astimezone(
                datetime.timezone.utc
            ):
                raise HttpConflictException(ConflictErrorCodes.RESERVATION_EXPIRED)

            reservation_entity.product.on_hand_stock -= reservation_entity.quantity
            reservation_entity.status = "confirmed"

            reservation = self.reservation_entity_to_object(reservation_entity)

        return reservation

    async def release_reservation(self, id_: uuid.UUID) -> Reservation:
        """
        Release a reservation.

        Args:
            id_ (uuid.UUID): The ID of the reservation.

        Returns:
            Reservation: The released reservation.
        """

        async with self.db.begin():
            try:
                reservation_entity = (
                    await self.db.execute(
                        select(ReservationEntity)
                        .where(ReservationEntity.id == id_)
                        .with_for_update()
                    )
                ).scalar_one()
            except NoResultFound:
                raise HttpNotFoundException(NotFoundErrorCodes.RESERVATION_NOT_FOUND)

            if reservation_entity.status != "active":
                raise HttpConflictException(ConflictErrorCodes.RESERVATION_NOT_ACTIVE)

            reservation_entity.status = "released"

            reservation = self.reservation_entity_to_object(reservation_entity)

        return reservation
