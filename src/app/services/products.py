import uuid
from typing import List

from sqlalchemy import desc, func, select
from sqlalchemy.exc import IntegrityError, NoResultFound
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.entities import ProductEntity
from app.exceptions import (
    HttpConflictException,
    HttpInternalServerErrorException,
    HttpNotFoundException,
)
from app.exceptions.error_codes import ConflictErrorCodes, NotFoundErrorCodes
from app.services.base import BaseService
from app.services.biz_objects import Barcode, Product


class ProductsService(BaseService):
    """
    A business logic service for products.

    Attributes:
        db (AsyncSession): The database session.
    """

    def __init__(self, db: AsyncSession):
        super().__init__(db)

    @classmethod
    def product_entity_to_object(cls, product_entity: ProductEntity) -> Product:
        """
        Converts a product entity to a product domain object.

        Args:
            product_entity (ProductEntity): A product entity.

        Returns:
            Product: A product domain object.
        """

        return Product(
            external_ref=product_entity.external_ref,
            sku=product_entity.sku,
            name=product_entity.name,
            on_hand_stock=product_entity.on_hand_stock,
            created_at=product_entity.created_at,
            barcodes=[
                Barcode(
                    id_=barcode_entity.id,
                    code=barcode_entity.code,
                    type_=barcode_entity.type,
                    notes=barcode_entity.notes,
                    created_at=barcode_entity.created_at,
                )
                for barcode_entity in product_entity.barcodes
            ],
        )

    async def count(self) -> int:
        """
        Count the number of products.

        Returns:
            int: The number of products.
        """

        return await self.db.scalar(select(func.count()).select_from(ProductEntity))

    async def collect(self, page: int, size: int) -> List[Product]:
        """
        Get a paginated list of products.

        Args:
            page (int): The page number.
            size (int): The page size.

        Returns:
            List[Product]: A list of products.
        """

        result = await self.db.execute(
            select(ProductEntity)
            .order_by(desc(ProductEntity.created_at))
            .offset((page - 1) * size)
            .limit(size)
        )

        return [
            self.product_entity_to_object(product_entity)
            for product_entity in result.scalars().all()
        ]

    async def fetch(self, sku: str) -> Product:
        """
        Get a product.

        Args:
            sku (str): The sku of the product.

        Returns:
            Product: The fetched product.
        """

        result = await self.db.execute(select(ProductEntity).where(ProductEntity.sku == sku))

        try:
            product_entity = result.scalar_one()
        except NoResultFound:
            raise HttpNotFoundException(NotFoundErrorCodes.PRODUCT_NOT_FOUND)

        return self.product_entity_to_object(product_entity)

    async def fetch_for_update(self, sku: str) -> ProductEntity:
        """
        Get a product for transactional updates.

        Args:
            sku (str): The sku of the product.

        Returns:
            ProductEntity: The fetched product.
        """

        if not self.db.in_transaction():
            raise HttpInternalServerErrorException(uuid.uuid4())

        result = await self.db.execute(
            select(ProductEntity).where(ProductEntity.sku == sku).with_for_update()
        )

        try:
            return result.scalar_one()
        except NoResultFound:
            raise HttpNotFoundException(NotFoundErrorCodes.PRODUCT_NOT_FOUND)

    async def create(self, product: Product) -> Product:
        """
        Create a new product.

        Args:
            product (Product): A product domain object with the product creation information.

        Returns:
            Product: A product domain object with the created product information.
        """

        product_entity = ProductEntity(
            sku=product.sku,
            external_ref=product.external_ref,
            name=product.name,
            on_hand_stock=0,
            created_at=product.created_at,
        )

        try:
            async with self.db.begin():
                self.db.add(product_entity)

        except IntegrityError as exc:
            pg_code = getattr(getattr(exc, "orig", None), "pgcode", None)

            match pg_code:
                case "23505":
                    raise HttpConflictException(ConflictErrorCodes.RESOURCE_ALREADY_EXISTS)
                case _:
                    raise HttpInternalServerErrorException(uuid.uuid4())

        await self.db.refresh(product_entity)
        return self.product_entity_to_object(product_entity)
