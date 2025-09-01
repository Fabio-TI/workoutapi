# workout_api/database.py
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from workout_api.settings import settings
from contextlib import asynccontextmanager

# Cria o motor assíncrono
engine = create_async_engine(settings.DATABASE_URL)

# Cria a fábrica de sessões
async_session = sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False
)

# Use asynccontextmanager
@asynccontextmanager
async def db_connection():
    async with async_session() as session:
        yield session