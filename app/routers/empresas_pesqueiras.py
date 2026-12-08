from typing import Literal
from fastapi import APIRouter, HTTPException, Query
from pymongo import ASCENDING, DESCENDING
from app.db.database import get_db
from scripts.filtrar_texto import filtro_texto

router = APIRouter(prefix="/empresas_pesqueiras", tags=["Empresas Pesqueiras"])

@router.get("")
def listar_empresas_pesqueiras(
    municipio: str | None = None,
    numero_rgp: str | None = None,
    razao_social: str | None = None,
    vinculo_rgp: str | None = None,
    pagina: int = Query(1, ge=1),
    limite: int = Query(20, ge=1, le=100),
    ordenar_por: Literal[
        "_id",
        "municipio",
        "numero_rgp",
        "razao_social",
        "vinculo_rgp"
    ] = "_id",
    ordem: Literal["asc", "desc"] = "asc"
):
    db = get_db()
    filtro = {}

    if municipio:
        filtro["municipio"] = filtro_texto(municipio)
    if numero_rgp:
        filtro["numero_rgp"] = numero_rgp.strip().upper()
    if razao_social:
        filtro["razao_social"] = filtro_texto(razao_social)
    if vinculo_rgp:
        filtro["vinculo_rgp"] = filtro_texto(vinculo_rgp)

    direcao = ASCENDING if ordem == "asc" else DESCENDING
    ordenacao = [(ordenar_por, direcao)]

    if ordenar_por != "_id":
        ordenacao.append(("_id", ASCENDING))

    deslocamento = (pagina - 1) * limite
    total = db.empresas.count_documents(filtro)

    empresas_pesqueiras = list(
        db.empresas.find(filtro)
        .sort(ordenacao)
        .skip(deslocamento)
        .limit(limite)
    )

    for empresa in empresas_pesqueiras:
        empresa["_id"] = str(empresa["_id"])

    return {
    "total": total,
    "pagina": pagina,
    "limite": limite,
    "empresas_pesqueiras": empresas_pesqueiras
    }