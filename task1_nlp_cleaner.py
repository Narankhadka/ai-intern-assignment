"""Task 1: clean noisy helpdesk tickets and run basic NLP preprocessing."""
import json
import re
from collections import Counter
from pathlib import Path

INPUT_PATH = Path("data/support_tickets.json")
OUTPUT_PATH = Path("data/cleaned_tickets.json")

STOP_WORDS = {
    "the", "is", "on", "and", "do", "i", "my", "to", "from", "or", "can",
    "how", "what", "after", "a", "an", "of", "in", "for", "at", "by", "are",
    "be", "with", "get", "me", "our", "your", "it", "this", "that", "as",
}

HTML_TAG_RE = re.compile(r"<[^>]+>")
NON_ALNUM_RE = re.compile(r"[^a-z0-9\s]")


def clean_tickets(tickets):
    """Deduplicate by ticket_id, drop empty queries, strip HTML/whitespace."""
    seen_ids = set()
    cleaned = []
    for ticket in tickets:
        tid = ticket.get("ticket_id")
        if tid in seen_ids:                      # keep first occurrence only
            continue
        query = ticket.get("query")
        if query is None or not query.strip():   # None, "" or whitespace only
            continue
        seen_ids.add(tid)
        text = HTML_TAG_RE.sub(" ", query)       # remove tags like <br>
        text = " ".join(text.split())            # collapse spaces + strip
        if not text:                             # query was only HTML tags
            continue
        cleaned.append({**ticket, "query": text})
    return cleaned


def simple_stem(word):
    """Very basic suffix-stripping stemmer (bonus). Not as good as Porter."""
    for suffix in ("ing", "ed", "es", "s"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            return word[: -len(suffix)]
    return word


def preprocess_text(text, stem=False):
    """Lowercase, remove punctuation, tokenize, remove stop words."""
    text = text.lower()
    text = NON_ALNUM_RE.sub(" ", text)           # keep only letters/digits
    tokens = text.split()
    tokens = [t for t in tokens if t not in STOP_WORDS]
    if stem:
        tokens = [simple_stem(t) for t in tokens]
    return tokens


def analyze_tickets(cleaned_tickets):
    """Print category counts + top 5 keywords; save records to JSON."""
    category_counts = Counter(t["category"] for t in cleaned_tickets)
    keyword_counts = Counter()
    records = []
    for ticket in cleaned_tickets:
        tokens = preprocess_text(ticket["query"])
        keyword_counts.update(tokens)
        records.append({
            **ticket,
            "tokens": tokens,
            "stems": preprocess_text(ticket["query"], stem=True),
        })

    print("Tickets per category:", dict(category_counts))
    print("Top 5 keywords:")
    for word, count in keyword_counts.most_common(5):
        print(f"  {word}: {count}")

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2, ensure_ascii=False)
    print(f"Saved {len(records)} records to {OUTPUT_PATH}")
    return dict(category_counts), keyword_counts.most_common(5)


def main():
    with open(INPUT_PATH, encoding="utf-8") as f:
        tickets = json.load(f)
    cleaned = clean_tickets(tickets)
    print(f"Valid tickets: {len(cleaned)} of {len(tickets)} raw")
    analyze_tickets(cleaned)


if __name__ == "__main__":
    main()
