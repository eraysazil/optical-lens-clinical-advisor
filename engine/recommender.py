"""
Unbiased Clinical & Optometric Lens Recommendation Synthesizer (recommender.py).

Ranks deterministically eligible optical lens families purely on objective optometric
fit, surface geometry, material physics, and peer-reviewed clinical trial evidence
(PubMed / Cochrane / verified technical studies) — with zero commercial pricing,
zero budget segmentation, and zero vendor/brand favoritism.
"""

from __future__ import annotations

import json
import re
import sqlite3
from pathlib import Path
from typing import Any

from engine.prescription_rules import (
    DeterministicFilterResult,
    UserPrescription,
    filter_lenses_deterministically,
)

MANDATORY_MEDICAL_DISCLAIMER = (
    "Bu sistem optik ürün ve klinik literatür bilgilendirmesi amaçlıdır; tıbbi teşhis yerine geçmez. "
    "Nihai göz muayenesi göz hastalıkları uzmanı hekim, odak ölçümü ve montaj yetkili optisyen tarafından yapılmalıdır."
)

INDEX_LABELS = {
    "1.50": "1.50 Standart Organik (CR-39 — Abbe ~58 Yüksek Optik Berraklık)",
    "1.53": "1.53 Trivex / PNX (Abbe ~43–45 — Yüksek Darbe ve Çekme Dayanımı)",
    "1.54": "1.54 Fotokromik Organik Materyal",
    "1.55": "1.55 Orta İndeks Organik",
    "1.56": "1.56 Orta İndeks Organik",
    "1.57": "1.57 Esnek Orta İndeks Organik",
    "1.58": "1.58 Yüksek Darbe Dayanımlı Organik",
    "1.59": "1.59 Polikarbonat (Darbe Güvenlik Materyali)",
    "1.60": "1.60 Yüksek İndeks Organik (MR-8 — Abbe ~41 & Yüksek Çekme Dayanımı)",
    "1.61": "1.61 Yüksek İndeks Organik",
    "1.67": "1.67 Ekstra İnce Yüksek İndeks (MR-7 — Abbe ~32)",
    "1.70": "1.70 Yüksek İndeks Mineral",
    "1.74": "1.74 Ultra İnce Çift Asferik Organik İndeks (Abbe ~33)",
    "1.80": "1.80 Ultra İnce Mineral (Tam Çerçeve)",
    "1.90": "1.90 Ekstrem İnce Mineral (Tam Çerçeve)",
}

VARIANT_TOKENS_RE = re.compile(
    r"\b(clear|chameleon|sunbird|sun|express|cm3sun|cm3|cmx|pol\.?|polarize|polarized|fotokromik|photochromic)\b",
    re.IGNORECASE,
)

PHOTOCHROMIC_KEYWORDS = (
    "colormatic",
    "cm3",
    "cmx",
    "photofusion",
    "transitions",
    "sensity",
    "chameleon",
    "photovision",
    "photex",
    "evosun",
    "neochromes",
    "fotokromik",
    "photochromic",
    "phototrans",
    "photo",
)

POLARIZED_KEYWORDS = (
    "polar",
    "pol.",
    "xperio",
    "sunbird",
    "nupolar",
    "polashade",
    "adaptivesun",
    "sunlens",
    "drivewear",
    "rx güneş",
)


def lens_has_photochromic(lens: dict[str, Any]) -> bool:
    hay = (
        f"{lens.get('series_name', '')} {lens.get('core_technology', '')} "
        f"{' '.join(lens.get('coatings', []))}"
    ).lower()
    return any(k in hay for k in PHOTOCHROMIC_KEYWORDS)


def lens_has_polarized(lens: dict[str, Any]) -> bool:
    hay = (
        f"{lens.get('series_name', '')} {lens.get('core_technology', '')} "
        f"{' '.join(lens.get('coatings', []))}"
    ).lower()
    return any(k in hay for k in POLARIZED_KEYWORDS)


def family_of(lens: dict[str, Any]) -> tuple[str, str]:
    """Group colour/photochromic/sun sub-variants under their shared optical technology family."""
    name = lens["series_name"]
    low = name.lower()
    brand = lens["brand"]
    for kw, fam in (
        ("miyosmart", "HOYA MiYOSMART"),
        ("myocare", "ZEISS MyoCare"),
        ("stellest", "Essilor Stellest"),
        ("mycon", "Rodenstock MyCon"),
        ("myopsee", "Nikon Myopsee"),
    ):
        if kw in low and lens["category"] == "Myopia Control":
            return fam.lower(), fam

    base = re.sub(r"\([^)]*\)", "", name)
    base = VARIANT_TOKENS_RE.sub("", base)
    base = re.sub(r"\s+", " ", base).strip(" -/")
    add_tag = "P" if lens["prescription_rules"].get("requires_add") else "S"
    return f"{brand}|{add_tag}|{base.lower()}", base or name


