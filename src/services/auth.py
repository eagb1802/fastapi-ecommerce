from datetime import datetime, timedelta, timezone

import bcrypt
from fastapi import HTTPException, status
import jwt
from sqlalchemy.orm import Session

from src.core.config import settings
from src.models.user import User
from src.repositories import user as user_repo
from src.schemas.user import TokenResponse, UserCreate, UserLogin


def hash_password(password: str) -> str:
    """Encripta una contraseña en texto plano usando bcrypt."""
    hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
    return hashed.decode('utf-8')


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Compara una contraseña en texto plano contra su hash bcrypt."""
    return bcrypt.checkpw(
        plain_password.encode('utf-8'),
        hashed_password.encode('utf-8'),
    )


def create_access_token(user: User) -> str:
    """Genera un JWT firmado con identificador de usuario, rol y expiración."""
    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(minutes=settings.jwt_expiration_minutes)
    payload = {
        'sub': str(user.id),
        'role': user.role,
        'iat': now,
        'exp': expires_at,
    }
    return jwt.encode(
        payload,
        settings.jwt_secret,
        algorithm=settings.jwt_algorithm,
    )


def register_user(db: Session, payload: UserCreate) -> User:
    """Registra un nuevo usuario con rol 'user' y contraseña encriptada."""
    normalized_email = payload.email.lower()
    existing_user = user_repo.get_by_email(db, normalized_email)
    if existing_user is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='El correo electrónico ya está registrado',
        )

    password_hash = hash_password(payload.password)
    try:
        user = user_repo.create(
            db,
            email=normalized_email,
            hashed_password=password_hash,
            role='user',
        )
        db.commit()
        db.refresh(user)
        return user
    except Exception:
        db.rollback()
        raise


def login_user(db: Session, payload: UserLogin) -> TokenResponse:
    """Autentica al usuario y retorna un token JWT de acceso."""
    normalized_email = payload.email.lower()
    user = user_repo.get_by_email(db, normalized_email)
    if user is None or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='Credenciales inválidas',
            headers={'WWW-Authenticate': 'Bearer'},
        )

    token = create_access_token(user)
    return TokenResponse(access_token=token)
