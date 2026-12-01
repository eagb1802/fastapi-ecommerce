from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configuración central de la aplicación cargada desde variables de entorno."""

    database_url: str = 'postgresql+psycopg://username:password@localhost:5432/db_name'
    jwt_secret: str = 'dev-secret-change-in-env-at-least-32-bytes'
    jwt_algorithm: str = 'HS256'
    jwt_expiration_minutes: int = 60

    model_config = SettingsConfigDict(env_file='.env', extra='ignore')


settings = Settings()
