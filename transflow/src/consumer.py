import os
import asyncio
import json
from aio_pika import connect_robust, IncomingMessage
from src.database.redis_client import get_redis
from src.database.mongo_client import get_mongo_collection

RABBIT_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@rabbitmq:5672/")

async def process_message(message: IncomingMessage):
    async with message.process():
        payload = json.loads(message.body.decode())
        motorista_name = payload.get("motorista", {}).get("nome", "").lower()
        valor = float(payload.get("valor_corrida", 0.0))
        # update redis balance atomically
        r = get_redis()
        key = f"saldo:{motorista_name}"
        # use redis transaction for atomicity
        async with r.pipeline() as pipe:
            while True:
                try:
                    await pipe.watch(key)
                    current = await r.get(key)
                    if current is None:
                        current = 0.0
                    else:
                        current = float(current)
                    new = current + valor
                    pipe.multi()
                    pipe.set(key, new)
                    await pipe.execute()
                    break
                except Exception:
                    # retry on watch error
                    continue
        # upsert corrida into mongo
        coll = get_mongo_collection()
        await coll.update_one({"id_corrida": payload["id_corrida"]}, {"$set": payload}, upsert=True)
        print(f"Processed corrida {payload.get('id_corrida')} -> motor: {motorista_name}, valor: {valor}")

async def consume():
    conn = await connect_robust(RABBIT_URL)
    async with conn:
        channel = await conn.channel()
        queue = await channel.declare_queue("corrida_finalizada", durable=True)
        await queue.consume(process_message)
        print("Consumer started, waiting messages...")
        # keep alive
        await asyncio.Future()

if __name__ == '__main__':
    asyncio.run(consume())
