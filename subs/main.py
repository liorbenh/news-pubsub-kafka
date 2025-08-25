from fastapi import FastAPI, Query
from pymongo import MongoClient
from kafka import KafkaConsumer
from datetime import datetime, timezone
import json
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


# Globals for topic/collection (settable via CLI flags)
TOPIC = os.environ.get("TOPIC")
DATABASE_NAME = os.environ.get("DATABASE_NAME")
MONGODB_SERVER = os.environ.get("MONGODB_SERVER")
KAFKA_BROKER = os.environ.get("KAFKA_BROKER")

app = FastAPI()

client = MongoClient(MONGODB_SERVER)
db = client[DATABASE_NAME]
collection = None
def set_collection(topic):
    global collection
    collection = db[topic]
    return collection

if TOPIC:
    set_collection(TOPIC)
else:
    # Will be set by CLI flag
    pass

def get_consumer(topic):
    consumer = KafkaConsumer(
        topic,
        group_id=f"{topic}_group",
        value_deserializer=lambda m: json.loads(m.decode('utf-8')),
        bootstrap_servers=[KAFKA_BROKER],
        consumer_timeout_ms=10000,
        auto_offset_reset='earliest'
    )
    return consumer

@app.get("/receive")
def receive_messages(n: int = Query(10, description="Number of messages to receive from Kafka")):
    """
    Receive up to n messages from Kafka and store them in MongoDB.
    """
    consumer = get_consumer(TOPIC)
    count = 0
    for message in consumer:
        print(f"Received message: {message.value}")
        data = message.value
        data["timestamp"] = datetime.now(timezone.utc)
        collection.insert_one(data)
        count += 1
        if count >= n:
            break
    consumer.close()
    return {"status": "received", "count": count}

@app.get("/messages")
def get_messages(since: str = Query(None, description="ISO timestamp, return messages since this time")):
    """
    Return all messages in the collection, or since a timestamp if provided.
    """
    query = {}
    if since:
        try:
            since_dt = datetime.fromisoformat(since)
            query = {"timestamp": {"$gt": since_dt}}
        except Exception:
            return {"error": "Invalid timestamp format. Use ISO format."}
    messages = list(collection.find(query, {"_id": 0}))
    return {"messages": messages}

if __name__ == "__main__":
    import argparse
    import uvicorn
    parser = argparse.ArgumentParser(description="Start SUBS FastAPI server")
    parser.add_argument("--host", type=str, default=os.environ.get("HOST", "0.0.0.0"), help="Host to bind")
    parser.add_argument("--port", type=int, default=int(os.environ.get("SUB_PORT", os.environ.get("SUB_INTERESTING_PORT"))), help="Port to bind")
    parser.add_argument("--topic", type=str, default=os.environ.get("TOPIC"), help="Kafka topic to consume")
    parser.add_argument("--reload", action="store_true", help="Enable auto-reload (dev only)")
    args = parser.parse_args()
    if args.topic:
        TOPIC = args.topic
        set_collection(TOPIC)
    if not TOPIC:
        raise ValueError("TOPIC must be set via --topic or environment variable")
    print(f"Starting FastAPI Subscriber server for topic '{TOPIC}' on {args.host}:{args.port}")
    uvicorn.run(app, host=args.host, port=args.port, reload=args.reload)