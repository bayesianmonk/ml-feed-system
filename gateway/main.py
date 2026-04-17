from fastapi import FastAPI
import httpx
import os

app = FastAPI(title="Bayesian Monk Gateway")

# Internal Docker URLs
RETRIEVAL_URL = os.getenv("RETRIEVAL_URL", "http://retrieval:8001/retrieve")
RANKING_URL = os.getenv("RANKING_URL", "http://ranking:8002/rank")

@app.get("/feed")
async def get_feed(query: str):
    async with httpx.AsyncClient() as client:
        try:
            # Step 1: Call Retrieval
            retrieval_response = await client.get(RETRIEVAL_URL, params={"query": query, "top_k": 50})
            
            # Check if Retrieval actually succeeded before parsing JSON
            if retrieval_response.status_code != 200:
                return {"error": f"Retrieval service failed with status {retrieval_response.status_code}"}
                
            candidates = retrieval_response.json().get("candidates", [])

            # Step 2: Call Ranking
            ranking_response = await client.post(RANKING_URL, json=candidates)
            
            if ranking_response.status_code != 200:
                return {"error": "Ranking service is currently unavailable.", "candidates": candidates}

            final_feed = ranking_response.json().get("ranked_results", [])

            return {
                "user": "Gaurav",
                "query": query,
                "feed_length": len(final_feed),
                "feed": final_feed[:10]
            }
            
        except Exception as e:
            # This catches network timeouts or the service being down
            return {"error": f"Gateway orchestration failed: {str(e)}"}