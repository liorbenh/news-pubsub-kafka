from fastapi import FastAPI
from sklearn.datasets import fetch_20newsgroups
import requests
import random

app = FastAPI()

# SUB URLs
SUB_INTERESTING_URL = "http://localhost:8001/receive"
SUB_NOT_INTERESTING_URL = "http://localhost:8002/receive"

# topics
TOPIC_INTERESTING = "interesting"
TOPIC_NOT_INTERESTING = "not_interesting"

# load dataset once
newsgroups = fetch_20newsgroups(subset='all')
categories = newsgroups.target_names

def classify(text, category):
    """לוגיקה פשוטה לדוגמה למיפוי interesting/not_interesting"""
    interesting_cats = ['comp.graphics', 'sci.space', 'rec.autos', 'sci.crypt']
    return TOPIC_INTERESTING if category in interesting_cats else TOPIC_NOT_INTERESTING

@app.get("/publish")
def publish_messages():
    messages_sent = []
    for i, cat in enumerate(categories):
        idxs = [j for j, t in enumerate(newsgroups.target) if t == i]
        if idxs:
            msg_idx = random.choice(idxs)
            text = newsgroups.data[msg_idx]
            topic = classify(text, cat)
            payload = {"category": cat, "text": text}
            url = SUB_INTERESTING_URL if topic == TOPIC_INTERESTING else SUB_NOT_INTERESTING_URL
            try:
                requests.post(url, json=payload)
            except Exception as e:
                print(f"Error sending to {topic}: {e}")
            messages_sent.append({"category": cat, "topic": topic})
    return {"status": "published", "messages": messages_sent}
