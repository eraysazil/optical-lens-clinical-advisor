"""
Database Builder for Open-Source Optical Lens Clinical Advisor (build_database.py).

1. Fetches or loads verified NCBI PubMed raw cache (`data/raw/pubmed_raw.json`).
2. Loads the price-free, neutral multi-brand optical technical catalog (`data/raw/catalog_technical_specs.json`).
3. Attaches verified clinical studies (`clinical_studies.py`) under a strict zero-hallucination policy.
4. Validates every record against the neutral JSON schema and builds `data/lenses_master.json` + SQLite `data/lenses.db`.
"""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

from research_agent.clinical_studies import resolve_studies_for_lens
from research_agent.pubmed_client import collect_all_clinical_literature

ALLOWED_CATEGORIES = {
    "Single Vision",
    "Anti-Fatigue",
    "Office",
    "Progressive",
    "Myopia Control",
    "Driving",
}

REQUIRED_TOP_KEYS = {
    "lens_id",
    "brand",
    "series_name",
    "category",
    "core_technology",
    "available_indices",
    "coatings",
    "prescription_rules",
    "clinical_evidence",
    "ideal_user_profile",
}


def validate_lens_schema(lens: dict[str, Any]) -> None:
    missing = REQUIRED_TOP_KEYS - set(lens.keys())
    if missing:
        raise ValueError(f"Lens {lens.get('lens_id')} missing keys: {missing}")

    if lens["category"] not in ALLOWED_CATEGORIES:
        raise ValueError(f"Invalid category '{lens['category']}' in {lens['lens_id']}")

    rules = lens["prescription_rules"]
    for req_rule in (
        "target_age_min",
        "target_age_max",
        "sph_min",
        "sph_max",
        "cyl_max",
        "requires_add",
    ):
        if req_rule not in rules:
            raise ValueError(f"Lens {lens['lens_id']} missing rule '{req_rule}'")

    # Ensure zero commercial pricing or budget-segmentation fields exist
    forbidden_commercial_keys = {
        "budget_tier",
        "price_segment",
        "reference_prices_tl",
        "_cost_units",
    }
    overlap = forbidden_commercial_keys & (set(rules.keys()) | set(lens.keys()))
    if overlap:
        raise ValueError(f"Commercial field(s) {overlap} found in open-source record {lens['lens_id']}")

    # Strict optometric invariant: Progressive/Office/Bifocal series MUST have requires_add == True
    if not rules["requires_add"]:
        if lens["category"] in {"Progressive", "Office"}:
            raise ValueError(f"ADD invariant violation in {lens['lens_id']} ({lens['series_name']})")
        sname_low = lens["series_name"].lower()
        if any(
            tok in sname_low
            for tok in (
                "progresif",
                "progressive",
                "bifokal",
                "bifocal",
                "varilux",
                "multivision",
                "officelens",
                "digitime",
                "addpower",
                "drivepro",
                "sportpro",
                "fujipilot",
                "drive x",
                "e-line",
                "ct28",
                "ct25",
                "ft28",
            )
        ) or " prog" in sname_low:
            raise ValueError(f"ADD invariant violation in {lens['lens_id']} ({lens['series_name']})")

    for ev in lens["clinical_evidence"]:
        for ev_key in (
            "study_title",
            "authors_or_institution",
            "year",
            "duration_years",
            "sample_size",
            "key_finding",
            "source_url",
        ):
            if ev_key not in ev:
                raise ValueError(f"Clinical evidence in {lens['lens_id']} missing '{ev_key}'")


