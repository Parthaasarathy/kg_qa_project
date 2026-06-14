"""
STEP 5: FastAPI Backend
Exposes the KG-QA pipeline as a REST API.
"""

import os
import sys
import time
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

sys.path.append(".")
from kg.cypher_translator import nl_to_cypher
from qa.answer_synthesizer import run_cypher, format_graph_facts, synthesize_answer

# ── Load API key ─────────────────────────────────────────────────
def load_env():
    if os.path.exists(".env"):
        with open(".env") as f:
            for line in f:
                line = line.strip()
                if "=" in line and not line.startswith("#"):
                    key, val = line.split("=", 1)
                    os.environ[key.strip()] = val.strip()

load_env()
# ─────────────────────────────────────────────────────────────────

app = FastAPI(
    title="Geopolitical KG-QA API",
    description="Knowledge Graph augmented QA on Indian bilateral treaties",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class QueryRequest(BaseModel):
    question: str


class QueryResponse(BaseModel):
    question: str
    cypher:   str
    facts:    list
    answer:   str
    status:   str


@app.get("/")
def root():
    return {
        "message": "Geopolitical KG-QA API is running",
        "endpoints": {
            "POST /ask":    "Ask a question about Indian treaties",
            "GET  /health": "Health check",
            "GET  /graph/stats": "Knowledge Graph statistics",
            "GET  /graph/sample": "Sample graph triplets",
        }
    }


@app.get("/health")
def health():
    return {"status": "ok", "model": "llama-3.1-8b-instant"}


@app.get("/graph/stats")
def graph_stats():
    node_count   = run_cypher("MATCH (n) RETURN count(n) AS c")
    rel_count    = run_cypher("MATCH ()-[r]->() RETURN count(r) AS c")
    
    # Count passages from jsonl file
    passages = 0
    try:
        import os
        f = "data/passages_with_wiki.jsonl"
        if not os.path.exists(f):
            f = "data/passages_augmented.jsonl"
        with open(f) as fp:
            passages = sum(1 for _ in fp)
    except:
        passages = 0

    return {
        "nodes":         node_count[0].get("c", 0) if node_count else 0,
        "relationships": rel_count[0].get("c", 0)  if rel_count  else 0,
        "passages":      passages,
        "treaties":      11
    }


@app.get("/graph/sample")
def graph_sample():
    records = run_cypher(
        "MATCH (n)-[r]->(m) RETURN n.name AS head, "
        "r.type AS relation, m.name AS tail LIMIT 20"
    )
    return {"triplets": records}


@app.post("/ask", response_model=QueryResponse)
def ask_question(req: QueryRequest):
    question = req.question.strip()

    if not question:
        return QueryResponse(
            question=question,
            cypher="",
            facts=[],
            answer="Please provide a valid question.",
            status="error"
        )

    # Step 1: NL → Cypher
    cypher = nl_to_cypher(question)
    time.sleep(1.5)

    # Step 2: Run graph query
    records = run_cypher(cypher)
    graph_facts = format_graph_facts(records, cypher)

    # Step 3: Synthesize answer
    answer = synthesize_answer(question, graph_facts, cypher)

    return QueryResponse(
        question=question,
        cypher=cypher,
        facts=records,
        answer=answer,
        status="ok"
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)