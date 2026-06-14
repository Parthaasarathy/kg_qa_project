"""
STEP 2: Neo4j Knowledge Graph Loader
Reads triplets.jsonl and loads them into Neo4j as a graph.
"""

import json
import os
from neo4j import GraphDatabase

# ── CONFIG ───────────────────────────────────────────────────────
NEO4J_URI      = "bolt://localhost:7687"
NEO4J_USER     = "neo4j"
NEO4J_PASSWORD = "In123dia"   # ← change if you used different password
TRIPLETS_FILE  = "data/triplets.jsonl"
# ─────────────────────────────────────────────────────────────────

def load_triplets():
    triplets = []
    with open(TRIPLETS_FILE, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                triplets.append(json.loads(line))
    return triplets

def clear_graph(session):
    session.run("MATCH (n) DETACH DELETE n")
    print("  Cleared existing graph")

def create_indexes(session):
    session.run("CREATE INDEX entity_name IF NOT EXISTS FOR (e:Entity) ON (e.name)")
    print("  Created indexes")

def load_into_neo4j(triplets):
    driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
    loaded = 0
    skipped = 0

    with driver.session() as session:
        clear_graph(session)
        create_indexes(session)

        for t in triplets:
            head     = str(t.get("head", "")).strip()
            relation = str(t.get("relation", "")).strip().upper()
            tail     = str(t.get("tail", "")).strip()
            source   = t.get("source_passage", "")

            # Skip empty or too-long values
            if not head or not tail or not relation:
                skipped += 1
                continue
            if len(head) > 100 or len(tail) > 100:
                skipped += 1
                continue

            query = """
            MERGE (h:Entity {name: $head})
            MERGE (t:Entity {name: $tail})
            MERGE (h)-[r:RELATION {type: $relation}]->(t)
            ON CREATE SET r.source = $source, r.count = 1
            ON MATCH  SET r.count  = r.count + 1
            """
            try:
                session.run(query, head=head, relation=relation,
                            tail=tail, source=source)
                loaded += 1
            except Exception as e:
                print(f"  [WARN] Skipping triplet: {head} -> {tail} | {e}")
                skipped += 1

    driver.close()
    return loaded, skipped

def print_stats(driver):
    with driver.session() as session:
        node_count = session.run("MATCH (n) RETURN count(n) AS c").single()["c"]
        rel_count  = session.run("MATCH ()-[r]->() RETURN count(r) AS c").single()["c"]
        rel_types  = session.run(
            "MATCH ()-[r]->() RETURN r.type AS type, count(r) AS c "
            "ORDER BY c DESC LIMIT 10"
        ).data()

        print(f"\n  Graph Statistics:")
        print(f"    Total nodes        : {node_count}")
        print(f"    Total relationships: {rel_count}")
        print(f"\n  Top relation types:")
        for r in rel_types:
            print(f"    {r['type']:<25} : {r['c']}")

if __name__ == "__main__":
    print("=" * 60)
    print("STEP 2: Loading triplets into Neo4j")
    print("=" * 60)

    triplets = load_triplets()
    print(f"  Loaded {len(triplets)} triplets from {TRIPLETS_FILE}")

    print(f"\n  Connecting to Neo4j at {NEO4J_URI}...")
    loaded, skipped = load_into_neo4j(triplets)

    print(f"\n{'=' * 60}")
    print(f"  Triplets loaded  : {loaded}")
    print(f"  Triplets skipped : {skipped}")

    # Print graph stats
    driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
    print_stats(driver)
    driver.close()

    print(f"\n  Done! Open Neo4j Browser at http://localhost:7474")
    print(f"  Run this to see the graph:")
    print(f"  MATCH (n)-[r]->(m) RETURN n,r,m LIMIT 50")