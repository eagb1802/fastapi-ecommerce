from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from src.models.product import Product


def get_all(db: Session) -> list[Product]:
    """Obtiene todos los productos ordenados por ID."""
    return list(db.scalars(select(Product).order_by(Product.id)))


def get_by_id(db: Session, product_id: int) -> Product | None:
    """Obtiene un producto por su ID."""
    return db.get(Product, product_id)


def get_by_ids_for_update(db: Session, product_ids: list[int]) -> list[Product]:
    """Obtiene y bloquea filas de productos dentro de una transacción."""
    stmt = (
        select(Product)
        .where(Product.id.in_(product_ids))
        .order_by(Product.id)
        .with_for_update()
    )
    return list(db.scalars(stmt))


def create(db: Session, data: dict[str, Any]) -> Product:
    """Crea un nuevo producto en la base de datos."""
    product = Product(**data, is_active=True)
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


def update(db: Session, product: Product, changes: dict[str, Any]) -> Product:
    """Actualiza los campos indicados de un producto."""
    for key, value in changes.items():
        setattr(product, key, value)
    db.commit()
    db.refresh(product)
    return product


def delete(db: Session, product: Product) -> None:
    """Elimina un producto de la base de datos."""
    db.delete(product)
    db.commit()
