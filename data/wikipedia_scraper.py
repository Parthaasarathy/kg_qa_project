"""
Wikipedia Scraper for KG-QA Project — Group 110
Domain: Geopolitical Alliances and Treaties

Fetches Wikipedia articles related to:
- Indian bilateral treaties and agreements
- Geopolitical alliances (NATO, SAARC, SCO, etc.)
- Key treaties in world history
- Countries and organizations in our KG

Run this on your Mac:
    pip install wikipedia-api
    python data/wikipedia_scraper.py

Output: data/wiki_passages.jsonl
        data/passages_with_wiki.jsonl  (combined with existing passages)
"""

import json
import os
import time
import re

try:
    import wikipediaapi
except ImportError:
    print("Install wikipedia-api first: pip install wikipedia-api")
    exit(1)

# ── CONFIG ───────────────────────────────────────────────────────────────────
OUTPUT_FILE        = "data/wiki_passages.jsonl"
COMBINED_FILE      = "data/passages_with_wiki.jsonl"
EXISTING_FILE      = "data/passages_augmented.jsonl"
CHUNK_SIZE         = 150      # words per passage
CHUNK_OVERLAP      = 30       # word overlap between chunks
DELAY_BETWEEN      = 1.0      # seconds between Wikipedia API calls
MIN_CHUNK_WORDS    = 40       # skip chunks shorter than this
# ─────────────────────────────────────────────────────────────────────────────

# Initialize Wikipedia API
wiki = wikipediaapi.Wikipedia(
    user_agent="KG-QA-Project/1.0 (BITS-Pilani-NLP-Research)",
    language="en",
    extract_format=wikipediaapi.ExtractFormat.WIKI
)

# ── ARTICLE LIST ─────────────────────────────────────────────────────────────
# Organized by category for the geopolitical treaties domain

ARTICLES = {

    # ── India Bilateral Relations ─────────────────────────────────────────
    "india_bilateral": [
        "India–Pakistan relations",
        "India–China relations",
        "India–Russia relations",
        "India–United States relations",
        "India–United Kingdom relations",
        "India–Afghanistan relations",
        "India–Sri Lanka relations",
        "India–Bangladesh relations",
        "India–Nepal relations",
        "India–Bhutan relations",
        "India–Maldives relations",
        "India–United Arab Emirates relations",
        "India–Israel relations",
        "India–Japan relations",
        "India–Australia relations",
        "Indo-Soviet Treaty of Peace, Friendship and Cooperation",
    ],

    # ── Key India Treaties ────────────────────────────────────────────────
    "india_treaties": [
        "Simla Agreement",
        "Indus Waters Treaty",
        "Comprehensive Economic Partnership Agreement",
        "Line of Actual Control",
        "Line of Control",
        "Tashkent Declaration",
        "Karachi Agreement",
        "Shimla Agreement",
        "Treaty of Peace and Friendship (India–Bhutan)",
        "South Asia Satellite",
        "SAARC",
        "South Asian Association for Regional Cooperation",
        "Bay of Bengal Initiative for Multi-Sectoral Technical and Economic Cooperation",
    ],

    # ── Major Global Alliances ────────────────────────────────────────────
    "global_alliances": [
        "NATO",
        "North Atlantic Treaty Organization",
        "Warsaw Pact",
        "AUKUS",
        "Five Eyes",
        "Quadrilateral Security Dialogue",
        "Shanghai Cooperation Organisation",
        "Collective Security Treaty Organization",
        "Arab League",
        "African Union",
        "Association of Southeast Asian Nations",
        "Gulf Cooperation Council",
        "Organisation of Islamic Cooperation",
        "Commonwealth of Nations",
    ],

    # ── Major Treaties in History ─────────────────────────────────────────
    "major_treaties": [
        "Treaty of Westphalia",
        "Treaty of Versailles",
        "Treaty of Paris (1783)",
        "Nuclear Non-Proliferation Treaty",
        "Comprehensive Nuclear-Test-Ban Treaty",
        "Chemical Weapons Convention",
        "Biological Weapons Convention",
        "Ottawa Treaty",
        "Intermediate-Range Nuclear Forces Treaty",
        "New START",
        "Strategic Arms Limitation Talks",
        "Paris Agreement",
        "Kyoto Protocol",
        "United Nations Charter",
        "Vienna Convention on Diplomatic Relations",
        "Vienna Convention on Consular Relations",
        "Geneva Conventions",
        "Convention on the Rights of the Child",
    ],

    # ── Geopolitical Organizations ────────────────────────────────────────
    "organizations": [
        "United Nations",
        "International Telecommunication Union",
        "World Trade Organization",
        "International Monetary Fund",
        "World Bank",
        "INTERPOL",
        "International Court of Justice",
        "G7",
        "G20",
        "BRICS",
        "Non-Aligned Movement",
        "Commonwealth of Independent States",
    ],

    # ── Countries in Our KG ───────────────────────────────────────────────
    "countries": [
        "India",
        "Pakistan",
        "Afghanistan",
        "China",
        "Russia",
        "United Kingdom",
        "United Arab Emirates",
        "Sri Lanka",
    ],

    # ── Specific Topics in Our Treaties ──────────────────────────────────
    "specific_topics": [
        "Digital India",
        "Traditional Chinese medicine",
        "Ayurveda",
        "Customs union",
        "Diplomatic mission",
        "Diplomatic immunity",
        "Memorandum of understanding",
        "Bilateral treaty",
        "Extradition treaty",
        "Status of forces agreement",
        "Free trade agreement",
        "Knowledge graph",
        "Geopolitics",
        "Foreign policy of India",
        "Ministry of External Affairs (India)",
    ],
}

