from typing import ClassVar, List
from pydantic_settings import BaseSettings
from sqlalchemy.orm import DeclarativeMeta, declarative_base

class Settings(BaseSettings):
    PROJECT_NAME: str = "Cursos API - FastAPI + SQLAlchemy + MySQL"
    API_V1_STR: str = "/api/v1"
    DB_URL: str = "mysql+asyncmy://root:root@localhost:3306/famp"
    DBBaseModel: ClassVar[DeclarativeMeta] = declarative_base()
    
    JWT_SECRET: str = "k4qUrTR3ItLQKGm-JeHxjlq0YU1LSD5Va92-c-pH20Y"
    
    """
    import secrets 
    token = secrets.token_urlsafe(32)
    """
    
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days
    
    class Config:        
        case_sensitive = True

settings: Settings = Settings()