#!/usr/bin/env python3
"""
Academic Literature Search Engine
Searches CrossRef and arXiv directly — no API keys or MCP required.

Usage:
    python scripts/academic_search.py --query "voice forgery detection" --max 30
    python scripts/academic_search.py --query "WavLM anti-spoofing" --max 20 --years 2020-2026
    python scripts/academic_search.py --bib input.bib --max 50  # import from BibTeX

Output: JSON to stdout with standardized paper records.
"""

import urllib.request
import urllib.parse
import json
import sys
import re
import argparse
import ssl
import io
from datetime import datetime
from xml.etree import ElementTree as ET
from concurrent.futures import ThreadPoolExecutor, as_completed

# Fix Windows console encoding for Unicode output
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------

CROSSREF_BASE = "https://api.crossref.org"
ARXIV_BASE = "http://export.arxiv.org/api"
USER_AGENT = "AcademicMatrix/2.1 (https://github.com/academic-matrix-web)"
REQUEST_TIMEOUT = 15  # seconds

# SSL context for environments with certificate issues
SSL_CTX = ssl.create_default_context()
SSL_CTX.check_hostname = False
SSL_CTX.verify_mode = ssl.CERT_NONE


# ---------------------------------------------------------------------------
# CrossRef
# ---------------------------------------------------------------------------

def search_crossref(query, max_results=30, year_from=None, year_to=None):
    """Search CrossRef for journal articles and conference papers."""
    params = {
        "query": query,
        "rows": min(max_results, 1000),
        "sort": "relevance",
        "order": "desc",
        "select": "DOI,title,author,published-print,published-online,container-title,abstract,type,is-referenced-by-count,subject,link",
    }
    if year_from or year_to:
        yf = year_from or "1900"
        yt = year_to or str(datetime.now().year)
        params["filter"] = f"from-pub-date:{yf},until-pub-date:{yt}"

    url = f"{CROSSREF_BASE}/works?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})

    try:
        resp = urllib.request.urlopen(req, timeout=REQUEST_TIMEOUT, context=SSL_CTX)
        data = json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        print(f"[CrossRef] Error: {e}", file=sys.stderr)
        return []

    papers = []
    for item in data.get("message", {}).get("items", []):
        title_list = item.get("title", [])
        title = title_list[0] if title_list else ""

        # Authors
        authors = []
        for a in item.get("author", []):
            name = f"{a.get('given', '')} {a.get('family', '')}".strip()
            if name:
                authors.append(name)

        # Year
        pub_date = item.get("published-print") or item.get("published-online") or {}
        year = None
        if pub_date.get("date-parts"):
            year = pub_date["date-parts"][0][0]

        # PDF URL
        pdf_url = None
        for link in item.get("link", []):
            if "pdf" in link.get("content-type", ""):
                pdf_url = link.get("URL")
                break

        papers.append({
            "id": "",  # assigned later
            "title": clean_text(title),
            "authors": authors,
            "year": year,
            "venue": item.get("container-title", [""])[0] if item.get("container-title") else "",
            "abstract": clean_text(item.get("abstract", "")),
            "doi": item.get("DOI"),
            "arxiv_id": None,
            "pdf_url": pdf_url,
            "citations": item.get("is-referenced-by-count", 0),
            "source": "crossref",
            "subjects": item.get("subject", []),
        })

    return papers


# ---------------------------------------------------------------------------
# arXiv
# ---------------------------------------------------------------------------

ARXIV_NS = {"atom": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}


