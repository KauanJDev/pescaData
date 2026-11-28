from functools import lru_cache
from pymongo import ASCENDING, MongoClient
from pymongo.database import Database
from app.config import mongo_db_name, mongo_uri

@lru_cache(maxsize=1)
def get_client() -> MongoClient:
    return MongoClient(
        mongo_uri(),
        serverSelectionTimeoutMS=4000
    )

def get_db() -> Database:
    return get_client()[mongo_db_name()]

def criar_indices(db: Database) -> None:
    
    for collection, indexes in {
        "pescadores": [
            [("municipio", ASCENDING), ("categoria", ASCENDING)],
            [("codigo_ibge", ASCENDING)],
            [("categoria", ASCENDING)],
            [("sexo", ASCENDING)],
            [("ano_nascimento", ASCENDING)],
            [("nivel_escolaridade", ASCENDING)],
        ],

        "embarcacoes": [
            [("numero_rgp", ASCENDING)],
            [("numero_inscricao_marinha", ASCENDING)],
            [("status", ASCENDING)],
            [("petrecho", ASCENDING)],
            [("caracteristicas.potencia_hp", ASCENDING)],
            [("caracteristicas.comprimento", ASCENDING)],
            [("caracteristicas.ano_construcao", ASCENDING)],
        ],

        "aquicultores": [
            [("numero_rgp", ASCENDING)],
            [("municipio", ASCENDING), ("sistema_cultivo", ASCENDING)],
            [("sistema_cultivo", ASCENDING)],
            [("tipo_atividade", ASCENDING)],
            [("tipo_registro", ASCENDING)],
        ],

        "armadores": [
            [("numero_rgp", ASCENDING)],
            [("municipio", ASCENDING)],
            [("tipo_pessoa", ASCENDING)],
            [("vinculos_rgp", ASCENDING)],
        ],

        "empresas_pesqueiras": [
            [("numero_rgp", ASCENDING)],
            [("municipio", ASCENDING)],
            [("vinculos_rgp", ASCENDING)],
        ],

        "estoques_lagosta": [
            [("data_envio", ASCENDING)],
            [("municipio", ASCENDING), ("data_envio", ASCENDING)],
            [("tipo_pessoa", ASCENDING)],
            [("modo_armazenamento", ASCENDING)],
            [("especies.especie", ASCENDING)],
        ],

        "municipios": [
            [("nome", ASCENDING)],
        ],

    }.items():

        for index in indexes:
            db[collection].create_index(index)

    db["municipios"].create_index(
        [("codigo_ibge", ASCENDING)],
        unique=True
    )

def fechar_conexao() -> None:
    if get_client.cache_info().currsize > 0:
        get_client().close()
        get_client.cache_clear()