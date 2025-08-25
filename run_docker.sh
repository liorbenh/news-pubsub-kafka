#!/bin/bash

# Load environment variables
if [ -f .env ]; then
    export $(grep -v '^#' .env | xargs)
fi

# Create network if not exists
docker network create newsnet || true

# Start Kafka container (Apache Kafka 4.0.0, single-node KRaft mode)
docker pull apache/kafka:4.0.0
docker run -d --name kafka --network newsnet -p 9092:9092 \
  -e KAFKA_LISTENERS=PLAINTEXT://:9092,CONTROLLER://:9093 \
  -e KAFKA_ADVERTISED_LISTENERS=PLAINTEXT://kafka:9092 \
  -e KAFKA_NODE_ID=1 \
  -e KAFKA_PROCESS_ROLES=broker,controller \
  -e KAFKA_CONTROLLER_LISTENER_NAMES=CONTROLLER \
  -e KAFKA_CONTROLLER_QUORUM_VOTERS=1@localhost:9093 \
  -e KAFKA_OFFSETS_TOPIC_REPLICATION_FACTOR=1 \
  -e KAFKA_AUTO_CREATE_TOPICS_ENABLE=true \
  apache/kafka:4.0.0
#   KAFKA_NODE_ID=1                     # Unique node ID for this broker/controller
#   KAFKA_PROCESS_ROLES=broker,controller # Run both broker and controller roles
#   KAFKA_CONTROLLER_QUORUM_VOTERS=1@localhost:9093 # Controller quorum voters (nodeId@host:controllerPort)
#   KAFKA_LISTENERS=PLAINTEXT://:9092,CONTROLLER://:9093 # Listen as broker on 9092, controller on 9093
#   KAFKA_ADVERTISED_LISTENERS=PLAINTEXT://kafka:9092   # How clients reach the broker (must match KAFKA_BROKER in .env)
#   KAFKA_CONTROLLER_LISTENER_NAMES=CONTROLLER           # Name of the controller listener
#   KAFKA_AUTO_CREATE_TOPICS_ENABLE=true                 # (Optional) Auto-create topics for dev convenience
#   KAFKA_OFFSETS_TOPIC_REPLICATION_FACTOR=1                # Required for a single node cluster

# Start MongoDB
# docker volume create mongo_data # Usually we would like our database to be presistent, in this exercise we won't
docker run -d --name mongo --network newsnet -p 27017:27017 \
  mongo:latest
  # -v mongo_data:/data/db \

# Build PUB & SUBS
docker build -t pub ./pub
docker build -t subs ./subs

# Run PUB with DATA_HOME set for Docker
docker run -d --name pub -p ${PUB_PORT}:${PUB_PORT} --network newsnet \
    --env-file .env \
    -e DATA_HOME=/app/data_cache \
    -e KAFKA_BROKER=kafka:9092 \
    pub python main.py --host 0.0.0.0 --port ${PUB_PORT}

# Run SUBS FastAPI with --topic flag (API only, one per topic/collection)
docker run -d --name sub_interesting_api -p ${SUB_INTERESTING_PORT}:${SUB_INTERESTING_PORT} --network newsnet \
    --env-file .env \
    -e KAFKA_BROKER=kafka:9092 \
    -e MONGODB_SERVER=mongodb://mongo:27017/ \
    subs python main.py --host 0.0.0.0 --port ${SUB_INTERESTING_PORT} --topic ${TOPIC_INTERESTING}

docker run -d --name sub_not_interesting_api \
    -p ${SUB_NOT_INTERESTING_PORT}:${SUB_NOT_INTERESTING_PORT} --network newsnet \
    --env-file .env \
    -e KAFKA_BROKER=kafka:9092 \
    -e MONGODB_SERVER=mongodb://mongo:27017/ \
    subs python main.py --host 0.0.0.0 --port ${SUB_NOT_INTERESTING_PORT} --topic ${TOPIC_NOT_INTERESTING}
    
echo "Services started successfully!"
echo "PUB API: http://localhost:${PUB_PORT}"
echo "SUB Interesting API: http://localhost:${SUB_INTERESTING_PORT}"
echo "SUB Not Interesting API: http://localhost:${SUB_NOT_INTERESTING_PORT}"

## Publish messages
# curl http://localhost:${PUB_PORT}/publish

## Get messages from Broker using SUB into Collection
# curl http://localhost:${SUB_INTERESTING_PORT}/receive

## Get all messages from SUBS Collections
# curl http://localhost:${SUB_INTERESTING_PORT}/messages   # interesting
# curl http://localhost:${SUB_NOT_INTERESTING_PORT}/messages   # not_interesting