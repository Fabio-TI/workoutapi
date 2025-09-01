# workout_api/atleta/controller.py
from datetime import datetime
from uuid import uuid4
from fastapi import APIRouter, Body, HTTPException, status, Depends
from pydantic import UUID4

from workout_api.atleta.schemas import AtletaIn, AtletaOut, AtletaUpdate
from workout_api.atleta.models import AtletaModel
from workout_api.categorias.models import CategoriaModel
from workout_api.centro_treinamento.models import CentroTreinamentoModel

from workout_api.contrib.dependencies import DatabaseDependency
from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

router = APIRouter()


@router.post(
    "/",
    summary="Criar um novo atleta",
    status_code=status.HTTP_201_CREATED,
    response_model=AtletaOut
)
async def post(
    atleta_in: AtletaIn = Body(...),
    db_session: AsyncSession = Depends(DatabaseDependency)
):
    categoria_nome = atleta_in.categoria.nome
    centro_treinamento_nome = atleta_in.centro_treinamento.nome

    # Busca categoria
    categoria = (await db_session.execute(
        select(CategoriaModel).filter_by(nome=categoria_nome)
    )).scalars().first()

    if not categoria:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"A categoria {categoria_nome} não foi encontrada."
        )

    # Busca centro de treinamento
    centro_treinamento = (await db_session.execute(
        select(CentroTreinamentoModel).filter_by(nome=centro_treinamento_nome)
    )).scalars().first()

    if not centro_treinamento:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"O centro de treinamento {centro_treinamento_nome} não foi encontrado."
        )

    try:
        # ✅ 1. Cria o objeto de saída com ID e created_at como string
        atleta_out = AtletaOut(
            id=str(uuid4()),
            created_at=datetime.utcnow().isoformat(),
            **atleta_in.model_dump()
        )

        # ✅ 2. Prepara os dados para o banco (remove campos que não existem no modelo)
        atleta_data = atleta_out.model_dump()
        atleta_data.pop("created_at", None)
        atleta_data.pop("categoria", None)
        atleta_data.pop("centro_treinamento", None)

        # ✅ 3. Cria o modelo do banco
        atleta_model = AtletaModel(**atleta_data)
        atleta_model.categoria_id = categoria.pk_id
        atleta_model.centro_treinamento_id = centro_treinamento.pk_id

        # ✅ 4. Salva no banco
        db_session.add(atleta_model)
        await db_session.commit()
        return atleta_out

    except IntegrityError as e:
        await db_session.rollback()
        error_msg = str(e)
        if "atletas_cpf_key" in error_msg:
            raise HTTPException(
                status_code=status.HTTP_303_SEE_OTHER,
                detail=f"Já existe um atleta com o cpf: {atleta_in.cpf}"
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Erro de integridade no banco: {error_msg}"
            )


@router.get(
    "/",
    summary="Consultar todos os atletas",
    status_code=status.HTTP_200_OK,
    response_model=list[AtletaOut]
)
async def query(db_session: AsyncSession = Depends(DatabaseDependency)) -> list[AtletaOut]:
    try:
        result = await db_session.execute(select(AtletaModel))
        atletas = result.scalars().all()
        return [
            AtletaOut(
                id=str(atleta.id),
                created_at=atleta.created_at.isoformat(),
                nome=atleta.nome,
                cpf=atleta.cpf,
                idade=atleta.idade,
                peso=atleta.peso,
                altura=atleta.altura,
                sexo=atleta.sexo,
                categoria={"nome": (await db_session.execute(select(CategoriaModel).filter_by(pk_id=atleta.categoria_id))).scalars().first().nome},
                centro_treinamento={"nome": (await db_session.execute(select(CentroTreinamentoModel).filter_by(pk_id=atleta.centro_treinamento_id))).scalars().first().nome}
            )
            for atleta in atletas
        ]
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao consultar atletas: {str(e)}"
        )


@router.get(
    "/{id}",
    summary="Consulta um atleta pelo id",
    status_code=status.HTTP_200_OK,
    response_model=AtletaOut
)
async def get(id: UUID4, db_session: AsyncSession = Depends(DatabaseDependency)) -> AtletaOut:
    try:
        result = await db_session.execute(select(AtletaModel).filter_by(id=id))
        atleta = result.scalars().first()

        if not atleta:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Atleta não encontrado no id: {id}"
            )

        categoria = (await db_session.execute(select(CategoriaModel).filter_by(pk_id=atleta.categoria_id))).scalars().first()
        centro_treinamento = (await db_session.execute(select(CentroTreinamentoModel).filter_by(pk_id=atleta.centro_treinamento_id))).scalars().first()

        return AtletaOut(
            id=str(atleta.id),
            created_at=atleta.created_at.isoformat(),
            nome=atleta.nome,
            cpf=atleta.cpf,
            idade=atleta.idade,
            peso=atleta.peso,
            altura=atleta.altura,
            sexo=atleta.sexo,
            categoria={"nome": categoria.nome},
            centro_treinamento={"nome": centro_treinamento.nome}
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao consultar atleta: {str(e)}"
        )


@router.patch("/{id}", summary="Editar um atleta pelo id", status_code=status.HTTP_200_OK, response_model=AtletaOut)
async def patch(id: UUID4, atleta_up: AtletaUpdate = Body(...), db_session: AsyncSession = Depends(DatabaseDependency)):
    result = await db_session.execute(select(AtletaModel).filter_by(id=id))
    atleta = result.scalars().first()

    if not atleta:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Atleta não encontrado no id: {id}")

    for key, value in atleta_up.model_dump(exclude_unset=True).items():
        setattr(atleta, key, value)

    await db_session.commit()
    await db_session.refresh(atleta)
    return atleta


@router.delete("/{id}", summary="Deletar um atleta pelo id", status_code=status.HTTP_204_NO_CONTENT)
async def delete(id: UUID4, db_session: AsyncSession = Depends(DatabaseDependency)):
    result = await db_session.execute(select(AtletaModel).filter_by(id=id))
    atleta = result.scalars().first()

    if not atleta:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Atleta não encontrado no id: {id}")

    await db_session.delete(atleta)
    await db_session.commit()