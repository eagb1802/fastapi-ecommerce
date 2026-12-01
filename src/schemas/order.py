from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class OrderItemCreate(BaseModel):
    """Ítem solicitado al crear una orden."""

    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0)


class OrderCreate(BaseModel):
    """Payload de creación de una orden de compra."""

    items: list[OrderItemCreate] = Field(min_length=1)


class OrderItemRead(BaseModel):
    """Representación de un ítem dentro de una orden."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    product_id: int
    quantity: int
    unit_price: Decimal


class OrderRead(BaseModel):
    """Representación pública de una orden con sus ítems."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    status: str
    total_amount: Decimal
    created_at: datetime
    items: list[OrderItemRead]
