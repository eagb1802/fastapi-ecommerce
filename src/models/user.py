from sqlalchemy import CheckConstraint, Column, DateTime, Integer, String, func

from src.db.session import Base


class User(Base):
    """Entidad ORM que representa a los usuarios del sistema."""

    __tablename__ = 'users'
    __table_args__ = (
        CheckConstraint("role IN ('user', 'admin')", name='ck_users_valid_role'),
    )

    id = Column(Integer, primary_key=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(50), nullable=False, default='user', server_default='user')
    created_at = Column(DateTime, nullable=False, server_default=func.now())
