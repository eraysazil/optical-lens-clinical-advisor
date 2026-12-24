"""
FastAPI Backend for OpticEvidence — Open-Source Optical Lens & Clinical Evidence Advisor (/app/server.py).
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Literal

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from engine.prescription_rules import EYE_CONDITIONS, EyeRx, UserPrescription
from engine.recommender import (
    MANDATORY_MEDICAL_DISCLAIMER,
    load_lenses_from_sqlite,
    recommend_top_lenses,
)

app = FastAPI(
    title="OpticEvidence — Open-Source Optical Lens & Clinical Prescription Engine",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class EyeInput(BaseModel):
    sph: float = Field(0.0, ge=-20.0, le=15.0)
    cyl: float = Field(0.0, ge=-8.0, le=8.0)
    ax: int = Field(0, ge=0, le=180)
    add: float = Field(0.0, ge=0.0, le=4.5)


class PrescriptionRequest(BaseModel):
    right_eye: EyeInput
    left_eye: EyeInput
    age: int = Field(32, ge=4, le=105)
    frame_type: Literal["Tam", "Yarım/Nylor", "Faset/Çerçevesiz"] = "Tam"
    screen_hours: float = Field(5.0, ge=0.0, le=18.0)
    night_driving: bool = False
    light_preference: Literal["clear", "photochromic", "polarized"] = "clear"
    eye_conditions: list[str] = Field(default_factory=list)
    brand_filter: str = "ALL"


class OcrTextRequest(BaseModel):
    raw_text: str


def normalize_cyl_to_minus(sph: float, cyl: float, ax: int) -> tuple[float, float, int]:
    """Transpose plus-cylinder notation to standard optometric minus-cylinder notation."""
    if cyl > 0:
        new_sph = round(sph + cyl, 2)
        new_cyl = round(-cyl, 2)
        new_ax = (ax + 90) % 180 or 180
        return new_sph, new_cyl, new_ax
    return sph, cyl, ax


@app.get("/api/health")
def health_check() -> dict[str, Any]:
    lenses = load_lenses_from_sqlite()
    return {
        "status": "ok",
        "total_lenses": len(lenses),
        "brands": sorted({l["brand"] for l in lenses}),
        "disclaimer": MANDATORY_MEDICAL_DISCLAIMER,
    }


@app.get("/api/eye-conditions")
def eye_conditions() -> list[dict[str, str]]:
    return [{"id": k, "label": v[0], "effect": v[1]} for k, v in EYE_CONDITIONS.items()]


@app.get("/api/catalog")
def get_catalog() -> dict[str, Any]:
    lenses = load_lenses_from_sqlite()
    brands = sorted({l["brand"] for l in lenses})
    categories = sorted({l["category"] for l in lenses})
    clinical_studies = sum(len(l.get("clinical_evidence", [])) for l in lenses)
    return {
        "total_lenses": len(lenses),
        "brands": brands,
        "categories": categories,
        "verified_clinical_links": clinical_studies,
        "lenses": lenses,
    }


@app.post("/api/recommend")
def recommend_endpoint(payload: PrescriptionRequest) -> dict[str, Any]:
    r_sph, r_cyl, r_ax = normalize_cyl_to_minus(
        payload.right_eye.sph, payload.right_eye.cyl, payload.right_eye.ax
    )
    l_sph, l_cyl, l_ax = normalize_cyl_to_minus(
        payload.left_eye.sph, payload.left_eye.cyl, payload.left_eye.ax
    )

    rx = UserPrescription(
        right_eye=EyeRx(sph=r_sph, cyl=r_cyl, ax=r_ax, add=payload.right_eye.add),
        left_eye=EyeRx(sph=l_sph, cyl=l_cyl, ax=l_ax, add=payload.left_eye.add),
        age=payload.age,
        frame_type=payload.frame_type,
        screen_hours=payload.screen_hours,
        night_driving=payload.night_driving,
        light_preference=payload.light_preference,
        eye_conditions=[c for c in payload.eye_conditions if c in EYE_CONDITIONS],
    )
    return recommend_top_lenses(rx, brand_filter=payload.brand_filter)


@app.post("/api/parse-prescription-text")
def parse_prescription_text(req: OcrTextRequest) -> dict[str, Any]:
    txt = req.raw_text.replace(",", ".")
    diopter_pattern = re.compile(r"([+-]?\s*\d{1,2}\.\d{2})")
    axis_pattern = re.compile(r"\b(180|1[0-7]\d|[1-9]?\d)\b")

    parsed: dict[str, Any] = {
        "right_eye": {"sph": 0.0, "cyl": 0.0, "ax": 180, "add": 0.0},
        "left_eye": {"sph": 0.0, "cyl": 0.0, "ax": 180, "add": 0.0},
        "detected": False,
    }

    lines = [ln.strip() for ln in txt.splitlines() if ln.strip()]
    right_line = next(
        (ln for ln in lines if re.search(r"\b(OD|R|SA[ĞG]|RIGHT)\b", ln, re.IGNORECASE)),
        None,
    )
    left_line = next(
        (ln for ln in lines if re.search(r"\b(OS|L|SOL|LEFT)\b", ln, re.IGNORECASE)),
        None,
    )

    for key, line in (("right_eye", right_line), ("left_eye", left_line)):
        if not line:
            continue
        nums = [float(m.replace(" ", "")) for m in diopter_pattern.findall(line)]
        if nums:
            parsed["detected"] = True
            parsed[key]["sph"] = nums[0]
        if len(nums) >= 2:
            parsed[key]["cyl"] = nums[1]
        if len(nums) >= 3 and 0.5 <= nums[2] <= 4.0:
            parsed[key]["add"] = abs(nums[2])

        cleaned_for_ax = diopter_pattern.sub(" ", line)
        ax_matches = [int(a) for a in axis_pattern.findall(cleaned_for_ax) if 1 <= int(a) <= 180]
        if ax_matches:
            parsed[key]["ax"] = ax_matches[0]

    add_match = re.search(r"ADD[:\s]*([+]?\s*\d\.\d{2})", txt, re.IGNORECASE)
    if add_match:
        add_val = abs(float(add_match.group(1).replace(" ", "")))
        parsed["right_eye"]["add"] = add_val
        parsed["left_eye"]["add"] = add_val
        parsed["detected"] = True

    return parsed


DIST_DIR = Path(__file__).resolve().parent / "dist"
if DIST_DIR.exists():
    assets_dir = DIST_DIR / "assets"
    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

    @app.get("/{full_path:path}")
    def serve_spa(full_path: str):
        candidate = DIST_DIR / full_path
        if (
            full_path
            and not Path(full_path).name.startswith(".")
            and candidate.exists()
            and candidate.is_file()
        ):
            return FileResponse(str(candidate))
        return FileResponse(str(DIST_DIR / "index.html"))
