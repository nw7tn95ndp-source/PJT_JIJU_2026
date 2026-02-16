from pydantic import BaseModel
import os


class Settings(BaseModel):
    app_name: str = "LawFirm MVP"
    database_url: str = os.getenv("DATABASE_URL", "postgresql+psycopg2://postgres:postgres@db:5432/lawfirm")
    jwt_secret: str = os.getenv("JWT_SECRET", "dev-secret")
    encryption_key: str = os.getenv("ENCRYPTION_KEY", "")
    access_token_expire_minutes: int = 60 * 8


settings = Settings()
