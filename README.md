# OpticEvidence — Açık Kaynak Optik Cam Literatür Araştırma & Deterministik Reçete Motoru

**OpticEvidence**, global ve bölgesel optik cam üreticilerinin cam gruplarını, kırılma indekslerini, yüzey mimarilerini ve **PubMed / Cochrane** üzerinde indekslenen hakemli klinik çalışmalarını yapısal bir veritabanında birleştiren; göz reçetesi parametrelerine göre **ticari fiyat, segmentasyon veya marka yanlılığı olmaksızın** deterministik optik fizik kurallarıyla analiz sunan açık kaynaklı bir karar destek projesidir.

---

## Temel İlkeler

1. **Sıfır Ticari Yönlendirme:** Sistemde hiçbir fiyat verisi, bütçe segmentasyonu veya marka önceliklendirmesi/dışlaması yer almaz. Sıralama yalnızca optometrik fizik uyumu ve hakemli klinik kanıt metriklerine (çalışma sayısı, takip yılı, örneklem büyüklüğü) dayanır.
2. **Sıfır Halüsinasyon (Zero-Hallucination Clinical Evidence):** Yalnızca gerçek PubMed PMID bağlantısına veya resmi Ar-Ge teknik dokümanına sahip çalışmalar `clinical_evidence` alanına eklenir (anlamlı fark bulunmayan negatif RCT sonuçları dahil şeffaf biçimde korunur). Klinik müdahale çalışması bulunmayan seriler yalnızca doğrulanmış optik mühendislik parametreleriyle raporlanır.
3. **Deterministik Optometrik Kural Motoru:** Kırılma indeksi, yüzey geometrisi (Sferik / Asferik / Bi-Asferik / FreeForm), çerçeve montaj dayanımı (Tam / Yarım-Nylor / Faset) ve presbiyopi (`ADD`) ayrımları kesin matematiksel kurallarla filtrelenir.

---

## Kapsanan Üreticiler ve Cam Grupları (14 Üretici · 434 Seri)

- **Üreticiler:** ZEISS, HOYA, Essilor, Rodenstock, SEIKO, Nikon, Optiswiss, Kodak, Fuji, VisionArt, ClearVision, Merve Optik, MultiFree, Tora.
- **6 Ana Cam Grubu:**
  - `Single Vision` (Tek Odaklı — Stok Sferik/Asferik & Bireysel FreeForm)
  - `Anti-Fatigue` (Akomodasyon Destekli Dijital Tek Odaklı)
  - `Office` (Mesleki / Yakın-Orta Mesafe Ofis Camları)
  - `Progressive` (Çok Odaklı Progresif & Bifokal)
  - `Myopia Control` (Pediatrik Miyopi Kontrol — D.I.M.S., H.A.L.T., C.A.R.E., DOT, HAPD)
  - `Driving` (Mezopik Pupil & Parlama Kontrollü Sürüş / Fotokromik / Polarize)

---

## Proje Mimarisi

```text
optical-lens-clinical-advisor/
├── research_agent/
│   ├── pubmed_client.py          # NCBI Entrez PubMed & Semantic Scholar API istemcisi
│   ├── brand_literature_scan.py  # Üretici ve optik teknoloji aileleri için PubMed tarayıcı
│   ├── clinical_studies.py       # Doğrulanmış PubMed PMID klinik çalışma kayıtları
│   └── build_database.py         # Şema doğrulayıcı ve JSON + SQLite veritabanı kurucu
├── data/
│   ├── raw/                      # Ham PubMed önbelleği ve teknik katalog spesifikasyonları
│   ├── lenses_master.json        # Yapısal ana katalog (434 seri)
│   └── lenses.db                 # İlişkisel SQLite veritabanı (lenses + clinical_evidence)
├── engine/
│   ├── prescription_rules.py     # Deterministik optometrik fizik ve materyal filtre motoru
│   └── recommender.py            # Tarafsız klinik kanıt ve optik uyum sıralayıcı
├── app/
│   ├── server.py                 # FastAPI REST API + Statik SPA sunucusu
│   └── src/App.jsx               # React + Tailwind v4 bilimsel karşılaştırma arayüzü
└── tests/
    ├── test_prescription_engine.py
    └── test_api_server.py
```

---

## Kurulum ve Çalıştırma

### 1. Python Ortamı ve Veritabanı İnşası
```bash
python -m venv .venv
# Windows:
.\.venv\Scripts\activate
# macOS / Linux:
# source .venv/bin/activate

pip install -r requirements.txt

# Veritabanını sıfırdan doğrulayıp oluşturmak için (isteğe bağlı, hazır data/ dahildir):
python -m research_agent.build_database
```

### 2. Testleri Çalıştırma
```bash
pytest -v
```

### 3. Web Arayüzünü ve API Sunucusunu Başlatma
Derlenmiş arayüz `app/dist/` içinde hazır gelir; doğrudan FastAPI ile başlatabilirsiniz:
```bash
uvicorn app.server:app --host 127.0.0.1 --port 8000
```
Tarayıcıda `http://127.0.0.1:8000` adresini açın.

*(Arayüz kaynak kodunda değişiklik yapmak isterseniz: `cd app && npm install && npm run build`)*

---

## Tıbbi Uyarı

> Bu sistem optik ürün ve klinik literatür bilgilendirmesi amaçlıdır; tıbbi teşhis yerine geçmez. Nihai göz muayenesi göz hastalıkları uzmanı hekim, odak ölçümü ve montaj yetkili optisyen tarafından yapılmalıdır.

## Lisans

[MIT License](LICENSE)
