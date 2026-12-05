import re

def filtro_texto(texto: str) -> dict:
    return {"$regex": re.escape(texto), "$options": "i"}