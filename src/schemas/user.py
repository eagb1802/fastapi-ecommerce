from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserCreate(BaseModel):
    """Datos de entrada para registrar un usuario."""

    email: EmailStr
    password: str = Field(min_length=8, max_length=72)


class UserLogin(BaseModel):
    """Credenciales para iniciar sesión."""

    email: EmailStr
    password: str = Field(min_length=1, max_length=72)


class UserRead(BaseModel):
    """Representación pública de un usuario sin contraseña."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    role: Literal['user', 'admin']
    created_at: datetime


class TokenResponse(BaseModel):
    """Respuesta devuelta al autenticar exitosamente."""

    access_token: str
    token_type: str = 'bearer'
