#!/usr/bin/env python3
"""
Batch PDF Downloader
Downloads PDFs from arXiv, CrossRef, and direct URLs — no API keys required.

Usage:
    python scripts/download_pdfs.py --input search-results.json --output references/ --max-concurrent 5

Input: JSON file with papers array (from academic_search.py output).
Output: PDF files in the output directory + download-state.json.
"""

import urllib.request
import urllib.error
import json
import sys
import os
import ssl
import hashlib
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed

USER_AGENT = "AcademicMatrix/2.1 (https://github.com/academic-matrix-web)"
REQUEST_TIMEOUT = 30
MAX_RETRIES = 2
MIN_PDF_SIZE = 10240  # 10KB
MAX_PDF_SIZE = 52428800  # 50MB

SSL_CTX = ssl.create_default_context()
SSL_CTX.check_hostname = False
SSL_CTX.verify_mode = ssl.CERT_NONE


def build_source_chain(paper):
    """Build ordered list of download sources for a paper."""
    sources = []

    # 1. arXiv (most reliable)
    if paper.get("arxiv_id"):
        sources.append({
            "name": "arxiv",
            "url": f"https://arxiv.org/pdf/{paper['arxiv_id']}.pdf"
        })

    # 2. Direct PDF URL
    if paper.get("pdf_url") and not any(s["url"] == paper["pdf_url"] for s in sources):
        sources.append({
            "name": "direct",
            "url": paper["pdf_url"]
        })

    # 3. CrossRef (resolve DOI to PDF)
    if paper.get("doi"):
        sources.append({
            "name": "crossref_doi",
            "url": f"https://doi.org/{paper['doi']}"
        })

    # 4. Unpaywall (open access)
    if paper.get("doi"):
        sources.append({
            "name": "unpaywall",
            "url": f"https://api.unpaywall.org/v2/{paper['doi']}?email=unpaywall@example.com"
        })

    return sources


def validate_pdf(data):
    """Check if the downloaded data is a valid PDF."""
    if len(data) < MIN_PDF_SIZE:
        return False, "too small"
    if len(data) > MAX_PDF_SIZE:
        return False, "too large"
    if not data[:5].startswith(b'%PDF'):
        return False, "not PDF"
    return True, "ok"


def download_one(paper, output_dir):
    """Download a single paper PDF."""
    paper_id = paper.get("id", "unknown")
    output_path = os.path.join(output_dir, f"{paper_id}.pdf")

    # Skip if already downloaded
    if os.path.exists(output_path):
        return {"id": paper_id, "status": "exists", "path": output_path, "source": "cache"}

    sources = build_source_chain(paper)

    for source in sources:
        for retry in range(MAX_RETRIES + 1):
            try:
                req = urllib.request.Request(source["url"], headers={
                    "User-Agent": USER_AGENT,
                    "Accept": "application/pdf,*/*"
                })

                resp = urllib.request.urlopen(req, timeout=REQUEST_TIMEOUT, context=SSL_CTX)
                data = resp.read()

                # Handle Unpaywall JSON response
                if source["name"] == "unpaywall":
                    try:
                        unpaywall = json.loads(data)
                        pdf_url = unpaywall.get("best_oa_location", {}).get("url_for_pdf")
                        if pdf_url:
                            req2 = urllib.request.Request(pdf_url, headers={"User-Agent": USER_AGENT})
                            resp2 = urllib.request.urlopen(req2, timeout=REQUEST_TIMEOUT, context=SSL_CTX)
                            data = resp2.read()
                        else:
                            continue
                    except (json.JSONDecodeError, KeyError):
                        continue

                valid, reason = validate_pdf(data)
                if valid:
                    with open(output_path, "wb") as f:
                        f.write(data)
                    return {
                        "id": paper_id,
                        "status": "success",
                        "path": output_path,
                        "source": source["name"],
                        "size": len(data)
                    }
                else:
                    if retry == MAX_RETRIES:
                        continue  # try next source

            except (urllib.error.URLError, urllib.error.HTTPError, Exception) as e:
                if retry == MAX_RETRIES:
                    continue  # try next source

    return {"id": paper_id, "status": "failed", "error": "All sources failed"}


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Batch PDF Downloader")
    parser.add_argument("--input", "-i", required=True, help="Input JSON file (from academic_search.py)")
    parser.add_argument("--output", "-o", default="references", help="Output directory")
    parser.add_argument("--max-concurrent", type=int, default=5, help="Max concurrent downloads")
    parser.add_argument("--verbose", "-v", action="store_true")

    args = parser.parse_args()

    # Load papers
    with open(args.input, "r", encoding="utf-8") as f:
        data = json.load(f)
    papers = data.get("papers", [])

    # Create output directory
    os.makedirs(args.output, exist_ok=True)

    # Download with concurrency
    results = {"success": [], "failed": [], "exists": []}
    state = {
        "started_at": datetime.now().isoformat(),
        "total": len(papers),
        "completed": 0,
        "failed": 0,
        "papers": {}
    }

    with ThreadPoolExecutor(max_workers=args.max_concurrent) as executor:
        futures = {
            executor.submit(download_one, paper, args.output): paper
            for paper in papers
        }
        for future in as_completed(futures):
            result = future.result()
            status = result["status"]
            results[status].append(result)
            state["papers"][result["id"]] = result

            if status == "success":
                state["completed"] += 1
            elif status == "failed":
                state["failed"] += 1
            else:
                state["completed"] += 1

            if args.verbose:
                print(f"[{status.upper()}] {result['id']}: {result.get('source', result.get('error', ''))}", file=sys.stderr)

    # Save state
    state["completed_at"] = datetime.now().isoformat()
    state_path = os.path.join(os.path.dirname(args.output), "download-state.json")
    with open(state_path, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)

    # Summary
    print(json.dumps({
        "total": len(papers),
        "success": len(results["success"]),
        "failed": len(results["failed"]),
        "exists": len(results["exists"]),
        "state_file": state_path
    }, indent=2))


if __name__ == "__main__":
    main()