def build_sqlite_db(lenses: list[dict[str, Any]], db_path: Path) -> None:
    if db_path.exists():
        db_path.unlink()

    conn = sqlite3.connect(str(db_path))
    cur = conn.cursor()

    cur.executescript(
        """
        PRAGMA foreign_keys = ON;

        CREATE TABLE lenses (
            lens_id TEXT PRIMARY KEY,
            brand TEXT NOT NULL,
            series_name TEXT NOT NULL,
            category TEXT NOT NULL,
            core_technology TEXT NOT NULL,
            available_indices_json TEXT NOT NULL,
            coatings_json TEXT NOT NULL,
            target_age_min INTEGER NOT NULL,
            target_age_max INTEGER NOT NULL,
            sph_min REAL NOT NULL,
            sph_max REAL NOT NULL,
            cyl_max REAL NOT NULL,
            requires_add INTEGER NOT NULL,
            design_type TEXT NOT NULL,
            geometry TEXT NOT NULL,
            is_mineral INTEGER NOT NULL,
            ideal_user_profile_json TEXT NOT NULL,
            raw_json TEXT NOT NULL
        );

        CREATE TABLE clinical_evidence (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            lens_id TEXT NOT NULL,
            study_title TEXT NOT NULL,
            authors_or_institution TEXT NOT NULL,
            year INTEGER NOT NULL,
            duration_years INTEGER NOT NULL,
            sample_size INTEGER NOT NULL,
            key_finding TEXT NOT NULL,
            source_url TEXT NOT NULL,
            FOREIGN KEY (lens_id) REFERENCES lenses(lens_id) ON DELETE CASCADE
        );

        CREATE INDEX idx_lenses_brand ON lenses(brand);
        CREATE INDEX idx_lenses_category ON lenses(category);
        CREATE INDEX idx_lenses_requires_add ON lenses(requires_add);
        CREATE INDEX idx_evidence_lens_id ON clinical_evidence(lens_id);
        """
    )

    for lens in lenses:
        rules = lens["prescription_rules"]
        cur.execute(
            """
            INSERT INTO lenses (
                lens_id, brand, series_name, category, core_technology,
                available_indices_json, coatings_json,
                target_age_min, target_age_max, sph_min, sph_max, cyl_max,
                requires_add, design_type, geometry, is_mineral,
                ideal_user_profile_json, raw_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                lens["lens_id"],
                lens["brand"],
                lens["series_name"],
                lens["category"],
                lens["core_technology"],
                json.dumps(lens["available_indices"], ensure_ascii=False),
                json.dumps(lens["coatings"], ensure_ascii=False),
                int(rules["target_age_min"]),
                int(rules["target_age_max"]),
                float(rules["sph_min"]),
                float(rules["sph_max"]),
                float(rules["cyl_max"]),
                1 if rules["requires_add"] else 0,
                rules.get("design_type", "FreeForm"),
                rules.get("geometry", "Aspheric"),
                1 if rules.get("is_mineral", False) else 0,
                json.dumps(lens["ideal_user_profile"], ensure_ascii=False),
                json.dumps(lens, ensure_ascii=False),
            ),
        )

        for ev in lens["clinical_evidence"]:
            cur.execute(
                """
                INSERT INTO clinical_evidence (
                    lens_id, study_title, authors_or_institution,
                    year, duration_years, sample_size, key_finding, source_url
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    lens["lens_id"],
                    ev["study_title"],
                    ev["authors_or_institution"],
                    int(ev["year"]),
                    int(ev["duration_years"]),
                    int(ev["sample_size"]),
                    ev["key_finding"],
                    ev["source_url"],
                ),
            )

    conn.commit()
    conn.close()


def main(refresh_pubmed: bool = False) -> None:
    root = Path(__file__).resolve().parent.parent
    data_dir = root / "data"
    raw_pubmed_path = data_dir / "raw" / "pubmed_raw.json"
    specs_path = data_dir / "raw" / "catalog_technical_specs.json"
    master_json_path = data_dir / "lenses_master.json"
    sqlite_db_path = data_dir / "lenses.db"

    if refresh_pubmed or not raw_pubmed_path.exists():
        print("[ResearchAgent] Fetching live clinical literature from NCBI PubMed Entrez...")
        collect_all_clinical_literature(raw_pubmed_path)
    else:
        print(f"[ResearchAgent] Using verified PubMed cache at {raw_pubmed_path}")

    lenses: list[dict[str, Any]] = json.loads(specs_path.read_text(encoding="utf-8"))
    for lens in lenses:
        lens["clinical_evidence"] = resolve_studies_for_lens(lens)
        if lens["clinical_evidence"] and lens["core_technology"].endswith(" [Teknik Özellik]"):
            lens["core_technology"] = lens["core_technology"][: -len(" [Teknik Özellik]")]
        validate_lens_schema(lens)

    data_dir.mkdir(parents=True, exist_ok=True)
    master_json_path.write_text(
        json.dumps(lenses, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    build_sqlite_db(lenses, sqlite_db_path)

    brands = sorted({l["brand"] for l in lenses})
    categories = sorted({l["category"] for l in lenses})
    evidence_count = sum(len(l["clinical_evidence"]) for l in lenses)
    print(
        f"[DatabaseBuilder] Built {len(lenses)} neutral lens series across {len(brands)} brands "
        f"and {len(categories)} categories ({evidence_count} verified clinical study links)."
    )


if __name__ == "__main__":
    main()
