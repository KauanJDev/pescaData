from pydantic import BaseModel
from typing import Literal

class MunicipioSchema(BaseModel):
    codigo_ibge: str
    nome: str
    uf: Literal["CE"]
    uf_nome: str