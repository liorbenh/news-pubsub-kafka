# News PubSub System

A microservices-based news classification and distribution system using Kafka, MongoDB, and FastAPI.

## Quick Start

### Docker Deployment

1. **Setup Environment**
   ```bash
   cp .env.example .env
   # Edit .env if needed (see comments inside)
   ```

2. **Start All Services**
   ```bash
   chmod +x run_docker.sh
   ./run_docker.sh
   ```

### Local Development

1. **Prepare Environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   cp .env.example .env
   # Edit .env for local (use localhost for KAFKA_BROKER and MONGODB_SERVER)
   ```

2. **Start All Services**
   ```bash
   chmod +x run_local.sh
   ./run_local.sh
   ```

## Usage

- **Publish messages:**  
  `curl http://localhost:8000/publish?n=10`
- **Consume messages into MongoDB:**  
  `curl http://localhost:8001/receive?n=5`  
  `curl http://localhost:8002/receive?n=5`
- **Retrieve stored messages:**  
  `curl http://localhost:8001/messages`  
  `curl http://localhost:8002/messages`

## Project Structure

```
├── pub/                 # Publisher service (FastAPI)
├── subs/                # Subscriber services (FastAPI, one per topic)
├── .env                 # Environment configuration
├── .env.example         # Example environment file
├── run_docker.sh        # Start all services with Docker
├── run_local.sh         # Start all services locally (besides mongoDB and Kafka)
├── requirements.txt     # Top-level requirements
└── architecture.md      # System design docs
```

## Configuration

All configuration is via environment variables in `.env` (see `.env.example`).  
Key variables:

- `PUB_PORT`, `SUB_INTERESTING_PORT`, `SUB_NOT_INTERESTING_PORT`: API ports
- `KAFKA_BROKER`, `MONGODB_SERVER`: Service addresses (use `kafka` and `mongo` as hostnames in Docker)
- `TOPIC_INTERESTING`, `TOPIC_NOT_INTERESTING`: Kafka topics
- `DATA_HOME`: Directory for dataset cache (default `/app/data_cache` in Docker, can be set for local use)

## Architecture

- **Publisher (PUB):** Classifies and publishes news to Kafka topics.
- **Subscribers (SUBS):** Consume from Kafka topics, store in MongoDB, and serve via REST API.
- **Infrastructure:** Kafka (broker), MongoDB (database), Docker network (`newsnet`).

For more details, see [`architecture.md`](architecture.md).

## Troubleshooting

- Check containers: `docker ps`
- Kafka logs: `docker logs kafka`
- MongoDB logs: `docker logs mongo`
- Port conflicts: Edit `.env` ports
