from typing import Literal
from fastapi import APIRouter, HTTPException, Query
from pymongo import ASCENDING, DESCENDING
from app.db.database import get_db
from scripts.filtrar_texto import filtro_texto

router = APIRouter(prefix="/embarcacoes", tags=["Embarcacoes"])

@router.get("")
def listar_embarcacoes(
    nome: str | None = None,
    numero_rgp: str | None = None,
    status: Literal["Deferida", "Suspensa", "Cancelada"] | None = None,
    petrecho: str | None = None,
    propulsao: str | None = None,
    potencia_min: float | None = Query(None, ge=0),
    potencia_max: float | None = Query(None, ge=0),
    comprimento_min: float | None = Query(None, ge=0),
    comprimento_max: float | None = Query(None, ge=0),
    ano_construcao_min: int | None = None,
    ano_construcao_max: int | None = None,
    pagina: int = Query(1, ge=1),
    limite: int = Query(20, ge=1, le=100),
    ordenar_por: Literal[
        "_id",
        "nome",
        "numero_rgp",
        "status",
        "potencia_hp",
        "comprimento",
        "ano_construcao"
    ] = "_id",
    ordem: Literal["asc", "desc"] = "asc"
):
    db = get_db()
    filtro = {}

    if nome:
        filtro["nome"] = filtro_texto(nome)
    if numero_rgp:
        filtro["Número de Inscrição no RGP (PPP ou RAEP)"] = (
            numero_rgp.strip().upper()
        )
    if status:
        filtro["Status"] = status
    if petrecho:
        filtro["Petrecho"] = filtro_texto(petrecho)
    if propulsao:
        filtro["Propulsão"] = filtro_texto(propulsao)

    intervalos = [
        ("HP", potencia_min, potencia_max),
        ("Comprimento", comprimento_min, comprimento_max),
        ("Ano de Construção", ano_construcao_min, ano_construcao_max)
    ]

    for campo, minimo, maximo in intervalos:
        if minimo is not None and maximo is not None:
            if minimo > maximo:
                raise HTTPException(
                    status_code=400,
                    detail=f"Intervalo invalido para {campo}"
                )

        if minimo is not None:
            filtro.setdefault(campo, {})["$gte"] = minimo
        if maximo is not None:
            filtro.setdefault(campo, {})["$lte"] = maximo

    direcao = ASCENDING if ordem == "asc" else DESCENDING
    ordernacao = [(ordenar_por, direcao)]

    if ordenar_por != "_id":
        ordernacao.append(("_id", ASCENDING))

    deslocamento = (pagina - 1) * limite
    total = db.embarcacoes.count_documents(filtro)

    documentos = list(
        db.embarcacoes.find(filtro).sort(ordernacao).skip(deslocamento).limit(limite)
    )

    for documento in documentos:
        documento["_id"] = str(documento["_id"])

    return {
        "total": total,
        "pagina": pagina,
        "limite": limite,
        "total_paginas": (total + limite - 1) // limite,
        "dados": documentos
    }

@router.get("estatisticas/media_potencia")
def media_potencia():
    db = get_db()

    resultado = db.embarcacoes.aggregate([
        {"$group": {"_id": None, "media_potencia": {"$avg": "$HP"}}},
        {"$project": {"_id": 0, "media_potencia": 1}}
    ])

    resultado_lista = list(resultado)

    resultado_lista[0]["media_potencia"] = round(resultado_lista[0]["media_potencia"], 2)

    return resultado_lista

@router.get("estatisticas/media_comprimento")
def media_comprimento():
    db = get_db()

    resultado = db.embarcacoes.aggregate([
        {"$group": {"_id": None, "media_comprimento": {"$avg": "$Comprimento"}}},
        {"$project": {"_id": 0, "media_comprimento": 1}}
    ])

    resultado_lista = list(resultado)

    resultado_lista[0]["media_comprimento"] = round(resultado_lista[0]["media_comprimento"], 2)

    return resultado_lista

@router.get("estatisticas/media_tripulacao")
def media_tripulacao():
    db = get_db()

    resultado = db.embarcacoes.aggregate([
        {"$group": {"_id": None, "media_tripulacao": {"$avg": "$Tripulação"}}},
        {"$project": {"_id": 0, "media_tripulacao": 1}}
    ])

    resultado_lista = list(resultado)

    resultado_lista[0]["media_tripulacao"] = round(resultado_lista[0]["media_tripulacao"], 2)

    return resultado_lista
