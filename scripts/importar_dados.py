import argparse
import csv

from pathlib import Path
from pymongo.database import ReplaceOne
from pymongo.database import Database

from app.database import criar_indices, get_db
from scripts.dados_transformacao import AUSENTES, COLUNAS, ARQUIVOS, campo

def localizar_arquivo(pasta: Path, colecao: str, uf: str) -> Path:
    prefixo=ARQUIVOS[colecao]
    arquivo = pasta / f"{prefixo}_{uf}.csv"
    if arquivo.is_file():
        return arquivo
    raise FileNotFoundError(
        f"Arquivo de {colecao} não encontrado em {pasta}."
    )

"""

FUNCAO INCOMPLETA


def escolher_csv(nomes: list[str],  prefixo: str, uf: str) -> str:
    arquivos = []
        
    for n in nomes:
        if n.lower().endswith('.csv'):
            arquivos.append(nome)
    
    for a in arquivos:
"""



