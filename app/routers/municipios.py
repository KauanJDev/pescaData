from typing import Literal
from fastapi import APIRouter, HTTPException, Query, Response
from pymongo import ASCENDING, DESCENDING
from app.db.database import get_db
from scripts.filtrar_texto import filtro_texto
from scripts.validar_id import validar_id
from scripts.serializar_documento import serializar_documento
from app.schemas.PescadorSchema import PescadorCreate, PescadorUpdate

router = APIRouter(prefix="/municipios", tags=["Municipios"])

@router.get("")
def listar_municipios(
    codigo_ibge: str | None = None,
    nome: str | None = None,
    limit: int | None = Query(None, ge=1)
):
    db = get_db()

    filtro = {}

    if nome:
        filtro["Municipio"] = filtro_texto(nome)
    if codigo_ibge:
        filtro["Código IBGE"] = codigo_ibge

    pipeline = []

    if filtro:
        pipeline.append({"$match": filtro})

    pipeline.append({"$group": {"_id": {"Municipio": "$Municipio", "Codigo_IBGE": "$Código IBGE"}}})
    pipeline.append({"$project": {"_id": 0, "Municipio": "$_id.Municipio", "Codigo_IBGE": "$_id.Codigo_IBGE"}})

    if limit:
        pipeline.append({"$limit": limit})

    resultado = db.pescadores.aggregate(pipeline)

    return list(resultado)

@router.get("/{codigo_ibge}/resumo")
def resumo_municipio(codigo_ibge: int, limit: int | None = 5):

    db = get_db()

    pipeline = [
        {"$match": {"Código IBGE": codigo_ibge}},

        {"$limit": 1},

        {
            "$addFields": {
                "cidade_uf": {
                    "$concat": ["$Municipio", "/", "$UF"]
                }
            }
        },
        {
            "$lookup": {
                "from": "pescadores",
                "localField": "Código IBGE",
                "foreignField": "Código IBGE",
                "as": "pescadores",
            }
        },
        {
            "$lookup": {
                "from": "aquicultores",
                "localField": "cidade_uf",
                "foreignField": "Cidade/UF",
                "as": "aquicultores",
            }
        },
        {
            "$lookup": {
                "from": "armadores",
                "localField": "Municipio",
                "foreignField": "cidade",
                "as": "armadores",
            }
        },
        {
            "$lookup": {
                "from": "empresas",
                "localField": "Municipio",
                "foreignField": "cidade",
                "as": "empresas_pesqueiras",
            }
        },
        {
            "$lookup": {
                "from": "estoques",
                "localField": "Municipio",
                "foreignField": "Município",
                "as": "estoques_lagosta",
            }
        },
        {
            "$project": {
                "_id": 0,
                "Código IBGE": 1,
                "Municipio": 1,
                "UF": 1,
                "totais": {
                    "pescadores": {"$size": "$pescadores"},
                    "aquicultores": {"$size": "$aquicultores"},
                    "armadores": {"$size": "$armadores"},
                    "empresas_pesqueiras": {"$size": "$empresas_pesqueiras"},
                    "estoques_lagosta": {"$size": "$estoques_lagosta"},
                },
                "pescadores": {"$slice": ["$pescadores", limit]} if limit else "$pescadores",
                "aquicultores": {"$slice": ["$aquicultores", limit]} if limit else "$aquicultores",
                "armadores": {"$slice": ["$armadores", limit]} if limit else "$armadores",
                "empresas_pesqueiras": {"$slice": ["$empresas_pesqueiras", limit]} if limit else "$empresas_pesqueiras",
                "estoques_lagosta": {"$slice": ["$estoques_lagosta", limit]} if limit else "$estoques_lagosta",
            }
        },
        {
            "$unset": [
                "pescadores._id",
                "pescadores.CPF",
                "pescadores.Nome do Pescador",
                "pescadores.cpf_mascarado",
                "pescadores.nome_mascarado",
                "aquicultores._id",
                "armadores._id",
                "empresas_pesqueiras._id",
                "estoques_lagosta._id",
            ]
        },
    ]

    resultado = list(
        db.pescadores.aggregate(
            pipeline,
            collation={"locale": "pt", "strength": 1}
        )
    )

    if not resultado:
        raise HTTPException(
            status_code=404,
            detail="Municipio nao encontrado"
        )

    return resultado[0]
