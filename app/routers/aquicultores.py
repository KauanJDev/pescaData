from typing import Literal
from fastapi import APIRouter, HTTPException, Query
from pymongo import ASCENDING, DESCENDING
from app.db.database import get_db
from scripts.filtrar_texto import filtro_texto

router = APIRouter(prefix="/aquicultores", tags=["Aquicultores"])

@router.get("")
def listar_aquicultores(
    municipio: str | None = None,
    numero_rgp: str | None = None,
    sistema_cultivo: Literal[
        "Intensivo",
        "Semi-intensivo",
        "Extensivo"
    ] | None = None,
    tipo_atividade: str | None = None,
    tipo_registro: Literal["Licença", "Registro"] | None = None,
    genero: Literal["Masculino", "Feminino", "Outros"] | None = None,
    pagina: int = Query(1, ge=1),
    limite: int = Query(20, ge=1, le=100),
    ordenar_por: Literal[
        "_id",
        "municipio",
        "numero_rgp",
        "sistema_cultivo",
        "tipo_atividade",
        "tipo_registro",
        "genero"
    ] = "_id",
    ordem: Literal["asc", "desc"] = "asc"
):
    db = get_db()
    filtro = {}

    if numero_rgp:
        filtro["numero_rgp"] = numero_rgp.strip().upper()
    if sistema_cultivo:
        filtro["sistema_cultivo"] = sistema_cultivo
    if tipo_atividade:
        filtro["tipo_atividade"] = filtro_texto(tipo_atividade)
    if municipio:
        filtro["municipio"] = filtro_texto(municipio)
    if tipo_registro:
        filtro["tipo_registro"] = tipo_registro
    if genero:
        filtro["genero"] = genero

    direcao = ASCENDING if ordem == "asc" else DESCENDING
    ordenacao = [(ordenar_por, direcao)]

    if ordenar_por != "_id":
        ordenacao.append(("_id", ASCENDING))

    deslocamento = (pagina - 1) * limite
    total = db.aquicultores.count_documents(filtro)

    aquicultores = list(
        db.aquicultores.find(filtro).sort(ordenacao).skip(deslocamento).limit(limite)
    )

    for aquicultor in aquicultores:
        aquicultor["_id"] = str(aquicultor["_id"])

    return {
        "total": total,
        "pagina": pagina,
        "limite": limite,
        "aquicultores": aquicultores
    }
