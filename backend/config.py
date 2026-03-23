"""
Configuration settings for the FND Backend API
"""
from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    # Server Settings
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # CORS Settings
    ALLOWED_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://localhost:5174",
    ]
    
    # API Settings
    MAX_TEXT_LENGTH: int = 10000
    MAX_IMAGE_SIZE_MB: int = 10
    
    # Model Settings
    TEXT_MODEL_PATH: str = "./models/bert-finetuned"
    IMAGE_MODEL_PATH: str = "./models/resnet50-finetuned"
    
    # Logging
    LOG_LEVEL: str = "info"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
