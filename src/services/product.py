from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from src.models.product import Product
from src.repositories import category as category_repo
from src.repositories import product as product_repo
from src.schemas.product import ProductCreate, ProductUpdate


def list_products(db: Session) -> list[Product]:
    """Lista todos los productos registrados."""
    return product_repo.get_all(db)


def get_product(db: Session, product_id: int) -> Product:
    """Obtiene un producto por ID o lanza 404 si no existe."""
    product = product_repo.get_by_id(db, product_id)
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='El producto no existe',
        )
    return product


def create_product(db: Session, payload: ProductCreate) -> Product:
    """Valida la categoría y crea un producto nuevo."""
    if category_repo.get_by_id(db, payload.category_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='La categoría asociada no existe',
        )
    return product_repo.create(db, payload.model_dump())


def update_product(
    db: Session,
    product_id: int,
    payload: ProductUpdate,
) -> Product:
    """Actualiza un producto validando su existencia y categoría."""
    product = get_product(db, product_id)
    changes = payload.model_dump(exclude_unset=True)

    if 'category_id' in changes:
        if changes['category_id'] is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail='La categoría no puede ser nula',
            )
        if category_repo.get_by_id(db, changes['category_id']) is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail='La categoría asociada no existe',
            )

    return product_repo.update(db, product, changes)


def delete_product(db: Session, product_id: int) -> dict[str, str]:
    """Elimina un producto existente."""
    product = get_product(db, product_id)
    product_repo.delete(db, product)
    return {'message': 'Producto eliminado'}
