# workout_api/categorias/controller.py
from datetime import datetime
from uuid import uuid4
from fastapi import APIRouter, Body, HTTPException, status, Depends
from pydantic import UUID4

from workout_api.categorias.schemas import CategoriaIn, CategoriaOut
from workout_api.categorias.models import CategoriaModel
from workout_api.contrib.dependencies import DatabaseDependency
from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

router = APIRouter()  # ← Remova o prefixo aqui


# workout_api/categorias/controller.py
@router.post(
    "/",
    summary="Criar uma nova categoria",
    status_code=status.HTTP_201_CREATED,
    response_model=CategoriaOut
)
async def post(
    categoria_in: CategoriaIn = Body(...),
    db_session: AsyncSession = Depends(DatabaseDependency)
):
    try:
        # ✅ Converte UUID e datetime para string
        categoria_out = CategoriaOut(
            id=str(uuid4()),  # ← str()
            created_at=datetime.utcnow().isoformat(),  # ← isoformat()
            **categoria_in.model_dump()
        )

        # ✅ Remove created_at para salvar no banco
        categoria_data = categoria_out.model_dump()
        categoria_data.pop('created_at', None)

        categoria_model = CategoriaModel(**categoria_data)
        db_session.add(categoria_model)
        await db_session.commit()
        return categoria_out

    except IntegrityError as e:
        await db_session.rollback()
        raise HTTPException(
            status_code=status.HTTP_303_SEE_OTHER,
            detail=f"Já existe uma categoria com o nome: {categoria_in.nome}"
        )
    except Exception as e:
        await db_session.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao salvar no banco: {str(e)}"
        )