def search_arxiv(query, max_results=30, year_from=None, year_to=None):
    """Search arXiv for preprints."""
    # arXiv search syntax
    search_query = f"all:{query}"
    params = {
        "search_query": search_query,
        "start": 0,
        "max_results": min(max_results, 200),
        "sortBy": "relevance",
        "sortOrder": "descending",
    }
    url = f"{ARXIV_BASE}/query?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})

    try:
        resp = urllib.request.urlopen(req, timeout=REQUEST_TIMEOUT, context=SSL_CTX)
        xml_text = resp.read().decode("utf-8")
    except Exception as e:
        print(f"[arXiv] Error: {e}", file=sys.stderr)
        return []

    root = ET.fromstring(xml_text)
    papers = []

    for entry in root.findall("atom:entry", ARXIV_NS):
        title = entry.findtext("atom:title", "", ARXIV_NS).strip().replace("\n", " ")
        abstract = entry.findtext("atom:summary", "", ARXIV_NS).strip().replace("\n", " ")

        # Authors
        authors = []
        for author in entry.findall("atom:author", ARXIV_NS):
            name = author.findtext("atom:name", "", ARXIV_NS).strip()
            if name:
                authors.append(name)

        # Year
        published = entry.findtext("atom:published", "", ARXIV_NS)
        year = int(published[:4]) if published else None

        # Filter by year
        if year_from and year and year < year_from:
            continue
        if year_to and year and year > year_to:
            continue

        # arXiv ID
        id_url = entry.findtext("atom:id", "", ARXIV_NS)
        arxiv_id = id_url.split("/abs/")[-1] if "/abs/" in id_url else None

        # PDF
        pdf_url = None
        for link in entry.findall("atom:link", ARXIV_NS):
            if link.get("title") == "pdf":
                pdf_url = link.get("href")
                break

        # DOI
        doi = entry.findtext("arxiv:doi", None, ARXIV_NS)

        # Categories
        categories = []
        for cat in entry.findall("atom:category", ARXIV_NS):
            term = cat.get("term", "")
            if term:
                categories.append(term)

        papers.append({
            "id": "",  # assigned later
            "title": clean_text(title),
            "authors": authors,
            "year": year,
            "venue": "arXiv",
            "abstract": clean_text(abstract),
            "doi": doi,
            "arxiv_id": arxiv_id,
            "pdf_url": pdf_url,
            "citations": 0,  # arXiv doesn't provide citation counts
            "source": "arxiv",
            "subjects": categories,
        })

    return papers


# ---------------------------------------------------------------------------
# Deduplication
# ---------------------------------------------------------------------------

def normalize_doi(doi):
    """Normalize DOI for comparison."""
    if not doi:
        return None
    return doi.lower().strip().replace("https://doi.org/", "").replace("http://dx.doi.org/", "")


def title_words(title):
    """Extract significant words from title for Jaccard comparison."""
    words = re.findall(r"[a-zA-Z0-9]+", title.lower())
    # Remove common stop words
    stops = {"a", "an", "the", "of", "in", "on", "for", "to", "and", "or", "is", "are", "was", "were", "with", "by", "from"}
    return set(w for w in words if w not in stops and len(w) > 2)


def jaccard(a, b):
    """Jaccard similarity between two word sets."""
    if not a or not b:
        return 0
    return len(a & b) / len(a | b)


def deduplicate(papers):
    """Remove duplicates by DOI (exact) and title+author (Jaccard)."""
    seen_dois = {}
    seen_title_authors = []
    unique = []

    for paper in papers:
        doi = normalize_doi(paper.get("doi"))
        if doi and doi in seen_dois:
            # Keep the one with more info
            existing = seen_dois[doi]
            if len(paper.get("abstract", "")) > len(existing.get("abstract", "")):
                unique.remove(existing)
                unique.append(paper)
                seen_dois[doi] = paper
            continue

        # Title + first author check
        t_words = title_words(paper.get("title", ""))
        authors = paper.get("authors", [])
        first_author = (authors[0] if authors else "").lower()

        is_dup = False
        for (seen_words, seen_author) in seen_title_authors:
            if first_author == seen_author and jaccard(t_words, seen_words) >= 0.80:
                is_dup = True
                break

        if not is_dup:
            unique.append(paper)
            if doi:
                seen_dois[doi] = paper
            seen_title_authors.append((t_words, first_author))

    return unique


# ---------------------------------------------------------------------------
# Ranking
# ---------------------------------------------------------------------------

def rank_papers(papers, query_keywords=None):
    """Rank papers by relevance, recency, and citations."""
    current_year = datetime.now().year

    for paper in papers:
        # Relevance score (keyword match in title + abstract)
        text = f"{paper.get('title', '')} {paper.get('abstract', '')}".lower()
        if query_keywords:
            matches = sum(1 for kw in query_keywords if kw.lower() in text)
            relevance = matches / len(query_keywords)
        else:
            relevance = 0.5

        # Recency score
        year = paper.get("year") or 2000
        recency = max(0, 1 - (current_year - year) / 10)

        # Citation score (log scale)
        citations = paper.get("citations", 0)
        citation_score = min(1, (citations + 1) / 100)

        paper["_score"] = 0.5 * relevance + 0.3 * recency + 0.2 * citation_score

    papers.sort(key=lambda p: p.get("_score", 0), reverse=True)
    return papers


# ---------------------------------------------------------------------------
# BibTeX Import
# ---------------------------------------------------------------------------

