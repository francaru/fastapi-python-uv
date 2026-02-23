from abc import ABC

from sqlalchemy.ext.asyncio import AsyncSession


class BaseService(ABC):
    """
    An abstract class for business logic services.

    Attributes:
        db (AsyncSession): The database session.
    """

    def __init__(self, db: AsyncSession):
        self.db = db
