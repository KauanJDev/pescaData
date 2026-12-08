from typing import Literal
from fastapi import APIRouter, HTTPException, Query
from pymongo import ASCENDING, DESCENDING
from app.db.database import get_db
from scripts.filtrar_texto import filtro_texto

router = APIRouter(prefix="/armadores", tags=["Armadores"])

@router.get("")
def listar_armadores(municipio: str | None = None,
    numero_rgp: str | None = None,
    tipo_pessoa: Literal[
        "Pessoa Física",
        "Pessoa Jurídica"
    ] | None = None,
    vinculo_rgp: Literal[
        "Armador de pesca",
        "Proprietário de embarcação",
        "Pescador profissional",
        "Arrendatário de embarcação"
    ] | None = None,
    pagina: int = Query(1, ge=1),
    limite: int = Query(20, ge=1, le=100),
    ordenar_por: Literal[
        "_id",
        "municipio",
        "numero_rgp",
        "tipo_pessoa",
        "vinculo_rgp"
    ] = "_id",
    ordem: Literal["asc", "desc"] = "asc"
):
    db = get_db()
    filtro = {}

    if numero_rgp:
        filtro["numero_rgp"] = numero_rgp.strip().upper()
    if tipo_pessoa:
        filtro["tipo_pessoa"] = tipo_pessoa
    if vinculo_rgp:
        filtro["vinculo_rgp"] = vinculo_rgp
    if municipio:
        filtro["municipio"] = filtro_texto(municipio)

    direcao = ASCENDING if ordem == "asc" else DESCENDING
    ordenacao = [(ordenar_por, direcao)]

    if ordenar_por != "_id":
        ordenacao.append(("_id", ASCENDING))

    deslocamento = (pagina - 1) * limite
    total = db.armadores.count_documents(filtro)

    armadores = list(
        db.armadores.find(filtro).sort(ordenacao).skip(deslocamento).limit(limite)
    )

    for armador in armadores:
        armador["_id"] = str(armador["_id"])

    return {
        "total": total,
        "pagina": pagina,
        "limite": limite,
        "armadores": armadores
    }