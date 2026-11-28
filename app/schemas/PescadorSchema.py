from pydantic import BaseModel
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