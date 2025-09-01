# workout_api/centro_treinamento/controller.py
# workout_api/centro_treinamento/controller.py
from datetime import datetime
from uuid import uuid4
from fastapi import APIRouter, Body, HTTPException, status, Depends
from pydantic import UUID4

from workout_api.centro_treinamento.schemas import CentroTreinamentoIn, CentroTreinamentoOut
from workout_api.centro_treinamento.models import CentroTreinamentoModel
from workout_api.contrib.dependencies import DatabaseDependency
from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

router = APIRouter()  # ← Sem prefixo aqui, ele já está em routers.py

@router.post(
    "/",
    summary="Criar um novo centro de treinamento",
    status_code=status.HTTP_201_CREATED,
    response_model=CentroTreinamentoOut
)
async def post(
    centro_treinamento_in: CentroTreinamentoIn = Body(...),
    db_session: AsyncSession = Depends(DatabaseDependency)
):
    try:
        # ✅ 1. Cria o objeto de saída com ID e timestamp
        centro_treinamento_out = CentroTreinamentoOut(
            id=str(uuid4()),
            created_at=datetime.utcnow().isoformat(),
            **centro_treinamento_in.model_dump()
        )

        # ✅ 2. Remove 'created_at' antes de converter para o modelo do banco
        centro_treinamento_data = centro_treinamento_out.model_dump()
        centro_treinamento_data.pop('created_at', None)  # Remove o campo que não existe no modelo

        # ✅ 3. Cria o modelo do banco
        centro_treinamento_model = CentroTreinamentoModel(**centro_treinamento_data)

        # ✅ 4. Salva no banco
        db_session.add(centro_treinamento_model)
        await db_session.commit()

        return centro_treinamento_out

    except IntegrityError as e:
        await db_session.rollback()
        raise HTTPException(
            status_code=status.HTTP_303_SEE_OTHER,
            detail=f"Já existe um centro de treinamento com o nome: {centro_treinamento_in.nome}"
        )
    except Exception as e:
        await db_session.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao salvar no banco: {str(e)}"
        )