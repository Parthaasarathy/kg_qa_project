"""
STEP 3: Natural Language to Cypher Translation Layer
Converts user questions into valid Neo4j Cypher queries using Groq LLM.
"""

import os
import re
from groq import Groq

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
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
# ─────────────────────────────────────────────────────────────────

CYPHER_SYSTEM_PROMPT = """You are a Cypher query generator for a Neo4j Knowledge Graph about Indian bilateral treaties.

GRAPH SCHEMA:
- All nodes: :Entity with property name (string)
- All relationships: :RELATION with property type (string)

CRITICAL RULES:
1. Return ONLY the Cypher query, nothing else
2. Always use :Entity label
3. Always filter relationships as [r:RELATION {type:'RELATION_TYPE'}]
4. Never use typed relationships like -[:SIGNED]-> — always use [:RELATION {type:'SIGNED'}]
5. For multi-hop: use separate MATCH statements, one per hop
6. Always end with RETURN

RELATION TYPES AVAILABLE:
SIGNED, SIGNED_BY, SIGNED_IN, MEMBER_OF, ALLIED_WITH, COVERS,
ESTABLISHES, IMPLEMENTS, REPRESENTS, PART_OF, GOVERNS,
VALID_FOR, LOCATED_IN, FOUNDED_IN

EXAMPLES:

Q: Which countries signed agreements with India?
A: MATCH (i:Entity {name:'India'})-[r:RELATION {type:'SIGNED'}]->(a:Entity)
MATCH (c:Entity)-[r2:RELATION {type:'SIGNED'}]->(a)
WHERE c.name <> 'India'
RETURN DISTINCT c.name AS country

Q: What agreements were signed in 2025?
A: MATCH (a:Entity)-[r:RELATION {type:'SIGNED_IN'}]->(y:Entity {name:'2025'})
RETURN a.name AS agreement

Q: Which countries are members of SAARC?
A: MATCH (c:Entity)-[r:RELATION {type:'MEMBER_OF'}]->(s:Entity {name:'SAARC'})
RETURN c.name AS country

Q: Who signed the Simla Agreement?
A: MATCH (p:Entity)-[r:RELATION {type:'SIGNED'}]->(a:Entity)
WHERE toLower(a.name) CONTAINS 'simla'
RETURN p.name AS signatory

Q: What does the MeitY MoDE MoU cover?
A: MATCH (a:Entity)-[r:RELATION {type:'COVERS'}]->(d:Entity)
WHERE toLower(a.name) CONTAINS 'meity' OR toLower(a.name) CONTAINS 'digital' OR toLower(a.name) CONTAINS 'sri lanka'
RETURN a.name AS agreement, d.name AS domain

Q: What bodies were established by agreements India signed in 2025?
A: MATCH (i:Entity {name:'India'})-[r:RELATION {type:'SIGNED'}]->(a:Entity)
MATCH (a)-[r2:RELATION {type:'SIGNED_IN'}]->(y:Entity {name:'2025'})
MATCH (a)-[r3:RELATION {type:'ESTABLISHES'}]->(b:Entity)
RETURN a.name AS agreement, b.name AS body

Q: Which organizations implement agreements that India signed?
A: MATCH (i:Entity {name:'India'})-[r:RELATION {type:'SIGNED'}]->(a:Entity)
MATCH (o:Entity)-[r2:RELATION {type:'IMPLEMENTS'}]->(a)
RETURN o.name AS organization, a.name AS agreement

Q: What domains do agreements between India and Afghanistan cover?
A: MATCH (i:Entity {name:'India'})-[r:RELATION {type:'SIGNED'}]->(a:Entity)
MATCH (af:Entity {name:'Afghanistan'})-[r2:RELATION {type:'SIGNED'}]->(a)
MATCH (a)-[r3:RELATION {type:'COVERS'}]->(d:Entity)
RETURN a.name AS agreement, d.name AS domain

Q: Who represents countries that signed agreements covering digital transformation?
A: MATCH (a:Entity)-[r:RELATION {type:'COVERS'}]->(d:Entity)
WHERE toLower(d.name) CONTAINS 'digital'
MATCH (c:Entity)-[r2:RELATION {type:'SIGNED'}]->(a)
MATCH (p:Entity)-[r3:RELATION {type:'REPRESENTS'}]->(c)
RETURN p.name AS person, c.name AS country, a.name AS agreement

Q: What do agreements cover that are signed by SAARC member countries?
A: MATCH (c:Entity)-[r:RELATION {type:'MEMBER_OF'}]->(s:Entity {name:'SAARC'})
MATCH (c)-[r2:RELATION {type:'SIGNED'}]->(a:Entity)
MATCH (a)-[r3:RELATION {type:'COVERS'}]->(d:Entity)
RETURN DISTINCT c.name AS country, a.name AS agreement, d.name AS domain
LIMIT 20

Q: Which agreements were signed by representatives of Russia?
A: MATCH (p:Entity)-[r:RELATION {type:'REPRESENTS'}]->(c:Entity {name:'Russia'})
MATCH (c)-[r2:RELATION {type:'SIGNED'}]->(a:Entity)
RETURN p.name AS person, a.name AS agreement

Q: What bodies are part of the Lalander Dam MoU?
A: MATCH (b:Entity)-[r:RELATION {type:'PART_OF'}]->(a:Entity)
WHERE toLower(a.name) CONTAINS 'lalander'
RETURN b.name AS body

Q: Which agreements does India implement?
A: MATCH (i:Entity {name:'India'})-[r:RELATION {type:'IMPLEMENTS'}]->(a:Entity)
RETURN a.name AS agreement

Q: What agreements did Indira Gandhi sign?
A: MATCH (p:Entity {name:'Indira Gandhi'})-[r:RELATION {type:'SIGNED'}]->(a:Entity)
RETURN a.name AS agreement

Q: Which agreements were signed in New Delhi?
A: MATCH (a:Entity)-[r:RELATION {type:'SIGNED_IN'}]->(p:Entity {name:'New Delhi'})
RETURN a.name AS agreement"""


