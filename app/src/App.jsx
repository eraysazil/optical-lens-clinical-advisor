import React, { useState, useEffect } from 'react';
import {
  AlertTriangle,
  Award,
  BookOpen,
  Car,
  CheckCircle2,
  Database,
  ExternalLink,
  Eye,
  FileText,
  Layers,
  Monitor,
  Search,
  ShieldCheck,
  SlidersHorizontal,
  Sparkles,
  Sun,
  Upload,
} from 'lucide-react';

const PRESET_SCENARIOS = [
  {
    id: 'pediatric',
    label: 'Pediatrik Miyopi Kontrolü (10 Yaş)',
    rx: {
      right_eye: { sph: -2.5, cyl: -0.5, ax: 180, add: 0 },
      left_eye: { sph: -2.25, cyl: -0.25, ax: 175, add: 0 },
      age: 10,
      frame_type: 'Tam',
      screen_hours: 3.5,
      night_driving: false,
      light_preference: 'clear',
      eye_conditions: [],
      brand_filter: 'ALL',
    },
  },
  {
    id: 'progressive_daily',
    label: 'Uzak + Yakın Presbiyop (Progresif)',
    rx: {
      right_eye: { sph: -1.75, cyl: -0.5, ax: 90, add: 2.0 },
      left_eye: { sph: -1.5, cyl: -0.5, ax: 90, add: 2.0 },
      age: 51,
      frame_type: 'Tam',
      screen_hours: 4.0,
      night_driving: false,
      light_preference: 'clear',
      eye_conditions: [],
      brand_filter: 'ALL',
    },
  },
  {
    id: 'office_presbyope',
    label: 'Ofis & Yoğun Ekran Presbiyop',
    rx: {
      right_eye: { sph: 1.25, cyl: -0.5, ax: 90, add: 2.0 },
      left_eye: { sph: 1.5, cyl: -0.5, ax: 90, add: 2.0 },
      age: 52,
      frame_type: 'Tam',
      screen_hours: 8.5,
      night_driving: false,
      light_preference: 'clear',
      eye_conditions: [],
      brand_filter: 'ALL',
    },
  },
  {
    id: 'photochromic',
    label: 'Fotokromik & Işık Duyarlılığı',
    rx: {
      right_eye: { sph: -2.0, cyl: -0.5, ax: 180, add: 0 },
      left_eye: { sph: -1.75, cyl: -0.25, ax: 175, add: 0 },
      age: 37,
      frame_type: 'Tam',
      screen_hours: 4.5,
      night_driving: false,
      light_preference: 'photochromic',
      eye_conditions: ['photophobia'],
      brand_filter: 'ALL',
    },
  },
  {
    id: 'astigmatism',
    label: 'Yüksek Astigmat (FreeForm)',
    rx: {
      right_eye: { sph: -3.25, cyl: -2.75, ax: 95, add: 0 },
      left_eye: { sph: -3.0, cyl: -2.25, ax: 85, add: 0 },
      age: 29,
      frame_type: 'Tam',
      screen_hours: 5.5,
      night_driving: false,
      light_preference: 'clear',
      eye_conditions: [],
      brand_filter: 'ALL',
    },
  },
  {
    id: 'night_driver',
    label: 'Gece Sürüşü (-4.75 D)',
    rx: {
      right_eye: { sph: -4.5, cyl: -0.75, ax: 180, add: 0 },
      left_eye: { sph: -4.75, cyl: -0.5, ax: 170, add: 0 },
      age: 36,
      frame_type: 'Tam',
      screen_hours: 3.0,
      night_driving: true,
      light_preference: 'clear',
      eye_conditions: [],
      brand_filter: 'ALL',
    },
  },
  {
    id: 'rimless_low',
    label: 'Faset Çerçeve Güvenlik',
    rx: {
      right_eye: { sph: -1.5, cyl: -0.25, ax: 180, add: 0 },
      left_eye: { sph: -1.25, cyl: 0.0, ax: 0, add: 0 },
      age: 31,
      frame_type: 'Faset/Çerçevesiz',
      screen_hours: 4.5,
      night_driving: false,
      light_preference: 'clear',
      eye_conditions: [],
      brand_filter: 'ALL',
    },
  },
];

