"""
STEP 4: Answer Synthesizer
Combines Knowledge Graph facts with Groq LLM to generate
accurate, relation-aware answers.
"""

import os
import json
import time    
from groq import Groq
from neo4j import GraphDatabase
import sys
sys.path.append(".")
from kg.cypher_translator import nl_to_cypher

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

# ── CONFIG ───────────────────────────────────────────────────────
NEO4J_URI      = "bolt://localhost:7687"
NEO4J_USER     = "neo4j"
NEO4J_PASSWORD = "In123dia"  
# ─────────────────────────────────────────────────────────────────

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))


def run_cypher(cypher: str) -> list:
    """Execute Cypher query and return results as list of dicts."""
    try:
        with driver.session() as session:
            result = session.run(cypher)
            records = []
            for record in result:
                records.append(dict(record))
            return records
    except Exception as e:
        return [{"error": str(e), "cypher": cypher}]


def format_graph_facts(records: list, cypher: str) -> str:
    """Format raw Neo4j records into readable facts string."""
    if not records:
        return "No results found in the Knowledge Graph."

    if "error" in records[0]:
        return f"Graph query error: {records[0]['error']}"

    lines = []
    for rec in records:
        parts = []
        for key, val in rec.items():
            if val is not None:
                parts.append(f"{key}: {val}")
        lines.append(" | ".join(parts))

    facts = "\n".join(f"  - {line}" for line in lines)
    return facts


def synthesize_answer(question: str, graph_facts: str, cypher: str) -> str:
    prompt = f"""You are an expert analyst on Indian bilateral treaties and geopolitical agreements.

A user asked: "{question}"

The following facts were retrieved from a Knowledge Graph of Indian treaties:

{graph_facts}

Instructions:
- Give a detailed, well-structured answer using the facts provided
- Use a clear heading that matches the question topic
- Organize the answer with sections, sub-points or bullet points where appropriate
- Bold key entities like country names, agreement names, dates and organizations
- If multiple items are returned, group and categorize them meaningfully
- Add brief context or significance where relevant
- If the facts are limited, clearly state what was found and what may be missing
- End with a brief Note if the knowledge graph facts had any limitations
- Do NOT make up facts beyond what is provided

Format your response in clean HTML using only these tags:
<h3> for the main heading
<p> for paragraphs
<ul> and <li> for bullet lists
<strong> for bold key terms
<div class="note"> for any notes or caveats at the end

Example structure:
<h3>Topic Heading</h3>
<p>Opening summary sentence.</p>
<ul>
  <li><strong>Entity</strong>: description</li>
</ul>
<div class="note">Note: any caveats about data coverage.</div>"""

    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=800,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"<p>Error generating answer: {e}</p>"


def ask(question: str) -> dict:
    """
    Full pipeline:
    1. NL → Cypher
    2. Cypher → Graph facts
    3. Graph facts + LLM → Answer
    """
    print(f"\n{'='*60}")
    print(f"Q: {question}")

    # Step 1: Translate to Cypher
    cypher = nl_to_cypher(question)
    print(f"Cypher: {cypher}")

    # Step 2: Run graph query
    records = run_cypher(cypher)
    graph_facts = format_graph_facts(records, cypher)
    print(f"Graph Facts:\n{graph_facts}")

    # Step 3: Synthesize answer
    answer = synthesize_answer(question, graph_facts, cypher)
    print(f"\nAnswer: {answer}")

    return {
        "question": question,
        "cypher":   cypher,
        "records":  records,
        "answer":   answer
    }


if __name__ == "__main__":
    print("=" * 60)
    print("STEP 4: Answer Synthesizer Test")
    print("=" * 60)

    # Multi-hop test questions
    test_questions = [
        "Which countries signed agreements with India?",
        "Who signed the Simla Agreement?",
        "What agreements were signed in 2025?",
        "Which countries are members of SAARC?",
        "What does the MoU between India and Sri Lanka cover?",
        "What bodies does the Lalander Dam MoU establish?",
        "Who represents Russia in the labour agreement?",
        "Which organizations implement agreements with India?",
    ]

    import time
    results = []
    for q in test_questions:
        result = ask(q)
        results.append(result)
        time.sleep(4)   # avoid rate limit

    # Save results
    with open("data/qa_test_results.json", "w") as f:
        json.dump(results, f, indent=2)

    print(f"\n{'='*60}")
    print("Results saved to data/qa_test_results.json")
    driver.close()