# ── HELPER FUNCTIONS ─────────────────────────────────────────────────────────

def clean_wiki_text(text: str) -> str:
    """Clean Wikipedia markup artifacts."""
    # Remove section markers
    text = re.sub(r'={2,}[^=]+=+', ' ', text)
    # Remove reference markers like [1], [2]
    text = re.sub(r'\[\d+\]', '', text)
    # Remove multiple spaces/newlines
    text = re.sub(r'\n+', ' ', text)
    text = re.sub(r'\s+', ' ', text)
    # Remove non-ASCII artifacts
    text = re.sub(r'[^\x20-\x7E]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def split_into_passages(text: str, chunk_size: int = CHUNK_SIZE,
                        overlap: int = CHUNK_OVERLAP) -> list:
    """Split text into overlapping word chunks."""
    words = text.split()
    passages = []
    step = chunk_size - overlap
    for i in range(0, len(words), step):
        chunk = words[i:i + chunk_size]
        if len(chunk) < MIN_CHUNK_WORDS:
            continue
        passages.append(' '.join(chunk))
    return passages


def fetch_article(title: str) -> dict | None:
    """Fetch a Wikipedia article and return its content."""
    try:
        page = wiki.page(title)
        if not page.exists():
            print(f"  [NOT FOUND] {title}")
            return None

        text = clean_wiki_text(page.text)
        if len(text) < 200:
            print(f"  [TOO SHORT] {title} ({len(text)} chars)")
            return None

        return {
            "title": page.title,
            "url": page.fullurl,
            "text": text,
            "summary": clean_wiki_text(page.summary)
        }
    except Exception as e:
        print(f"  [ERROR] {title}: {e}")
        return None


def article_to_passages(article: dict, category: str) -> list:
    """Convert article text into passage objects."""
    chunks = split_into_passages(article["text"])
    passages = []
    for i, chunk in enumerate(chunks):
        passages.append({
            "id": f"wiki_{article['title'].replace(' ', '_')}_{i:03d}",
            "file_id": f"WIKI_{category.upper()}",
            "title": article["title"],
            "source": "Wikipedia",
            "url": article["url"],
            "category": category,
            "countries": [],
            "year": "various",
            "type": "Wikipedia Article",
            "domain": "Geopolitical / Alliances / Treaties",
            "subtype": "wikipedia",
            "text": chunk
        })
    return passages


