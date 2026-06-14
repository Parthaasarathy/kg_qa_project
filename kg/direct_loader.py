"""
Direct KG Loader - No API needed
Converts treaty metadata directly to triplets and loads into Neo4j
"""

from neo4j import GraphDatabase

NEO4J_URI      = "bolt://localhost:7687"
NEO4J_USER     = "neo4j"
NEO4J_PASSWORD = "In123dia"  # ← your password

TRIPLETS = [
    # ── India-Afghanistan Satellite Agreement (2017) ──
    ("India", "SIGNED", "South Asia Satellite Agreement"),
    ("Afghanistan", "SIGNED", "South Asia Satellite Agreement"),
    ("South Asia Satellite Agreement", "SIGNED_IN", "2017"),
    ("South Asia Satellite Agreement", "SIGNED_IN", "New Delhi"),
    ("Dr. S. Jaishankar", "REPRESENTS", "India"),
    ("Hikmat Khalil Karzai", "REPRESENTS", "Afghanistan"),
    ("India", "ALLIED_WITH", "Afghanistan"),
    ("South Asia Satellite Agreement", "COVERS", "Satellite Telecom"),
    ("South Asia Satellite", "PART_OF", "SAARC"),
    ("India", "MEMBER_OF", "SAARC"),
    ("Afghanistan", "MEMBER_OF", "SAARC"),
    ("South Asia Satellite", "LOCATED_IN", "97.3 degrees East"),
    ("India", "SIGNED", "ITU filing INSAT-KUP-FSS"),
    ("South Asia Satellite Agreement", "GOVERNS", "ITU Coordination"),
    ("ITU", "GOVERNS", "South Asia Satellite"),

    # ── India-Afghanistan Dam MoU (2021) ──
    ("India", "SIGNED", "Lalander Dam MoU"),
    ("Afghanistan", "SIGNED", "Lalander Dam MoU"),
    ("Lalander Dam MoU", "SIGNED_IN", "2021"),
    ("Lalander Dam MoU", "SIGNED_IN", "New Delhi"),
    ("Dr. S. Jaishankar", "REPRESENTS", "India"),
    ("Mohammed Haneef Atmar", "REPRESENTS", "Afghanistan"),
    ("Lalander Dam MoU", "COVERS", "Infrastructure"),
    ("Lalander Dam MoU", "COVERS", "Water Supply"),
    ("Lalander Dam MoU", "ESTABLISHES", "Joint Project Monitoring Committee"),
    ("Lalander Dam MoU", "ESTABLISHES", "JPMC"),
    ("JPMC", "IMPLEMENTS", "Lalander Dam MoU"),
    ("NWARA", "IMPLEMENTS", "Lalander Dam MoU"),
    ("India", "IMPLEMENTS", "Lalander Dam Project"),
    ("Lalander Dam", "LOCATED_IN", "Kabul"),
    ("Lalander Dam MoU", "VALID_FOR", "Seven years"),
    ("India", "ALLIED_WITH", "Afghanistan"),
    ("Indian PMC", "PART_OF", "Lalander Dam MoU"),
    ("Afghan PMT", "PART_OF", "Lalander Dam MoU"),
    ("JPMC", "PART_OF", "Lalander Dam MoU"),
    ("India", "PROVIDES", "Financial Assistance"),

    # ── India-UAE Diplomatic Training MoU (2018) ──
    ("India", "SIGNED", "FSI-EDA MoU"),
    ("UAE", "SIGNED", "FSI-EDA MoU"),
    ("FSI-EDA MoU", "SIGNED_IN", "2018"),
    ("FSI-EDA MoU", "SIGNED_IN", "New Delhi"),
    ("FSI-EDA MoU", "COVERS", "Diplomatic Training"),
    ("FSI-EDA MoU", "COVERS", "Diplomatic Studies"),
    ("FSI", "IMPLEMENTS", "FSI-EDA MoU"),
    ("Emirates Diplomatic Academy", "IMPLEMENTS", "FSI-EDA MoU"),
    ("FSI", "LOCATED_IN", "New Delhi"),
    ("Emirates Diplomatic Academy", "LOCATED_IN", "Abu Dhabi"),
    ("FSI-EDA MoU", "VALID_FOR", "Three years"),
    ("India", "ALLIED_WITH", "UAE"),

    # ── India-UAE Employment MoU (2025) ──
    ("India", "SIGNED", "UAE Employment MoU"),
    ("UAE", "SIGNED", "UAE Employment MoU"),
    ("UAE Employment MoU", "SIGNED_IN", "2025"),
    ("UAE Employment MoU", "SIGNED_IN", "Abu Dhabi"),
    ("Vikram Misri", "REPRESENTS", "India"),
    ("Reem Ebrahim Al Hashimy", "REPRESENTS", "UAE"),
    ("UAE Employment MoU", "COVERS", "Gainful Employment"),
    ("UAE Employment MoU", "COVERS", "Diplomatic Missions"),
    ("UAE Employment MoU", "GOVERNS", "Dependent Employment"),
    ("UAE Employment MoU", "VALID_FOR", "Five years"),
    ("UAE Employment MoU", "ESTABLISHES", "Employment Authorization"),
    ("Vienna Convention 1961", "GOVERNS", "UAE Employment MoU"),
    ("India", "ALLIED_WITH", "UAE"),

    # ── India-China Traditional Medicine MoU (2019) ──
    ("India", "SIGNED", "AYUSH-NATCM MoU"),
    ("China", "SIGNED", "AYUSH-NATCM MoU"),
    ("AYUSH-NATCM MoU", "SIGNED_IN", "2019"),
    ("AYUSH-NATCM MoU", "SIGNED_IN", "Beijing"),
    ("Ministry of AYUSH", "REPRESENTS", "India"),
    ("NATCM", "REPRESENTS", "China"),
    ("AYUSH-NATCM MoU", "COVERS", "Traditional Medicine"),
    ("AYUSH-NATCM MoU", "COVERS", "Health Cooperation"),
    ("AYUSH-NATCM MoU", "COVERS", "Pharmacopoeia Standards"),
    ("AYUSH-NATCM MoU", "ESTABLISHES", "Annual Conference"),
    ("Ministry of AYUSH", "IMPLEMENTS", "AYUSH-NATCM MoU"),
    ("NATCM", "IMPLEMENTS", "AYUSH-NATCM MoU"),
    ("AYUSH-NATCM MoU", "VALID_FOR", "Five years"),
    ("India", "ALLIED_WITH", "China"),

    # ── India-UK Cultural Cooperation (2025) ──
    ("India", "SIGNED", "UK Cultural Cooperation Programme"),
    ("United Kingdom", "SIGNED", "UK Cultural Cooperation Programme"),
    ("UK Cultural Cooperation Programme", "SIGNED_IN", "2025"),
    ("UK Cultural Cooperation Programme", "SIGNED_IN", "New Delhi"),
    ("Gajendra Singh Shekhawat", "REPRESENTS", "India"),
    ("Lisa Nandy", "REPRESENTS", "United Kingdom"),
    ("UK Cultural Cooperation Programme", "COVERS", "Culture"),
    ("UK Cultural Cooperation Programme", "COVERS", "Arts"),
    ("UK Cultural Cooperation Programme", "COVERS", "Heritage"),
    ("UK Cultural Cooperation Programme", "COVERS", "Digital Technologies"),
    ("UK Cultural Cooperation Programme", "VALID_FOR", "Five years"),
    ("British Council", "IMPLEMENTS", "UK Cultural Cooperation Programme"),
    ("Ministry of Culture India", "IMPLEMENTS", "UK Cultural Cooperation Programme"),
    ("British Museum", "PART_OF", "UK Cultural Cooperation Programme"),
    ("British Library", "PART_OF", "UK Cultural Cooperation Programme"),
    ("Victoria and Albert Museum", "PART_OF", "UK Cultural Cooperation Programme"),
    ("India", "ALLIED_WITH", "United Kingdom"),

    # ── India-UK Criminal Records Arrangement (2025) ──
    ("India", "SIGNED", "Criminal Records Arrangement"),
    ("United Kingdom", "SIGNED", "Criminal Records Arrangement"),
    ("Criminal Records Arrangement", "SIGNED_IN", "2025"),
    ("Criminal Records Arrangement", "SIGNED_IN", "New Delhi"),
    ("Alok Ranjan", "REPRESENTS", "India"),
    ("Lindy Cameron", "REPRESENTS", "United Kingdom"),
    ("Criminal Records Arrangement", "COVERS", "Law Enforcement"),
    ("Criminal Records Arrangement", "COVERS", "Criminal Records"),
    ("Criminal Records Arrangement", "ESTABLISHES", "Criminal Information Sharing"),
    ("NCRB", "IMPLEMENTS", "Criminal Records Arrangement"),
    ("ACRO", "IMPLEMENTS", "Criminal Records Arrangement"),
    ("National Crime Agency", "IMPLEMENTS", "Criminal Records Arrangement"),
    ("Home Office", "IMPLEMENTS", "Criminal Records Arrangement"),
    ("INTERPOL", "GOVERNS", "Criminal Records Arrangement"),
    ("Criminal Records Arrangement", "VALID_FOR", "Indefinite"),
    ("NCRB", "LOCATED_IN", "India"),
    ("ACRO", "LOCATED_IN", "United Kingdom"),

    # ── India-Sri Lanka Digital MoU (2025) ──
    ("India", "SIGNED", "MeitY-MoDE MoU"),
    ("Sri Lanka", "SIGNED", "MeitY-MoDE MoU"),
    ("MeitY-MoDE MoU", "SIGNED_IN", "2025"),
    ("MeitY-MoDE MoU", "SIGNED_IN", "Colombo"),
    ("Santosh Jha", "REPRESENTS", "India"),
    ("Waruna Sri Dhanapala", "REPRESENTS", "Sri Lanka"),
    ("MeitY-MoDE MoU", "COVERS", "Digital Transformation"),
    ("MeitY-MoDE MoU", "COVERS", "Capacity Building"),
    ("MeitY-MoDE MoU", "ESTABLISHES", "Joint Working Group"),
    ("MeitY", "IMPLEMENTS", "MeitY-MoDE MoU"),
    ("MoDE", "IMPLEMENTS", "MeitY-MoDE MoU"),
    ("Joint Working Group", "PART_OF", "MeitY-MoDE MoU"),
    ("MeitY-MoDE MoU", "VALID_FOR", "Three years"),
    ("India", "ALLIED_WITH", "Sri Lanka"),
    ("MeitY", "LOCATED_IN", "India"),
    ("MoDE", "LOCATED_IN", "Sri Lanka"),

    # ── India-Pakistan Customs Agreement (2012) ──
    ("India", "SIGNED", "India-Pakistan Customs Agreement"),
    ("Pakistan", "SIGNED", "India-Pakistan Customs Agreement"),
    ("India-Pakistan Customs Agreement", "SIGNED_IN", "2012"),
    ("India-Pakistan Customs Agreement", "SIGNED_IN", "Islamabad"),
    ("India-Pakistan Customs Agreement", "COVERS", "Customs Cooperation"),
    ("India-Pakistan Customs Agreement", "COVERS", "Trade Facilitation"),
    ("India-Pakistan Customs Agreement", "ESTABLISHES", "Joint Customs Cooperation Committee"),
    ("India-Pakistan Customs Agreement", "ESTABLISHES", "Joint Border Liaison Committees"),
    ("CBEC", "IMPLEMENTS", "India-Pakistan Customs Agreement"),
    ("Federal Board of Revenue", "IMPLEMENTS", "India-Pakistan Customs Agreement"),
    ("CBEC", "LOCATED_IN", "India"),
    ("Federal Board of Revenue", "LOCATED_IN", "Pakistan"),
    ("India-Pakistan Customs Agreement", "VALID_FOR", "Indefinite"),
    ("India", "ALLIED_WITH", "Pakistan"),
    ("WTO", "GOVERNS", "India-Pakistan Customs Agreement"),

    # ── Simla Agreement (1972) ──
    ("India", "SIGNED", "Simla Agreement"),
    ("Pakistan", "SIGNED", "Simla Agreement"),
    ("Simla Agreement", "SIGNED_IN", "1972"),
    ("Simla Agreement", "SIGNED_IN", "Simla"),
    ("Indira Gandhi", "REPRESENTS", "India"),
    ("Zulfikar Ali Bhutto", "REPRESENTS", "Pakistan"),
    ("Simla Agreement", "COVERS", "Bilateral Relations"),
    ("Simla Agreement", "COVERS", "Peace"),
    ("Simla Agreement", "ESTABLISHES", "Line of Control"),
    ("Simla Agreement", "GOVERNS", "Jammu and Kashmir"),
    ("Line of Control", "PART_OF", "Simla Agreement"),
    ("India", "ALLIED_WITH", "Pakistan"),
    ("UN Charter", "GOVERNS", "Simla Agreement"),

    # ── India-Russia Labour Agreement (2025) ──
    ("India", "SIGNED", "India-Russia Labour Agreement"),
    ("Russia", "SIGNED", "India-Russia Labour Agreement"),
    ("India-Russia Labour Agreement", "SIGNED_IN", "2025"),
    ("India-Russia Labour Agreement", "SIGNED_IN", "New Delhi"),
    ("Dr. Subrahmanyam Jaishankar", "REPRESENTS", "India"),
    ("Vladimir Kolokoltsev", "REPRESENTS", "Russia"),
    ("India-Russia Labour Agreement", "COVERS", "Labour Migration"),
    ("India-Russia Labour Agreement", "COVERS", "Temporary Employment"),
    ("India-Russia Labour Agreement", "ESTABLISHES", "Joint Working Group"),
    ("Ministry of External Affairs", "IMPLEMENTS", "India-Russia Labour Agreement"),
    ("Ministry of Labour and Employment", "IMPLEMENTS", "India-Russia Labour Agreement"),
    ("Ministry of Interior Russia", "IMPLEMENTS", "India-Russia Labour Agreement"),
    ("India-Russia Labour Agreement", "VALID_FOR", "Five years"),
    ("India", "ALLIED_WITH", "Russia"),
    ("Ministry of External Affairs", "LOCATED_IN", "India"),
    ("Ministry of Interior Russia", "LOCATED_IN", "Russia"),

    # ── Cross-entity relations ──
    ("Dr. S. Jaishankar", "REPRESENTS", "India"),
    ("Dr. Subrahmanyam Jaishankar", "REPRESENTS", "India"),
    ("India", "MEMBER_OF", "SAARC"),
    ("Afghanistan", "MEMBER_OF", "SAARC"),
    ("India", "MEMBER_OF", "G20"),
    ("India", "MEMBER_OF", "UN"),
    ("Pakistan", "MEMBER_OF", "SAARC"),
    ("Sri Lanka", "MEMBER_OF", "SAARC"),
    ("United Kingdom", "MEMBER_OF", "UN"),
    ("Russia", "MEMBER_OF", "UN"),
    ("China", "MEMBER_OF", "UN"),
]


