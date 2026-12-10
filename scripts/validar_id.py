from bson import ObjectId
from fastapi import HTTPException

def validar_id(id: str) -> ObjectId:
    if not ObjectId.is_valid(id):
        raise HTTPException(
            status_code=400,
            detail="Id invalido"
        )
    return ObjectId(id)