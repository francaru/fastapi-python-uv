import datetime
from typing import List

from app.api import dtos
from app.api.dtos import ReservationStatus
from app.mapping import pagination
from app.services.biz_objects import Reservation


def from_create_dto(reservation: dtos.ReservationCreate) -> Reservation:
    """
    Creates a new reservation domain object from the given reservation creation DTO.

    Args:
        reservation (dtos.ReservationCreate): The reservation creation DTO.

    Returns:
        Reservation: The created reservation domain object.
    """

    now = datetime.datetime.now().astimezone(datetime.timezone.utc)

    return Reservation(
        product_sku=reservation.product_sku,
        quantity=reservation.quantity,
        ttl_seconds=reservation.ttl_seconds,
        status=ReservationStatus.active.value,
        created_at=now,
        expires_at=now + datetime.timedelta(seconds=reservation.ttl_seconds),
    )


def to_dto(reservation: Reservation) -> dtos.Reservation:
    """
    Creates a new reservation DTO from a given reservation domain object.

    Args:
        reservation (Reservation): The reservation domain object.

    Returns:
        dtos.Reservation: The created reservation DTO.
    """

    return dtos.Reservation(
        id=str(reservation.id),
        product_sku=reservation.product_sku,
        quantity=reservation.quantity,
        status=dtos.ReservationStatus(reservation.status),
        created_at=reservation.created_at.astimezone(datetime.timezone.utc),
        expires_at=reservation.expires_at.astimezone(datetime.timezone.utc),
    )


def to_list_dto(
    reservations: List[Reservation], page: int, size: int, total: int
) -> dtos.ReservationList:
    return dtos.ReservationList(
        data=[to_dto(reservation) for reservation in reservations],
        pagination=pagination.to_dto(page, size, total),
    )
