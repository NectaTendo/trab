import os
from motor.motor_asyncio import AsyncIOMotorClient

MONGO_URL = os.getenv("MONGODB_URL", "mongodb://mongo:27017")
_db = None

def get_client():
    global _db
    if _db is None:
        client = AsyncIOMotorClient(MONGO_URL)
        _db = client["transflow_db"]
    return _db

def get_mongo_collection():
    db = get_client()
    return db.get_collection("corridas")
