"""
PubMed (NCBI Entrez E-Utilities) & Semantic Scholar API Client.

Fetches peer-reviewed clinical studies for optical lens technologies directly from
NCBI PubMed and Semantic Scholar, parses XML metadata/abstracts, and caches raw
verified outputs in /data/raw/ without fabricating any unverified statistics.
"""

from __future__ import annotations

import json
import re
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

import requests

ESEARCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
EFETCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
SEMANTIC_SCHOLAR_URL = "https://api.semanticscholar.org/graph/v1/paper/search"

HEADERS = {
    "User-Agent": "OpticalLensResearchAgent/1.0 (mailto:research@optic-advisor.local)"
}

# Targeted PubMed queries mapped to specific optical technologies
TECHNOLOGY_QUERIES: list[dict[str, Any]] = [
    {
        "tech_key": "DIMS_MIYOSMART",
        "brand": "HOYA",
        "query": '"Defocus Incorporated Multiple Segments"[Title/Abstract] AND Lam[Author] AND clinical trial',
        "known_pmids": ["31142465"],
    },
    {
        "tech_key": "HALT_STELLEST",
        "brand": "Essilor",
        "query": '"aspherical lenslets"[Title/Abstract] AND Bao[Author] AND myopia',
        "known_pmids": ["35357402"],
    },
    {
        "tech_key": "CARE_MYOCARE",
        "brand": "ZEISS",
        "query": '("Cylindrical Annular Refractive Elements"[Title/Abstract] OR "MyoCare"[Title/Abstract]) AND myopia',
        "known_pmids": [],
    },
    {
        "tech_key": "DOT_MYOPSEE",
        "brand": "Nikon",
        "query": '("Diffusion Optics Technology"[Title/Abstract] OR "CYPRESS"[Title/Abstract]) AND Rappon[Author]',
        "known_pmids": [],
    },
    {
        "tech_key": "HAPD_MYCON",
        "brand": "Rodenstock",
        "query": 'Tarutta[Author] AND ("Perifocal"[Title/Abstract] OR "peripheral defocus"[Title/Abstract]) AND myopia',
        "known_pmids": [],
    },
    {
        "tech_key": "OCCUPATIONAL_OFFICE",
        "brand": "ALL_OFFICE",
        "query": '"occupational progressive"[Title/Abstract] OR ("computer glasses"[Title/Abstract] AND presbyopia AND clinical)',
        "known_pmids": [],
    },
    {
        "tech_key": "FREEFORM_PAL",
        "brand": "ALL_PROGRESSIVE",
        "query": '"progressive addition lenses"[Title] AND ("free-form"[Title/Abstract] OR "customized"[Title/Abstract]) AND trial',
        "known_pmids": [],
    },
    {
        "tech_key": "DRIVING_GLARE_AR",
        "brand": "ALL_DRIVING",
        "query": '("night driving"[Title/Abstract] AND "spectacle lenses"[Title/Abstract] AND glare)',
        "known_pmids": [],
    },
]


def search_pubmed_ids(query: str, retmax: int = 5) -> list[str]:
    """Search PubMed via Entrez esearch and return matching PMIDs."""
    try:
        resp = requests.get(
            ESEARCH_URL,
            params={
                "db": "pubmed",
                "term": query,
                "retmode": "json",
                "retmax": retmax,
                "sort": "relevance",
            },
            headers=HEADERS,
            timeout=15,
        )
        resp.raise_for_status()
        data = resp.json()
        return data.get("esearchresult", {}).get("idlist", [])
    except Exception as exc:
        print(f"[PubMed] esearch warning for '{query[:45]}...': {exc}")
        return []


