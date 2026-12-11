from typing import Literal
from fastapi import APIRouter, HTTPException, Query, Response
from pymongo import ASCENDING, DESCENDING
from app.db.database import get_db
from scripts.filtrar_texto import filtro_texto
from scripts.validar_id import validar_id
from scripts.serializar_documento import serializar_documento
from app.schemas.PescadorSchema import PescadorCreate, PescadorUpdate

router = APIRouter(prefix="/pescadores", tags=["Pescadores"])

@router.get("")
def listar_pescadores(
    municipio: str | None = None,
    categoria: Literal["ARTESANAL", "INDUSTRIAL"] | None = None,
    sexo: str | None = None,
    nivel_escolaridade: str | None = None,
    forma_atuacao: str | None = None,
    ano_nascimento_min: int | None = None,
    ano_nascimento_max: int | None = None,
    pagina: int = Query(1, ge=1),
    limite: int = Query(20, ge=1, le=100),
    ordenar_por: Literal[
        "_id",
        "municipio",
        "categoria",
        "sexo",
        "ano_nascimento",
        "nivel_escolaridade"
    ] = "_id",
    ordem: Literal["asc", "desc"] = "asc"
):
    db = get_db()
    filtro = {}

    if (
        ano_nascimento_min is not None
        and ano_nascimento_max is not None
        and ano_nascimento_min > ano_nascimento_max
    ):
        raise HTTPException(
            status_code=400,
            detail="ano inicial maior que o ano final"
        )

    if municipio:
        filtro["municipio"] = filtro_texto(municipio)
    if categoria:
        filtro["categoria"] = categoria
    if sexo:
        filtro["Sexo"] = filtro_texto(sexo)
    if nivel_escolaridade:
        filtro["nivel_escolaridade"] = filtro_texto(nivel_escolaridade)
    if forma_atuacao:
        filtro["forma_atuacao"] = filtro_texto(forma_atuacao)
    if ano_nascimento_min is not None:
        filtro.setdefault("ano_nascimento", {})
        filtro["ano_nascimento"]["$gte"] = ano_nascimento_min
    if ano_nascimento_max is not None:
        filtro.setdefault("ano_nascimento", {})
        filtro["ano_nascimento"]["$lte"] = ano_nascimento_max

    direcao = ASCENDING if ordem == "asc" else DESCENDING
    ordenar = [(ordenar_por, direcao)]

    if ordenar_por != "_id":
        ordenar.append(("_id", ASCENDING))

    deslocamento = (pagina - 1) * limite
    total = db.pescadores.count_documents(filtro)

    documentos = list(
        db.pescadores.find(
            filtro,
            {
                "cpf_mascarado": 0,
                "nome_mascarado": 0,
            }
        ).sort(ordenar).skip(deslocamento).limit(limite)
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

@router.post("", status_code=201)
def criar_pescador(dados: PescadorCreate):
    db = get_db()
    pescador = dados.model_dump()
    resultado = db.pescadores.insert_one(pescador)
    pescador["_id"] = str(resultado.inserted_id)
    return serializar_documento(pescador)

@router.get("/{id}")
def obter_pescador(id: str):
    db = get_db()
    object_id = validar_id(id)
    pescador = db.pescadores.find_one({"_id": object_id}, {"cpf_mascarado": 0, "nome_mascarado": 0})
    
    if not pescador:
        raise HTTPException(status_code=404, detail="Pescador não encontrado")
    pescador["_id"] = str(pescador["_id"])
    return serializar_documento(pescador)

@router.patch("/{id}")
def atualizar_pescador(id: str, dados: PescadorUpdate):
    db = get_db()
    object_id = validar_id(id)
    pescador = dados.model_dump(exclude_unset=True, exclude_none=True)
    if not pescador:
        raise HTTPException(status_code=400, detail="Nenhum dado fornecido para atualização")
    
    if ("municipio" in pescador) != ("codigo_ibge" in pescador):
        raise HTTPException(
            status_code=422,
            detail="Informe municipio e codigo IBGE juntos"
    )
    pescador_atualizado = db.pescadores.find_one_and_update(
        {"_id": object_id},
        {"$set": pescador},
        return_document=True
    )

    if not pescador_atualizado:
        raise HTTPException(status_code=404, detail="Pescador não encontrado")
    return serializar_documento(pescador_atualizado)

@router.delete("/{id}", status_code=204)
def excluir_pescador(id: str):
    db = get_db()
    resultado = db.pescadores.delete_one({
        "_id": validar_id(id)
    })

    if resultado.deleted_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Pescador nao encontrado"
        )
    return Response(status_code=204)
    
@router.get("/estatisticas/pescadores_por_municipio")
def pescadores_por_municipio(limit: int | None = None, decrescente: bool | None = None):
    db = get_db()

    ordem = -1 if decrescente else 1

    pipeline = [
            {"$group": {"_id": "$Municipio", "qtd_pescadores": {"$sum": 1}}},
            {"$sort": {"qtd_pescadores" : ordem}},
            {"$project": {"_id": 0, "Municipio": "$_id", "qtd_pescadores": 1}}
    ]

    if limit:
        pipeline.append({"$limit": limit})


    resultado = db.pescadores.aggregate(pipeline)

    return list(resultado)

@router.get("/estatisticas/pescadores_por_categoria")
def pescadores_por_categoria(limit: int | None = None, decrescente: bool | None = None):
    db = get_db()

    ordem = -1 if decrescente else 1

    pipeline = [
        {"$group": {"_id": "$Categoria", "qtd_pescadores": {"$sum": 1}}},
        {"$sort": {"qtd_pescadores" : ordem}},
        {"$project": {"_id": 0, "Categoria": "$_id", "qtd_pescadores": 1}}
    ]

    if limit:
        pipeline.append({"$limit": limit})

    resultado = db.pescadores.aggregate(pipeline)

    return list(resultado) 

@router.get("/estatisticas/pescadores_por_sexo")
def pescadores_por_sexo(limit: int | None = None, decrescente: bool | None = None):
    db = get_db()

    ordem = -1 if decrescente else 1

    pipeline = [
        {"$group": {"_id": "$Sexo", "qtd_pescadores": {"$sum": 1}}},
        {"$sort": {"qtd_pescadores" : ordem}},
        {"$project": {"_id": 0, "Categoria": "$_id", "qtd_pescadores": 1}}
    ]

    if limit:
        pipeline.append({"$limit": limit})

    resultado = db.pescadores.aggregate(pipeline)

    return list(resultado) 

@router.get("/estatisticas/pescadores_por_escolaridade")
def pescadores_por_escolaridade(limit: int | None = None, decrescente: bool | None = None):
    db = get_db()

    ordem = -1 if decrescente else 1

    pipeline = [
        {"$group": {"_id": "$Nivel Escolaridade", "qtd_pescadores": {"$sum": 1}}},
        {"$sort": {"qtd_pescadores" : ordem}},
        {"$project": {"_id": 0, "Categoria": "$_id", "qtd_pescadores": 1}}
    ]

    if limit:
        pipeline.append({"$limit": limit})

    resultado = db.pescadores.aggregate(pipeline)

    return list(resultado) 
