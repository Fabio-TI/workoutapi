# workout_api/settings.py
import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+asyncpg://workout:workout@localhost:5432/workoutdb"
    # DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./workout.db")

    class Config:
        case_sensitive = True

settings = Settings()