def load_lenses_from_sqlite(db_path: Path | None = None) -> list[dict[str, Any]]:
    root = Path(__file__).resolve().parent.parent
    target_db = db_path or (root / "data" / "lenses.db")

    if not target_db.exists():
        json_fallback = root / "data" / "lenses_master.json"
        return json.loads(json_fallback.read_text(encoding="utf-8"))

    conn = sqlite3.connect(str(target_db))
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    lens_rows = cur.execute("SELECT * FROM lenses ORDER BY brand, series_name").fetchall()
    ev_rows = cur.execute("SELECT * FROM clinical_evidence ORDER BY year DESC").fetchall()
    conn.close()

    ev_by_lens: dict[str, list[dict[str, Any]]] = {}
    for ev in ev_rows:
        ev_by_lens.setdefault(ev["lens_id"], []).append(
            {
                "study_title": ev["study_title"],
                "authors_or_institution": ev["authors_or_institution"],
                "year": ev["year"],
                "duration_years": ev["duration_years"],
                "sample_size": ev["sample_size"],
                "key_finding": ev["key_finding"],
                "source_url": ev["source_url"],
            }
        )

    lenses: list[dict[str, Any]] = []
    for row in lens_rows:
        record = json.loads(row["raw_json"])
        record["clinical_evidence"] = ev_by_lens.get(row["lens_id"], [])
        lenses.append(record)
    return lenses


def choose_optimal_coating(lens: dict[str, Any], rx: UserPrescription) -> str:
    coatings: list[str] = lens.get("coatings", [])
    if not coatings:
        return "Çok Katmanlı Antirefle (AR) UV Kaplama"

    if rx.wants_polarized:
        for c in coatings:
            if any(k in c.lower() for k in POLARIZED_KEYWORDS):
                return c

    if rx.wants_photochromic:
        for c in coatings:
            if any(k in c.lower() for k in PHOTOCHROMIC_KEYWORDS):
                return c

    if rx.is_pediatric_myopia and lens.get("category") == "Myopia Control":
        for c in coatings:
            if any(k in c.lower() for k in ("kids", "miyosmart", "pediatrik")):
                return c
        return coatings[0]

    if rx.night_driving:
        for c in coatings:
            if any(
                k in c.lower()
                for k in ("drivesafe", "enroute", "road", "drive", "meiryo", "sapphire", "reveal", "layr")
            ):
                return c

    if rx.screen_hours >= 5.0:
        for c in coatings:
            if any(k in c.lower() for k in ("blue", "prevencia", "screen", "balance")):
                return c

    return coatings[0]


