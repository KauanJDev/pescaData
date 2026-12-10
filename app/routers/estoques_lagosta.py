from datetime import datetime
from typing import Literal
from fastapi import APIRouter, HTTPException, Query, Response
from pymongo import ASCENDING, DESCENDING
from app.db.database import get_db
from app.schemas.EstoqueLagosta import EstoqueLagostaSchema
from scripts.filtrar_texto import filtro_texto
from scripts.validar_id import validar_id
from scripts.serializar_documento import serializar_documento

router = APIRouter(prefix="/estoques_lagosta", tags=["Estoques de Lagosta"])


@router.get("")
def listar_estoques_lagosta(
    municipio: str | None = None,
    tipo_pessoa: Literal["Pessoa Física", "Pessoa Jurídica"] | None = None,
    modo_armazenamento: Literal["Vivo", "Morto"] | None = None,
    especie: Literal["Vermelha", "Verde", "Pintada"] | None = None,
    data_inicio: datetime | None = None,
    data_fim: datetime | None = None,
    pagina: int = Query(1, ge=1),
    limite: int = Query(20, ge=1, le=100),
    ordenar_por: Literal["_id", "data_envio", "municipio", "tipo_pessoa"] = "data_envio",
    ordem: Literal["asc", "desc"] = "desc",
):
    db = get_db()
    filtro: dict = {}

    if data_inicio and data_fim and data_inicio > data_fim:
        raise HTTPException(status_code=400, detail="data_inicio maior que data_fim")

    if municipio:
        filtro["municipio"] = filtro_texto(municipio)
    if tipo_pessoa:
        filtro["tipo_pessoa"] = tipo_pessoa
    if modo_armazenamento:
        filtro["modo_armazenamento"] = modo_armazenamento
    if especie:
        filtro["especies.especie"] = especie
    if data_inicio:
        filtro.setdefault("data_envio", {})["$gte"] = data_inicio
    if data_fim:
        filtro.setdefault("data_envio", {})["$lte"] = data_fim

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


@router.post("", status_code=201)
def criar_estoque_lagosta(dados: EstoqueLagostaSchema):
    db = get_db()
    doc = dados.model_dump()
    resultado = db.estoques_lagosta.insert_one(doc)
    doc["_id"] = str(resultado.inserted_id)
    return serializar_documento(doc)


@router.get("/{id}")
def obter_estoque_lagosta(id: str):
    db = get_db()
    doc = db.estoques_lagosta.find_one({"_id": validar_id(id)})
    if not doc:
        raise HTTPException(status_code=404, detail="registro de estoque nao encontrado")
    return serializar_documento(doc)


@router.put("/{id}")
def atualizar_estoque_lagosta(id: str, dados: EstoqueLagostaSchema):
    db = get_db()
    object_id = validar_id(id)
    atualizado = db.estoques_lagosta.find_one_and_update(
        {"_id": object_id},
        {"$set": dados.model_dump()},
        return_document=True,
    )
    if not atualizado:
        raise HTTPException(status_code=404, detail="registro de estoque nao encontrado")
    return serializar_documento(atualizado)


@router.delete("/{id}", status_code=204)
def remover_estoque_lagosta(id: str):
    db = get_db()
    resultado = db.estoques_lagosta.delete_one({"_id": validar_id(id)})
    if resultado.deleted_count == 0:
        raise HTTPException(status_code=404, detail="registro de estoque nao encontrado")
    return Response(status_code=204)