import re
import unicodedata
from datetime import datetime
from decimal import Decimal, InvalidOperation

AUSENTES = {
    "",
    "#NULO",
    "#NULO#",
    "#NE",
    "#NE#",
    "NULO",
    "NULL",
    "NÃO DIVULGÁVEL"
}

ARQUIVOS = {
    "pescadores": "pescadores_ce.csv",
    "embarcacoes": "embarcacoes_ce.csv",
    "aquicultores": "aquicultores_ce.csv",
    "armadores": "armadores_ce.csv",
    "empresas": "empresas_pesqueiras_ce.csv",
    "estoques": "estoque_lagosta_ce.csv"
}

MAPAS = {
    "pescadores": {
        "dt_nascimento": "ano_nascimento",
        "nome_do_pescador": "nome_mascarado",
        "cpf": "cpf_mascarado",
        "forma_de_atuacao": "forma_atuacao",
    },

    "embarcacoes": {
        "nome_da_embarcacao": "nome_embarcacao",
        "numero_de_inscricao_no_rgp_ppp_ou_raep": "numero_rgp",
        "numero_de_inscricao_na_marinha_do_brasil":
            "numero_inscricao_marinha",
        "ab": "arqueacao_bruta",
        "hp": "potencia_hp",
        "capacidade_do_porao": "capacidade_porao",
        "volume_do_tanque": "volume_tanque",
        "numero_de_covos": "numero_covos",
        "numero_da_frota": "numero_frota",
        "ano_de_construcao": "ano_construcao",
    },

    "aquicultores": {
        "numero_no_rgp": "numero_rgp",
        "sistema_de_cultivo": "sistema_cultivo",
        "tipo_de_atividade": "tipo_atividade",
        "cidade_uf": "municipio",
        "tipo_de_registro": "tipo_registro",
    },

    "armadores": {
        "cidade": "municipio",
        "numero_no_rgp": "numero_rgp",
        "vinculo_com_o_rgp": "vinculo_rgp",
        "tipo_de_pessoa": "tipo_pessoa",
    },

    "empresas": {
        "cidade": "municipio",
        "nome_razao_social": "razao_social",
        "numero_no_rgp": "numero_rgp",
        "vinculo_com_o_rgp": "vinculo_rgp",
        "tipo_de_pessoa": "tipo_pessoa",
    },

    "estoques": {
        "data_de_envio": "data_envio",
        "selecione_o_tipo_de_pessoa_para_declaracao":
            "tipo_pessoa",
        "local_de_armazenamento": "local_armazenamento",
        "modo_de_armazenamento": "modo_armazenamento",
    }
}

CAMPOS_INTEIROS = {
    "ano_nascimento",
    "ano_construcao",
    "tripulacao",
    "numero_covos"
}

CAMPOS_DECIMAIS = {
    "arqueacao_bruta",
    "comprimento",
    "potencia_hp",
    "capacidade_porao",
    "volume_tanque"
}

CAMPOS_DATAS = {
    "data_envio"
}

def campo(row: dict, key: str) -> str | None:
    valor = row.get(key)
    if valor is None:
        return None

    valor = str(valor).strip()
    return None if valor.upper() in AUSENTES else valor

def decimal(value: str | None) -> float | None:
    if value is None:
        return None

    try:
        numero = Decimal(value.replace(",", "."))
        if not numero.is_finite():
            raise ValueError("Numero nao finito")
        return float(numero)

    except InvalidOperation as erro:
        raise ValueError("Valor decimal invalido") from erro

def integer(value: str | None) -> int | None:
    if value is None:
        return None
    numero = decimal(value)

    if not numero.is_integer():
        raise ValueError("Valor inteiro invalido")
    return int(numero)

def iso_date(value: str | None) -> datetime | None:
    if value is None:
        return None

    for formato in ("%d/%m/%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(value, formato)

        except ValueError:
            continue
    raise ValueError("Data invalida")

def ano(value: str | None) -> int | None:
    return integer(value)

def normalizar_campo(nome: str) -> str:
    nome = unicodedata.normalize("NFKD", nome)
    nome = "".join(
        caractere for caractere in nome
        if not unicodedata.combining(caractere)
    )

    nome = nome.lower().strip()
    nome = re.sub(r"[^a-z0-9]+", "_", nome)
    return nome.strip("_")

def transformar(colecao: str, linha: dict) -> dict:
    registro = {}

    mapa = MAPAS.get(colecao, {})
    for chave in linha:
        if chave is None:
            raise ValueError("Coluna invalida no CSV")

        nome = normalizar_campo(chave)
        nome = mapa.get(nome, nome)
        valor = campo(linha, chave)

        if nome == "id":
            continue
        if nome in registro:
            raise ValueError(f"Atributo duplicado: {nome}")
        if nome in CAMPOS_INTEIROS or nome.endswith("_un"):
            registro[nome] = integer(valor)
        elif nome in CAMPOS_DECIMAIS or nome.endswith("_kg"):
            registro[nome] = decimal(valor)
        elif nome in CAMPOS_DATAS:
            registro[nome] = iso_date(valor)
        else:
            registro[nome] = valor

    return registro