def parse_bibtex(filepath):
    """Parse a .bib file and return paper records."""
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    papers = []
    entries = re.split(r"\n@", content)

    for entry in entries:
        if not entry.strip():
            continue

        # Extract entry type and key
        match = re.match(r"(\w+)\{(\w+),", entry)
        if not match:
            continue

        fields = {}
        for field_match in re.finditer(r"(\w+)\s*=\s*\{([^}]*)\}", entry):
            key = field_match.group(1).lower()
            value = field_match.group(2).strip()
            fields[key] = value

        if not fields.get("title"):
            continue

        # Parse authors
        authors = []
        if fields.get("author"):
            for author_str in fields["author"].split(" and "):
                author_str = author_str.strip()
                if "," in author_str:
                    parts = author_str.split(",", 1)
                    authors.append(f"{parts[1].strip()} {parts[0].strip()}")
                else:
                    authors.append(author_str)

        year = None
        if fields.get("year"):
            try:
                year = int(fields["year"][:4])
            except ValueError:
                pass

        papers.append({
            "id": "",
            "title": fields.get("title", ""),
            "authors": authors,
            "year": year,
            "venue": fields.get("journal") or fields.get("booktitle") or "",
            "abstract": fields.get("abstract", ""),
            "doi": fields.get("doi"),
            "arxiv_id": None,
            "pdf_url": fields.get("url"),
            "citations": 0,
            "source": "bibtex",
            "subjects": [],
        })

    return papers


# ---------------------------------------------------------------------------
# Utilities
# ---------------------------------------------------------------------------

def clean_text(text):
    """Clean up text from API responses."""
    if not text:
        return ""
    # Remove HTML tags
    text = re.sub(r"<[^>]+>", "", text)
    # Normalize whitespace
    text = re.sub(r"\s+", " ", text).strip()
    return text


def assign_ids(papers):
    """Assign sequential IDs to papers."""
    for i, paper in enumerate(papers):
        paper["id"] = f"P{i+1:03d}"
    return papers


def strip_internal(papers):
    """Remove internal scoring fields before output."""
    for paper in papers:
        paper.pop("_score", None)
    return papers


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Academic Literature Search")
    parser.add_argument("--query", "-q", type=str, help="Search query")
    parser.add_argument("--max", "-m", type=int, default=30, help="Max results per source")
    parser.add_argument("--years", type=str, help="Year range, e.g. 2020-2026")
    parser.add_argument("--bib", type=str, help="Import from BibTeX file")
    parser.add_argument("--output", "-o", type=str, help="Output JSON file (default: stdout)")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output to stderr")

    args = parser.parse_args()

    if not args.query and not args.bib:
        parser.error("Either --query or --bib is required")

    # Parse year range
    year_from = year_to = None
    if args.years:
        parts = args.years.split("-")
        year_from = int(parts[0]) if len(parts) > 0 else None
        year_to = int(parts[1]) if len(parts) > 1 else year_from

    # Parse query keywords for ranking
    query_keywords = args.query.split() if args.query else []

    all_papers = []

    # Search from BibTeX
    if args.bib:
        if args.verbose:
            print(f"[BibTeX] Importing from {args.bib}...", file=sys.stderr)
        bib_papers = parse_bibtex(args.bib)
        all_papers.extend(bib_papers)
        if args.verbose:
            print(f"[BibTeX] Imported {len(bib_papers)} papers", file=sys.stderr)

    # Search online
    if args.query:
        with ThreadPoolExecutor(max_workers=2) as executor:
            futures = {
                executor.submit(search_crossref, args.query, args.max, year_from, year_to): "CrossRef",
                executor.submit(search_arxiv, args.query, args.max, year_from, year_to): "arXiv",
            }
            for future in as_completed(futures):
                source = futures[future]
                try:
                    results = future.result()
                    all_papers.extend(results)
                    if args.verbose:
                        print(f"[{source}] Found {len(results)} papers", file=sys.stderr)
                except Exception as e:
                    if args.verbose:
                        print(f"[{source}] Error: {e}", file=sys.stderr)

    # Deduplicate
    if args.verbose:
        print(f"[Dedup] Before: {len(all_papers)} papers", file=sys.stderr)
    all_papers = deduplicate(all_papers)
    if args.verbose:
        print(f"[Dedup] After: {len(all_papers)} papers", file=sys.stderr)

    # Rank
    all_papers = rank_papers(all_papers, query_keywords)

    # Limit to max
    if args.max:
        all_papers = all_papers[:args.max]

    # Assign IDs
    all_papers = assign_ids(all_papers)

    # Clean up
    all_papers = strip_internal(all_papers)

    # Output
    output = {
        "meta": {
            "query": args.query,
            "total": len(all_papers),
            "sources": list(set(p["source"] for p in all_papers)),
            "searched_at": datetime.now().isoformat(),
            "year_range": args.years,
        },
        "papers": all_papers,
    }

    json_str = json.dumps(output, ensure_ascii=False, indent=2)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(json_str)
        if args.verbose:
            print(f"[Output] Written to {args.output}", file=sys.stderr)
    else:
        print(json_str)


if __name__ == "__main__":
    main()
