from pydantic import BaseModel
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