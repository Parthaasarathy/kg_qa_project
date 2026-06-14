"""
STEP 1A: Passage Generator
Reads all treaty .txt files and splits them into 150-word passages.
Output: data/passages.jsonl
"""

import os
import json
import re

# Metadata for each treaty file
TREATY_METADATA = {
    "AF17B3193": {
        "countries": ["India", "Afghanistan"],
        "year": "2017",
        "type": "Bilateral Agreement",
        "domain": "Satellite / Telecom",
        "title": "South Asia Satellite Orbit-Frequency Coordination Agreement"
    },
    "AF21B3747": {
        "countries": ["India", "Afghanistan"],
        "year": "2021",
        "type": "MoU",
        "domain": "Infrastructure",
        "title": "Lalander (Shatoot) Dam Construction MoU"
    },
    "AR18B3512": {
        "countries": ["India", "UAE"],
        "year": "2018",
        "type": "MoU",
        "domain": "Diplomacy / Education",
        "title": "MoU on Cooperation in Diplomatic Studies and Training"
    },
    "AR25B4880-1": {
        "countries": ["India", "UAE"],
        "year": "2025",
        "type": "MoU",
        "domain": "Employment / Consular",
        "title": "MoU on Gainful Employment for Dependents of Diplomatic Missions"
    },
    "CH19B3585": {
        "countries": ["India", "China"],
        "year": "2019",
        "type": "MoU",
        "domain": "Health / Traditional Medicine",
        "title": "MoU on Cooperation in Traditional Medicine (AYUSH & NATCM)"
    },
    "GB25B4617": {
        "countries": ["India", "United Kingdom"],
        "year": "2025",
        "type": "Programme",
        "domain": "Culture / Arts",
        "title": "Programme of Cultural Cooperation 2025-2030"
    },
    "GB25B4739-1": {
        "countries": ["India", "United Kingdom"],
        "year": "2025",
        "type": "Arrangement",
        "domain": "Security / Law Enforcement",
        "title": "Arrangement on Sharing of Criminal Record Information"
    },
    "LK25B4602": {
        "countries": ["India", "Sri Lanka"],
        "year": "2025",
        "type": "MoU",
        "domain": "Digital Transformation",
        "title": "MoU on Cooperation in Digital Solutions for Digital Transformation"
    },
    "PA12B0214": {
        "countries": ["India", "Pakistan"],
        "year": "2012",
        "type": "Agreement",
        "domain": "Trade / Customs",
        "title": "Agreement on Cooperation and Mutual Assistance in Customs Matters"
    },
    "PA72B1578": {
        "countries": ["India", "Pakistan"],
        "year": "1972",
        "type": "Agreement",
        "domain": "Peace / Bilateral Relations",
        "title": "Simla Agreement on Bilateral Relations"
    },
    "RU25B4715": {
        "countries": ["India", "Russia"],
        "year": "2025",
        "type": "Agreement",
        "domain": "Labour / Migration",
        "title": "Agreement on Temporary Labor Activity of Citizens"
    },
}

# ── UPDATE THESE TWO PATHS FOR YOUR MAC ──────────────────────────
SOURCE_DIR = "data"               # folder where your .txt files are
OUTPUT_FILE = "data/passages.jsonl"  # output file
# ─────────────────────────────────────────────────────────────────

CHUNK_SIZE = 150  # words per passage


def clean_text(text):
    """Remove OCR artifacts, page markers, excessive whitespace."""
    text = re.sub(r'Page \d+ of \d+', '', text)
    lines = text.split('\n')
    clean_lines = []
    for line in lines:
        line = line.strip()
        if len(line) < 4 and not re.search(r'[a-zA-Z]', line):
            continue
        if re.match(r'^[\W\d]+$', line):
            continue
        clean_lines.append(line)
    text = ' '.join(clean_lines)
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'[^\x20-\x7E]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def split_into_passages(text, chunk_size=CHUNK_SIZE):
    """Split text into overlapping chunks of ~chunk_size words."""
    words = text.split()
    passages = []
    step = chunk_size - 30  # 30-word overlap between chunks
    for i in range(0, len(words), step):
        chunk = words[i:i + chunk_size]
        if len(chunk) < 30:
            continue
        passages.append(' '.join(chunk))
    return passages


def generate_passages():
    all_passages = []
    passage_id = 0

    for file_id, meta in TREATY_METADATA.items():
        filepath = os.path.join(SOURCE_DIR, f"{file_id}.txt")
        if not os.path.exists(filepath):
            print(f"  [SKIP] {file_id}.txt not found at {filepath}")
            continue

        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            raw_text = f.read()

        cleaned = clean_text(raw_text)
        chunks = split_into_passages(cleaned)

        for chunk in chunks:
            passage = {
                "id": f"passage_{passage_id:04d}",
                "file_id": file_id,
                "title": meta["title"],
                "countries": meta["countries"],
                "year": meta["year"],
                "type": meta["type"],
                "domain": meta["domain"],
                "text": chunk
            }
            all_passages.append(passage)
            passage_id += 1

        print(f"  [OK] {file_id:<18} → {len(chunks):>3} passages  | {meta['title'][:50]}")

    os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        for p in all_passages:
            f.write(json.dumps(p) + '\n')

    print(f"\n{'='*60}")
    print(f"Total passages generated : {len(all_passages)}")
    print(f"Output written to        : {OUTPUT_FILE}")
    return all_passages


if __name__ == "__main__":
    print("="*60)
    print("STEP 1A: Generating passages from treaty documents")
    print("="*60)
    passages = generate_passages()

    # Print a sample
    print(f"\n--- Sample passage ---")
    if passages:
        p = passages[1]
        print(f"File   : {p['file_id']}")
        print(f"Title  : {p['title']}")
        print(f"Domain : {p['domain']}")
        print(f"Text   : {p['text'][:300]}...")