from typing import Literal
from fastapi import APIRouter, HTTPException, Query, Response
from pymongo import ASCENDING, DESCENDING
from app.schemas.Aquicultor import AquicultorCreate, AquicultorUpdate
from app.db.database import get_db
from scripts.filtrar_texto import filtro_texto
from scripts.validar_id import validar_id
from scripts.serializar_documento import serializar_documento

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

@router.post("", status_code=201)
def criar_aquicultor(aquicultor: AquicultorCreate):
    db = get_db()
    aquicultor_dict = aquicultor.model_dump()
    resultado = db.aquicultores.insert_one(aquicultor_dict)
    aquicultor_dict["_id"] = str(resultado.inserted_id)
    return serializar_documento(aquicultor_dict)

@router.get("/{id}")
def obter_aquicultor(id: str):
    db = get_db()
    object_id = validar_id(id)
    aquicultor = db.aquicultores.find_one({"_id": object_id})
    if not aquicultor:
        raise HTTPException(status_code=404, detail="Aquicultor não encontrado")
    
    aquicultor["_id"] = str(aquicultor["_id"])
    return serializar_documento(aquicultor)

@router.patch("/{id}")
def atualizar_aquicultor(id: str, aquicultor: AquicultorUpdate):
    db = get_db()
    object_id = validar_id(id)
    aquicultor_dict = aquicultor.model_dump(exclude_unset=True, exclude_none=True)
    resultado = db.aquicultores.update_one({"_id": object_id}, {"$set": aquicultor_dict})
    if resultado.matched_count == 0:
        raise HTTPException(status_code=404, detail="Aquicultor não encontrado")
    
    aquicultor_atualizado = db.aquicultores.find_one({"_id": object_id})
    aquicultor_atualizado["_id"] = str(aquicultor_atualizado["_id"])
    return serializar_documento(aquicultor_atualizado)
@router.delete("/{id}", status_code=204)
def deletar_aquicultor(id: str):
    db = get_db()
    object_id = validar_id(id)
    resultado = db.aquicultores.delete_one({"_id": object_id})
    if resultado.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Aquicultor não encontrado")
    return Response(status_code=204)

@router.get("/estatisticas/aquicultores_por_sistema")
def aquicultores_por_sistema(limit: int | None = None, decrescente: bool | None = None):
    db = get_db()

    ordem = -1 if decrescente else 1

    pipeline = [
        {"$group": {"_id": "$Sistema de cultivo", "qtd_aquicultores": {"$sum": 1}}},
        {"$sort": {"qtd_aquicultores" : ordem}},
        {"$project": {"_id": 0, "Sistema de cultivo": "$_id", "qtd_aquicultores": 1}}
    ]

    if limit:
        pipeline.append({"$limit": limit})

    resultado = db.aquicultores.aggregate(pipeline)

    return list(resultado)

@router.get("/estatisticas/aquicultores_por_tipo")
def aquicultores_por_sistema(limit: int | None = None, decrescente: bool | None = None):
    db = get_db()

    ordem = -1 if decrescente else 1

    pipeline = [
        {"$group": {"_id": "$Tipo de atividade", "qtd_aquicultores": {"$sum": 1}}},
        {"$sort": {"qtd_aquicultores" : ordem}},
        {"$project": {"_id": 0, "Tipo de atividade": "$_id", "qtd_aquicultores": 1}}
    ]

    if limit:
        pipeline.append({"$limit": limit})

    resultado = db.aquicultores.aggregate(pipeline)

    return list(resultado)
