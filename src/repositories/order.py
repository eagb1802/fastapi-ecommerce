from decimal import Decimal
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from src.models.order import Order
from src.models.order_item import OrderItem


def create_with_items(
    db: Session,
    user_id: int,
    total_amount: Decimal,
    items_data: list[dict[str, Any]],
) -> Order:
    """Crea una orden y sus ítems dentro de la transacción activa."""
    order = Order(
        user_id=user_id,
        status='pending',
        total_amount=total_amount,
    )
    for item_data in items_data:
        order.items.append(
            OrderItem(
                product_id=item_data['product_id'],
                quantity=item_data['quantity'],
                unit_price=item_data['unit_price'],
            )
        )
    db.add(order)
    db.flush()
    return order


def get_all(db: Session) -> list[Order]:
    """Obtiene todas las órdenes con sus ítems ordenadas por ID."""
    stmt = (
        select(Order)
        .options(selectinload(Order.items))
        .order_by(Order.id)
    )
    return list(db.scalars(stmt))


def get_by_user_id(db: Session, user_id: int) -> list[Order]:
    """Obtiene las órdenes de un usuario específico con sus ítems."""
    stmt = (
        select(Order)
        .where(Order.user_id == user_id)
        .options(selectinload(Order.items))
        .order_by(Order.id)
    )
    return list(db.scalars(stmt))


def get_by_id(db: Session, order_id: int) -> Order | None:
    """Obtiene una orden por su ID junto con sus ítems."""
    stmt = (
        select(Order)
        .where(Order.id == order_id)
        .options(selectinload(Order.items))
    )
    return db.scalar(stmt)