def score_clinical_and_optical_fit(
    lens: dict[str, Any],
    rx: UserPrescription,
    filter_res: DeterministicFilterResult,
) -> float:
    """
    Pure objective scoring based on:
      1. Category alignment with deterministic optometric need
      2. Verified peer-reviewed clinical trial strength (study count, follow-up years, sample size, positive vs null outcome)
      3. Surface geometry & FreeForm precision for prescription complexity
      4. Functional light/coating & clinical eye-condition alignment
    """
    score = 50.0
    category = lens["category"]
    rules = lens["prescription_rules"]
    evidence = lens.get("clinical_evidence", [])
    design_type = rules.get("design_type", "FreeForm")
    geometry = rules.get("geometry", "Aspheric")
    chosen_idx = lens.get("_recommended_index", "1.60")

    # 1. Category alignment
    if category in filter_res.priority_categories:
        rank_idx = filter_res.priority_categories.index(category)
        score += max(30.0 - (rank_idx * 8.0), 10.0)

    # 2. Pediatric myopia clinical priority
    if rx.is_pediatric_myopia and category == "Myopia Control":
        score += 42.0
        if rx.max_abs_sph >= 4.25 and float(chosen_idx) >= 1.60:
            score += 8.0

    # 3. Objective clinical evidence evaluation
    if evidence:
        positive_studies = [
            e
            for e in evidence
            if "anlamlı fark bulunmadı" not in e.get("key_finding", "").lower()
        ]
        if positive_studies:
            max_duration = max(e.get("duration_years", 1) for e in positive_studies)
            total_sample = sum(e.get("sample_size", 0) for e in positive_studies)
            score += 18.0 + min(len(positive_studies) * 4.0, 14.0) + min(max_duration * 1.6, 10.0)
            score += min(total_sample / 120.0, 6.0)
        else:
            # Transparent handling when published RCTs showed null effect vs control
            score += 4.0

    # 4. Optical geometry & FreeForm precision
    if design_type == "FreeForm":
        score += 16.0 if rx.requires_freeform else 6.0
    if geometry == "Bi-Aspheric":
        score += 10.0 if rx.max_abs_sph >= 4.25 or rx.max_abs_cyl >= 1.50 else 4.0
    elif geometry == "Aspheric":
        score += 3.0

    # 5. Night driving alignment
    if rx.night_driving:
        if category == "Driving":
            score += 24.0
        coating = choose_optimal_coating(lens, rx).lower()
        if any(k in coating for k in ("drivesafe", "enroute", "road", "drive", "meiryo", "sapphire", "layr")):
            score += 8.0

    # 6. Digital screen load alignment
    if not rx.has_add and not rx.is_pediatric_myopia and rx.screen_hours >= 6.0:
        if category == "Anti-Fatigue" and 13 <= rx.age <= 45:
            score += 14.0
    if rx.has_add and rx.screen_hours >= 6.0 and category == "Office":
        score += 14.0

    # 7. Light adaptation & clinical eye-condition features
    photo = lens_has_photochromic(lens)
    polar = lens_has_polarized(lens)
    coat_str = " ".join(lens.get("coatings", [])).lower()
    blue = any(k in coat_str or k in lens["series_name"].lower() for k in ("blue", "prevencia", "balance"))

    if rx.light_preference == "photochromic":
        score += 30.0 if photo else -12.0
    elif rx.light_preference == "polarized":
        score += 32.0 if polar else -12.0

    if any(rx.has_condition(c) for c in ("cataract", "pseudophakia", "amd", "diabetic_retinopathy", "photophobia")):
        if photo or polar:
            score += 22.0
        if blue:
            score += 6.0
    if rx.has_condition("dry_eye") and (photo or polar or blue):
        score += 5.0
    if rx.has_condition("glaucoma") or rx.has_condition("keratoconus"):
        if design_type == "FreeForm" and geometry == "Bi-Aspheric":
            score += 14.0
        if rx.has_condition("glaucoma") and category == "Office":
            score -= 8.0

    return round(score, 2)


def build_why_explanation(
    lens: dict[str, Any],
    rx: UserPrescription,
    chosen_index: str,
    chosen_coating: str,
    badge_role: str,
) -> str:
    parts: list[str] = []
    category = lens["category"]
    rules = lens["prescription_rules"]

    if rx.is_pediatric_myopia and category == "Myopia Control":
        parts.append(
            f"{rx.age} yaş ve {rx.min_sph:+.2f} D pediatrik miyopi profilinde miyopi progresyonunu ve aksiyel uzamayı yavaşlatmaya yönelik hakemli klinik çalışmalara sahip miyopi kontrol teknolojisidir."
        )
    elif category == "Office":
        parts.append(
            f"+{rx.max_add:.2f} D yakın ilavesi (ADD) ve günde {rx.screen_hours:g} saat ekran mesaisi için masa/monitör mesafesinde geniş ergonomik görüş koridoru sağlar."
        )
    elif category == "Progressive":
        parts.append(
            f"+{rx.max_add:.2f} D ADD presbiyopi reçetesinde uzak, orta ve yakın mesafeler arasında kesintisiz çok odaklı geçiş sunar."
        )
    elif category == "Driving":
        parts.append(
            "Gece sürüşünde genişleyen (mezopik) pupil çapındaki yüksek dereceli sapmaları telafi eder ve far parlamalarını azaltır."
        )
    elif category == "Anti-Fatigue":
        parts.append(
            f"Günde {rx.screen_hours:g} saat yoğun yakın/ekran kullanımında alt bakış bölgesindeki akomodasyon desteğiyle görsel yorgunluğu azaltır."
        )
    else:
        parts.append(
            "Reçete diyoptrilerinize göre optik eksenden çevreye yüksek çözünürlüklü tek odaklı görme keskinliği sunar."
        )

    if rx.is_rimless_or_semi and rx.max_abs_sph <= 2.00:
        parts.append(
            f"'{rx.frame_type}' çerçeve montaj güvenliği için kırılgan 1.50 elenerek yüksek çekme/darbe dayanımlı {chosen_index} materyal seçilmiştir."
        )
    else:
        parts.append(
            f"|SPH|={rx.max_abs_sph:.2f} D için optik incelik ve Abbe berraklığını dengeleyen {chosen_index} ({rules.get('geometry', 'Aspheric')}) indeks eşleştirilmiştir."
        )

    if rx.requires_freeform:
        parts.append(
            "Yüksek silindirik güç / anizometropi veya klinik kornea/prizma gereksinimi nedeniyle stok camlar elenerek bireysel FreeForm yüzey uygulanmıştır."
        )

    if rx.wants_photochromic and lens_has_photochromic(lens):
        parts.append("Dış mekân UV altında koyulaşıp iç mekânda şeffaflaşan fotokromik uyumluluğa sahiptir.")

    parts.append(f"Önerilen kaplama/yüzey kombinasyonu: '{chosen_coating}' ({badge_role}).")
    return " ".join(parts)


