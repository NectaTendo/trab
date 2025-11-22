# TransFlow - Prototype

Projeto protótipo do backend TransFlow com FastAPI, MongoDB, Redis e RabbitMQ.

## O que existe neste repositório
- API FastAPI (`src/main.py`) com endpoints para cadastrar e consultar corridas.
- `src/producer.py` publica eventos `corrida_finalizada` no RabbitMQ.
- `src/consumer.py` consome eventos, atualiza saldo no Redis e armazena/atualiza corrida no MongoDB.
- Conexões em `src/database/` (motor para MongoDB e redis.asyncio).
- `docker-compose.yml` para orquestrar app, consumer, mongo, redis e rabbitmq.

## Requisitos
- Docker e Docker Compose

## Como subir o ambiente
1. Copie `.env` para `.env` na raiz (já incluso).
2. Execute:
```bash
docker-compose up --build
```
3. A API estará em `http://localhost:8000`

## Endpoints
- `POST /corridas` - publica evento `corrida_finalizada` (o consumer processará e fará persistência).
  - body exemplo (sem id):
```json
{
  "passageiro": {"nome":"João","telefone":"99999-1111"},
  "motorista": {"nome":"Carla","nota":4.8},
  "origem":"Centro",
  "destino":"Inoã",
  "valor_corrida":35.5,
  "forma_pagamento":"DigitalCoin"
}
```
- `GET /corridas` - lista corridas salvas no MongoDB.
- `GET /corridas/{forma_pagamento}` - filtra por forma de pagamento.
- `GET /saldo/{motorista}` - retorna saldo atual do motorista no Redis.

## Notas técnicas
- Atomicidade no Redis é feita com WATCH / MULTI / EXEC via pipeline (redis.asyncio).
- O producer usa `aio_pika` para publicar mensagens no RabbitMQ.
- O consumer declara a fila `corrida_finalizada` e realiza um upsert no MongoDB.

## Testes rápidos
1. POST uma corrida (use Postman ou curl).
2. Abra logs do serviço `consumer` (ou console) e verifique mensagem de processamento.
3. GET /saldo/{motorista} para ver valor atualizado.
4. GET /corridas para confirmar persistência.

## Captura de tela
Suba tudo e abra `http://localhost:15672` para acessar a UI do RabbitMQ (guest/guest). Tire uma captura de tela da UI, e do Swagger da API em `http://localhost:8000/docs` para anexar aqui.

