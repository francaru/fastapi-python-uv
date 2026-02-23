import uuid

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.entities.barcodes import BarcodeEntity
from app.exceptions import (
    HttpConflictException,
    HttpInternalServerErrorException,
    HttpNotFoundException,
)
from app.exceptions.error_codes import ConflictErrorCodes, NotFoundErrorCodes
from app.services.base import BaseService
from app.services.biz_objects import Barcode


class BarcodesService(BaseService):
    """
    A business logic service for barcodes.

    Attributes:
        db (AsyncSession): The database session.
    """

    def __init__(self, db: AsyncSession):
        super().__init__(db)

    @classmethod
    def barcode_entity_to_object(cls, barcode_entity: BarcodeEntity) -> Barcode:
        """
        Converts a barcode entity to a barcode domain object.

        Args:
            barcode_entity (BarcodeEntity): A barcode entity.

        Returns:
            Barcode: A barcode domain object.
        """

        return Barcode(
            id_=barcode_entity.id,
            code=barcode_entity.code,
            type_=barcode_entity.type,
            notes=barcode_entity.notes,
            created_at=barcode_entity.created_at,
        )

    async def create(self, product_sku: str, barcode: Barcode) -> Barcode:
        """
        Create a new barcode.

        Args:
            product_sku (str): The product sku.
            barcode (Barcode): A barcode domain object with the barcode creation information.

        Returns:
            Barcode: A barcode domain object with the created barcode information.
        """

        barcode_entity = BarcodeEntity(
            id=uuid.uuid4(),
            product_sku=product_sku,
            code=barcode.code,
            type=barcode.type,
            notes=barcode.notes,
            created_at=barcode.created_at,
        )

        try:
            async with self.db.begin():
                self.db.add(barcode_entity)

        except IntegrityError as exc:
            pg_code = getattr(getattr(exc, "orig", None), "pgcode", None)

            match pg_code:
                case "23503":
                    raise HttpNotFoundException(NotFoundErrorCodes.PRODUCT_NOT_FOUND)
                case "23505":
                    raise HttpConflictException(ConflictErrorCodes.RESOURCE_ALREADY_EXISTS)
                case _:
                    raise HttpInternalServerErrorException(uuid.uuid4())

        await self.db.refresh(barcode_entity)
        return self.barcode_entity_to_object(barcode_entity)
