from bson import ObjectId
from fastapi.encoders import jsonable_encoder

def serializar_documento(dados):
    return jsonable_encoder(
        dados,
        custom_encoder={ObjectId: str}
    )