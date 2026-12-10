from datetime import date
from pydantic import BaseModel, ConfigDict, Field
from typing import Literal

class PescadorSchema(BaseModel):
    cpf_mascarado: str
    nome_mascarado: str | None = None
    ano_nascimento: int
    nivel_escolaridade: str | None = None
    tipo_alfabetizacao: str | None = None
    sexo: str | None = None
    categoria: Literal["ARTESANAL", "INDUSTRIAL"]
    forma_atuacao: str | None = None
    uf: Literal["CE"]
    municipio: str
    codigo_ibge: str
    uf_nome: str

class PescadorCreate(BaseModel):
    ano_nascimento: int = Field(ge=1900, le=date.today().year)
    nivel_escolaridade: str | None = None
    tipo_alfabetizacao: str | None = None
    sexo: Literal["Masculino", "Feminino"] | None = None
    categoria: Literal["ARTESANAL", "INDUSTRIAL"]
    forma_atuacao: str | None = None
    municipio: str
    codigo_ibge: str
    uf: Literal["CE"] = "CE"
    uf_nome: str = "Ceará"


class PescadorUpdate(BaseModel):
    ano_nascimento: int | None = Field(default=None, ge=1900, le=date.today().year)
    nivel_escolaridade: str | None = None
    tipo_alfabetizacao: str | None = None
    sexo: Literal["Masculino", "Feminino"] | None = None
    categoria: Literal["ARTESANAL", "INDUSTRIAL"] | None = None
    forma_atuacao: str | None = None
    municipio: str | None = None
    codigo_ibge: str | None = None