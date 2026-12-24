"""
14 marka / tüm ürün aileleri için PubMed taraması.

Her ürün ailesi için PubMed'de ürün adı (başlık/özet) aranır. Bir makale yalnızca başlığında
veya özetinde ürün anahtar kelimesi GEÇİYORSA kabul edilir (doğrulama). Sonuçlar
data/raw/brand_literature_raw.json dosyasına yazılır.
"""
from __future__ import annotations

import json
import re
import time
from pathlib import Path

from research_agent.pubmed_client import fetch_pubmed_details, search_pubmed_ids

# family_key -> (PubMed sorgusu, makalede ZORUNLU geçmesi gereken anahtar kelimeler (herhangi biri))
FAMILIES: dict[str, tuple[str, list[str]]] = {
    # HOYA
    "HOYA_MIYOSMART": ('"MiYOSMART"[tiab] OR "defocus incorporated multiple segments"[tiab]', ["miyosmart", "defocus incorporated multiple segments", "dims"]),
    "HOYA_ID": ('"Hoyalux iD"[tiab] OR "Hoya iD"[tiab] OR "Hoyalux" [tiab]', ["hoyalux", "hoya"]),
    "HOYA_SYNC": ('"Hoya Sync"[tiab] OR ("Hoya"[tiab] AND "digital"[tiab] AND "lens"[tiab] AND myopia)', ["hoya"]),
    "HOYA_SENSITY": ('"Sensity"[tiab] AND photochromic', ["sensity"]),
    # ZEISS
    "ZEISS_SMARTLIFE": ('"ZEISS SmartLife"[tiab] OR "Zeiss"[tiab] AND "progressive"[tiab] AND lens', ["zeiss"]),
    "ZEISS_DURAVISION": ('"DuraVision"[tiab] OR "ZEISS DriveSafe"[tiab] OR "Zeiss" AND "driving" AND lens', ["zeiss", "duravision", "drivesafe"]),
    "ZEISS_MYOCARE": ('"MyoCare"[tiab] OR "Cylindrical Annular Refractive Elements"[tiab]', ["myocare", "cylindrical annular refractive"]),
    "ZEISS_OFFICELENS": ('"Zeiss"[tiab] AND ("office lens"[tiab] OR "digital"[tiab] AND "lens"[tiab])', ["zeiss"]),
    # ESSILOR
    "ESSILOR_STELLEST": ('"Stellest"[tiab] OR "highly aspherical lenslets"[tiab]', ["stellest", "highly aspherical lenslet", "lenslet"]),
    "ESSILOR_VARILUX": ('"Varilux"[tiab]', ["varilux"]),
    "ESSILOR_EYEZEN": ('"Eyezen"[tiab] OR "Essilor"[tiab] AND "digital"[tiab] AND lens', ["eyezen", "essilor"]),
    "ESSILOR_CRIZAL": ('"Crizal"[tiab]', ["crizal"]),
    "ESSILOR_TRANSITIONS": ('"Transitions"[tiab] AND photochromic AND lens', ["transitions"]),
    # SEIKO
    "SEIKO_PAL": ('"Seiko"[tiab] AND ("progressive"[tiab] OR "lens"[tiab]) AND spectacle', ["seiko"]),
    # Nikon
    "NIKON_MYOPSEE": ('"Myopsee"[tiab] OR "diffusion optics technology"[tiab]', ["myopsee", "diffusion optics"]),
    "NIKON_PRESIO": ('"Nikon"[tiab] AND ("progressive"[tiab] OR "spectacle lens"[tiab])', ["nikon"]),
    # Rodenstock
    "RODENSTOCK_MYCON": ('"MyCon"[tiab] AND Rodenstock OR "Rodenstock"[tiab] AND myopia', ["mycon", "rodenstock"]),
    "RODENSTOCK_PAL": ('"Rodenstock"[tiab] AND ("progressive"[tiab] OR "Impression"[tiab] OR "Multigressiv"[tiab])', ["rodenstock", "impression", "multigressiv"]),
    # Kodak / Fuji / Optiswiss / ClearVision / diğerleri
    "KODAK_UNIQUE": ('"Kodak"[tiab] AND ("progressive"[tiab] OR "Unique"[tiab]) AND lens', ["kodak"]),
    "FUJI_LENS": ('"Fuji"[tiab] AND ("Satin"[tiab] OR "FUJIPure"[tiab] OR "FUJIRelax"[tiab] OR spectacle lens)', ["fuji"]),
    "OPTISWISS_BE4TY": ('"Optiswiss"[tiab] OR "be 4ty"[tiab]', ["optiswiss", "be 4ty"]),
    "CLEARVISION": ('"ClearVision"[tiab] AND spectacle lens', ["clearvision"]),
    "MERVE_IDT": ('"Merve Optik"[tiab] OR "IDT"[tiab] AND "spectacle lens"[tiab]', ["merve optik"]),
    "TORA_VISIONART_MULTIFREE": ('"MultiFree"[tiab] OR "VisionArt"[tiab] OR "Tora"[tiab] AND "spectacle lens"[tiab]', ["multifree", "visionart"]),
    # Jenerik teknoloji (marka bağımsız) — SADECE ilgili kategorilere eklenir
    "GEN_ANTIFATIGUE": ('"spectacle lenses"[tiab] AND ("near addition"[tiab] OR "accommodative support"[tiab]) AND "asthenopia"[tiab] AND "randomized"[tiab]', ["asthenopia", "accommodative"]),
    "GEN_FREEFORM_PAL": ('"progressive addition lenses"[ti] AND ("freeform"[tiab] OR "free-form"[tiab] OR "customized"[tiab] OR "personalized"[tiab])', ["freeform", "free-form", "customized", "personalized", "individualized"]),
    "GEN_MYOPIA_LENS": ('"spectacle lens"[tiab] AND "myopia control"[tiab] AND "randomized"[tiab]', ["myopia control", "myopia progression"]),
    "GEN_DRIVING": ('"night driving"[tiab] AND (spectacle[tiab] OR lens[tiab] OR "anti-reflective"[tiab])', ["driving"]),
    "GEN_AR_BLUE": ('"blue-light filtering"[tiab] AND "spectacle lenses"[tiab] AND "randomized"[tiab]', ["blue"]),
    "GEN_HIGH_INDEX": ('"high-index"[tiab] AND "spectacle lens"[tiab]', ["high-index", "high index"]),
    "GEN_POLYCARB_SAFETY": ('"polycarbonate lenses"[tiab] AND (children[tiab] OR impact[tiab])', ["polycarbonate"]),
}


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    out = root / "data" / "raw" / "brand_literature_raw.json"
    result: dict[str, list[dict]] = {}
    for key, (query, must) in FAMILIES.items():
        ids = search_pubmed_ids(query, retmax=8)
        time.sleep(0.4)
        arts = fetch_pubmed_details(ids)
        time.sleep(0.4)
        verified = []
        for a in arts:
            hay = f"{a['title']} {a['abstract']}".lower()
            if a["abstract"] and any(m in hay for m in must):
                verified.append(a)
        result[key] = verified
        print(f"{key:28} aranan={len(ids):2d} doğrulanan={len(verified)}")
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Kaydedildi:", out)


if __name__ == "__main__":
    main()
