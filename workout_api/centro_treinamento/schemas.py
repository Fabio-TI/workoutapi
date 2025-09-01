# workout_api/centro_treinamento/schemas.py
from pydantic import BaseModel, Field
from workout_api.contrib.schemas import BaseSchema


class CentroTreinamentoIn(BaseSchema):
    """
    Schema de entrada para criação de centro de treinamento.
    """
    nome: str = Field(description="Nome do centro de treinamento", example="Academia Top", max_length=50)
    endereco: str = Field(description="Endereço do centro de treinamento", example="Av. Principal, 1000", max_length=60)
    proprietario: str = Field(description="Proprietário do centro de treinamento", example="Carlos Silva", max_length=30)


class CentroTreinamentoOut(BaseSchema):
    """
    Schema de saída para centro de treinamento.
    """
    id: str = Field(description="Identificador único (UUID)")
    nome: str = Field(description="Nome do centro de treinamento", example="Academia Top")
    endereco: str = Field(description="Endereço do centro de treinamento", example="Av. Principal, 1000")
    proprietario: str = Field(description="Proprietário do centro de treinamento", example="Carlos Silva")
    created_at: str = Field(description="Data de criação")


class CentroTreinamentoAtleta(BaseSchema):
    """
    Schema simplificado do centro de treinamento para uso em atletas.
    """
    nome: str = Field(description="Nome do centro de treinamento", example="Academia Top")