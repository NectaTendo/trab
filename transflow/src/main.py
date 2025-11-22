from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from src.producer import publish_corrida
from src.models.corrida_model import CorridaModel
from src.database.mongo_client import get_mongo_collection
from typing import List
import uuid

app = FastAPI(title="TransFlow - API")

# Pydantic model for request
class CorridaIn(BaseModel):
    passageiro: dict
    motorista: dict
    origem: str
    destino: str
    valor_corrida: float
    forma_pagamento: str

@app.post("/corridas", status_code=201)
async def create_corrida(c: CorridaIn):
    # generate id
    id_corrida = str(uuid.uuid4())[:8]
    payload = CorridaModel(
        id_corrida=id_corrida,
        passageiro=c.passageiro,
        motorista=c.motorista,
        origem=c.origem,
        destino=c.destino,
        valor_corrida=c.valor_corrida,
        forma_pagamento=c.forma_pagamento,
    ).dict()
    # publish to broker for async processing
    await publish_corrida(payload)
    return {"status":"published","id_corrida": id_corrida}

@app.get("/corridas", response_model=List[CorridaModel])
async def list_corridas():
    coll = get_mongo_collection()
    docs = await coll.find().to_list(length=1000)
    return docs

@app.get("/corridas/{forma_pagamento}", response_model=List[CorridaModel])
async def filter_corridas(forma_pagamento: str):
    coll = get_mongo_collection()
    docs = await coll.find({"forma_pagamento": forma_pagamento}).to_list(length=1000)
    return docs

@app.get("/saldo/{motorista}")
async def get_saldo(motorista: str):
    # returns the saldo key from redis via the consumer utility (direct redis usage)
    from src.database.redis_client import get_redis
    r = get_redis()
    key = f"saldo:{motorista.lower()}"
    val = await r.get(key)
    if val is None:
        return {"motorista": motorista, "saldo": 0.0}
    return {"motorista": motorista, "saldo": float(val)}
