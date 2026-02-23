import uuid

from app.exceptions import HttpNotFoundException
from app.exceptions.error_codes import NotFoundErrorCodes


def to_uuid(uid: str) -> uuid.UUID:
    """
    Convert a UUID string to an uuid.UUID object.

    Args:
        uid (str): The UUID string to convert.

    Returns:
        uuid.UUID: The converted UUID object.
    """

    try:
        return uuid.UUID(uid)
    except ValueError:
        raise HttpNotFoundException(error_code=NotFoundErrorCodes.INVALID_ID_FORMAT)
