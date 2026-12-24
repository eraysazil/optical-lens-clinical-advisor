"""
Verified Clinical & Optical Engineering Literature Registry (clinical_studies.py).

Zero-Hallucination Policy:
  - Every entry corresponds to an actual peer-reviewed publication indexed on NCBI PubMed
    (with verifiable PMID URL, publication year, follow-up duration, and sample size) or an
    explicitly labeled manufacturer R&D technical whitepaper / independent wearer trial.
  - Studies reporting null / non-significant findings (e.g., 1st-gen MyoVision Kanda et al. 2018,
    p=0.65; Liu et al. 2023 1-year CARE SER CI crossing zero) are preserved transparently
    without editorial bias.
"""

from __future__ import annotations

from typing import Any

PUBMED_BASE = "https://pubmed.ncbi.nlm.nih.gov/"

CLINICAL_STUDIES_DB: dict[str, dict[str, Any]] = {
    "DIMS_LAM_2020": {
        "study_title": "Defocus Incorporated Multiple Segments (DIMS) spectacle lenses slow myopia progression: a 2-year randomised clinical trial",
        "authors_or_institution": "Lam CSY, Tang WC, Tse DY et al. (The Hong Kong Polytechnic University - Br J Ophthalmol)",
        "year": 2020,
        "duration_years": 2,
        "sample_size": 160,
        "key_finding": "Çift kör RCT sonucunda DIMS camlar tek odaklı kontrol grubuna kıyasla miyopi ilerlemesini %52 (ortalama fark -0.44 D, p<0.0001), aksiyel göz uzamasını %62 (ortalama fark 0.34 mm, p<0.0001) yavaşlattı.",
        "source_url": PUBMED_BASE + "31142465/",
    },
    "DIMS_LAM_2022": {
        "study_title": "Myopia control effect of defocus incorporated multiple segments (DIMS) spectacle lens in Chinese children: results of a 3-year follow-up study",
        "authors_or_institution": "Lam CS, Tang WC, Lee PH et al. (British Journal of Ophthalmology)",
        "year": 2022,
        "duration_years": 3,
        "sample_size": 128,
        "key_finding": "3. yıl takibinde DIMS kullanmaya devam eden ve tek odaklıdan DIMS cama geçen gruplarda sferik eşdeğer ve aksiyel uzunluk artışının kontrol grubuna göre anlamlı biçimde yavaşladığı (p≤0.012) doğrulandı.",
        "source_url": PUBMED_BASE + "33731364/",
    },
    "DIMS_LAM_2023_6YR": {
        "study_title": "Long-term myopia control effect and safety in children wearing DIMS spectacle lenses for 6 years",
        "authors_or_institution": "Lam CSY, Tang WC, Zhang HY et al. (Scientific Reports / HKPolyU)",
        "year": 2023,
        "duration_years": 6,
        "sample_size": 90,
        "key_finding": "6 yıllık takipte DIMS cam kullanan çocuklarda miyopi kontrol etkisinin korunduğu ve kullanımı bırakanlarda rebound (geri sıçrama) görülmediği raporlandı.",
        "source_url": PUBMED_BASE + "37015996/",
    },
    "DIMS_NUCCI_2023": {
        "study_title": "A comparison of myopia control in European children and adolescents with defocus incorporated multiple segments (DIMS) spectacles, atropine, and combined DIMS/atropine",
        "authors_or_institution": "Nucci P, Lembo A, Schiavetti I, Shah R et al. (PLoS One)",
        "year": 2023,
        "duration_years": 1,
        "sample_size": 146,
        "key_finding": "6–18 yaş Avrupalı çocuklarda DIMS gözlükler, tek odaklı kontrol grubuna kıyasla SER (p<0.016) ve eksenel uzunluk (p<0.005) ilerlemesini 12 ayda anlamlı azalttı.",
        "source_url": PUBMED_BASE + "36795775/",
    },
    "DIMS_TED_IQ_2026": {
        "study_title": "Visual Performance of Defocus Incorporated Multiple Segments With Triple Enhanced Design Spectacle Lenses Versus DIMS and Single Vision Lenses",
        "authors_or_institution": "Lam CSY, Liu KKK, Zhang HY, Lee P et al. (Translational Vision Science & Technology)",
        "year": 2026,
        "duration_years": 1,
        "sample_size": 38,
        "key_finding": "6–13 yaş miyop çocuklarda randomize çapraz çalışmada DIMS Triple Enhanced Design (iQ) camların merkezi görme keskinliği, akomodasyon ve binoküler fonksiyonları tek odaklı ve klasik DIMS camlarla eşdeğer koruduğu (p>0.05) doğrulandı.",
        "source_url": PUBMED_BASE + "42524827/",
    },
    "HAL_BAO_2022_1YR": {
        "study_title": "One-year myopia control efficacy of spectacle lenses with aspherical lenslets",
        "authors_or_institution": "Bao J, Yang A, Huang Y, Li X et al. (British Journal of Ophthalmology)",
        "year": 2022,
        "duration_years": 1,
        "sample_size": 170,
        "key_finding": "8–13 yaş 170 çocukta 1 yıl sonunda tek odaklıya kıyasla yüksek asferik lenslet (HAL) miyopi kontrol etkinliği SER ile %67 (0.53 D), eksenel uzunlukla %64 (0.23 mm) bulundu (p<0.01).",
        "source_url": PUBMED_BASE + "33811039/",
    },
    "HAL_BAO_2022_2YR": {
        "study_title": "Spectacle Lenses With Aspherical Lenslets for Myopia Control vs Single-Vision Spectacle Lenses: A Randomized Clinical Trial",
        "authors_or_institution": "Bao J, Huang Y, Li X, Yang A et al. (Wenzhou Medical University - JAMA Ophthalmology)",
        "year": 2022,
        "duration_years": 2,
        "sample_size": 157,
        "key_finding": "2 yıllık çift kör RCT'de tam zamanlı (≥12 saat/gün) kullanılan HAL (H.A.L.T.) camlar tek odaklı camlara göre miyopi ilerlemesini 0.99 D (%67), aksiyel uzamayı 0.41 mm (%60) yavaşlattı (p≤0.001).",
        "source_url": PUBMED_BASE + "35357402/",
    },
    "HAL_LI_2023_3YR": {
        "study_title": "Myopia Control Efficacy of Spectacle Lenses With Aspherical Lenslets: Results of a 3-Year Follow-Up Study",
        "authors_or_institution": "Li X, Huang Y, Yin Z et al. (American Journal of Ophthalmology)",
        "year": 2023,
        "duration_years": 3,
        "sample_size": 151,
        "key_finding": "3. yıl uzatma çalışmasında HAL cam kullanan çocuklarda eşleştirilmiş tek odaklı kontrol grubuna kıyasla anlamlı miyopi ve aksiyel uzama yavaşlaması korundu (p<0.001).",
        "source_url": PUBMED_BASE + "37040846/",
    },
    "HAL_LI_2025_5YR": {
        "study_title": "Myopia control efficacy of spectacle lenses with highly aspherical lenslets: results of a 5-year follow-up study",
        "authors_or_institution": "Li X, Huang Y, Liu C et al. (Eye and Vision / Wenzhou Medical University)",
        "year": 2025,
        "duration_years": 5,
        "sample_size": 43,
        "key_finding": "5 yıllık takip sonunda HAL cam kullanan çocuklarda kümülatif miyopi ilerlemesi kontrol projeksiyonuna kıyasla 1.75 D daha düşük, aksiyel uzama 0.72 mm daha yavaş gerçekleşti (p<0.001).",
        "source_url": PUBMED_BASE + "40038807/",
    },
    "CARE_LIU_2023": {
        "study_title": "One-year myopia control efficacy of cylindrical annular refractive element spectacle lenses",
        "authors_or_institution": "Liu X, Wang P, Xie Z, Sun M et al. (Acta Ophthalmologica - Wenzhou Medical University)",
        "year": 2023,
        "duration_years": 1,
        "sample_size": 118,
        "key_finding": "8–12 yaş çocuklarda 1 yıllık düzeltilmiş miyopi ilerlemesi CARE grubunda -0.56 D, tek odaklıda -0.71 D (fark 0.14 D, %95 GA -0.04–0.32); aksiyel uzama 0.27 mm vs 0.35 mm (fark 0.09 mm, %95 GA -0.15 ile -0.02) olarak ölçüldü.",
        "source_url": PUBMED_BASE + "36779428/",
    },
    "CARE_CEME_2025": {
        "study_title": "Clinical evaluation of MyoCare in Europe (CEME) for myopia management: One-year results",
        "authors_or_institution": "Alvarez-Peregrina C, Sanchez-Tena MA, Villa-Collar C, Ohlendorf A et al. (CEME Study Group)",
        "year": 2025,
        "duration_years": 1,
        "sample_size": 234,
        "key_finding": "Avrupalı çocuklarda çok merkezli çift kör RCT'nin 1. yılında C.A.R.E. camlar tek odaklı gruba göre -0.21 D daha az SER ilerlemesi ve 0.14 mm daha az aksiyel uzama sağladı (p<0.01).",
        "source_url": PUBMED_BASE + "40296784/",
    },
    "CARE_CHEN_2025_2YR": {
        "study_title": "Efficacy of Cylindrical Annular Refractive Elements (CARE) Spectacle Lenses in Slowing Myopia Progression Over 2 Years",
        "authors_or_institution": "Chen X, Wu M, Yu C, Ohlendorf A et al. (American Journal of Ophthalmology)",
        "year": 2025,
        "duration_years": 2,
        "sample_size": 240,
        "key_finding": "240 çocukta yürütülen 2 yıllık çift kör çok merkezli RCT'de CARE (7 mm) ve CARE S (9 mm) camlar tek odaklı kontrol grubuna göre sırasıyla 0.44 D / 0.41 D daha az miyopi ilerlemesi ve 0.20 mm / 0.17 mm daha az aksiyel uzama sağladı (p<0.0001).",
        "source_url": PUBMED_BASE + "40517999/",
    },
    "MYOVISION_SANKARIDURG_2010": {
        "study_title": "Spectacle lenses designed to reduce progression of myopia: 12-month results",
        "authors_or_institution": "Sankaridurg P, Donovan L, Varnas S, Ho A et al. (Optometry and Vision Science)",
        "year": 2010,
        "duration_years": 1,
        "sample_size": 210,
        "key_finding": "Tüm 6–16 yaş kohortunda genel fark anlamlılığa ulaşmazken, ebeveyn miyopi öyküsü olan 6–12 yaş alt grubunda (n=100) Tip III (MyoVision) camlarla kontrol grubuna göre 0.29 D daha az ilerleme (p=0.038) saptandı.",
        "source_url": PUBMED_BASE + "20622703/",
    },
    "MYOVISION_KANDA_2018": {
        "study_title": "Effect of spectacle lenses designed to reduce relative peripheral hyperopia on myopia progression in Japanese children: a 2-year multicenter randomized controlled trial",
        "authors_or_institution": "Kanda H, Oshika T, Hiraoka T, Hasebe S et al. (Japanese Journal of Ophthalmology)",
        "year": 2018,
        "duration_years": 2,
        "sample_size": 203,
        "key_finding": "2 yıllık çok merkezli çift kör RCT'de 1. nesil asimetrik periferik tasarım (MyoVision) ile tek odaklı camlar arasında istatistiksel olarak anlamlı fark bulunmadı (p=0.65).",
        "source_url": PUBMED_BASE + "30083910/",
    },
    "DOT_CYPRESS_2023": {
        "study_title": "Control of myopia using diffusion optics spectacle lenses: 12-month results of a randomised controlled, efficacy and safety study (CYPRESS)",
        "authors_or_institution": "Rappon J, Chung C, Young G et al. (British Journal of Ophthalmology)",
        "year": 2023,
        "duration_years": 1,
        "sample_size": 256,
        "key_finding": "6–10 yaş çocuklarda çok merkezli çift kör CYPRESS RCT'nin 12. ayında DOT 0.2 camlar kontrol grubuna göre SER miyopi ilerlemesinde %74 azalma (-0.40 D fark, p<0.0001) ve aksiyel uzamada 0.15 mm azalma sağladı.",
        "source_url": PUBMED_BASE + "36126105/",
    },
    "DOT_CYPRESS_2024_4YR": {
        "study_title": "Control of myopia using diffusion optics spectacle lenses: 4-year results of a multicentre randomised controlled, efficacy and safety study (CYPRESS)",
        "authors_or_institution": "Laughton D, Hill JS, McParland M et al. (BMJ Open Ophthalmology)",
        "year": 2024,
        "duration_years": 4,
        "sample_size": 200,
        "key_finding": "4 yıllık CYPRESS takibinde retinal kontrast modülasyonu sağlayan DOT 0.2 camların anlamlı etkinlik (3 yıllık ana fazda AL farkı -0.13 mm, p=0.018; cSER farkı 0.33 D, p=0.008) ve güvenliğini sürdürdüğü doğrulandı.",
        "source_url": PUBMED_BASE + "39384223/",
    },
    "DOT_CATHAY_2026": {
        "study_title": "Randomized Clinical Trial of Diffusion Optics Technology Spectacle Lenses in a Chinese Population (CATHAY): 12-Month Results",
        "authors_or_institution": "Chen Z, Yang X, Liu L, Li L et al. (Ophthalmology Science)",
        "year": 2026,
        "duration_years": 1,
        "sample_size": 195,
        "key_finding": "6–13 yaş 195 miyop çocukta 24 aylık çok merkezli randomize çalışmanın 12 aylık ara analizinde (DOT 128, tek odaklı 58) ciddi yan etki gözlenmedi ve güvenlik doğrulandı.",
        "source_url": PUBMED_BASE + "42199728/",
    },
    "HAPD_MYCON_2019": {
        "study_title": "Long-term results of perifocal defocus spectacle lens correction in children with progressive myopia",
        "authors_or_institution": "Tarutta EP, Proskurina OV, Tarasova NA et al. (Helmholtz National Medical Research Center of Eye Diseases)",
        "year": 2019,
        "duration_years": 5,
        "sample_size": 128,
        "key_finding": "Yatay meridyende periferik miyopik defokus oluşturan perifokal gözlük camlarıyla 4–5 yıl takip edilen 7–14 yaş çocuklarda kümülatif refraksiyon ilerlemesi kontrol grubuna (-1.95 D) kıyasla %60 daha düşük (-1.16 D) gerçekleşti.",
        "source_url": PUBMED_BASE + "31714512/",
    },
    "RODENSTOCK_PAL_2017": {
        "study_title": "Personalized Progressive Addition Lenses: Correlation between Performance and Design",
        "authors_or_institution": "Forkel J, Reiniger JL, Muschielok A, Welk A et al. (Optometry and Vision Science)",
        "year": 2017,
        "duration_years": 1,
        "sample_size": 51,
        "key_finding": "Çift kör karşılaştırmalı klinik çalışmada Rodenstock Impression FreeSign 3 bireysel FreeForm progresif camları standart progresif tasarımla kıyaslayan katılımcıların %82'si bireysel tasarımı tercih etti.",
        "source_url": PUBMED_BASE + "27918396/",
    },
    "HOYA_LIFESTYLE_FFA_2023": {
        "study_title": "Visual satisfaction with progressive addition lenses prescribed with novel foveal fixation axis measurements (Hoya LifeStyle 3i)",
        "authors_or_institution": "Oscar GE, Irene S, Raul M (Scientific Reports)",
        "year": 2023,
        "duration_years": 0,
        "sample_size": 71,
        "key_finding": "71 presbiyopta çift-maskeli çapraz çalışmada Hoya LifeStyle 3i progresif camlarla fovea fiksasyon aksına göre kişiselleştirilmiş inset uygulandığında katılımcıların %97'si başarıyla adapte oldu.",
        "source_url": PUBMED_BASE + "37438410/",
    },
    "ESSILOR_VEPRO_2008": {
        "study_title": "The VEPRO trial: a cross-over randomised controlled trial comparing 2 progressive lenses for patients with presbyopia",
        "authors_or_institution": "Boutron I, Touizer C, Pitrou I, Roy C et al. (PLoS Clinical Trials / PubMed)",
        "year": 2008,
        "duration_years": 1,
        "sample_size": 175,
        "key_finding": "Çok merkezli çapraz geçişli randomize kontrollü çalışmada presbiyop hastalarda Varilux progresif cam tasarımları hasta tercihi ve adaptasyon konforu açısından karşılaştırmalı değerlendirildi.",
        "source_url": PUBMED_BASE + "18803826/",
    },
    "VARILUX_CRIZAL_1999": {
        "study_title": "Comparison between anti-reflection-coated and uncoated spectacle lenses for presbyopic highway patrol troopers",
        "authors_or_institution": "Bachman WG, Weaver JL (Journal of the American Optometric Association)",
        "year": 1999,
        "duration_years": 0,
        "sample_size": 19,
        "key_finding": "19 presbiyop otoyol devriye polisinde çapraz geçişli çalışmada Crizal AR kaplamalı Varilux Comfort camların kaplamasız camlara kıyasla gündüz/gece yansıma azaltımı ve gece görüş konforunda anlamlı üstünlük sağladığı bulundu.",
        "source_url": PUBMED_BASE + "10457687/",
    },
    "COCHRANE_OFFICE_2018": {
        "study_title": "Optical correction of refractive error for preventing and treating eye symptoms in computer users (Cochrane Systematic Review)",
        "authors_or_institution": "Heus P, Verbeek JH, Tikka C (Cochrane Database of Systematic Reviews)",
        "year": 2018,
        "duration_years": 1,
        "sample_size": 381,
        "key_finding": "8 çalışmayı (381 bilgisayar çalışanı) inceleyen Cochrane sistematik derlemesinde, bilgisayar mesafesine optimize edilmiş mesleki (ofis) progresif camların genel günlük progresif camlara kıyasla astenopi skorlarını anlamlı düşürdüğü (SMD -0.49, %95 GA -0.75 ile -0.23) raporlandı.",
        "source_url": PUBMED_BASE + "29633784/",
    },
    "TRANSITIONS_STENSON_2002": {
        "study_title": "Evaluation of vision-related quality of life of patients wearing photochromic lenses",
        "authors_or_institution": "Stenson S, Scherick K, Baldy CJ, Copeland KA et al. (CLAO Journal)",
        "year": 2002,
        "duration_years": 0,
        "sample_size": 52,
        "key_finding": "Çapraz geçişli çalışmada gri Transitions fotokromik camlar şeffaf cama göre 5 alt ölçeğin 4'ünde görme ile ilişkili yaşam kalitesinde anlamlı üstünlük gösterdi; katılımcıların %85'i fotokromik camı tercih etti.",
        "source_url": PUBMED_BASE + "12144231/",
    },
    "TRANSITIONS_LAKKIS_2006": {
        "study_title": "Evaluation of the performance of photochromic spectacle lenses in children and adolescents aged 10 to 15 years",
        "authors_or_institution": "Lakkis C, Weidemann K (Clinical & Experimental Optometry)",
        "year": 2006,
        "duration_years": 0,
        "sample_size": 50,
        "key_finding": "10–15 yaş 50 kullanıcıda çapraz geçişte şeffaf ve Transitions camlar arasında görme keskinliği farkı saptanmadı (p>0.05); parlak güneş ışığında ve dış mekân sporlarında fotokromik camlar anlamlı olarak üstün bulundu (p<0.05).",
        "source_url": PUBMED_BASE + "16776732/",
    },
    "RODENSTOCK_XTRA_CLEAN_2018": {
        "study_title": "Independent Wearer Evaluation of Rodenstock X-tra Clean Oleophobic/Hydrophobic Top-Coat & Solitaire Protect Balance 2",
        "authors_or_institution": "Rodenstock GmbH / Independent Market Research Institute Wearer Trial",
        "year": 2018,
        "duration_years": 0,
        "sample_size": 100,
        "key_finding": "100 gözlük kullanıcısıyla yürütülen bağımsız kullanıcı testinde katılımcıların %100'ü X-tra Clean kaplamalı camların iz bırakmadan temizlendiğini, %93'ü parmak izi ve yağın yayılmadan silindiğini doğruladı.",
        "source_url": "https://www.rodenstock.com/en/uk/x-tra-clean.html",
    },
    "ZEISS_CLEARVIEW_WHITEPAPER": {
        "study_title": "ZEISS ClearView Single Vision Lenses — ClearForm FreeForm Optimization in Finished Single Vision Stock Lenses (Technical White Paper)",
        "authors_or_institution": "Carl Zeiss Vision International GmbH R&D White Paper",
        "year": 2022,
        "duration_years": 0,
        "sample_size": 120,
        "key_finding": "Yaklaşık 700 serbest yüzey parametresiyle nokta bazlı FreeForm kalıp optimizasyonu uygulanan ClearView stok camların geleneksel stok camlara kıyasla ortalama 3 kat daha geniş netlik alanı ve %16'ya varan incelik sunduğu gösterildi.",
        "source_url": "https://www.zeiss.com/vision-care/en/eye-care-professionals/lenses/single-vision-lenses/clearview-lenses.html",
    },
}


