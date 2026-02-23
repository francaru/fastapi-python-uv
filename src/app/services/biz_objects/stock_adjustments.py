import datetime
import uuid


class StockAdjustment:
    """
    A domain object representing a barcode.

    Attributes:
        id (uuid.UUID): The ID of the stock adjustment.
        product_sku (str): The product sku of the adjustment.
        delta (int): The delta value for the adjustment.
        reason (str): The reason for the adjustment.
        created_at (datetime.datetime): The date and time the adjustment was created.
    """

    def __init__(
        self,
        id_: uuid.UUID = None,
        product_sku: str = None,
        delta: int = None,
        reason: str = None,
        created_at: datetime.datetime = None,
    ):
        self.id = id_
        self.product_sku = product_sku
        self.delta = delta
        self.reason = reason
        self.created_at = created_at
