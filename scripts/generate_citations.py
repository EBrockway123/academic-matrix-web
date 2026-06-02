#!/usr/bin/env python3
"""
Citation Generator
Generates BibTeX and RIS files from paper records — no API keys required.

Usage:
    python scripts/generate_citations.py --input search-results.json --output references/

Output: library.bib and library.ris in the output directory.
"""

import json
import sys
import os
import re
import argparse
from datetime import datetime


def clean_bibtex(text):
    """Escape special BibTeX characters."""
    if not text:
        return ""
    for ch in ["{", "}", "#", "%", "&", "_", "^", "~"]:
        text = text.replace(ch, f"\\{ch}")
    return text


def format_authors_bibtex(authors):
    """Format author list for BibTeX: 'Last, First and Last, First'."""
    if not authors:
        return "Unknown"
    formatted = []
    for author in authors:
        parts = author.strip().split()
        if len(parts) >= 2:
            formatted.append(f"{parts[-1]}, {' '.join(parts[:-1])}")
        else:
            formatted.append(author)
    return " and ".join(formatted)


def generate_bibtex(paper):
    """Generate a BibTeX entry for a paper."""
    entry_type = "article"
    venue = paper.get("venue", "")
    if "conference" in venue.lower() or "proceedings" in venue.lower() or venue in ["arXiv"]:
        entry_type = "misc" if venue == "arXiv" else "inproceedings"

    key = paper.get("id", "unknown")
    fields = []

    fields.append(f"  author    = {{{format_authors_bibtex(paper.get('authors', []))}}}")
    fields.append(f"  title     = {{{clean_bibtex(paper.get('title', ''))}}}")
    fields.append(f"  year      = {{{paper.get('year', '')}}}")

    if venue:
        if entry_type == "inproceedings":
            fields.append(f"  booktitle = {{{clean_bibtex(venue)}}}")
        else:
            fields.append(f"  journal   = {{{clean_bibtex(venue)}}}")

    if paper.get("doi"):
        fields.append(f"  doi       = {{{paper['doi']}}}")

    if paper.get("arxiv_id"):
        fields.append(f"  howpublished = {{arXiv preprint arXiv:{paper['arxiv_id']}}}")
        fields.append(f"  eprint    = {{{paper['arxiv_id']}}}")

    if paper.get("pdf_url"):
        fields.append(f"  url       = {{{paper['pdf_url']}}}")

    return f"@{entry_type}{{{key},\n" + ",\n".join(fields) + "\n}"


def format_authors_ris(authors):
    """Format author list for RIS: one AU line per author."""
    lines = []
    for author in (authors or []):
        parts = author.strip().split()
        if len(parts) >= 2:
            lines.append(f"AU  - {parts[-1]}, {' '.join(parts[:-1])}")
        else:
            lines.append(f"AU  - {author}")
    return lines


def generate_ris(paper):
    """Generate a RIS entry for a paper."""
    venue = paper.get("venue", "")
    ris_type = "JOUR"
    if "conference" in venue.lower() or "proceedings" in venue.lower():
        ris_type = "CPAPER"
    elif venue == "arXiv":
        ris_type = "UNPB"

    lines = [f"TY  - {ris_type}"]
    lines.extend(format_authors_ris(paper.get("authors", [])))
    lines.append(f"TI  - {paper.get('title', '')}")

    if venue:
        lines.append(f"JO  - {venue}")

    lines.append(f"PY  - {paper.get('year', '')}")

    if paper.get("doi"):
        lines.append(f"DO  - {paper['doi']}")

    if paper.get("abstract"):
        abstract = paper["abstract"][:500]  # truncate long abstracts
        lines.append(f"AB  - {abstract}")

    if paper.get("pdf_url"):
        lines.append(f"UR  - {paper['pdf_url']}")

    lines.append("ER  - ")
    lines.append("")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Citation Generator")
    parser.add_argument("--input", "-i", required=True, help="Input JSON file")
    parser.add_argument("--output", "-o", default="references", help="Output directory")
    parser.add_argument("--format", choices=["bibtex", "ris", "both"], default="both")

    args = parser.parse_args()

    with open(args.input, "r", encoding="utf-8") as f:
        data = json.load(f)

    papers = data.get("papers", [])
    os.makedirs(args.output, exist_ok=True)

    # Filter papers with identifiers
    citable = [p for p in papers if p.get("doi") or p.get("arxiv_id")]

    if args.format in ("bibtex", "both"):
        bib_entries = [generate_bibtex(p) for p in citable]
        bib_path = os.path.join(args.output, "library.bib")
        with open(bib_path, "w", encoding="utf-8") as f:
            f.write("\n\n".join(bib_entries) + "\n")
        print(f"BibTeX: {len(bib_entries)} entries → {bib_path}")

    if args.format in ("ris", "both"):
        ris_entries = [generate_ris(p) for p in citable]
        ris_path = os.path.join(args.output, "library.ris")
        with open(ris_path, "w", encoding="utf-8") as f:
            f.write("\n".join(ris_entries))
        print(f"RIS: {len(ris_entries)} entries → {ris_path}")


if __name__ == "__main__":
    main()
