from decimal import Decimal
from typing import Any

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from src.models.order import Order
from src.models.user import User
from src.repositories import order as order_repo
from src.repositories import product as product_repo
from src.schemas.order import OrderCreate


def create_order(db: Session, current_user: User, payload: OrderCreate) -> Order:
    """Crea una orden de compra de forma atómica descontando el stock."""
    product_ids = [item.product_id for item in payload.items]
    if len(product_ids) != len(set(product_ids)):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='No se permiten productos repetidos en la misma orden',
        )

    # Bloquear las filas de productos para evitar condiciones de carrera en stock
    products = product_repo.get_by_ids_for_update(db, product_ids)
    products_by_id = {product.id: product for product in products}

    total_amount = Decimal('0.00')
    items_data: list[dict[str, Any]] = []

    for item in payload.items:
        product = products_by_id.get(item.product_id)
        if product is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f'El producto con ID {item.product_id} no existe',
            )
        if not product.is_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f'El producto "{product.name}" no está disponible',
            )
        if product.stock < item.quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f'Stock insuficiente para el producto "{product.name}"',
            )

        unit_price = Decimal(product.price)
        total_amount += unit_price * item.quantity
        items_data.append(
            {
                'product_id': product.id,
                'quantity': item.quantity,
                'unit_price': unit_price,
            }
        )

    try:
        for item in payload.items:
            product = products_by_id[item.product_id]
            product.stock -= item.quantity

        order = order_repo.create_with_items(
            db=db,
            user_id=current_user.id,
            total_amount=total_amount,
            items_data=items_data,
        )
        db.commit()
        db.refresh(order)
        created_order = order_repo.get_by_id(db, order.id)
        return created_order if created_order is not None else order
    except Exception:
        db.rollback()
        raise


def list_orders(db: Session, current_user: User) -> list[Order]:
    """Lista las órdenes del usuario autenticado, o todas si es administrador."""
    if current_user.role == 'admin':
        return order_repo.get_all(db)
    return order_repo.get_by_user_id(db, current_user.id)


def get_order(db: Session, order_id: int, current_user: User) -> Order:
    """Obtiene una orden por ID validando que pertenezca al usuario o sea admin."""
    order = order_repo.get_by_id(db, order_id)
    if order is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='La orden no existe',
        )
    if current_user.role != 'admin' and order.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail='No tienes permisos para consultar esta orden',
        )
    return order
