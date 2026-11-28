from pydantic import BaseModel
from typing import Literal

class ArmadorSchema(BaseModel):
    nome_razao_social: str
    numero_rgp: str
    vinculos_rgp: list[str]
    municipio: str
    uf: Literal["CE"]
    tipo_pessoa: Literal[
        "Pessoa Física",
        "Pessoa Jurídica"
    ]