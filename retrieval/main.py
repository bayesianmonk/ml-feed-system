from fastapi import FastAPI, Query
from qdrant_client import QdrantClient
from sentence_transformers import SentenceTransformer
import os

app = FastAPI(title="Bayesian Monk Retrieval Service")

# 1. Connect to our Vector DB
# Note: In Docker, we'll use the service name 'qdrant'. For local testing, use 'localhost'.
QDRANT_HOST = os.getenv("QDRANT_HOST", "localhost")
client = QdrantClient(host=QDRANT_HOST, port=6333)

# 2. Load the Encoder
# This MUST be the same model used in the ingestion script.
model = SentenceTransformer('all-MiniLM-L6-v2')

COLLECTION_NAME = "monk_feed_large"

from qdrant_client.http import models

def init_db():
    # Check if the collection already exists
    collections = client.get_collections().collections
    exists = any(c.name == COLLECTION_NAME for c in collections)

    if not exists:
        print(f"Creating collection: {COLLECTION_NAME}")
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=models.VectorParams(
                size=384,  # Size for all-MiniLM-L6-v2
                distance=models.Distance.COSINE
            )
        )
    else:
        print(f"Collection {COLLECTION_NAME} already exists.")

# Run the initialization
init_db()

@app.get("/retrieve")
async def retrieve(query: str = Query(..., min_length=3), top_k: int = 50):
    # Vectorize the user's intent
    query_vector = model.encode(query).tolist()

    # Search the wisdom store using the modern Query API
    # Note: 'search' was replaced by 'query_points'
    response = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_vector, # query_vector -> query
        limit=top_k,
        with_payload=True
    )

    # In the new API, results are stored in the '.points' attribute
    candidates = [
        {
            "id": point.id,
            "score": point.score,
            "quote": point.payload.get("quote"),
            "author": point.payload.get("author")
        }
        for point in response.points
    ]

    return {
        "query": query,
        "count": len(candidates),
        "candidates": candidates
    }

@app.get("/health")
def health():
    return {"status": "online", "collection": COLLECTION_NAME}