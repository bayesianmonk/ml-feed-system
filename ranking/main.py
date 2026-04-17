from fastapi import FastAPI
from typing import List
import os

app = FastAPI(title="Bayesian Monk Ranking Service")

# These are authors the "Bayesian Monk" prefers
PRIORITY_AUTHORS = ["Albert Camus", "Marcus Aurelius", "Seneca", "Epictetus"]

@app.post("/rank")
async def rank(candidates: List[dict]):
    ranked_results = []
    seen_quotes = set()

    for item in candidates:
        quote_text = item['quote']
        
        # 1. HARD FILTER: De-duplication
        if quote_text in seen_quotes:
            continue
        seen_quotes.add(quote_text)

        # 2. HEURISTIC SCORING: Start with the retrieval score
        final_score = item['score']

        # Boost priority authors
        if item['author'] in PRIORITY_AUTHORS:
            final_score += 0.1
        
        # Penalize very short quotes
        if len(quote_text.split()) < 5:
            final_score -= 0.2

        ranked_results.append({
            **item,
            "final_score": round(final_score, 4)
        })

    # Sort by the new final score
    ranked_results = sorted(ranked_results, key=lambda x: x['final_score'], reverse=True)

    return {"ranked_results": ranked_results}