def nl_to_cypher(question: str) -> str:
    """Convert a natural language question to a Cypher query."""
    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": CYPHER_SYSTEM_PROMPT},
                {"role": "user",   "content": f"Question: {question}"}
            ],
            temperature=0,
            max_tokens=200,
        )
        cypher = response.choices[0].message.content.strip()

        # Clean up any accidental markdown
        cypher = cypher.replace("```cypher", "").replace("```", "").strip()

        # Basic validation - must contain MATCH and RETURN
        if "MATCH" not in cypher.upper() or "RETURN" not in cypher.upper():
            return fallback_cypher(question)

        return cypher

    except Exception as e:
        print(f"  [ERROR] nl_to_cypher: {e}")
        return fallback_cypher(question)


def fallback_cypher(question: str) -> str:
    """Rule-based fallback when LLM fails."""
    q = question.lower()

    if "sign" in q and "india" in q:
        return "MATCH (i:Entity {name:'India'})-[r:RELATION {type:'SIGNED'}]->(a:Entity) RETURN a.name"
    elif "member" in q:
        return "MATCH (e:Entity)-[r:RELATION {type:'MEMBER_OF'}]->(g:Entity) RETURN e.name, g.name LIMIT 20"
    elif "allied" in q or "alliance" in q:
        return "MATCH (a:Entity)-[r:RELATION {type:'ALLIED_WITH'}]->(b:Entity) RETURN a.name, b.name LIMIT 20"
    elif "establishes" in q or "establish" in q:
        return "MATCH (a:Entity)-[r:RELATION {type:'ESTABLISHES'}]->(b:Entity) RETURN a.name, b.name LIMIT 20"
    elif "covers" in q or "cover" in q:
        return "MATCH (a:Entity)-[r:RELATION {type:'COVERS'}]->(b:Entity) RETURN a.name, b.name LIMIT 20"
    elif "represent" in q:
        return "MATCH (p:Entity)-[r:RELATION {type:'REPRESENTS'}]->(c:Entity) RETURN p.name, c.name LIMIT 20"
    else:
        return "MATCH (n)-[r]->(m) RETURN n.name, r.type, m.name LIMIT 25"


# ── Test the translator ───────────────────────────────────────────
if __name__ == "__main__":
    print("=" * 60)
    print("STEP 3: NL to Cypher Translation Layer")
    print("=" * 60)

    test_questions = [
        "Which countries signed agreements with India?",
        "Who signed the Simla Agreement?",
        "What agreements were signed in 2025?",
        "What does the MoU between India and Sri Lanka cover?",
        "Which organizations implement agreements?",
        "What bodies does the Lalander Dam MoU establish?",
        "Who represents Russia in the labour agreement?",
        "Which countries are members of SAARC?",
    ]

    print("\nTesting NL → Cypher translations:\n")
    for q in test_questions:
        cypher = nl_to_cypher(q)
        print(f"Q: {q}")
        print(f"C: {cypher}")
        print()