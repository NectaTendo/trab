import json
import os
import asyncio
from aio_pika import connect_robust, Message

RABBIT_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@rabbitmq:5672/")

async def _connect():
    return await connect_robust(RABBIT_URL)

async def publish_corrida_async(payload: dict):
    conn = await _connect()
    async with conn:
        channel = await conn.channel()
        await channel.default_exchange.publish(
            Message(body=json.dumps(payload).encode()),
            routing_key="corrida_finalizada"
        )

def publish_corrida(payload: dict):
    # helper to be used by FastAPI (non-blocking)
    loop = asyncio.get_event_loop()
    if loop.is_running():
        # create background task
        asyncio.create_task(publish_corrida_async(payload))
    else:
        loop.run_until_complete(publish_corrida_async(payload))
