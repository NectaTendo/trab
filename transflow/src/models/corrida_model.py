from pydantic import BaseModel

class CorridaModel(BaseModel):
    id_corrida: str
    passageiro: dict
    motorista: dict
    origem: str
    destino: str
    valor_corrida: float
    forma_pagamento: str

    class Config:
        schema_extra = {
            "example": {
                "id_corrida": "abc123",
                "passageiro": {"nome":"João","telefone":"99999-1111"},
                "motorista": {"nome":"Carla","nota":4.8},
                "origem":"Centro",
                "destino":"Inoã",
                "valor_corrida":35.5,
                "forma_pagamento":"DigitalCoin"
            }
        }
