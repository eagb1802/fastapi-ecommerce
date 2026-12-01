from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class ProductBase(BaseModel):
    """Campos base compartidos de un producto."""

    name: str = Field(min_length=3, max_length=255)
    description: Optional[str] = None
    price: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    stock: int = Field(default=0, ge=0)
    category_id: int = Field(gt=0)


class ProductRead(ProductBase):
    """Representación pública de un producto."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    is_active: bool


class ProductCreate(ProductBase):
    """Datos requeridos para crear un producto."""

    pass


class ProductUpdate(BaseModel):
    """Datos opcionales para actualizar un producto."""

    name: Optional[str] = Field(default=None, min_length=3, max_length=255)
    description: Optional[str] = None
    price: Optional[Decimal] = Field(default=None, gt=0, max_digits=10, decimal_places=2)
    stock: Optional[int] = Field(default=None, ge=0)
    category_id: Optional[int] = Field(default=None, gt=0)
    is_active: Optional[bool] = None
