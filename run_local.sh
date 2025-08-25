#!/bin/bash

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
    echo "Virtual environment activated"
fi

# Load environment variables
if [ -f .env ]; then
    export $(grep -v '^#' .env | xargs)
fi

# Check if containers are already running and remove them
docker rm -f kafka mongo 2>/dev/null || true

# Start Kafka
docker run -d --name kafka -p 9092:9092 apache/kafka:4.0.0

# Start MongoDB  
docker run -d --name mongo -p 27017:27017 mongo

# Wait a moment for services to start
echo "Waiting for services to start..."
sleep 5

echo "Starting services locally..."


# Start PUB in background
cd pub && python main.py --host 0.0.0.0 --port ${PUB_PORT} &
PUB_PID=$!

# Start SUBS interesting in background with --topic flag
cd ../subs && python main.py --host 0.0.0.0 --port ${SUB_INTERESTING_PORT} --topic ${TOPIC_INTERESTING} &
SUB1_PID=$!

# Start SUBS not_interesting in background with --topic flag
python main.py --host 0.0.0.0 --port ${SUB_NOT_INTERESTING_PORT} --topic ${TOPIC_NOT_INTERESTING} &
SUB2_PID=$!

echo "Services started!"
echo "PUB API: http://localhost:${PUB_PORT}"
echo "SUB Interesting API: http://localhost:${SUB_INTERESTING_PORT}"  
echo "SUB Not Interesting API: http://localhost:${SUB_NOT_INTERESTING_PORT}"

# Cleanup function
cleanup() {
    echo "Stopping services..."
    kill $PUB_PID $SUB1_PID $SUB2_PID 2>/dev/null
    docker rm -f kafka mongo 2>/dev/null
    exit 0
}

trap cleanup SIGINT

echo "Press Ctrl+C to stop all services"
wait