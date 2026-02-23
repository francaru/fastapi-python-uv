import datetime

from app.api import dtos
from app.services.biz_objects import Barcode


def from_create_dto(barcode: dtos.Barcode) -> Barcode:
    """
    Creates a new barcode domain object from the given barcode creation DTO.

    Args:
        barcode (dtos.Barcode): The barcode creation DTO.

    Returns:
        Barcode: The created barcode domain object.
    """

    now = datetime.datetime.now().astimezone(datetime.timezone.utc)

    return Barcode(
        code=barcode.code,
        type_=barcode.type,
        notes=barcode.notes,
        created_at=now,
    )


def to_dto(barcode: Barcode) -> dtos.Barcode:
    """
    Creates a new barcode DTO from a given barcode domain object.

    Args:
        barcode (Barcode): The barcode domain object.

    Returns:
        dtos.Barcode: The created barcode DTO.
    """

    return dtos.Barcode(
        code=barcode.code,
        type=barcode.type,
        notes=barcode.notes,
    )
