from pydantic import BaseModel
from typing import Literal

class CaracteristicasEmbarcacaoSchema(BaseModel):
    arqueacao_bruta: float | None = None
    comprimento: float
    propulsao: str | None = None
    potencia_hp: float | None = None
    capacidade_porao: float | None = None
    volume_tanque: float | None = None
    tripulacao: int | None = None
    numero_covos: int | None = None
    ano_construcao: int | None = None

class EmbarcacaoSchema(BaseModel):
    nome_embarcacao: str
    numero_rgp: str
    numero_inscricao_marinha: str
    status: Literal["Deferida", "Suspensa", "Cancelada"]
    uf: Literal["CE"]
    numero_frota: str
    codigo_in: str
    petrecho: str
    caracteristicas: CaracteristicasEmbarcacaoSchema