def recommend_top_lenses(
    rx: UserPrescription,
    db_path: Path | None = None,
    brand_filter: str | None = None,
) -> dict[str, Any]:
    """
    Execute deterministic optometric filtering + neutral clinical-evidence ranking
    and return the top 4 distinct lens family recommendations.
    """
    all_lenses = load_lenses_from_sqlite(db_path)
    if brand_filter and brand_filter != "ALL":
        all_lenses = [l for l in all_lenses if l["brand"] == brand_filter]

    filter_res = filter_lenses_deterministically(rx, all_lenses)

    scored: list[tuple[float, dict[str, Any]]] = [
        (score_clinical_and_optical_fit(lens, rx, filter_res), lens)
        for lens in filter_res.eligible_lenses
    ]

    # Group sub-variants under their optical technology family neutrally
    families: dict[str, list[tuple[float, dict[str, Any]]]] = {}
    for sc, ln in scored:
        fkey, _ = family_of(ln)
        families.setdefault(fkey, []).append((sc, ln))

    grouped: list[tuple[float, dict[str, Any]]] = []
    for members in families.values():
        def _variant_rank(it: tuple[float, dict[str, Any]]) -> tuple[int, float, int]:
            nm = it[1]["series_name"]
            nm_low = nm.lower()
            is_special = bool(VARIANT_TOKENS_RE.search(nm.replace("Clear", "")))
            if rx.wants_photochromic:
                is_photo = any(
                    k in nm_low
                    for k in ("chameleon", "cm3", "cmx", "colormatic", "photofusion", "transitions", "sensity", "fotokromik", "photo")
                ) and "cm3sun" not in nm_low
                return (1 if is_photo else 0, it[0], len(it[1].get("clinical_evidence", [])))
            if rx.wants_polarized:
                is_pol = any(k in nm_low for k in ("sunbird", "pol", "polar", "sun", "xperio"))
                return (1 if is_pol else 0, it[0], len(it[1].get("clinical_evidence", [])))
            return (0 if is_special else 1, it[0], len(it[1].get("clinical_evidence", [])))

        members.sort(key=_variant_rank, reverse=True)
        rep_score, rep_orig = members[0]
        rep = dict(rep_orig)
        rep["_family_name"] = family_of(rep)[1]
        rep["_variants"] = [
            {
                "series_name": m[1]["series_name"],
                "recommended_index": m[1]["_recommended_index"],
                "is_recommended": m[1]["lens_id"] == rep["lens_id"],
            }
            for m in members
        ]
        grouped.append((rep_score, rep))

    grouped.sort(
        key=lambda item: (
            item[0],
            len(item[1].get("clinical_evidence", [])),
            item[1]["series_name"],
        ),
        reverse=True,
    )

    selected: list[tuple[str, float, dict[str, Any]]] = []
    used_ids: set[str] = set()
    used_brands: set[str] = set()

    # Slot 1: Highest Clinical & Optical Match
    if grouped:
        slot1_pool = grouped
        if rx.has_add:
            pal_pool = [it for it in grouped if it[1]["category"] in {"Progressive", "Driving"}]
            if pal_pool:
                slot1_pool = pal_pool
        sc1, ln1 = slot1_pool[0]
        selected.append(("1. En Yüksek Klinik & Optik Eşleşme", sc1, ln1))
        used_ids.add(ln1["lens_id"])
        used_brands.add(ln1["brand"])

    # Slot 2: Occupational Office Companion (when ADD > 0 & screen >= 6h) OR Distinct-Brand Scientific Match
    if len(grouped) > 1:
        slot2_pick: tuple[str, float, dict[str, Any]] | None = None
        if filter_res.include_office_companion:
            office_pool = [
                it for it in grouped if it[1]["lens_id"] not in used_ids and it[1]["category"] == "Office"
            ]
            if office_pool:
                slot2_pick = ("2. Mesleki Ofis & Ekran Tamamlayıcısı", office_pool[0][0], office_pool[0][1])

        if slot2_pick is None:
            diff_brand = [
                it
                for it in grouped
                if it[1]["lens_id"] not in used_ids
                and it[1]["brand"] not in used_brands
                and (not rx.has_add or it[1]["category"] != "Office")
            ]
            fallback = [
                it
                for it in grouped
                if it[1]["lens_id"] not in used_ids
                and (not rx.has_add or it[1]["category"] != "Office")
            ]
            pool2 = diff_brand or fallback
            if pool2:
                slot2_pick = ("2. Alternatif Klinik Teknoloji", pool2[0][0], pool2[0][1])

        if slot2_pick:
            selected.append(slot2_pick)
            used_ids.add(slot2_pick[2]["lens_id"])
            used_brands.add(slot2_pick[2]["brand"])

    # Slots 3 & 4: Distinct Manufacturers / Optical Architectures
    for slot_label in ("3. Alternatif Üretici & Tasarım", "4. Ek Bilimsel Alternatif"):
        diff_brand = [
            it
            for it in grouped
            if it[1]["lens_id"] not in used_ids
            and it[1]["brand"] not in used_brands
            and (not rx.has_add or it[1]["category"] in {"Progressive", "Driving"})
        ]
        fallback = [
            it
            for it in grouped
            if it[1]["lens_id"] not in used_ids
            and (not rx.has_add or it[1]["category"] in {"Progressive", "Driving"})
        ]
        pool = diff_brand or fallback
        if pool:
            selected.append((slot_label, pool[0][0], pool[0][1]))
            used_ids.add(pool[0][1]["lens_id"])
            used_brands.add(pool[0][1]["brand"])

    recommendations: list[dict[str, Any]] = []
    for role_badge, raw_score, lens in selected:
        chosen_idx = lens["_recommended_index"]
        chosen_coating = choose_optimal_coating(lens, rx)
        recommendations.append(
            {
                "rank_badge": role_badge,
                "match_score": min(max(round(raw_score), 55), 99),
                "lens_id": lens["lens_id"],
                "brand": lens["brand"],
                "series_name": lens.get("_family_name", lens["series_name"]),
                "recommended_variant": lens["series_name"],
                "variants": lens.get("_variants", []),
                "category": lens["category"],
                "core_technology": lens["core_technology"],
                "recommended_index": chosen_idx,
                "recommended_index_detail": INDEX_LABELS.get(chosen_idx, chosen_idx),
                "recommended_coating": chosen_coating,
                "available_indices": lens["available_indices"],
                "all_coatings": lens["coatings"],
                "design_type": lens["prescription_rules"].get("design_type", "FreeForm"),
                "geometry": lens["prescription_rules"].get("geometry", "Aspheric"),
                "why_this_lens": build_why_explanation(
                    lens, rx, chosen_idx, chosen_coating, role_badge
                ),
                "clinical_evidence": lens.get("clinical_evidence", []),
                "has_verified_clinical_study": len(lens.get("clinical_evidence", [])) > 0,
                "ideal_user_profile": lens.get("ideal_user_profile", []),
            }
        )

    return {
        "prescription_summary": {
            "max_abs_sph": rx.max_abs_sph,
            "max_abs_cyl": rx.max_abs_cyl,
            "max_add": rx.max_add,
            "anisometropia_diff": rx.anisometropia_diff,
            "age": rx.age,
            "frame_type": rx.frame_type,
            "screen_hours": rx.screen_hours,
            "night_driving": rx.night_driving,
            "light_preference": rx.light_preference,
        },
        "deterministic_filter": {
            "required_min_index": filter_res.required_min_index,
            "allowed_indices": filter_res.allowed_indices,
            "required_geometry": filter_res.required_geometry,
            "eliminate_stock_lenses": filter_res.eliminate_stock_lenses,
            "priority_categories": filter_res.priority_categories,
            "include_office_companion": filter_res.include_office_companion,
            "pediatric_myopia_priority": filter_res.pediatric_myopia_priority,
            "night_driving_priority": filter_res.night_driving_priority,
            "eligible_count": len(filter_res.eligible_lenses),
            "applied_rules_trace": filter_res.applied_rules_trace,
            "eye_conditions": rx.eye_conditions,
            "condition_notes": filter_res.condition_notes,
        },
        "recommendations": recommendations,
        "medical_disclaimer": MANDATORY_MEDICAL_DISCLAIMER,
    }
