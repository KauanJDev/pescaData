from pydantic import BaseModel, ConfigDict, Field
from typing import Literal

class AquicultorSchema(BaseModel):
    nome_razao_social: str
    numero_rgp: str
    sistema_cultivo: Literal[
        "Intensivo",
        "Semi-intensivo",
        "Extensivo"
    ]
    tipo_atividade: str
    municipio: str
    uf: Literal["CE"]
    tipo_registro: Literal["Licença", "Registro"]
    genero: Literal["Masculino", "Feminino", "Outros"]

class AquicultorCreate(BaseModel):
    numero_rgp: str | None = None
    sistema_cultivo: Literal[
        "Intensivo",
        "Semi-intensivo",
        "Extensivo"
    ]
    tipo_atividade: str
    municipio: str
    uf: Literal["CE"] = "CE"
    tipo_registro: Literal["Licença", "Registro"]
    genero: Literal["Masculino", "Feminino", "Outros"] | None = None

class AquicultorUpdate(BaseModel):
    numero_rgp: str | None = None
    sistema_cultivo: Literal[
        "Intensivo",
        "Semi-intensivo",
        "Extensivo"
    ] | None = None
    tipo_atividade: str | None = None
    municipio: str | None = None
    tipo_registro: Literal["Licença", "Registro"] | None = None
    genero: Literal["Masculino", "Feminino", "Outros"] | None = None

class AquicultoresLote(BaseModel):
    ids: list[str] = Field(min_length=1, max_length=100)
class AquicultoresLoteUpdate(AquicultoresLote):
    dados: AquicultorUpdate