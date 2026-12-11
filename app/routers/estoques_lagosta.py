from datetime import datetime
from typing import Literal
from fastapi import APIRouter, HTTPException, Query, Response
from pymongo import ASCENDING, DESCENDING
from app.db.database import get_db
from app.schemas.EstoqueLagosta import EstoqueLagostaSchema
from scripts.filtrar_texto import filtro_texto
from scripts.validar_id import validar_id
from scripts.serializar_documento import serializar_documento

router = APIRouter()


@router.get("/estoques-lagosta", tags=["Estoques de Lagosta"])
def listar_estoques_lagosta(
    municipio: str | None = None,
    especie: Literal["Vermelha", "Verde", "Pintada"] | None = None,
    peso_min: float | None = Query(None, ge=0),
    peso_max: float | None = Query(None, ge=0),
    modo_armazenamento: Literal["Vivo", "Morto"] | None = None,
    data_inicio: datetime | None = None,
    data_fim: datetime | None = None,
    pagina: int = Query(1, ge=1),
    limite: int = Query(20, ge=1, le=100),
    ordenar_por: Literal["_id", "data_envio", "municipio", "modo_armazenamento"] = "data_envio",
    ordem: Literal["asc", "desc"] = "desc",
):
    db = get_db()
    condicoes_and = []

    if data_inicio and data_fim and data_inicio > data_fim:
        raise HTTPException(status_code=400, detail="data_inicio maior que data_fim")
    if peso_min is not None and peso_max is not None and peso_min > peso_max:
        raise HTTPException(status_code=400, detail="peso_min maior que peso_max")

    if municipio:
        condicoes_and.append({"municipio": filtro_texto(municipio)})
    if especie:
        condicoes_and.append({"especies.especie": especie})
    if modo_armazenamento:
        condicoes_and.append({"modo_armazenamento": modo_armazenamento})
    if data_inicio:
        condicoes_and.append({"data_envio": {"$gte": data_inicio}})
    if data_fim:
        condicoes_and.append({"data_envio": {"$lte": data_fim}})
    if peso_min is not None or peso_max is not None:
        faixa_peso = {}
        if peso_min is not None:
            faixa_peso["$gte"] = peso_min
        if peso_max is not None:
            faixa_peso["$lte"] = peso_max
        condicoes_and.append({
            "$or": [
                {"especies.inteira.peso_kg": faixa_peso},
                {"especies.cauda.peso_kg": faixa_peso},
            ]
        })

    filtro = {"$and": condicoes_and} if condicoes_and else {}
    direcao = ASCENDING if ordem == "asc" else DESCENDING
    ordenacao = [(ordenar_por, direcao)]
    if ordenar_por != "_id":
        ordenacao.append(("_id", ASCENDING))

    deslocamento = (pagina - 1) * limite
    total = db.estoques_lagosta.count_documents(filtro)
    documentos = list(
        db.estoques_lagosta.find(filtro).sort(ordenacao).skip(deslocamento).limit(limite)
    )

    return serializar_documento({
        "total": total,
        "pagina": pagina,
        "limite": limite,
        "dados": documentos,
    })


@router.post("/estoques-lagosta", status_code=201, tags=["Estoques de Lagosta"])
def criar_estoque_lagosta(dados: EstoqueLagostaSchema):
    db = get_db()
    doc = dados.model_dump()
    resultado = db.estoques_lagosta.insert_one(doc)
    doc["_id"] = str(resultado.inserted_id)
    return serializar_documento(doc)


@router.get("/estoques-lagosta/{id}", tags=["Estoques de Lagosta"])
def obter_estoque_lagosta(id: str):
    db = get_db()
    doc = db.estoques_lagosta.find_one({"_id": validar_id(id)})
    if not doc:
        raise HTTPException(status_code=404, detail="registro de estoque nao encontrado")
    return serializar_documento(doc)


@router.put("/estoques-lagosta/{id}", tags=["Estoques de Lagosta"])
def atualizar_estoque_lagosta(id: str, dados: EstoqueLagostaSchema):
    db = get_db()
    atualizado = db.estoques_lagosta.find_one_and_update(
        {"_id": validar_id(id)},
        {"$set": dados.model_dump()},
        return_document=True,
    )
    if not atualizado:
        raise HTTPException(status_code=404, detail="registro de estoque nao encontrado")
    return serializar_documento(atualizado)


