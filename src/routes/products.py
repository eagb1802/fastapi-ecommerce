from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from src.db.session import get_db
from src.middlewares.auth import require_admin
from src.schemas.product import ProductCreate, ProductRead, ProductUpdate
from src.services import product as product_service

router = APIRouter(tags=['Products'])


@router.get('/products', response_model=list[ProductRead])
def get_products(db: Session = Depends(get_db)) -> list[ProductRead]:
    """Lista todos los productos."""
    return product_service.list_products(db)


@router.get('/products/{product_id}', response_model=ProductRead)
def get_product(product_id: int, db: Session = Depends(get_db)) -> ProductRead:
    """Obtiene el detalle de un producto por su ID."""
    return product_service.get_product(db, product_id)


@router.post(
    '/products',
    response_model=ProductRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
)
def create_product(
    product: ProductCreate,
    db: Session = Depends(get_db),
) -> ProductRead:
    """Crea un nuevo producto."""
    return product_service.create_product(db, product)


@router.put(
    '/products/{product_id}',
    response_model=ProductRead,
    dependencies=[Depends(require_admin)],
)
def update_product(
    product_id: int,
    product: ProductUpdate,
    db: Session = Depends(get_db),
) -> ProductRead:
    """Actualiza un producto existente."""
    return product_service.update_product(db, product_id, product)


@router.delete(
    '/products/{product_id}',
    dependencies=[Depends(require_admin)],
)
def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
) -> dict[str, str]:
    """Elimina un producto existente."""
    return product_service.delete_product(db, product_id)
