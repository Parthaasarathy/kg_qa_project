"""
STEP 1C: Triplet Extractor
Reads passages_augmented.jsonl and extracts (head, relation, tail) triplets
using Groq API (Llama3).
Output: data/triplets.jsonl
"""

import json
import os
import time
from groq import Groq

# ── PATHS ────────────────────────────────────────────────────────
AUGMENTED_FILE = "data/passages_with_wiki.jsonl"
TRIPLETS_FILE  = "data/triplets.jsonl"
# ─────────────────────────────────────────────────────────────────

# Load API key from .env manually (no extra library needed)
def load_env():
    env_path = ".env"
    if os.path.exists(env_path):
        with open(env_path) as f:
            for line in f:
                line = line.strip()
                if "=" in line and not line.startswith("#"):
                    key, val = line.split("=", 1)
                    os.environ[key.strip()] = val.strip()

load_env()

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

SYSTEM_PROMPT = """You are a Knowledge Graph extraction assistant specializing in geopolitical treaties and bilateral agreements.

Given a passage about treaties, agreements or MoUs, extract all factual relationship triplets.

Return ONLY a valid JSON array. Each item must have exactly these keys: "head", "relation", "tail"

Use ONLY these relation types:
- SIGNED           : a party or person signed an agreement
- SIGNED_BY        : an agreement was signed by a person
- SIGNED_IN        : an agreement was signed in a year or place
- MEMBER_OF        : an entity is a member of a group or organization
- ALLIED_WITH      : two countries have an alliance or agreement
- FOUNDED_IN       : an organization or agreement was founded or established in a year
- HEADQUARTERED_IN : an organization is located in a place
- REPRESENTS       : a person represents a country or organization
- PART_OF          : an entity is part of a larger entity
- COVERS           : an agreement covers a domain or area
- ESTABLISHES      : an agreement establishes a body, rule or mechanism
- IMPLEMENTS       : a body implements an agreement
- VALID_FOR        : an agreement is valid for a duration
- OPPOSES          : an entity opposes another
- SUCCESSOR_OF     : an entity succeeded another
- LOCATED_IN       : an entity is located in a place
- GOVERNS          : a law or body governs an entity or process

Rules:
- Keep head and tail SHORT (1-5 words), use proper nouns
- Do NOT include full sentences as head or tail
- Return ONLY the JSON array, no explanation, no markdown, no backticks
- If no triplets found return empty array []

Example output:
[
  {"head": "India", "relation": "SIGNED", "tail": "Simla Agreement"},
  {"head": "Simla Agreement", "relation": "SIGNED_IN", "tail": "1972"},
  {"head": "Indira Gandhi", "relation": "REPRESENTS", "tail": "India"},
  {"head": "Simla Agreement", "relation": "ESTABLISHES", "tail": "Line of Control"}
]"""


def extract_triplets(passage_text, passage_id):
    """Call Groq API to extract triplets from a passage."""
    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user",   "content": f"Passage: {passage_text}"}
            ],
            temperature=0,
            max_tokens=500,
        )
        raw = response.choices[0].message.content.strip()

        # Clean up response in case model adds markdown
        raw = raw.replace("```json", "").replace("```", "").strip()

        triplets = json.loads(raw)

        # Validate structure
        valid = []
        for t in triplets:
            if isinstance(t, dict) and all(k in t for k in ["head", "relation", "tail"]):
                if t["head"] and t["tail"] and t["relation"]:
                    valid.append({
                        "head":     str(t["head"]).strip(),
                        "relation": str(t["relation"]).strip().upper(),
                        "tail":     str(t["tail"]).strip(),
                        "source_passage": passage_id
                    })
        return valid

    except json.JSONDecodeError:
        print(f"    [WARN] JSON parse error on {passage_id}")
        return []
    except Exception as e:
        print(f"    [ERROR] {passage_id}: {e}")
        return []


def load_passages():
    passages = []
    with open(AUGMENTED_FILE, "r", encoding="utf-8") as f:
        for line in f:
            passages.append(json.loads(line))
    return passages


def run_extraction(batch_size=5, delay=3.0, max_passages=None, start_from=0):
    passages = load_passages()
    
    # Apply start_from always
    passages = passages[start_from:]
    
    # Apply max_passages if set
    if max_passages:
        passages = passages[:max_passages]

    total = len(passages)
    print(f"  Processing {total} passages...")
    print(f"  Estimated time: ~{round(total * delay / 60, 1)} minutes\n")

    all_triplets = []
    skipped = 0

    for i, passage in enumerate(passages):
        pid  = passage.get("id", f"p{i}")
        text = passage.get("text", "").strip()

        if len(text) < 30:
            skipped += 1
            continue

        triplets = extract_triplets(text, pid)
        all_triplets.extend(triplets)

        if (i + 1) % batch_size == 0 or (i + 1) == total:
            print(f"  [{i+1:>4}/{total}] passages done | "
                  f"triplets so far: {len(all_triplets)}")

        time.sleep(delay)

    # Write output
    os.makedirs(os.path.dirname(TRIPLETS_FILE), exist_ok=True)
    with open(TRIPLETS_FILE, "a", encoding="utf-8") as f:
        for t in all_triplets:
            f.write(json.dumps(t) + "\n")

    print(f"\n{'='*60}")
    print(f"Total passages processed : {total - skipped}")
    print(f"Total triplets extracted : {len(all_triplets)}")
    print(f"Output written to        : {TRIPLETS_FILE}")

    print(f"\n--- Sample triplets ---")
    for t in all_triplets[:10]:
        print(f"  ({t['head']})  --[{t['relation']}]-->  ({t['tail']})")

if __name__ == "__main__":
    print("=" * 60)
    print("STEP 1C: Triplet Extraction via Groq API")
    print("=" * 60)

    # ── TEST FIRST on 10 passages ──────────────────────────────
    # Change to max_passages=None to run on all 474 passages
    run_extraction(
        batch_size=10,
        delay=3.0,
        max_passages=None,
        start_from=474      
    )