@router.delete("/estoques-lagosta/{id}", status_code=204, tags=["Estoques de Lagosta"])
def remover_estoque_lagosta(id: str):
    db = get_db()
    resultado = db.estoques_lagosta.delete_one({"_id": validar_id(id)})
    if resultado.deleted_count == 0:
        raise HTTPException(status_code=404, detail="registro de estoque nao encontrado")
    return Response(status_code=204)


@router.get("/estatisticas/estoques-lagosta", tags=["Estatisticas"])
def estatisticas_estoques_lagosta(
    municipio: str | None = None,
    data_inicio: datetime | None = None,
    data_fim: datetime | None = None,
):
    if data_inicio and data_fim and data_inicio > data_fim:
        raise HTTPException(status_code=400, detail="data_inicio maior que data_fim")

    db = get_db()
    match_stage: dict = {}
    if municipio:
        match_stage["municipio"] = filtro_texto(municipio)
    if data_inicio:
        match_stage.setdefault("data_envio", {})["$gte"] = data_inicio
    if data_fim:
        match_stage.setdefault("data_envio", {})["$lte"] = data_fim

    pipeline = []
    if match_stage:
        pipeline.append({"$match": match_stage})

    pipeline.extend([
        {"$unwind": "$especies"},
        {
            "$group": {
                "_id": "$especies.especie",
                "soma_peso_inteira_kg": {"$sum": "$especies.inteira.peso_kg"},
                "soma_peso_cauda_kg": {"$sum": "$especies.cauda.peso_kg"},
                "total_unidades_inteira": {"$sum": "$especies.inteira.unidades"},
                "total_unidades_cauda": {"$sum": "$especies.cauda.unidades"},
                "media_peso_inteira_kg": {"$avg": "$especies.inteira.peso_kg"},
                "media_peso_cauda_kg": {"$avg": "$especies.cauda.peso_kg"},
                "media_unidades_inteira": {"$avg": "$especies.inteira.unidades"},
                "media_unidades_cauda": {"$avg": "$especies.cauda.unidades"},
            }
        },
        {"$sort": {"soma_peso_inteira_kg": -1}},
        {
            "$project": {
                "_id": 0,
                "especie": "$_id",
                "soma_peso_inteira_kg": {"$round": ["$soma_peso_inteira_kg", 2]},
                "soma_peso_cauda_kg": {"$round": ["$soma_peso_cauda_kg", 2]},
                "total_unidades_inteira": 1,
                "total_unidades_cauda": 1,
                "media_peso_inteira_kg": {"$round": ["$media_peso_inteira_kg", 2]},
                "media_peso_cauda_kg": {"$round": ["$media_peso_cauda_kg", 2]},
                "media_unidades_inteira": {"$round": ["$media_unidades_inteira", 1]},
                "media_unidades_cauda": {"$round": ["$media_unidades_cauda", 1]},
            }
        },
    ])

    return list(db.estoques_lagosta.aggregate(pipeline))


@router.get("/municipios/{codigo_ibge}/resumo", tags=["Municipios"])
def resumo_municipio(codigo_ibge: str, limit: int | None = 5):
    db = get_db()

    pipeline = [
        {"$match": {"codigo_ibge": codigo_ibge.strip()}},
        {
            "$lookup": {
                "from": "pescadores",
                "localField": "codigo_ibge",
                "foreignField": "codigo_ibge",
                "as": "pescadores",
            }
        },
        {
            "$lookup": {
                "from": "aquicultores",
                "localField": "nome",
                "foreignField": "municipio",
                "as": "aquicultores",
            }
        },
        {
            "$lookup": {
                "from": "armadores",
                "localField": "nome",
                "foreignField": "municipio",
                "as": "armadores",
            }
        },
        {
            "$lookup": {
                "from": "empresas_pesqueiras",
                "localField": "nome",
                "foreignField": "municipio",
                "as": "empresas_pesqueiras",
            }
        },
        {
            "$lookup": {
                "from": "estoques_lagosta",
                "localField": "nome",
                "foreignField": "municipio",
                "as": "estoques_lagosta",
            }
        },
        {
            "$project": {
                "_id": 0,
                "codigo_ibge": 1,
                "municipio": "$nome",
                "uf": 1,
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
                "pescadores.cpf_mascarado",
                "pescadores.nome_mascarado",
                "aquicultores._id",
                "armadores._id",
                "empresas_pesqueiras._id",
                "estoques_lagosta._id",
            ]
        },
    ]

    resultado = list(db.municipios.aggregate(pipeline))

    if not resultado:
        raise HTTPException(status_code=404, detail="municipio não encontrado")

    return resultado[0]