def fetch_pubmed_details(pmids: list[str]) -> list[dict[str, Any]]:
    """Fetch structured article metadata and abstract text from PubMed efetch XML."""
    if not pmids:
        return []
    unique_ids = list(dict.fromkeys(pmids))
    try:
        resp = requests.get(
            EFETCH_URL,
            params={
                "db": "pubmed",
                "id": ",".join(unique_ids),
                "retmode": "xml",
            },
            headers=HEADERS,
            timeout=20,
        )
        resp.raise_for_status()
        root = ET.fromstring(resp.text)
    except Exception as exc:
        print(f"[PubMed] efetch warning for PMIDs {unique_ids}: {exc}")
        return []

    articles: list[dict[str, Any]] = []
    for article_el in root.findall(".//PubmedArticle"):
        pmid = article_el.findtext(".//MedlineCitation/PMID", default="").strip()
        title = "".join(
            article_el.find(".//ArticleTitle").itertext()
            if article_el.find(".//ArticleTitle") is not None
            else []
        ).strip()

        year_str = (
            article_el.findtext(".//Article/Journal/JournalIssue/PubDate/Year")
            or article_el.findtext(".//Article/ArticleDate/Year")
            or ""
        )
        if not year_str:
            medline_date = article_el.findtext(
                ".//Article/Journal/JournalIssue/PubDate/MedlineDate", default=""
            )
            m = re.search(r"(19|20)\d{2}", medline_date)
            year_str = m.group(0) if m else "0"

        journal = article_el.findtext(".//Article/Journal/Title", default="").strip()

        authors: list[str] = []
        for auth in article_el.findall(".//AuthorList/Author")[:4]:
            last = auth.findtext("LastName", default="").strip()
            init = auth.findtext("Initials", default="").strip()
            if last:
                authors.append(f"{last} {init}".strip())
        author_str = ", ".join(authors)
        if len(article_el.findall(".//AuthorList/Author")) > 4:
            author_str += " et al."

        abstract_parts: list[str] = []
        for abs_el in article_el.findall(".//Abstract/AbstractText"):
            label = abs_el.attrib.get("Label", "")
            txt = "".join(abs_el.itertext()).strip()
            if txt:
                abstract_parts.append(f"{label}: {txt}" if label else txt)
        abstract_text = " ".join(abstract_parts)

        articles.append(
            {
                "pmid": pmid,
                "title": title,
                "authors": author_str or "PubMed Indexed Authors",
                "journal": journal,
                "year": int(year_str) if year_str.isdigit() else 0,
                "abstract": abstract_text,
                "source_url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/" if pmid else "",
            }
        )
    return articles


def search_semantic_scholar(query: str, limit: int = 3) -> list[dict[str, Any]]:
    """Optional supplementary query against Semantic Scholar Graph API."""
    try:
        resp = requests.get(
            SEMANTIC_SCHOLAR_URL,
            params={
                "query": query,
                "limit": limit,
                "fields": "title,year,authors,url,externalIds,abstract",
            },
            headers=HEADERS,
            timeout=12,
        )
        if resp.status_code != 200:
            return []
        items = resp.json().get("data", [])
        results = []
        for item in items:
            authors = [a.get("name", "") for a in item.get("authors", [])[:3]]
            author_str = ", ".join([a for a in authors if a])
            if len(item.get("authors", [])) > 3:
                author_str += " et al."
            results.append(
                {
                    "paper_id": item.get("paperId", ""),
                    "title": item.get("title", ""),
                    "year": item.get("year") or 0,
                    "authors": author_str,
                    "abstract": item.get("abstract") or "",
                    "source_url": item.get("url") or "",
                }
            )
        return results
    except Exception:
        return []


def collect_all_clinical_literature(output_path: Path) -> dict[str, list[dict[str, Any]]]:
    """Run live PubMed queries across all target optical technologies and save raw JSON."""
    collected: dict[str, list[dict[str, Any]]] = {}

    for entry in TECHNOLOGY_QUERIES:
        tech_key = entry["tech_key"]
        found_ids = search_pubmed_ids(entry["query"], retmax=4)
        time.sleep(0.35)  # Respect NCBI 3 req/sec limit without API key
        merged_ids = list(dict.fromkeys(entry["known_pmids"] + found_ids))
        details = fetch_pubmed_details(merged_ids[:5])
        time.sleep(0.35)
        collected[tech_key] = details
        print(f"[PubMed] {tech_key}: fetched {len(details)} verified articles.")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(collected, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return collected
