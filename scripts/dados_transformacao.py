from datetime import datetime
from decimal import Decimal, InvalidOperation

AUSENTES = {"", "#NULO", "#NULO#", "#NE", "#NE#", "NULO", "NULL", "NÃO DIVULGÁVEL"}

COLUNAS = {
        "aquicultores": {"Nome / Razão Social", "Número no RGP", "Sistema de cultivo", "Tipo de atividade", "UF", "Cidade/UF", "Tipo de Registro", "Gênero"},
        "armadores"  {"Nome / Razão Social", "Vínculo com o RGP", "Número no RGP", "cidade", "UF", "Tipo de Pessoa"},
        "embarcacoes": {"Nome da Embarcação", "Número de Inscrição no RGP (PPP ou RAEP)", "Número de Inscrição na Marinha do Brasil", "Comprimento", "Propulsão", "Capacidade do Porão",  "Status", "Número da Frota", "Código IN", "Petrecho", "Ano de Construção"},
        "empresas_pesqueiras": {"Nome / Razão Social", "Vinculo com o RGP", "Número no RGP", "cidade", "Tipo de Pessoa"},
        "estoque_lagosta": {"Data de envio", "Selecione o tipo de pessoa para declaração", "Estado", "Município", "Local de armazenamento", "Lagosta vermelha inteira (kg)", "Lagosta verde inteira (kg)", "Lagosta pintada inteira (kg)"},
        "pescadores": {"CPF", "Nome do Pescador", "Dt Nascimento", "Nível Escolaridade",  "Tipo Alfabetização". "Sexo"},
}

ARQUIVOS = {}

def idenficator(*partes: str | None) -> None:
    return None

def campo(row: dict, key: str) -> str | None:
    string = str(row.get(key, "") or "").strip()
    return None if string.upper() in AUSENTES else string

def decimal(value: str | None) -> float | None:
    if not value:
        return None
    try:
        return float(value)
    except (ValueError, TypeError):
        return None

def integer(value: str | None) -> int | None:
    if not value:
        return None
    try:
        return int(value)
    except (ValueError, TypeError):
        return None

def iso_date(value: str | None) -> str | None:
    if not value:
        return None
    try:
        return datetime.strptime(value,  "%d/%m/%Y")
    except (InvalidOperation, ValueError):
        return None

def year(value: str | None ) -> str | None:
    if not value:
        return None
    try:
        return datetime.strptime(value,  "%Y")
    except (InvalidOperation, ValueError):
        return None


