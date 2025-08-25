# News PubSub Architecture

## Overview

```
20Newsgroups Dataset
        |
        v
    PUB (FastAPI)
        |----> Kafka Topic: interesting
        |----> Kafka Topic: not_interesting
        |
    SUBS (FastAPI)
        |--- Consumer Topic: interesting -> MongoDB collection "interesting"
        |--- Consumer Topic: not_interesting -> MongoDB collection "not_interesting"
```

## Components

- **Publisher (PUB):**
  - FastAPI app (port 8000, configurable)
  - Publishes classified news to Kafka topics
  - Endpoint: `GET /publish?n=20&start=0`

- **Subscribers (SUBS):**
  - Two FastAPI apps (ports 8001/8002)
  - Each consumes a Kafka topic and stores to MongoDB
  - Endpoints:
    - `GET /receive?n=10` (consume from Kafka)
    - `GET /messages?since=<timestamp>` (query MongoDB)

## Data Flow

1. **Publish:** PUB reads dataset → classifies → sends to Kafka topics
2. **Consume:** SUBS `/receive` → consume from Kafka → store in MongoDB
3. **Retrieve:** SUBS `/messages` → serve stored data

## Infrastructure

- **Kafka:** Message broker (`kafka:9092` in Docker)
- **MongoDB:** Database (`mongo:27017` in Docker)
- **Network:** Docker bridge network (`newsnet`)
- **Config:** All via `.env