export default function App() {
  const [activeTab, setActiveTab] = useState('advisor');
  const [rxForm, setRxForm] = useState(PRESET_SCENARIOS[0].rx);
  const [activePreset, setActivePreset] = useState('pediatric');
  const [result, setResult] = useState(null);
  const [catalog, setCatalog] = useState(null);
  const [eyeConditionList, setEyeConditionList] = useState([]);
  const [loading, setLoading] = useState(false);
  const [ocrStatus, setOcrStatus] = useState('');

  // Public Catalog Explorer Filters
  const [brandFilter, setBrandFilter] = useState('ALL');
  const [categoryFilter, setCategoryFilter] = useState('ALL');
  const [onlyWithEvidence, setOnlyWithEvidence] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');

  const runAnalysis = async (payload = rxForm) => {
    setLoading(true);
    try {
      const resp = await fetch('/api/recommend', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      const data = await resp.json();
      setResult(data);
    } catch (err) {
      console.error('Analiz hatası:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    runAnalysis(PRESET_SCENARIOS[0].rx);
    fetch('/api/eye-conditions')
      .then((r) => r.json())
      .then((d) => setEyeConditionList(d))
      .catch(() => {});
    fetch('/api/catalog')
      .then((r) => r.json())
      .then((d) => setCatalog(d))
      .catch(() => {});
  }, []);

  const updateEye = (eyeKey, field, val) => {
    setActivePreset('');
    const num = field === 'ax' ? parseInt(val || '0', 10) : parseFloat(val || '0');
    setRxForm((prev) => ({
      ...prev,
      [eyeKey]: {
        ...prev[eyeKey],
        [field]: Number.isNaN(num) ? 0 : num,
      },
    }));
  };

  const handlePresetClick = (preset) => {
    setActivePreset(preset.id);
    const merged = { ...preset.rx, brand_filter: rxForm.brand_filter };
    setRxForm(merged);
    runAnalysis(merged);
  };

  const handlePhotoUpload = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setOcrStatus('Reçete görseli OCR ile okunuyor...');
    try {
      const Tesseract = await import('tesseract.js');
      const {
        data: { text },
      } = await Tesseract.recognize(file, 'eng');
      const parseResp = await fetch('/api/parse-prescription-text', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ raw_text: text }),
      });
      const parsed = await parseResp.json();
      if (parsed.detected) {
        const nextRx = {
          ...rxForm,
          right_eye: parsed.right_eye,
          left_eye: parsed.left_eye,
        };
        setRxForm(nextRx);
        setActivePreset('');
        setOcrStatus('Reçete diyoptri değerleri forma aktarıldı.');
        runAnalysis(nextRx);
      } else {
        setOcrStatus('Standart OD/OS satırı seçilemedi; lütfen değerleri manuel kontrol ediniz.');
      }
    } catch {
      setOcrStatus('Görsel okunamadı; lütfen reçete değerlerini manuel giriniz.');
    }
  };

  const filteredCatalog =
    catalog?.lenses?.filter((l) => {
      if (brandFilter !== 'ALL' && l.brand !== brandFilter) return false;
      if (categoryFilter !== 'ALL' && l.category !== categoryFilter) return false;
      if (onlyWithEvidence && (!l.clinical_evidence || l.clinical_evidence.length === 0)) {
        return false;
      }
      if (searchQuery.trim()) {
        const q = searchQuery.toLowerCase();
        const hay = `${l.brand} ${l.series_name} ${l.core_technology} ${l.available_indices.join(' ')} ${l.coatings.join(' ')}`.toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    }) || [];

  const brandCounts = {};
  catalog?.lenses?.forEach((l) => {
    brandCounts[l.brand] = (brandCounts[l.brand] || 0) + 1;
  });

  return (
    <div className="min-h-screen flex flex-col bg-slate-50 text-slate-900">
      <header className="bg-white border-b border-slate-200 sticky top-0 z-20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 py-4 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-slate-900 text-white flex items-center justify-center">
              <Eye className="w-5 h-5" />
            </div>
            <div>
              <h1 className="text-lg font-semibold tracking-tight text-slate-900">
                OpticEvidence — Açık Kaynak Optik Cam &amp; Klinik Reçete Motoru
              </h1>
              <p className="text-xs text-slate-500">
                {catalog?.brands?.length || 14} Üretici • {catalog?.total_lenses || 434} Optik Cam Serisi •{' '}
                {catalog?.verified_clinical_links || 176} Doğrulanmış PubMed / Klinik Literatür Eşleşmesi
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2 bg-slate-100 p-1 rounded-xl self-start sm:self-auto">
            <button
              type="button"
              onClick={() => setActiveTab('advisor')}
              className={`px-3.5 py-1.5 rounded-lg text-xs font-medium transition flex items-center gap-1.5 cursor-pointer ${
                activeTab === 'advisor'
                  ? 'bg-white text-slate-900 shadow-xs'
                  : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              <Sparkles className="w-3.5 h-3.5" />
              Deterministik Reçete Analizi
            </button>
            <button
              type="button"
              onClick={() => setActiveTab('database')}
              className={`px-3.5 py-1.5 rounded-lg text-xs font-medium transition flex items-center gap-1.5 cursor-pointer ${
                activeTab === 'database'
                  ? 'bg-white text-slate-900 shadow-xs'
                  : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              <Database className="w-3.5 h-3.5" />
              Cam Grupları &amp; Klinik Veritabanı ({catalog?.total_lenses || 434})
            </button>
          </div>
        </div>
      </header>

      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 py-6 space-y-6">
        {activeTab === 'advisor' ? (
          <>
            {/* Quick Clinical Scenarios */}
            <section className="bg-white rounded-2xl border border-slate-200 p-4 shadow-2xs">
              <div className="flex flex-wrap items-center justify-between gap-2 mb-3">
                <span className="text-xs font-semibold uppercase tracking-wider text-slate-500 flex items-center gap-1.5">
                  <SlidersHorizontal className="w-3.5 h-3.5" />
                  Örnek Klinik Reçete Senaryoları
                </span>
                <label className="inline-flex items-center gap-1.5 text-xs font-medium text-slate-800 bg-slate-100 hover:bg-slate-200 border border-slate-300 px-3 py-1.5 rounded-lg cursor-pointer transition">
                  <Upload className="w-3.5 h-3.5" />
                  Reçete Görseli Yükle (OCR)
                  <input
                    type="file"
                    accept="image/*"
                    onChange={handlePhotoUpload}
                    className="hidden"
                  />
                </label>
              </div>

              <div className="flex flex-wrap gap-2">
                {PRESET_SCENARIOS.map((p) => (
                  <button
                    key={p.id}
                    type="button"
                    onClick={() => handlePresetClick(p)}
                    className={`px-3 py-1.5 rounded-lg text-xs font-medium border transition cursor-pointer ${
                      activePreset === p.id
                        ? 'bg-slate-900 text-white border-slate-900'
                        : 'bg-slate-50 text-slate-700 border-slate-200 hover:bg-slate-100'
                    }`}
                  >
                    {p.label}
                  </button>
                ))}
              </div>
              {ocrStatus && (
                <p className="mt-2.5 text-xs text-slate-700 bg-slate-100 border border-slate-200 rounded-lg px-3 py-1.5">
                  {ocrStatus}
                </p>
              )}
            </section>

            {/* Prescription Form */}
            <section className="bg-white rounded-2xl border border-slate-200 p-5 shadow-2xs">
              <form
                onSubmit={(e) => {
                  e.preventDefault();
                  runAnalysis(rxForm);
                }}
                className="space-y-6"
              >
                <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
                  <div className="lg:col-span-7 space-y-3">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <h2 className="text-sm font-semibold text-slate-800 flex items-center gap-2">
                        <FileText className="w-4 h-4 text-slate-500" />
                        Refraksiyon Değerleri (Diyoptri)
                      </h2>

                      <select
                        value={rxForm.brand_filter || 'ALL'}
                        onChange={(e) => {
                          const next = { ...rxForm, brand_filter: e.target.value };
                          setRxForm(next);
                          runAnalysis(next);
                        }}
                        className="px-2.5 py-1 border border-slate-300 rounded-lg text-xs bg-slate-50 font-medium"
                      >
                        <option value="ALL">Tüm Üreticiler (Tarafsız Karşılaştırma)</option>
                        {catalog?.brands?.map((b) => (
                          <option key={b} value={b}>
                            Sadece {b}
                          </option>
                        ))}
                      </select>
                    </div>

                    <div className="overflow-x-auto border border-slate-200 rounded-xl">
                      <table className="w-full text-sm">
                        <thead className="bg-slate-50 text-xs text-slate-500 uppercase">
                          <tr>
                            <th className="py-2.5 px-3 text-left font-semibold">Göz</th>
                            <th className="py-2.5 px-3 text-left font-semibold">SPH</th>
                            <th className="py-2.5 px-3 text-left font-semibold">CYL</th>
                            <th className="py-2.5 px-3 text-left font-semibold">AX (°)</th>
                            <th className="py-2.5 px-3 text-left font-semibold">ADD</th>
                          </tr>
                        </thead>
                        <tbody className="divide-y divide-slate-200">
                          {[
                            { key: 'right_eye', label: 'Sağ Göz (OD)' },
                            { key: 'left_eye', label: 'Sol Göz (OS)' },
                          ].map((row) => (
                            <tr key={row.key}>
                              <td className="py-2.5 px-3 font-medium text-slate-800 whitespace-nowrap">
                                {row.label}
                              </td>
                              <td className="py-2 px-2">
                                <input
                                  type="number"
                                  step="0.25"
                                  min="-20"
                                  max="12"
                                  value={rxForm[row.key].sph}
                                  onChange={(e) => updateEye(row.key, 'sph', e.target.value)}
                                  className="w-24 px-2.5 py-1.5 border border-slate-300 rounded-lg text-sm"
                                />
                              </td>
                              <td className="py-2 px-2">
                                <input
                                  type="number"
                                  step="0.25"
                                  min="-6"
                                  max="6"
                                  value={rxForm[row.key].cyl}
                                  onChange={(e) => updateEye(row.key, 'cyl', e.target.value)}
                                  className="w-24 px-2.5 py-1.5 border border-slate-300 rounded-lg text-sm"
                                />
                              </td>
                              <td className="py-2 px-2">
                                <input
                                  type="number"
                                  step="1"
                                  min="0"
                                  max="180"
                                  value={rxForm[row.key].ax}
                                  onChange={(e) => updateEye(row.key, 'ax', e.target.value)}
                                  className="w-20 px-2.5 py-1.5 border border-slate-300 rounded-lg text-sm"
                                />
                              </td>
                              <td className="py-2 px-2">
                                <input
                                  type="number"
                                  step="0.25"
                                  min="0"
                                  max="4.0"
                                  value={rxForm[row.key].add}
                                  onChange={(e) => updateEye(row.key, 'add', e.target.value)}
                                  className="w-24 px-2.5 py-1.5 border border-slate-300 rounded-lg text-sm"
                                />
                              </td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </div>

                  <div className="lg:col-span-5 grid grid-cols-2 gap-3 content-start">
                    <div>
                      <label className="block text-xs font-medium text-slate-600 mb-1">Yaş</label>
                      <input
                        type="number"
                        min="5"
                        max="100"
                        value={rxForm.age}
                        onChange={(e) => {
                          setActivePreset('');
                          setRxForm({ ...rxForm, age: parseInt(e.target.value || '30', 10) });
                        }}
                        className="w-full px-3 py-1.5 border border-slate-300 rounded-lg text-sm"
                      />
                    </div>

                    <div>
                      <label className="block text-xs font-medium text-slate-600 mb-1">
                        Çerçeve Tipi
                      </label>
                      <select
                        value={rxForm.frame_type}
                        onChange={(e) => {
                          setActivePreset('');
                          setRxForm({ ...rxForm, frame_type: e.target.value });
                        }}
                        className="w-full px-3 py-1.5 border border-slate-300 rounded-lg text-sm bg-white"
                      >
                        <option value="Tam">Tam Çerçeve</option>
                        <option value="Yarım/Nylor">Yarım / Nylor</option>
                        <option value="Faset/Çerçevesiz">Faset / Çerçevesiz</option>
                      </select>
                    </div>

                    <div className="col-span-2">
                      <label className="text-xs font-medium text-slate-600 mb-1 flex items-center gap-1">
                        <Sun className="w-3.5 h-3.5" />
                        Işık Adaptasyonu Tercihi
                      </label>
                      <select
                        value={rxForm.light_preference || 'clear'}
                        onChange={(e) => {
                          setActivePreset('');
                          const next = { ...rxForm, light_preference: e.target.value };
                          setRxForm(next);
                          runAnalysis(next);
                        }}
                        className="w-full px-3 py-1.5 border border-slate-300 rounded-lg text-sm bg-white"
                      >
                        <option value="clear">Şeffaf Optik Materyal</option>
                        <option value="photochromic">Fotokromik (UV İle Koyulaşan)</option>
                        <option value="polarized">Polarize Dış Mekân</option>
                      </select>
                    </div>

                    <div className="col-span-2">
                      <label className="text-xs font-medium text-slate-600 mb-1 flex items-center gap-1">
                        <Monitor className="w-3.5 h-3.5" />
                        Günlük Ekran Süresi ({rxForm.screen_hours} saat/gün)
                      </label>
                      <input
                        type="range"
                        min="0"
                        max="14"
                        step="0.5"
                        value={rxForm.screen_hours}
                        onChange={(e) => {
                          setActivePreset('');
                          setRxForm({ ...rxForm, screen_hours: parseFloat(e.target.value) });
                        }}
                        className="w-full accent-slate-900"
                      />
                    </div>
                  </div>
                </div>

                {/* Clinical Eye Conditions */}
                <div className="pt-4 border-t border-slate-200">
                  <div className="text-xs font-semibold text-slate-700 mb-1">
                    Klinik Göz Durumları / Hekim Notları (İsteğe Bağlı)
                  </div>
                  <p className="text-xs text-slate-500 mb-2.5">
                    İşaretlenen durumlar yalnızca optik materyal güvenliği ve yüzey filtresi kurallarını çalıştırır.
                  </p>
                  <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-2">
                    {eyeConditionList.map((c) => {
                      const checked = (rxForm.eye_conditions || []).includes(c.id);
                      return (
                        <label
                          key={c.id}
                          title={c.effect}
                          className={`flex items-center gap-2 text-xs px-3 py-2 rounded-lg border cursor-pointer select-none ${
                            checked
                              ? 'bg-slate-900 text-white border-slate-900'
                              : 'bg-slate-50 text-slate-700 border-slate-200 hover:bg-slate-100'
                          }`}
                        >
                          <input
                            type="checkbox"
                            checked={checked}
                            onChange={(e) => {
                              setActivePreset('');
                              const cur = rxForm.eye_conditions || [];
                              const next = e.target.checked
                                ? [...cur, c.id]
                                : cur.filter((x) => x !== c.id);
                              const nextForm = { ...rxForm, eye_conditions: next };
                              setRxForm(nextForm);
                              runAnalysis(nextForm);
                            }}
                            className="accent-slate-900"
                          />
                          {c.label}
                        </label>
                      );
                    })}
                  </div>
                </div>

                <div className="pt-3 border-t border-slate-200 flex flex-wrap items-center justify-between gap-3">
                  <label className="inline-flex items-center gap-2 text-xs font-medium text-slate-700 cursor-pointer select-none">
                    <input
                      type="checkbox"
                      checked={rxForm.night_driving}
                      onChange={(e) => {
                        setActivePreset('');
                        const next = { ...rxForm, night_driving: e.target.checked };
                        setRxForm(next);
                        runAnalysis(next);
                      }}
                      className="w-4 h-4 rounded border-slate-300 accent-slate-900"
                    />
                    <Car className="w-4 h-4 text-slate-500" />
                    Gece Araç Kullanımı Var
                  </label>

                  <button
                    type="submit"
                    disabled={loading}
                    className="px-5 py-2 bg-slate-900 hover:bg-slate-800 text-white text-xs font-semibold rounded-xl transition cursor-pointer disabled:opacity-50"
                  >
                    {loading ? 'Hesaplanıyor...' : 'Deterministik Optik & Klinik Analiz'}
                  </button>
                </div>
              </form>
            </section>

            {/* Deterministic Rule Trace */}
            {result && (
              <section className="bg-slate-900 text-slate-100 rounded-2xl p-4 sm:p-5">
                <div className="flex flex-wrap items-center justify-between gap-2 mb-3">
                  <div className="flex items-center gap-2">
                    <ShieldCheck className="w-4 h-4 text-emerald-400" />
                    <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-200">
                      Deterministik Optik Fizik &amp; Filtre Çıktısı
                    </h3>
                  </div>
                  <div className="flex flex-wrap gap-2 text-xs">
                    <span className="px-2.5 py-0.5 rounded-full bg-slate-800 text-emerald-300 border border-slate-700">
                      Min. İndeks: {result.deterministic_filter.required_min_index}
                    </span>
                    <span className="px-2.5 py-0.5 rounded-full bg-slate-800 text-sky-300 border border-slate-700">
                      Geometri: {result.deterministic_filter.required_geometry}
                    </span>
                    <span className="px-2.5 py-0.5 rounded-full bg-slate-800 text-amber-300 border border-slate-700">
                      {result.deterministic_filter.eliminate_stock_lenses
                        ? 'Stok Elendi (FreeForm Zorunlu)'
                        : 'Stok & FreeForm Uygun'}
                    </span>
                    <span className="px-2.5 py-0.5 rounded-full bg-slate-800 text-slate-300 border border-slate-700">
                      Uygun Seri: {result.deterministic_filter.eligible_count}
                    </span>
                  </div>
                </div>

                <ul className="space-y-1.5 text-xs text-slate-300">
                  {result.deterministic_filter.applied_rules_trace.map((rule, i) => (
                    <li key={i} className="flex items-start gap-2">
                      <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400 shrink-0 mt-0.5" />
                      <span>{rule}</span>
                    </li>
                  ))}
                  {(result.deterministic_filter.condition_notes || []).map((n, i) => (
                    <li key={`cn-${i}`} className="flex items-start gap-2 text-amber-200">
                      <AlertTriangle className="w-3.5 h-3.5 text-amber-400 shrink-0 mt-0.5" />
                      <span>{n}</span>
                    </li>
                  ))}
                </ul>
              </section>
            )}

            {/* Top 4 Unbiased Scientific Recommendations */}
            {result && (
              <section className="space-y-3">
                <h2 className="text-base font-semibold text-slate-900 flex items-center gap-2">
                  <Award className="w-5 h-5 text-slate-700" />
                  Klinik &amp; Optik Uyum Sıralaması (4 Farklı Teknoloji Ailesi)
                </h2>

                <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-5">
                  {result.recommendations.map((rec, idx) => (
                    <article
                      key={rec.lens_id}
                      className={`bg-white rounded-2xl border p-5 flex flex-col justify-between shadow-xs ${
                        idx === 0 ? 'border-slate-900 ring-1 ring-slate-900/10' : 'border-slate-200'
                      }`}
                    >
                      <div className="space-y-4">
                        <div className="flex items-start justify-between gap-2">
                          <span
                            className={`text-xs font-semibold px-2.5 py-1 rounded-lg ${
                              idx === 0 ? 'bg-slate-900 text-white' : 'bg-slate-100 text-slate-700'
                            }`}
                          >
                            {rec.rank_badge}
                          </span>
                          <span className="text-xs font-bold px-2.5 py-0.5 rounded-md border bg-slate-50 text-slate-800 border-slate-200">
                            {rec.brand}
                          </span>
                        </div>

                        <div>
                          <h3 className="text-base font-bold text-slate-900 leading-snug">
                            {rec.series_name}
                          </h3>
                          <div className="flex flex-wrap gap-1.5 mt-2">
                            <span className="text-[11px] font-medium px-2 py-0.5 rounded bg-slate-100 text-slate-700">
                              {rec.category}
                            </span>
                            <span className="text-[11px] font-medium px-2 py-0.5 rounded bg-slate-100 text-slate-700">
                              {rec.design_type} • {rec.geometry}
                            </span>
                          </div>

                          {rec.variants && rec.variants.length > 1 && (
                            <div className="mt-2.5 border border-slate-200 rounded-lg p-2 bg-slate-50">
                              <div className="text-[10px] uppercase tracking-wider text-slate-400 font-semibold mb-1">
                                Alt Varyantlar
                              </div>
                              <ul className="space-y-0.5">
                                {rec.variants.map((v) => (
                                  <li
                                    key={v.series_name}
                                    className={`text-[11px] ${
                                      v.is_recommended
                                        ? 'font-semibold text-slate-900'
                                        : 'text-slate-600'
                                    }`}
                                  >
                                    {v.is_recommended ? '• ' : '· '}
                                    {v.series_name}
                                  </li>
                                ))}
                              </ul>
                            </div>
                          )}
                        </div>

                        <div className="bg-slate-50 border border-slate-200/80 rounded-xl p-3 space-y-2">
                          <div>
                            <div className="text-[11px] uppercase tracking-wider text-slate-400 font-semibold">
                              Önerilen Kırılma İndeksi
                            </div>
                            <div className="text-xs font-semibold text-slate-900 flex items-center gap-1.5 mt-0.5">
                              <Layers className="w-3.5 h-3.5 text-slate-700 shrink-0" />
                              {rec.recommended_index_detail}
                            </div>
                          </div>
                          <div className="border-t border-slate-200/80 pt-2">
                            <div className="text-[11px] uppercase tracking-wider text-slate-400 font-semibold">
                              Önerilen Kaplama / Materyal
                            </div>
                            <div className="text-xs font-semibold text-slate-900 mt-0.5">
                              {rec.recommended_coating}
                            </div>
                          </div>
                        </div>

                        <div>
                          <div className="text-xs font-semibold text-slate-700 mb-1">
                            Optik Mimari
                          </div>
                          <p className="text-xs text-slate-600 leading-relaxed">
                            {rec.core_technology}
                          </p>
                        </div>

                        <div className="bg-slate-100/80 border border-slate-200 rounded-xl p-3">
                          <div className="text-xs font-semibold text-slate-900 mb-1">
                            Optometrik Gerekçe
                          </div>
                          <p className="text-xs text-slate-700 leading-relaxed">
                            {rec.why_this_lens}
                          </p>
                        </div>

                        <div className="pt-1">
                          <div className="text-xs font-semibold text-slate-800 flex items-center gap-1.5 mb-2">
                            <BookOpen className="w-3.5 h-3.5 text-emerald-700" />
                            Klinik Çalışma &amp; Literatür Kanıtları
                          </div>

                          {rec.clinical_evidence && rec.clinical_evidence.length > 0 ? (
                            <div className="space-y-2.5">
                              {rec.clinical_evidence.map((ev, evIdx) => (
                                <div
                                  key={evIdx}
                                  className="bg-emerald-50/60 border border-emerald-200/80 rounded-xl p-3 space-y-1.5"
                                >
                                  <div className="text-[11px] font-bold text-emerald-900 leading-tight">
                                    {ev.study_title}
                                  </div>
                                  <div className="flex flex-wrap gap-1.5 text-[10px] font-semibold text-emerald-800">
                                    <span className="bg-white px-2 py-0.5 rounded border border-emerald-200">
                                      Yıl: {ev.year}
                                    </span>
                                    <span className="bg-white px-2 py-0.5 rounded border border-emerald-200">
                                      Süre: {ev.duration_years > 0 ? `${ev.duration_years} Yıl` : '<1 Yıl'}
                                    </span>
                                    <span className="bg-white px-2 py-0.5 rounded border border-emerald-200">
                                      n={ev.sample_size}
                                    </span>
                                  </div>
                                  <p className="text-[11px] text-emerald-950 leading-relaxed">
                                    {ev.key_finding}
                                  </p>
                                  <div className="flex items-center justify-between pt-1">
                                    <span className="text-[10px] text-emerald-700 truncate max-w-[70%]">
                                      {ev.authors_or_institution}
                                    </span>
                                    {ev.source_url && (
                                      <a
                                        href={ev.source_url}
                                        target="_blank"
                                        rel="noopener noreferrer"
                                        className="inline-flex items-center gap-1 text-[11px] font-semibold text-emerald-800 hover:underline"
                                      >
                                        Kaynak <ExternalLink className="w-3 h-3" />
                                      </a>
                                    )}
                                  </div>
                                </div>
                              ))}
                            </div>
                          ) : (
                            <div className="bg-slate-50 border border-slate-200 rounded-xl p-3 text-[11px] text-slate-600 leading-relaxed">
                              Sıfır-halüsinasyon ilkesi gereği hakemli klinik müdahale yüzdesi bulunmayan bu seri için yalnızca doğrulanmış optik mühendislik ve materyal parametreleri raporlanmıştır.
                            </div>
                          )}
                        </div>
                      </div>
                    </article>
                  ))}
                </div>
              </section>
            )}
          </>
        ) : (
          /* Public Open-Source Manufacturer Lens Groups & Clinical Database */
          <section className="bg-white rounded-2xl border border-slate-200 p-5 shadow-2xs space-y-4">
            <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-3">
              <div>
                <h2 className="text-base font-semibold text-slate-900">
                  Üretici Optik Cam Grupları &amp; Klinik Çalışma Veritabanı
                </h2>
                <p className="text-xs text-slate-500">
                  Gösterilen: {filteredCatalog.length} / {catalog?.total_lenses || 0} seri •{' '}
                  {catalog?.verified_clinical_links || 0} doğrulanmış klinik çalışma referansı
                </p>
              </div>

              <div className="flex flex-wrap items-center gap-2">
                <div className="relative">
                  <Search className="w-3.5 h-3.5 text-slate-400 absolute left-2.5 top-2.5" />
                  <input
                    type="text"
                    placeholder="Seri, teknoloji, indeks ara..."
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                    className="pl-8 pr-3 py-1.5 border border-slate-300 rounded-lg text-xs w-52"
                  />
                </div>

                <select
                  value={brandFilter}
                  onChange={(e) => setBrandFilter(e.target.value)}
                  className="px-3 py-1.5 border border-slate-300 rounded-lg text-xs bg-white"
                >
                  <option value="ALL">Tüm Üreticiler ({catalog?.brands?.length || 14})</option>
                  {catalog?.brands?.map((b) => (
                    <option key={b} value={b}>
                      {b} ({brandCounts[b] || 0})
                    </option>
                  ))}
                </select>

                <select
                  value={categoryFilter}
                  onChange={(e) => setCategoryFilter(e.target.value)}
                  className="px-3 py-1.5 border border-slate-300 rounded-lg text-xs bg-white"
                >
                  <option value="ALL">Tüm Cam Grupları (6)</option>
                  {catalog?.categories?.map((c) => (
                    <option key={c} value={c}>
                      {c}
                    </option>
                  ))}
                </select>

                <label className="inline-flex items-center gap-1.5 text-xs px-3 py-1.5 rounded-lg border border-slate-300 bg-slate-50 cursor-pointer select-none">
                  <input
                    type="checkbox"
                    checked={onlyWithEvidence}
                    onChange={(e) => setOnlyWithEvidence(e.target.checked)}
                    className="accent-slate-900"
                  />
                  Sadece Klinik Çalışmalı
                </label>
              </div>
            </div>

            <div className="flex flex-wrap gap-1.5">
              <button
                type="button"
                onClick={() => setBrandFilter('ALL')}
                className={`px-2.5 py-1 rounded-lg text-[11px] font-semibold border cursor-pointer ${
                  brandFilter === 'ALL'
                    ? 'bg-slate-900 text-white border-slate-900'
                    : 'bg-slate-50 text-slate-700 border-slate-200 hover:bg-slate-100'
                }`}
              >
                Tümü ({catalog?.total_lenses || 0})
              </button>
              {catalog?.brands?.map((b) => (
                <button
                  key={b}
                  type="button"
                  onClick={() => setBrandFilter(b)}
                  className={`px-2.5 py-1 rounded-lg text-[11px] font-semibold border cursor-pointer ${
                    brandFilter === b
                      ? 'bg-slate-900 text-white border-slate-900'
                      : 'bg-slate-50 text-slate-700 border-slate-200 hover:bg-slate-100'
                  }`}
                >
                  {b} ({brandCounts[b] || 0})
                </button>
              ))}
            </div>

            <div className="overflow-x-auto border border-slate-200 rounded-xl max-h-[68vh]">
              <table className="w-full text-xs text-left">
                <thead className="bg-slate-50 text-slate-500 uppercase sticky top-0">
                  <tr>
                    <th className="py-2.5 px-3">Üretici</th>
                    <th className="py-2.5 px-3">Seri Adı</th>
                    <th className="py-2.5 px-3">Cam Grubu</th>
                    <th className="py-2.5 px-3">Kırılma İndeksleri</th>
                    <th className="py-2.5 px-3">Kaplamalar</th>
                    <th className="py-2.5 px-3">Yüzey Mimarisi</th>
                    <th className="py-2.5 px-3">Klinik Literatür</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-200">
                  {filteredCatalog.map((lens) => (
                    <tr key={lens.lens_id} className="hover:bg-slate-50/80">
                      <td className="py-2.5 px-3 font-semibold whitespace-nowrap">{lens.brand}</td>
                      <td className="py-2.5 px-3 font-medium text-slate-900">
                        <div>{lens.series_name}</div>
                        <div className="text-[11px] text-slate-500 line-clamp-1 max-w-md">
                          {lens.core_technology}
                        </div>
                      </td>
                      <td className="py-2.5 px-3 whitespace-nowrap">{lens.category}</td>
                      <td className="py-2.5 px-3">{lens.available_indices.join(', ')}</td>
                      <td className="py-2.5 px-3 max-w-xs truncate" title={lens.coatings.join(', ')}>
                        {lens.coatings.slice(0, 3).join(', ')}
                        {lens.coatings.length > 3 ? ` +${lens.coatings.length - 3}` : ''}
                      </td>
                      <td className="py-2.5 px-3 whitespace-nowrap">
                        {lens.prescription_rules.design_type} ({lens.prescription_rules.geometry})
                      </td>
                      <td className="py-2.5 px-3 whitespace-nowrap">
                        {lens.clinical_evidence?.length > 0 ? (
                          <a
                            href={lens.clinical_evidence[0].source_url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="text-emerald-700 font-semibold hover:underline inline-flex items-center gap-1"
                          >
                            {lens.clinical_evidence.length} Çalışma <ExternalLink className="w-3 h-3" />
                          </a>
                        ) : (
                          <span className="text-slate-400">Teknik Spesifikasyon</span>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>
        )}
      </main>

      <footer className="bg-amber-50 border-t border-amber-200 mt-8">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 py-3.5 flex items-center gap-2.5 text-xs text-amber-950">
          <AlertTriangle className="w-4 h-4 text-amber-600 shrink-0" />
          <p className="font-medium">
            {result?.medical_disclaimer ||
              'Bu sistem optik ürün ve klinik literatür bilgilendirmesi amaçlıdır; tıbbi teşhis yerine geçmez. Nihai göz muayenesi göz hastalıkları uzmanı hekim, odak ölçümü ve montaj yetkili optisyen tarafından yapılmalıdır.'}
          </p>
        </div>
      </footer>
    </div>
  );
}
