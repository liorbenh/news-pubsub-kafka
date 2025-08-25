import os
from fastapi import FastAPI, Query
from sklearn.datasets import fetch_20newsgroups
from kafka import KafkaProducer
import json
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

KAFKA_BROKER = os.environ.get("KAFKA_BROKER")
TOPIC_INTERESTING = os.environ.get("TOPIC_INTERESTING")
TOPIC_NOT_INTERESTING = os.environ.get("TOPIC_NOT_INTERESTING")

app = FastAPI()

def get_producer():
    producer = KafkaProducer(
        bootstrap_servers=[KAFKA_BROKER],
        value_serializer=lambda x: json.dumps(x).encode('utf-8')
    )
    return producer

# Use a unified data_home for dataset caching (works in Docker and locally)
DATA_HOME = os.environ.get("DATA_HOME", os.path.expanduser("~/scikit_learn_data"))
os.makedirs(DATA_HOME, exist_ok=True)
newsgroups_data = fetch_20newsgroups(subset='all', data_home=DATA_HOME)
categories = newsgroups_data.target_names

producer = get_producer()

# Explicitly define interesting categories
INTERESTING_CATEGORIES = [
    'alt.atheism',
    'comp.graphics',
    'comp.os.ms-windows.misc',
    'comp.sys.ibm.pc.hardware',
    'comp.sys.mac.hardware',
    'comp.windows.x',
    'misc.forsale',
    'rec.autos',
    'rec.motorcycles',
    'rec.sport.baseball'
]

def classify(category):
    """Return the topic based on explicit interesting categories"""
    if category in INTERESTING_CATEGORIES:
        return TOPIC_INTERESTING
    else:
        return TOPIC_NOT_INTERESTING

# Use example: If you call /publish?n=5&start=20, it will send 5 messages starting from index 20.
@app.get("/publish")
def publish_messages(
    n: int = Query(20, description="Number of sequential messages to publish"), 
    start: int = Query(0, description="Start index")
    ):
    sent = []
    total = len(newsgroups_data.data)
    end = min(start + n, total)
    for idx in range(start, end):
        cat_idx = newsgroups_data.target[idx]
        cat = categories[cat_idx]
        text = newsgroups_data.data[idx]
        topic = classify(cat)
        payload = {"category": cat, "text": text}
        future = producer.send(topic, payload)
        try:
            record_metadata = future.get(timeout=10)
            print("Message sent to", record_metadata.topic, record_metadata.partition)
            sent.append({"category": cat, "topic": topic})
        except Exception as e:
            print("Send failed:", e)
    producer.flush()
    return {"status": "published", "count": {"published": len(sent), "total": end-start}, "messages": sent}

if __name__ == "__main__":
    import argparse
    import uvicorn
    parser = argparse.ArgumentParser(description="Start PUB FastAPI server")
    parser.add_argument("--host", type=str, default=os.environ.get("HOST", "0.0.0.0"), help="Host to bind")
    parser.add_argument("--port", type=int, default=int(os.environ.get("PUB_PORT")), help="Port to bind")
    parser.add_argument("--reload", action="store_true", help="Enable auto-reload (dev only)")
    args = parser.parse_args()
    print(f"Starting PUB FastAPI server on {args.host}:{args.port}")
    uvicorn.run("main:app", host=args.host, port=args.port, reload=args.reload)