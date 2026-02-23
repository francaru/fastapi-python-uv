from app.api import dtos


def to_dto(page: int, size: int, total: int) -> dtos.Pagination:
    """
    Creates a pagination DTO from the provided details.

    Args:
        page (int): The page number.
        size (int): The page size.
        total (int): The total page size.

    Returns:
        dtos.Pagination: The created pagination object.
    """

    return dtos.Pagination(
        page=page,
        size=size,
        total=total,
    )
