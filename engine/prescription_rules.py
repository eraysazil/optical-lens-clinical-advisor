"""
Deterministic Optical Prescription Filtering Engine (prescription_rules.py).

Applies strict optometric, refractive, and material-physics constraints BEFORE
scientific evidence ranking, preventing any diopter, index, or category hallucination.
Completely free of commercial pricing, segmentation, or vendor bias.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import re
from typing import Any

VALID_FRAMES = {"Tam", "Yarım/Nylor", "Faset/Çerçevesiz"}
VALID_LIGHT_PREFS = {"clear", "photochromic", "polarized"}

EYE_CONDITIONS: dict[str, tuple[str, str]] = {
    "keratoconus": (
        "Keratokonus / düzensiz astigmat",
        "Bireysel FreeForm çift asferik tasarım zorunludur; ileri evrede sert kontakt lens değerlendirmesi hekime aittir.",
    ),
    "glaucoma": (
        "Glokom",
        "Geniş periferik görüş alanlı ve düşük distorsiyonlu FreeForm tasarımlar önceliklendirilir.",
    ),
    "cataract": (
        "Katarakt",
        "UV400/mavi ışık filtreli ve kamaşma azaltıcı fotokromik veya polarize seçenekler önceliklendirilir.",
    ),
    "pseudophakia": (
        "Katarakt cerrahisi sonrası (psödofaki)",
        "UV koruma ve parlama kontrolü önceliklidir; ADD değeri hekim reçetesine göre uygulanır.",
    ),
    "diabetic_retinopathy": (
        "Diyabetik retinopati",
        "Yüksek kontrast ve UV/parlama kontrolü sunan optik kaplamalar önceliklendirilir.",
    ),
    "amd": (
        "Yaşa bağlı maküla dejenerasyonu (AMD)",
        "UV/mavi ışık filtreli ve kontrast destekli seçenekler önceliklendirilir.",
    ),
    "amblyopia": (
        "Ambliyopi (tembel göz)",
        "Sağlıklı gözün fiziksel korunması için yüksek darbe dayanımlı materyaller (1.53 Trivex, 1.59 Polikarbonat, 1.60 MR-8) zorunludur.",
    ),
    "monocular": (
        "Tek gözlü görme (monoküler)",
        "Gören gözün fiziksel korunması için yüksek darbe dayanımlı materyaller (1.53 Trivex, 1.59 Polikarbonat, 1.60 MR-8) zorunludur.",
    ),
    "strabismus_prism": (
        "Şaşılık / prizmatik düzeltme",
        "Prizma telafisi ve montaj açıları için bireysel FreeForm tasarım zorunludur.",
    ),
    "dry_eye": (
        "Kuru göz sendromu",
        "Yansıma ve ışık konforu sağlayan kaplamalar destekleyici olarak önceliklendirilir.",
    ),
    "photophobia": (
        "Fotofobi (ışığa aşırı duyarlılık)",
        "Fotokromik ve polarize ışık adaptasyonlu teknolojiler önceliklendirilir.",
    ),
}

MULTIFOCAL_NAME_GUARD_RE = re.compile(
    r"(\bprog\b|progresif|progressive|bifokal|bifocal|varilux|multivision|"
    r"officelens|digitime|addpower|drivepro|sportpro|fujipilot|drive\s+x|"
    r"\be-line\b|\bct28\b|\bct25\b|\bft28\b)",
    re.IGNORECASE,
)


def is_multifocal_or_add_required(lens: dict[str, Any]) -> bool:
    """Ensure zero multifocal (Progressive / Bifocal / Office) leak when ADD is absent."""
    rules = lens.get("prescription_rules", {})
    if rules.get("requires_add", False):
        return True
    if lens.get("category") in {"Progressive", "Office"}:
        return True
    if MULTIFOCAL_NAME_GUARD_RE.search(lens.get("series_name", "")):
        return True
    return False


@dataclass
class EyeRx:
    sph: float = 0.0
    cyl: float = 0.0
    ax: int = 0
    add: float = 0.0

    @property
    def spherical_equivalent(self) -> float:
        return self.sph + (self.cyl / 2.0)


@dataclass
class UserPrescription:
    right_eye: EyeRx
    left_eye: EyeRx
    age: int
    frame_type: str = "Tam"
    screen_hours: float = 4.0
    night_driving: bool = False
    light_preference: str = "clear"  # "clear" | "photochromic" | "polarized"
    eye_conditions: list[str] = field(default_factory=list)

    def has_condition(self, cond: str) -> bool:
        return cond in self.eye_conditions

    @property
    def needs_impact_safety(self) -> bool:
        return any(c in self.eye_conditions for c in ("amblyopia", "monocular"))

    @property
    def wants_photochromic(self) -> bool:
        return self.light_preference == "photochromic" or any(
            c in self.eye_conditions
            for c in ("photophobia", "cataract", "pseudophakia", "amd", "diabetic_retinopathy")
        )

    @property
    def wants_polarized(self) -> bool:
        return self.light_preference == "polarized"

    @property
    def max_abs_sph(self) -> float:
        return max(abs(self.right_eye.sph), abs(self.left_eye.sph))

    @property
    def min_sph(self) -> float:
        return min(self.right_eye.sph, self.left_eye.sph)

    @property
    def max_sph(self) -> float:
        return max(self.right_eye.sph, self.left_eye.sph)

    @property
    def max_abs_cyl(self) -> float:
        return max(abs(self.right_eye.cyl), abs(self.left_eye.cyl))

    @property
    def max_add(self) -> float:
        return max(self.right_eye.add or 0.0, self.left_eye.add or 0.0)

    @property
    def has_add(self) -> bool:
        return self.max_add >= 0.50

    @property
    def anisometropia_diff(self) -> float:
        sph_diff = abs(self.right_eye.sph - self.left_eye.sph)
        se_diff = abs(
            self.right_eye.spherical_equivalent - self.left_eye.spherical_equivalent
        )
        return round(max(sph_diff, se_diff), 2)

    @property
    def requires_freeform(self) -> bool:
        return (
            self.max_abs_cyl >= 2.00
            or self.anisometropia_diff >= 1.50
            or any(c in self.eye_conditions for c in ("keratoconus", "strabismus_prism"))
        )

    @property
    def is_pediatric_myopia(self) -> bool:
        return (6 <= self.age <= 18) and (self.min_sph <= -0.50)

    @property
    def is_rimless_or_semi(self) -> bool:
        return self.frame_type in {"Yarım/Nylor", "Faset/Çerçevesiz"}


@dataclass
class DeterministicFilterResult:
    required_min_index: str
    allowed_indices: list[str]
    required_geometry: str
    eliminate_stock_lenses: bool
    priority_categories: list[str]
    include_office_companion: bool
    pediatric_myopia_priority: bool
    night_driving_priority: bool
    applied_rules_trace: list[str] = field(default_factory=list)
    condition_notes: list[str] = field(default_factory=list)
    eligible_lenses: list[dict[str, Any]] = field(default_factory=list)


def determine_index_and_geometry_constraints(
    rx: UserPrescription,
) -> tuple[str, list[str], str, list[str]]:
    """
    Deterministic refractive index & surface geometry rules:
      - |SPH| 0.00–2.00: 1.50–1.60; if frame is Yarım/Nylor or Faset/Çerçevesiz, eliminate
        brittle 1.50/1.56/mineral and require impact-resistant >= 1.53 Trivex / 1.59 PC / 1.60 MR-8.
      - |SPH| 2.25–4.00: min 1.60 index.
      - |SPH| 4.25–6.00: min 1.67 Aspheric / Bi-Aspheric.
      - |SPH| >= 6.25: min 1.74 Bi-Aspheric.
    """
    abs_sph = rx.max_abs_sph
    trace: list[str] = []

    if abs_sph <= 2.00:
        if rx.is_rimless_or_semi:
            min_idx = "1.53"
            allowed = ["1.53", "1.59", "1.60", "1.67", "1.74"]
            geom = "Any"
            trace.append(
                f"|SPH|={abs_sph:.2f} D (0.00–2.00 aralığı) ve '{rx.frame_type}' çerçeve: "
                "delik/kanal çatlama riskine karşı kırılgan 1.50/1.56 ve mineral camlar elendi; darbe dayanımlı 1.53 Trivex / 1.59 Polikarbonat / 1.60 MR-8 zorunlu tutuldu."
            )
        else:
            min_idx = "1.50"
            allowed = ["1.50", "1.53", "1.54", "1.55", "1.56", "1.57", "1.58", "1.59", "1.60", "1.61"]
            geom = "Any"
            trace.append(
                f"|SPH|={abs_sph:.2f} D (0.00–2.00 aralığı) ve Tam çerçeve: yüksek Abbe berraklığı sağlayan 1.50–1.60 indeks aralığı uygun."
            )
    elif abs_sph <= 4.00:
        min_idx = "1.60"
        allowed = ["1.60", "1.61", "1.67", "1.70", "1.74"]
        geom = "Any"
        trace.append(
            f"|SPH|={abs_sph:.2f} D (2.25–4.00 aralığı): optik incelik ve mekanik dayanım için minimum 1.60 indeks kuralı uygulandı."
        )
    elif abs_sph <= 6.00:
        min_idx = "1.67"
        allowed = ["1.67", "1.70", "1.74", "1.80"]
        geom = "Aspheric"
        trace.append(
            f"|SPH|={abs_sph:.2f} D (4.25–6.00 aralığı): kalınlık ve periferik aberasyon kontrolü için minimum 1.67 asferik / çift asferik kuralı uygulandı."
        )
    else:
        min_idx = "1.74"
        allowed = ["1.74"] if rx.is_rimless_or_semi else ["1.74", "1.80", "1.90"]
        geom = "Bi-Aspheric"
        trace.append(
            f"|SPH|={abs_sph:.2f} D (≥ 6.25 aralığı): maksimum incelik ve optik sapma telafisi için 1.74 çift asferik (Bi-Aspheric) kuralı uygulandı."
        )

    return min_idx, allowed, geom, trace


def select_optimal_index_for_lens(
    lens: dict[str, Any],
    rx: UserPrescription,
    allowed_indices: list[str],
) -> str | None:
    """Select the lowest valid refractive index offered by the lens to maximize Abbe clarity."""
    avail = lens.get("available_indices", [])
    category = lens.get("category", "")

    if category == "Myopia Control" and rx.is_pediatric_myopia:
        valid_std = [idx for idx in allowed_indices if idx in avail]
        if valid_std:
            return sorted(valid_std, key=float)[0]
        for safety_idx in ("1.59", "1.53"):
            if safety_idx in avail and rx.max_abs_sph <= 10.0:
                return safety_idx

    matching = [idx for idx in allowed_indices if idx in avail]
    if not matching:
        return None

    matching_sorted = sorted(matching, key=float)
    if rx.max_abs_sph <= 2.00 and rx.is_rimless_or_semi:
        for pref in ("1.53", "1.59", "1.60"):
            if pref in matching_sorted:
                return pref

    return matching_sorted[0]


def geometry_satisfies_requirement(lens_geometry: str, required_geometry: str) -> bool:
    if required_geometry == "Any":
        return True
    if required_geometry == "Aspheric":
        return lens_geometry in {"Aspheric", "Bi-Aspheric"}
    if required_geometry == "Bi-Aspheric":
        return lens_geometry == "Bi-Aspheric"
    return True


def filter_lenses_deterministically(
    rx: UserPrescription,
    all_lenses: list[dict[str, Any]],
) -> DeterministicFilterResult:
    min_idx, allowed_indices, req_geom, trace = determine_index_and_geometry_constraints(rx)

    condition_notes: list[str] = []
    for cond in rx.eye_conditions:
        if cond in EYE_CONDITIONS:
            condition_notes.append(f"{EYE_CONDITIONS[cond][0]}: {EYE_CONDITIONS[cond][1]}")

    if rx.needs_impact_safety:
        impact = [i for i in allowed_indices if i in {"1.53", "1.59", "1.60"}]
        if impact:
            allowed_indices = impact
            trace.append(
                "Ambliyopi / monoküler güvenlik kuralı: darbe dayanımlı materyaller (1.53 Trivex, 1.59 Polikarbonat, 1.60 MR-8) zorunlu tutuldu; mineral ve kırılgan camlar elendi."
            )
        else:
            trace.append(
                "Ambliyopi / monoküler güvenlik kuralı: mineral camlar elendi; yüksek diyoptri nedeniyle hekim/optisyen darbe güvenlik değerlendirmesi önerilir."
            )

    if rx.has_condition("keratoconus") or rx.has_condition("strabismus_prism"):
        trace.append(
            "Keratokonus / prizmatik düzeltme bildirildi: standart stok camlar elenerek bireysel FreeForm tasarımlar zorunlu tutuldu."
        )

    eliminate_stock = rx.requires_freeform
    if eliminate_stock:
        reasons = []
        if rx.max_abs_cyl >= 2.00:
            reasons.append(f"|CYL|={rx.max_abs_cyl:.2f} D ≥ 2.00 D")
        if rx.anisometropia_diff >= 1.50:
            reasons.append(f"Anizometropi={rx.anisometropia_diff:.2f} D ≥ 1.50 D")
        if reasons:
            trace.append(
                f"{' ve '.join(reasons)} tespit edildi: Standart stok camlar elenerek kişiselleştirilmiş FreeForm yüzey zorunlu tutuldu."
            )

    priority_categories: list[str] = []
    include_office = False

    if rx.is_pediatric_myopia:
        priority_categories.append("Myopia Control")
        trace.append(
            f"Pediatrik miyopi profili (Yaş={rx.age}, min SPH={rx.min_sph:.2f} D ≤ -0.50 D): Klinik çalışmalı Miyopi Kontrol camları en üst önceliğe alındı."
        )

    if rx.has_add:
        if rx.night_driving:
            priority_categories.extend(["Driving", "Progressive"])
        else:
            priority_categories.append("Progressive")
        trace.append(f"ADD=+{rx.max_add:.2f} D mevcut: Presbiyopi için Progresif seriler etkinleştirildi.")
        if rx.screen_hours >= 6.0:
            include_office = True
            priority_categories.append("Office")
            trace.append(
                f"Günlük ekran süresi={rx.screen_hours:.1f} saat (≥ 6 saat) ve ADD mevcut: Ergonomik yakın/orta alan için ek olarak Mesleki Ofis camları havuza dahil edildi."
            )
    else:
        trace.append(
            "ADD=0.00 D (yakın ilavesi yok): Tüm Progresif, Bifokal ve Ofis cam serileri kesin kural ile elendi."
        )
        if not rx.is_pediatric_myopia:
            if rx.night_driving:
                priority_categories.append("Driving")
            if rx.screen_hours >= 6.0 and 13 <= rx.age <= 45:
                priority_categories.append("Anti-Fatigue")
            priority_categories.append("Single Vision")
            if 4.0 <= rx.screen_hours < 6.0 and 13 <= rx.age <= 45:
                priority_categories.append("Anti-Fatigue")
        else:
            priority_categories.append("Single Vision")

    if rx.night_driving:
        trace.append(
            "Gece sürüşü aktif: Mezopik pupil optimizasyonlu Sürüş serileri ve düşük yansımalı AR kaplamalar önceliklendirildi."
        )
    if rx.wants_photochromic:
        trace.append(
            "Fotokromik / ışık duyarlılığı aktif: UV altında koyulaşıp iç mekânda şeffaflaşan fotokromik teknolojiler önceliklendirildi."
        )
    elif rx.wants_polarized:
        trace.append("Polarize güneş tercihi aktif: Polarize yansıma kesici dış mekân seçenekleri önceliklendirildi.")

    eligible: list[dict[str, Any]] = []
    for lens in all_lenses:
        rules = lens.get("prescription_rules", {})
        category = lens.get("category", "")
        design_type = rules.get("design_type", "FreeForm")
        lens_geom = rules.get("geometry", "Aspheric")

        if rules.get("is_mineral", False) and (rx.is_rimless_or_semi or rx.age < 18 or rx.needs_impact_safety):
            continue

        if not (rules.get("target_age_min", 0) <= rx.age <= rules.get("target_age_max", 99)):
            continue

        needs_add = is_multifocal_or_add_required(lens)
        if rx.has_add and not needs_add:
            continue
        if not rx.has_add and needs_add:
            continue
        if category == "Myopia Control" and not rx.is_pediatric_myopia:
            continue

        sph_min = float(rules.get("sph_min", -12.0))
        sph_max = float(rules.get("sph_max", 8.0))
        cyl_max_abs = abs(float(rules.get("cyl_max", -6.0)))
        if rx.min_sph < sph_min or rx.max_sph > sph_max:
            continue
        if rx.max_abs_cyl > cyl_max_abs:
            continue

        if eliminate_stock and design_type == "Stock":
            continue

        effective_geom = "Bi-Aspheric" if design_type == "FreeForm" and lens_geom == "Bi-Aspheric" else lens_geom
        if category != "Myopia Control" and not geometry_satisfies_requirement(effective_geom, req_geom):
            continue

        chosen_index = select_optimal_index_for_lens(lens, rx, allowed_indices)
        if chosen_index is None:
            continue

        annotated = dict(lens)
        annotated["_recommended_index"] = chosen_index
        eligible.append(annotated)

    return DeterministicFilterResult(
        required_min_index=min_idx,
        allowed_indices=allowed_indices,
        required_geometry=req_geom,
        eliminate_stock_lenses=eliminate_stock,
        priority_categories=list(dict.fromkeys(priority_categories)),
        include_office_companion=include_office,
        pediatric_myopia_priority=rx.is_pediatric_myopia,
        night_driving_priority=rx.night_driving,
        applied_rules_trace=trace,
        condition_notes=condition_notes,
        eligible_lenses=eligible,
    )
