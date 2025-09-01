from typing import Annotated

# workout_api/categorias/schemas.py
from pydantic import BaseModel, Field
from workout_api.contrib.schemas import BaseSchema

class CategoriaIn(BaseSchema):
    nome: str = Field(description="Nome da categoria", example="Scale", max_length=50)

class CategoriaOut(BaseSchema):
    id: str = Field(description="Identificador único (UUID)")
    nome: str = Field(description="Nome da categoria", example="Scale")
    created_at: str = Field(description="Data de criação")  # ← Adicione created_at aqui