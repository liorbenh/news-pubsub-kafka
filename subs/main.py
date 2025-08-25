from fastapi import FastAPI, Request
from pymongo import MongoClient
from datetime import datetime
import argparse

# parse arguments
parser = argparse.ArgumentParser()
parser.add_argument("--topic", required=True, help="Topic name")
parser.add_argument("--collection", required=True, help="MongoDB collection name")
args, _ = parser.parse_known_args()

TOPIC = args.topic
COLLECTION_NAME = args.collection

app = FastAPI()

# connect to MongoDB
client = MongoClient("mongodb://localhost:27017/")
db = client["news_db"]
collection = db[COLLECTION_NAME]

last_retrieval_time = None

@app.post("/receive")
async def receive_message(request: Request):
    data = await request.json()
    data["timestamp"] = datetime.utcnow()
    collection.insert_one(data)
    return {"status": "saved", "topic": TOPIC}

@app.get("/messages")
def get_messages():
    global last_retrieval_time
    query = {}
    if last_retrieval_time:
        query["timestamp"] = {"$gt": last_retrieval_time}
    messages = list(collection.find(query, {"_id": 0}))
    last_retrieval_time = datetime.utcnow()
    return {"messages": messages}