def load_into_neo4j(triplets):
    driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
    loaded = 0
    skipped = 0

    with driver.session() as session:
        # Clear existing graph
        session.run("MATCH (n) DETACH DELETE n")
        print("  Cleared existing graph")

        # Create index
        session.run("CREATE INDEX entity_name IF NOT EXISTS FOR (e:Entity) ON (e.name)")
        print("  Created indexes")

        for head, relation, tail in triplets:
            if not head or not tail or not relation:
                skipped += 1
                continue

            query = """
            MERGE (h:Entity {name: $head})
            MERGE (t:Entity {name: $tail})
            MERGE (h)-[r:RELATION {type: $relation}]->(t)
            ON CREATE SET r.count = 1
            ON MATCH  SET r.count = r.count + 1
            """
            try:
                session.run(query, head=head, relation=relation, tail=tail)
                loaded += 1
            except Exception as e:
                print(f"  [WARN] {head} -> {tail}: {e}")
                skipped += 1

    driver.close()
    return loaded, skipped


def print_stats():
    driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
    with driver.session() as session:
        nodes = session.run("MATCH (n) RETURN count(n) AS c").single()["c"]
        rels  = session.run("MATCH ()-[r]->() RETURN count(r) AS c").single()["c"]
        types = session.run(
            "MATCH ()-[r]->() RETURN r.type AS type, count(r) AS c "
            "ORDER BY c DESC LIMIT 15"
        ).data()

        print(f"\n  Graph Statistics:")
        print(f"    Total nodes        : {nodes}")
        print(f"    Total relationships: {rels}")
        print(f"\n  Relation types:")
        for r in types:
            print(f"    {r['type']:<30} : {r['c']}")
    driver.close()


if __name__ == "__main__":
    print("=" * 60)
    print("Direct KG Loader — No API Required")
    print("=" * 60)
    print(f"  Total triplets to load: {len(TRIPLETS)}")

    loaded, skipped = load_into_neo4j(TRIPLETS)

    print(f"\n{'=' * 60}")
    print(f"  Triplets loaded  : {loaded}")
    print(f"  Triplets skipped : {skipped}")

    print_stats()

    print(f"\n  Done! Open Neo4j Browser at http://localhost:7474")
    print(f"  Query: MATCH (n)-[r]->(m) RETURN n,r,m LIMIT 50")