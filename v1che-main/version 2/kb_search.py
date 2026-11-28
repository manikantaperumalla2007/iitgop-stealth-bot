"""
kb_search.py — Knowledge Base search module for the stealth AI bot.

Searches .txt, .md, and .pdf files in the knowledge_base/ folder for
content relevant to a given query string. Returns the best matching
text chunks to inject into the AI prompt as reference material.
"""

import os
import re

# Resolve KB folder relative to this file (works both as script and frozen exe)
if getattr(__import__('sys'), 'frozen', False):
    _BASE = os.path.dirname(__import__('sys').executable)
else:
    _BASE = os.path.dirname(os.path.abspath(__file__))

KB_DIR = os.path.join(_BASE, "knowledge_base")

CHUNK_SIZE = 400       # characters per chunk
TOP_K      = 5         # max chunks to return
MIN_SCORE  = 1         # minimum keyword hits to include a chunk


def _load_txt(path):
    try:
        with open(path, encoding="utf-8", errors="ignore") as f:
            return f.read()
    except Exception:
        return ""


def _load_pdf(path):
    try:
        import pdfplumber
        text = []
        with pdfplumber.open(path) as pdf:
            for page in pdf.pages:
                t = page.extract_text()
                if t:
                    text.append(t)
        return "\n".join(text)
    except ImportError:
        pass
    try:
        # Fallback: PyPDF2
        import PyPDF2
        text = []
        with open(path, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                t = page.extract_text()
                if t:
                    text.append(t)
        return "\n".join(text)
    except Exception:
        return ""


def _read_file(path):
    ext = os.path.splitext(path)[1].lower()
    if ext in (".txt", ".md"):
        return _load_txt(path)
    elif ext == ".pdf":
        return _load_pdf(path)
    return ""


def _extract_keywords(query):
    """Pull meaningful words (3+ chars) from the query, skip stop words."""
    stop = {
        "the","and","for","with","that","this","are","was","were","has","have",
        "not","from","its","what","which","when","where","how","why","can","will",
        "output","result","value","answer","option","question","following","choose",
        "correct","given","below","above","code","program","return","returns","find"
    }
    words = re.findall(r'[a-zA-Z0-9_]+', query.lower())
    return [w for w in words if len(w) >= 3 and w not in stop]


def _score_chunk(chunk_lower, keywords):
    """Count how many keywords appear in this chunk."""
    return sum(1 for kw in keywords if kw in chunk_lower)


def search(query, top_k=TOP_K):
    """
    Search the knowledge base for chunks relevant to `query`.

    Returns a string of the most relevant passages (ready to inject into
    an AI prompt), or an empty string if nothing useful is found.
    """
    if not os.path.isdir(KB_DIR):
        return ""

    keywords = _extract_keywords(query)
    if not keywords:
        return ""

    scored = []

    for fname in os.listdir(KB_DIR):
        fpath = os.path.join(KB_DIR, fname)
        if not os.path.isfile(fpath):
            continue
        ext = os.path.splitext(fname)[1].lower()
        if ext not in (".txt", ".md", ".pdf"):
            continue

        text = _read_file(fpath)
        if not text:
            continue

        # Split into overlapping chunks
        for i in range(0, len(text), CHUNK_SIZE // 2):
            chunk = text[i:i + CHUNK_SIZE]
            score = _score_chunk(chunk.lower(), keywords)
            if score >= MIN_SCORE:
                scored.append((score, fname, chunk.strip()))

    if not scored:
        return ""

    # Sort by score descending, deduplicate by content
    scored.sort(key=lambda x: x[0], reverse=True)
    seen, results = set(), []
    for score, fname, chunk in scored:
        key = chunk[:80]
        if key not in seen:
            seen.add(key)
            results.append(f"[{fname}]\n{chunk}")
            if len(results) >= top_k:
                break

    return "\n\n---\n\n".join(results)


if __name__ == "__main__":
    # Quick test
    q = input("Test query: ")
    out = search(q)
    print("\n--- KB Results ---")
    print(out or "(no results)")
