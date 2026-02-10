"""
Configuration settings for the Plant Doctor API.
Loads environment variables and provides application settings.
"""
from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Application Info
    app_name: str = "Plant Doctor API"
    app_version: str = "1.0.0"
    debug: bool = True

    # Server
    host: str = "0.0.0.0"
    port: int = 8000

    # Database
    database_url: str = "sqlite:///./plant_doctor.db"

    # File Upload
    upload_dir: str = "./uploads"
    max_file_size: int = 10485760  # 10MB
    allowed_extensions: List[str] = ["jpg", "jpeg", "png", "webp"]

    # ML Model
    model_path: str = "./models/plant_model.h5"
    model_input_size: int = 224
    confidence_threshold: float = 0.7

    # Plant.id API
    plant_id_api_key: str = ""
    plant_id_api_url: str = "https://plant.id/api/v3"

    # CORS
    cors_origins: str = "http://localhost:5173,http://localhost:3000"

    @property
    def cors_origins_list(self) -> List[str]:
        """Convert comma-separated CORS origins to list."""
        origins = [origin.strip() for origin in self.cors_origins.split(",")]
        # In debug mode, allow all localhost ports
        if self.debug:
            origins.append("http://localhost:5173")
            origins.append("http://localhost:5174")
            origins.append("http://localhost:5175")
            origins.append("http://localhost:5176")
            origins.append("http://localhost:3000")
        return list(set(origins))  # Remove duplicates

    class Config:
        env_file = ".env"
        case_sensitive = False


# Create global settings instance
settings = Settings()

# Ensure upload directory exists
os.makedirs(settings.upload_dir, exist_ok=True)