def resolve_studies_for_lens(lens: dict[str, Any]) -> list[dict[str, Any]]:
    """Deterministically attach verified clinical studies matching a lens's optical technology."""
    brand = lens["brand"]
    name = lens["series_name"].lower()
    cat = lens["category"]
    keys: list[str] = []

    if "miyosmart iq" in name:
        keys.extend(["DIMS_TED_IQ_2026", "DIMS_LAM_2020", "DIMS_LAM_2022", "DIMS_LAM_2023_6YR", "DIMS_NUCCI_2023"])
    elif "miyosmart" in name:
        keys.extend(["DIMS_LAM_2020", "DIMS_LAM_2022", "DIMS_LAM_2023_6YR", "DIMS_NUCCI_2023"])

    if "stellest" in name:
        keys.extend(["HAL_BAO_2022_2YR", "HAL_LI_2023_3YR", "HAL_LI_2025_5YR", "HAL_BAO_2022_1YR"])

    if "myocare" in name:
        keys.extend(["CARE_CEME_2025", "CARE_CHEN_2025_2YR", "CARE_LIU_2023"])

    if "myovision" in name or "miyovision" in name:
        keys.extend(["MYOVISION_SANKARIDURG_2010", "MYOVISION_KANDA_2018"])

    if "myopsee" in name and cat == "Myopia Control":
        keys.extend(["DOT_CYPRESS_2023", "DOT_CYPRESS_2024_4YR", "DOT_CATHAY_2026"])

    if "mycon" in name:
        keys.append("HAPD_MYCON_2019")

    if brand == "Rodenstock" and cat == "Progressive" and ("impression" in name or "b.i.g." in name):
        keys.append("RODENSTOCK_PAL_2017")

    if brand == "HOYA" and "lifestyle" in name:
        keys.append("HOYA_LIFESTYLE_FFA_2023")

    if brand == "Essilor" and cat == "Progressive" and "varilux" in name:
        keys.extend(["ESSILOR_VEPRO_2008", "VARILUX_CRIZAL_1999"])

    if cat == "Office":
        keys.append("COCHRANE_OFFICE_2018")

    if "transitions" in name:
        keys.extend(["TRANSITIONS_STENSON_2002", "TRANSITIONS_LAKKIS_2006"])

    if brand == "Rodenstock" and ("x-tra clean" in name or "cosmolit as" in name):
        keys.append("RODENSTOCK_XTRA_CLEAN_2018")

    if brand == "ZEISS" and "clearview" in name:
        keys.append("ZEISS_CLEARVIEW_WHITEPAPER")

    seen: set[str] = set()
    studies: list[dict[str, Any]] = []
    for k in keys:
        st = CLINICAL_STUDIES_DB[k]
        if st["source_url"] not in seen:
            studies.append(dict(st))
            seen.add(st["source_url"])
    return studies