# ── MAIN SCRAPER ─────────────────────────────────────────────────────────────

def scrape_all():
    all_wiki_passages = []
    total_articles = sum(len(v) for v in ARTICLES.values())
    article_count = 0
    failed = []

    print("=" * 65)
    print("Wikipedia Scraper — Geopolitical Treaties Domain")
    print("=" * 65)
    print(f"  Total articles to fetch : {total_articles}")
    print(f"  Chunk size              : {CHUNK_SIZE} words")
    print(f"  Overlap                 : {CHUNK_OVERLAP} words")
    print(f"  Output                  : {OUTPUT_FILE}")
    print()

    for category, titles in ARTICLES.items():
        print(f"\n── Category: {category} ({len(titles)} articles) ──")

        for title in titles:
            article_count += 1
            print(f"  [{article_count:>3}/{total_articles}] Fetching: {title}...", end=" ")

            article = fetch_article(title)
            if article is None:
                failed.append(title)
                continue

            passages = article_to_passages(article, category)
            all_wiki_passages.extend(passages)
            print(f"→ {len(passages)} passages (article: {len(article['text'])} chars)")

            time.sleep(DELAY_BETWEEN)

    # Save Wikipedia passages
    os.makedirs(os.path.dirname(OUTPUT_FILE) if os.path.dirname(OUTPUT_FILE) else ".", exist_ok=True)
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        for p in all_wiki_passages:
            f.write(json.dumps(p) + "\n")

    print(f"\n{'=' * 65}")
    print(f"  Wikipedia passages saved : {len(all_wiki_passages)}")
    print(f"  Articles failed          : {len(failed)}")
    if failed:
        print(f"  Failed articles: {', '.join(failed[:10])}")
    print(f"  Output: {OUTPUT_FILE}")

    return all_wiki_passages


def combine_with_existing(wiki_passages: list):
    """Merge Wikipedia passages with existing augmented passages."""
    existing = []
    if os.path.exists(EXISTING_FILE):
        with open(EXISTING_FILE, encoding="utf-8") as f:
            for line in f:
                existing.append(json.loads(line))
        print(f"\n  Loaded {len(existing)} existing passages from {EXISTING_FILE}")
    else:
        print(f"\n  WARNING: {EXISTING_FILE} not found — saving Wikipedia-only")

    # Reassign IDs to avoid conflicts
    offset = len(existing)
    for i, p in enumerate(wiki_passages):
        p["id"] = f"passage_{offset + i:04d}"

    combined = existing + wiki_passages

    with open(COMBINED_FILE, "w", encoding="utf-8") as f:
        for p in combined:
            f.write(json.dumps(p) + "\n")

    print(f"  Combined passages saved  : {len(combined)}")
    print(f"    - Existing             : {len(existing)}")
    print(f"    - Wikipedia            : {len(wiki_passages)}")
    print(f"  Output: {COMBINED_FILE}")

    return combined


def print_sample(passages: list, n: int = 3):
    print(f"\n── Sample Wikipedia Passages ──")
    for p in passages[:n]:
        print(f"\n  Title   : {p['title']}")
        print(f"  Category: {p['category']}")
        print(f"  Text    : {p['text'][:200]}...")


if __name__ == "__main__":
    # Step 1: Scrape Wikipedia
    wiki_passages = scrape_all()

    # Step 2: Combine with existing passages
    combined = combine_with_existing(wiki_passages)

    # Step 3: Print stats
    print_sample(wiki_passages)

    print(f"\n{'=' * 65}")
    print(f"DONE! Total passages for KG-QA system: {len(combined)}")
    print(f"\nNext steps:")
    print(f"  1. Run triplet extraction on the new passages:")
    print(f"     python data/triplet_extractor.py")
    print(f"     (update AUGMENTED_FILE to 'data/passages_with_wiki.jsonl')")
    print(f"  2. Reload Neo4j:")
    print(f"     python kg/neo4j_loader.py")
    print(f"{'=' * 65}")