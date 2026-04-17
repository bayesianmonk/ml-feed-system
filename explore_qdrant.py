from qdrant_client import QdrantClient
import json

client = QdrantClient(host="localhost", port=6333)
COLLECTION_NAME = "monk_feed_large"

def explore():
    # 1. Get Collection Stats
    collection_info = client.get_collection(collection_name=COLLECTION_NAME)
    print("--- 📊 COLLECTION STATS ---")
    print(f"Total Points: {collection_info.points_count}")
    print(f"Vector Size: {collection_info.config.params.vectors.size}")
    print(f"Distance Metric: {collection_info.config.params.vectors.distance}")
    print("-" * 25)

    # 2. Scroll through the first 5 items
    # 'scroll' lets you paginated through data without a search query
    print("\n--- 📜 FIRST 5 ENTRIES (Payload Only) ---")
    records, _ = client.scroll(
        collection_name=COLLECTION_NAME,
        limit=5,
        with_payload=True,
        with_vectors=False # We don't need the numbers right now
    )

    for record in records:
        print(f"ID {record.id}: \"{record.payload['quote']}\"")
        print(f"   — {record.payload['author']}")
        print("-" * 15)

    # 3. Semantic Sanity Check
    # Let's see what the system thinks is "similar" to a random concept
    print("\n--- 🧠 SEMANTIC SANITY CHECK ---")
    test_query = "What is the meaning of life?"
    print(f"Searching for: '{test_query}'")
    
    # We need to import the model to vectorize the test query
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer('all-MiniLM-L6-v2')
    query_vector = model.encode(test_query).tolist()

    response = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_vector,
        limit=3,
        with_payload=True
    )

    for hit in response.points:
        print(f"[Score: {hit.score:.4f}] {hit.payload['quote']} ({hit.payload['author']})")

if __name__ == "__main__":
    explore()