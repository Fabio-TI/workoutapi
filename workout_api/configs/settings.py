from pydantic import Field
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str = Field(default='postgresql://workout:workout@localhost/workout')


settings = Settings()