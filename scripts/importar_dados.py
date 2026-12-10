import argparse
import csv
import logging

from pathlib import Path
from pymongo.database import Database
from app.db.database import get_db
from scripts.dados_transformacao import (
    ARQUIVOS,
    transformar
)

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s %(message)s"
)
logger = logging.getLogger("importar_dados")

PASTA_DADOS = Path(__file__).resolve().parents[1] / "data"

def localizar_arquivo(pasta: Path, colecao: str) -> Path:
    arquivo = pasta / ARQUIVOS[colecao]
    if arquivo.is_file():
        return arquivo

    raise FileNotFoundError(
        f"Arquivo nao encontrado: {arquivo.resolve()}"
    )

def importar_colecao(
    db: Database,
    colecao: str,
    arquivo: Path,
    tamanho_lote: int = 1000
) -> dict:
    if tamanho_lote < 1:
        raise ValueError("Tamanho do lote invalido")

    if db[colecao].find_one({}, {"_id": 1}) is not None:
        logger.warning(
            "%s ja possui dados. Importacao ignorada",
            colecao
        )
        return {
            "colecao": colecao,
            "status": "ignorada",
            "importados": 0
        }
    documentos = []
    ignorados = 0

    with arquivo.open(
        encoding="utf-8-sig",
        newline=""
    ) as texto:
        leitor = csv.DictReader(
            texto,
            delimiter=";"
        )
        for linha in leitor:
            try:
                registro = transformar(colecao, linha)
                documentos.append(registro)
            except ValueError as erro:
                ignorados += 1
                logger.warning(
                    "%s - linha %d ignorada: %s",
                    colecao,
                    leitor.line_num,
                    erro
                )
    total = 0

    for inicio in range(0, len(documentos), tamanho_lote):
        lote = documentos[inicio:inicio + tamanho_lote]
        resultado = db[colecao].insert_many(lote)
        total += len(resultado.inserted_ids)

    logger.info(
        "%s: %d registros importados e %d ignorados",
        colecao,
        total,
        ignorados
    )
    return {
        "colecao": colecao,
        "status": "finalizada",
        "importados": total,
        "ignorados": ignorados
    }

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Importar dados do PescaData"
    )
    parser.add_argument(
        "--pasta",
        type=Path,
        default=PASTA_DADOS
    )
    parser.add_argument(
        "--colecao",
        choices=["todas", *ARQUIVOS],
        default="todas"
    )
    parser.add_argument(
        "--lote",
        type=int,
        default=1000
    )
    args = parser.parse_args()
    if args.lote < 1:
        parser.error("O tamanho do lote deve ser maior que zero")

    db = get_db()
    try:
        db.client.admin.command("ping")
        escolhidas = (
            list(ARQUIVOS)
            if args.colecao == "todas"
            else [args.colecao]
        )

        for nome in escolhidas:

            arquivo = localizar_arquivo(
                args.pasta,
                nome
            )
            resultado = importar_colecao(
                db,
                nome,
                arquivo,
                tamanho_lote=args.lote
            )
            print(resultado)
        logger.info("Importacao finalizada")
    finally:
        db.client.close()

if __name__ == "__main__":
    main()