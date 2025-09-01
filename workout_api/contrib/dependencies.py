# workout_api/contrib/dependencies.py
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from workout_api.database import db_connection

async def DatabaseDependency() -> AsyncSession:
    async with db_connection() as session:
        yield session