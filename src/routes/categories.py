from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from src.db.session import get_db
from src.middlewares.auth import require_admin
import src.repositories.category as categories_repo
from src.schemas.category import CategoryCreate, CategoryRead, CategoryUpdate

router = APIRouter(tags=['Categories'])


@router.get('/categories', response_model=list[CategoryRead])
def get_categories(db: Session = Depends(get_db)) -> list[CategoryRead]:
    """Lista todas las categorías."""
    return categories_repo.get_all(db)


@router.get('/categories/{category_id}', response_model=CategoryRead)
def get_category(category_id: int, db: Session = Depends(get_db)) -> CategoryRead:
    """Obtiene una categoría por su ID."""
    category = categories_repo.get_by_id(db, category_id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='La categoría no existe',
        )
    return category


@router.post(
    '/categories',
    response_model=CategoryRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
)
def create_category(
    category: CategoryCreate,
    db: Session = Depends(get_db),
) -> CategoryRead:
    """Crea una nueva categoría."""
    if categories_repo.get_by_name(db, category.name):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='El nombre de la categoría ya existe',
        )
    return categories_repo.create(db, category.model_dump())


@router.put(
    '/categories/{category_id}',
    response_model=CategoryRead,
    dependencies=[Depends(require_admin)],
)
def update_category(
    category_id: int,
    category: CategoryUpdate,
    db: Session = Depends(get_db),
) -> CategoryRead:
    """Actualiza una categoría existente."""
    current = categories_repo.get_by_id(db, category_id)
    if not current:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='La categoría a actualizar no existe',
        )

    changes = category.model_dump(exclude_unset=True)

    if 'name' in changes:
        if changes['name'] is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail='El nombre no puede estar vacío',
            )
        existing = categories_repo.get_by_name(db, changes['name'])
        if existing and existing.id != category_id:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail='Ya existe una categoría con ese nombre',
            )

    return categories_repo.update(db, current, changes)


@router.delete(
    '/categories/{category_id}',
    dependencies=[Depends(require_admin)],
)
def delete_category(
    category_id: int,
    db: Session = Depends(get_db),
) -> dict[str, str]:
    """Elimina una categoría existente."""
    category = categories_repo.get_by_id(db, category_id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Categoría no encontrada',
        )

    categories_repo.delete(db, category)
    return {'message': 'Categoría eliminada'}
