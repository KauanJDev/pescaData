import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pymongo.errors import (
    PyMongoError,
    ConnectionFailure,
    DuplicateKeyError
)
from app.routers import (
    armadores,
    pescadores,
    embarcacoes,
    aquicultores,
    empresas_pesqueiras,
    estoques_lagosta,
    municipios
)
from app.db.database import get_client, fechar_conexao

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s %(name)s: %(message)s"
)
logger = logging.getLogger("pesca_data")

@asynccontextmanager
async def lifespan(app: FastAPI):

    logger.info("Aplicacao iniciada")

    try:
        yield

    finally:
        fechar_conexao()
        logger.info("Aplicacao encerrada")

app = FastAPI(
    title="PescaData API",
    version="1.0.0",
    description=(
        "API para consulta e analise dos dados abertos da pesca e aquicultura do Ceara"
    ),
    lifespan=lifespan
)

app.include_router(pescadores.router)
app.include_router(embarcacoes.router)
app.include_router(aquicultores.router)
app.include_router(armadores.router)
app.include_router(empresas_pesqueiras.router)
app.include_router(estoques_lagosta.router)
app.include_router(municipios.router)

@app.exception_handler(PyMongoError)
async def lidar_erro_banco(request: Request, exc: PyMongoError):
    logger.error(
        "Falha no Mongo: %s %s",
        request.method,
        request.url.path,
        exc_info=exc
    )

    if isinstance(exc, DuplicateKeyError):
        return JSONResponse(
            status_code=409,
            content={"detail": "Registro duplicado"}
        )

    if isinstance(exc, ConnectionFailure):
        return JSONResponse(
            status_code=503,
            content={"detail": "Banco de dados indisponivel"}
        )

    return JSONResponse(
        status_code=500,
        content={"detail": "Erro interno no banco de dados"}
    )

@app.get("/", tags=["Sistema"])
def inicio():
    return {
        "mensagem": "PescaData API - Dados Abertos do Ceara",
        "versao": app.version,
        "documentacao": "/docs",
        "fonte": (
            "https://dados.gov.br/dados/organizacoes/"
            "visualizar/ministerio-da-pesca-e-aquicultura"
        ),
        "colecoes": [
            "pescadores",
            "embarcacoes",
            "aquicultores",
            "armadores",
            "empresas_pesqueiras",
            "estoques_lagosta",
            "municipios"
        ]
    }

@app.get("/health", tags=["Sistema"])
def health():

    try:
        get_client().admin.command("ping")

    except PyMongoError as erro:
        raise HTTPException(
            status_code=503,
            detail="MongoDB indisponivel"
        ) from erro

    return {
        "status": "ok",
        "mongodb": "conectado"
    }
