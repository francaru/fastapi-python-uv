import uuid
from typing import List

from sqlalchemy import desc, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.entities import StockAdjustmentEntity
from app.exceptions import (
    HttpConflictException,
    HttpInternalServerErrorException,
    HttpNotFoundException,
)
from app.exceptions.error_codes import ConflictErrorCodes, NotFoundErrorCodes
from app.services import ProductsService
from app.services.base import BaseService
from app.services.biz_objects import StockAdjustment


class StockAdjustmentsService(BaseService):
    """
    A business logic service for stock adjustments.

    Attributes:
        db (AsyncSession): The database session.
    """

    def __init__(self, db: AsyncSession):
        super().__init__(db)

    @classmethod
    def stock_adjustment_entity_to_object(
        cls, stock_adjustment_entity: StockAdjustmentEntity
    ) -> StockAdjustment:
        """
        Converts a stock adjustment entity to a stock adjustment domain object.

        Args:
            stock_adjustment_entity (StockAdjustmentEntity): A stock adjustment entity.

        Returns:
            StockAdjustment: A stock adjustment domain object.
        """

        return StockAdjustment(
            id_=stock_adjustment_entity.id,
            product_sku=stock_adjustment_entity.product_sku,
            delta=stock_adjustment_entity.delta,
            reason=stock_adjustment_entity.reason,
            created_at=stock_adjustment_entity.created_at,
        )

    async def count(self, product_sku: str) -> int:
        """
        Count the number of stock adjustments.

        Args:
            product_sku (str): The product sku.

        Returns:
            int: The number of stock adjustments.
        """

        return await self.db.scalar(
            select(func.count())
            .where(StockAdjustmentEntity.product_sku == product_sku)
            .select_from(StockAdjustmentEntity)
        )

    async def collect(self, product_sku: str, page: int, size: int) -> List[StockAdjustment]:
        """
        Get a paginated list of stock adjustments.

        Args:
            product_sku (str): The product sku.
            page (int): The page number.
            size (int): The page size.

        Returns:
            List[StockAdjustment]: A list of stock adjustments.
        """

        result = await self.db.execute(
            select(StockAdjustmentEntity)
            .order_by(desc(StockAdjustmentEntity.created_at))
            .where(StockAdjustmentEntity.product_sku == product_sku)
            .offset((page - 1) * size)
            .limit(size)
        )

        return [
            self.stock_adjustment_entity_to_object(stock_adjustment_entity)
            for stock_adjustment_entity in result.scalars().all()
        ]

    async def create(self, product_sku: str, stock_adjustment: StockAdjustment) -> StockAdjustment:
        """
        Create a new stock adjustment.

        Args:
            product_sku (str): The product sku.
            stock_adjustment (StockAdjustment): A stock adjustment domain object with the stock
                adjustment creation information.

        Returns:
            StockAdjustment: A stock adjustment domain object with the created stock
                adjustment information.
        """

        stock_adjustment_entity = StockAdjustmentEntity(
            id=uuid.uuid4(),
            product_sku=product_sku,
            delta=stock_adjustment.delta,
            reason=stock_adjustment.reason,
            created_at=stock_adjustment.created_at,
        )

        try:
            async with self.db.begin():
                products_service = ProductsService(self.db)
                product = await products_service.fetch_for_update(product_sku)

                new_stock = product.on_hand_stock + stock_adjustment_entity.delta

                if new_stock < 0:
                    raise HttpConflictException(ConflictErrorCodes.INSUFFICIENT_STOCK)

                # Update the on-hand stock of the product.
                product.on_hand_stock += stock_adjustment_entity.delta

                self.db.add(stock_adjustment_entity)

        except IntegrityError as exc:
            pg_code = getattr(getattr(exc, "orig", None), "pgcode", None)

            match pg_code:
                case "23503":
                    raise HttpNotFoundException(NotFoundErrorCodes.PRODUCT_NOT_FOUND)
                case "23505":
                    raise HttpConflictException(ConflictErrorCodes.RESOURCE_ALREADY_EXISTS)
                case _:
                    raise HttpInternalServerErrorException(uuid.uuid4())

        await self.db.refresh(stock_adjustment_entity)
        return self.stock_adjustment_entity_to_object(stock_adjustment_entity)
