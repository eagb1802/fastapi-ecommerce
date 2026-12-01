from sqlalchemy import select
from sqlalchemy.orm import Session

from src.models.user import User


def get_by_id(db: Session, user_id: int) -> User | None:
    """Obtiene un usuario por su identificador."""
    return db.get(User, user_id)


def get_by_email(db: Session, email: str) -> User | None:
    """Obtiene un usuario por su correo electrónico."""
    return db.scalar(select(User).where(User.email == email))


def create(db: Session, email: str, hashed_password: str, role: str = 'user') -> User:
    """Registra un nuevo usuario en la sesión sin confirmar la transacción."""
    user = User(
        email=email,
        hashed_password=hashed_password,
        role=role,
    )
    db.add(user)
    db.flush()
    return user
