import datetime
import uuid


class Reservation:
    """
    A domain object representing a reservation.

    Attributes:
        id (uuid.UUID): The ID of the reservation.
        product_sku (str): The product sku of the reservation.
        quantity (int): The quantity of the reservation.
        status (str): The status of the reservation.
        ttl_seconds (int): The amount of time before the reservation expires.
        created_at (datetime.datetime): The date and time the reservation was created.
        expires_at (datetime.datetime): The date and time the reservation expires.
    """

    def __init__(
        self,
        id_: uuid.UUID = None,
        product_sku: str = None,
        quantity: int = None,
        status: str = None,
        ttl_seconds: int = None,
        created_at: datetime.datetime = None,
        expires_at: datetime.datetime = None,
    ):
        self.id = id_
        self.product_sku = product_sku
        self.quantity = quantity
        self.status = status
        self.ttl_seconds = ttl_seconds
        self.created_at = created_at
        self.expires_at = expires_at
