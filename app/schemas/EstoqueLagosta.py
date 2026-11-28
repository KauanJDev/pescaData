from datetime import datetime
from pydantic import BaseModel, Field
from typing import Literal

class QuantidadeLagostaSchema(BaseModel):
    peso_kg: float = Field(ge=0)
    unidades: int = Field(ge=0)

class EspecieLagostaSchema(BaseModel):
    especie: Literal[
        "Vermelha",
        "Verde",
        "Pintada"
    ]
    inteira: QuantidadeLagostaSchema
    cauda: QuantidadeLagostaSchema

class EstoqueLagostaSchema(BaseModel):
    data_envio: datetime
    tipo_pessoa: Literal[
        "Pessoa Física",
        "Pessoa Jurídica"
    ]
    estado: Literal["Ceará"]
    municipio: str
    local_armazenamento: str
    modo_armazenamento: Literal[
        "Vivo",
        "Morto"
    ] | None = None
    especies: list[EspecieLagostaSchema]