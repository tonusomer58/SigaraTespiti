import React, { useMemo, useState } from "react";
import {
  ChevronLeft,
  ChevronRight,
  Download,
  Eye,
  Filter,
  RotateCcw,
  Search,
  ShieldCheck,
  ShieldOff,
  Trash2,
} from "lucide-react";

const STATUS_META = {
  CONFIRMED: {
    label: "AKTİF İHLAL",
    badge: "bg-red-500/20 text-red-300 border-red-500/40",
  },
  DISPATCHED: {
    label: "DEVRİYEYE İLETİLDİ",
    badge: "bg-emerald-500/20 text-emerald-300 border-emerald-500/40",
  },
  FALSE_POSITIVE: {
    label: "HATALI TESPİT",
    badge: "bg-slate-600/30 text-slate-300 border-slate-500/40",
  },
};

/**
 * İP 5.4 & 5.5: Tarih, saat, kamera adı, güven skoru ve duruma göre
 * arama, filtreleme ve sayfalama (pagination) sunan İhlal Arşiv Tablosu.
 */
export default function ViolationsTable({
  events,
  cameras,
  onSelectEvent,
  onQuickFlag,
  onClearHistory,
  onRefresh,
}) {
  const [searchQuery, setSearchQuery] = useState("");
  const [selectedCamera, setSelectedCamera] = useState("");
  const [selectedStatus, setSelectedStatus] = useState("");
  const [minConf, setMinConf] = useState(0);
  const [dateFrom, setDateFrom] = useState("");
  const [dateTo, setDateTo] = useState("");
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(10);

  // Kamera seçenekleri: kayıtlı kameralar + olaylardaki benzersiz kamera/kaynak adları
  const cameraOptions = useMemo(() => {
    const names = new Set();
    (cameras || []).forEach((c) => c.name && names.add(c.name));
    (events || []).forEach((e) => {
      if (e.camera_name) names.add(e.camera_name);
    });
    return Array.from(names);
  }, [cameras, events]);

  const filtered = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    return (events || []).filter((ev) => {
      if (selectedCamera && ev.camera_name !== selectedCamera && ev.source !== selectedCamera) {
        return false;
      }
      if (selectedStatus && ev.status !== selectedStatus) {
        return false;
      }
      if (minConf > 0 && Number(ev.conf || 0) * 100 < minConf) {
        return false;
      }
      if (dateFrom && ev.timestamp) {
        const evDate = ev.timestamp.slice(0, 10);
        if (evDate < dateFrom) return false;
      }
      if (dateTo && ev.timestamp) {
        const evDate = ev.timestamp.slice(0, 10);
        if (evDate > dateTo) return false;
      }
      if (q) {
        const hay = `${ev.id} ${ev.camera_name} ${ev.camera_location} ${ev.source} track #${ev.track_id} ${ev.timestamp} ${ev.operator_notes || ""}`.toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });
  }, [events, searchQuery, selectedCamera, selectedStatus, minConf, dateFrom, dateTo]);

  const totalPages = Math.max(1, Math.ceil(filtered.length / pageSize));
  const safePage = Math.min(page, totalPages);
  const pageItems = filtered.slice((safePage - 1) * pageSize, safePage * pageSize);

  const resetFilters = () => {
    setSearchQuery("");
    setSelectedCamera("");
    setSelectedStatus("");
    setMinConf(0);
    setDateFrom("");
    setDateTo("");
    setPage(1);
  };

  const exportCsv = () => {
    const headers = [
      "ID",
      "Tarih/Saat",
      "Kamera",
      "Track ID",
      "Guven (%)",
      "Y_rel",
      "Kisi Sayisi",
      "Durum",
      "Operator Notu",
    ];
    const rows = filtered.map((e) => [
      e.id,
      e.timestamp,
      e.camera_name,
      e.track_id,
      Math.round((e.conf || 0) * 100),
      e.y_rel,
      e.crowd_person_count,
      e.status,
      (e.operator_notes || "").replace(/[\r\n,]+/g, " "),
    ]);
    const csv = [headers.join(","), ...rows.map((r) => r.map((x) => `"${x}"`).join(","))].join("\n");
    const blob = new Blob(["\uFEFF" + csv], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `gokboru_ihlaller_${new Date().toISOString().slice(0, 10)}.csv`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="bg-[#0f172a] border border-[#1e3358] rounded-xl p-4 space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h2 className="text-base font-bold text-slate-100">
            İhlal Arşivi, Filtreleme ve Zor-Negatif Yönetimi
          </h2>
          <p className="text-xs text-slate-400">
            Toplam <b>{filtered.length}</b> kayıt listeleniyor (Sistem geneli: {(events || []).length})
          </p>
        </div>

        <div className="flex items-center gap-2 flex-wrap">
          <button
            type="button"
            onClick={exportCsv}
            disabled={filtered.length === 0}
            className="px-3 py-1.5 rounded-lg bg-[#131e36] hover:bg-slate-800 disabled:opacity-40 border border-[#1e3358] text-xs font-semibold text-cyan-300 inline-flex items-center gap-1.5 transition"
          >
            <Download className="w-3.5 h-3.5" />
            CSV İndir
          </button>
          <button
            type="button"
            onClick={onRefresh}
            className="px-3 py-1.5 rounded-lg bg-[#131e36] hover:bg-slate-800 border border-[#1e3358] text-xs font-semibold text-slate-200 transition"
          >
            Yenile
          </button>
          <button
            type="button"
            onClick={onClearHistory}
            className="px-3 py-1.5 rounded-lg bg-red-600/20 hover:bg-red-600/30 border border-red-500/40 text-xs font-semibold text-red-300 inline-flex items-center gap-1.5 transition"
          >
            <Trash2 className="w-3.5 h-3.5" />
            Geçmişi Temizle
          </button>
        </div>
      </div>

      {/* Filtre Paneli */}
      <div className="bg-[#131e36] border border-[#1e3358] rounded-xl p-3 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-6 gap-2.5 text-xs">
        <div className="relative lg:col-span-2">
          <Search className="w-3.5 h-3.5 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => {
              setSearchQuery(e.target.value);
              setPage(1);
            }}
            placeholder="Kamera, Track ID, saat veya not ara..."
            className="w-full pl-8 pr-3 py-2 bg-[#080e1e] border border-[#1e3358] focus:border-cyan-400 focus:outline-none rounded-lg text-slate-100"
          />
        </div>

        <select
          value={selectedCamera}
          onChange={(e) => {
            setSelectedCamera(e.target.value);
            setPage(1);
          }}
          className="bg-[#080e1e] border border-[#1e3358] rounded-lg px-2.5 py-2 text-slate-200"
        >
          <option value="">Tüm Kameralar</option>
          {cameraOptions.map((c) => (
            <option key={c} value={c}>
              {c}
            </option>
          ))}
        </select>

        <select
          value={selectedStatus}
          onChange={(e) => {
            setSelectedStatus(e.target.value);
            setPage(1);
          }}
          className="bg-[#080e1e] border border-[#1e3358] rounded-lg px-2.5 py-2 text-slate-200"
        >
          <option value="">Tüm Durumlar</option>
          <option value="CONFIRMED">Aktif İhlal (CONFIRMED)</option>
          <option value="DISPATCHED">Devriyeye İletildi (DISPATCHED)</option>
          <option value="FALSE_POSITIVE">Hatalı Tespit (FALSE_POSITIVE)</option>
        </select>

        <input
          type="date"
          value={dateFrom}
          onChange={(e) => {
            setDateFrom(e.target.value);
            setPage(1);
          }}
          title="Başlangıç Tarihi"
          className="bg-[#080e1e] border border-[#1e3358] rounded-lg px-2.5 py-2 text-slate-200"
        />

        <input
          type="date"
          value={dateTo}
          onChange={(e) => {
            setDateTo(e.target.value);
            setPage(1);
          }}
          title="Bitiş Tarihi"
          className="bg-[#080e1e] border border-[#1e3358] rounded-lg px-2.5 py-2 text-slate-200"
        />

        <div className="sm:col-span-2 lg:col-span-4 flex items-center gap-3 pt-1">
          <Filter className="w-3.5 h-3.5 text-cyan-400 shrink-0" />
          <span className="text-slate-300 shrink-0">
            Min. Güven Skoru: <b className="text-[#00e5ff]">%{minConf}</b>
          </span>
          <input
            type="range"
            min="0"
            max="95"
            step="5"
            value={minConf}
            onChange={(e) => {
              setMinConf(Number(e.target.value));
              setPage(1);
            }}
            className="flex-1 accent-cyan-400"
          />
        </div>

        <div className="sm:col-span-2 lg:col-span-2 flex items-center justify-end gap-2">
          <button
            type="button"
            onClick={resetFilters}
            className="px-3 py-1.5 rounded-lg bg-[#080e1e] hover:bg-slate-800 border border-[#1e3358] text-slate-300 inline-flex items-center gap-1.5 transition"
          >
            <RotateCcw className="w-3.5 h-3.5" />
            Filtreleri Sıfırla
          </button>
        </div>
      </div>

      {/* Veri Tablosu */}
      <div className="overflow-x-auto border border-[#1e3358] rounded-xl">
        <table className="w-full text-left border-collapse text-xs">
          <thead>
            <tr className="bg-[#0b1326] text-slate-400 uppercase tracking-wider text-[11px] border-b border-[#1e3358]">
              <th className="py-3 px-3">Kanıt</th>
              <th className="py-3 px-3">Tarih / Saat</th>
              <th className="py-3 px-3">Kamera / Kaynak</th>
              <th className="py-3 px-3">Track &amp; Kişi</th>
              <th className="py-3 px-3">Güven / Y_rel</th>
              <th className="py-3 px-3">Durum</th>
              <th className="py-3 px-3 text-right">İşlemler</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-[#1e3358]/60 bg-[#0f172a]">
            {pageItems.length === 0 ? (
              <tr>
                <td colSpan={7} className="py-10 text-center text-slate-500">
                  Seçilen filtrelere uygun ihlal kaydı bulunamadı.
                </td>
              </tr>
            ) : (
              pageItems.map((ev) => {
                const st = STATUS_META[ev.status] || STATUS_META.CONFIRMED;
                const pct = Math.round((ev.conf || 0) * 100);
                return (
                  <tr
                    key={ev.id}
                    onClick={() => onSelectEvent(ev)}
                    className={`hover:bg-[#131e36] cursor-pointer transition ${
                      ev.status === "FALSE_POSITIVE" ? "opacity-65" : ""
                    }`}
                  >
                    <td className="py-2.5 px-3">
                      {ev.snapshot_url ? (
                        <img
                          src={ev.person_crop_url || ev.snapshot_url}
                          alt="Kanıt"
                          className="w-16 h-11 object-cover rounded-md border border-[#1e3358] bg-black"
                        />
                      ) : (
                        <div className="w-16 h-11 rounded-md bg-slate-900 border border-[#1e3358] flex items-center justify-center text-[10px] text-slate-500">
                          Yok
                        </div>
                      )}
                    </td>
                    <td className="py-2.5 px-3 font-mono text-slate-200 whitespace-nowrap">
                      {ev.timestamp}
                    </td>
                    <td className="py-2.5 px-3">
                      <div className="font-semibold text-slate-100">{ev.camera_name}</div>
                      {ev.camera_location && (
                        <div className="text-[11px] text-slate-400">{ev.camera_location}</div>
                      )}
                    </td>
                    <td className="py-2.5 px-3 whitespace-nowrap">
                      <span className="font-semibold text-cyan-300">#{ev.track_id}</span>
                      <span className="text-slate-400 ml-1.5">
                        ({ev.crowd_person_count || 1} kişi)
                      </span>
                    </td>
                    <td className="py-2.5 px-3 whitespace-nowrap">
                      <span
                        className={`font-bold ${
                          pct >= 70 ? "text-red-400" : pct >= 50 ? "text-amber-300" : "text-slate-200"
                        }`}
                      >
                        %{pct}
                      </span>
                      <span className="text-slate-400 ml-2">Y: {ev.y_rel}</span>
                    </td>
                    <td className="py-2.5 px-3">
                      <span
                        className={`inline-block px-2 py-0.5 rounded-full text-[10px] font-bold border ${st.badge}`}
                      >
                        {st.label}
                      </span>
                      {ev.operator_notes && (
                        <div className="text-[10px] text-slate-400 truncate max-w-[160px] mt-0.5">
                          Not: {ev.operator_notes}
                        </div>
                      )}
                    </td>
                    <td
                      className="py-2.5 px-3 text-right whitespace-nowrap"
                      onClick={(e) => e.stopPropagation()}
                    >
                      <div className="inline-flex items-center gap-1">
                        <button
                          type="button"
                          onClick={() => onSelectEvent(ev)}
                          className="p-1.5 rounded-lg bg-sky-600/20 hover:bg-sky-600/40 text-sky-300 border border-sky-500/30 transition"
                          title="Olay Detayını Aç"
                        >
                          <Eye className="w-3.5 h-3.5" />
                        </button>
                        <button
                          type="button"
                          onClick={() => onQuickFlag(ev.id, "DISPATCHED")}
                          className="p-1.5 rounded-lg bg-emerald-600/20 hover:bg-emerald-600/40 text-emerald-300 border border-emerald-500/30 transition"
                          title="Devriyeye İlet"
                        >
                          <ShieldCheck className="w-3.5 h-3.5" />
                        </button>
                        <button
                          type="button"
                          onClick={() => onQuickFlag(ev.id, "FALSE_POSITIVE")}
                          className="p-1.5 rounded-lg bg-slate-700/60 hover:bg-slate-600 text-slate-300 border border-slate-500/40 transition"
                          title="Hatalı Tespit (Zor-Negatif)"
                        >
                          <ShieldOff className="w-3.5 h-3.5" />
                        </button>
                      </div>
                    </td>
                  </tr>
                );
              })
            )}
          </tbody>
        </table>
      </div>

      {/* Sayfalama (Pagination) */}
      <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-slate-400">
        <div className="flex items-center gap-2">
          <span>Sayfa başı:</span>
          <select
            value={pageSize}
            onChange={(e) => {
              setPageSize(Number(e.target.value));
              setPage(1);
            }}
            className="bg-[#080e1e] border border-[#1e3358] rounded px-2 py-1 text-slate-200"
          >
            <option value={10}>10</option>
            <option value={20}>20</option>
            <option value={50}>50</option>
          </select>
          <span>
            Gösterilen: {filtered.length === 0 ? 0 : (safePage - 1) * pageSize + 1}–
            {Math.min(safePage * pageSize, filtered.length)} / {filtered.length}
          </span>
        </div>

        <div className="flex items-center gap-1.5">
          <button
            type="button"
            disabled={safePage <= 1}
            onClick={() => setPage((p) => Math.max(1, p - 1))}
            className="px-2.5 py-1 rounded-lg bg-[#131e36] border border-[#1e3358] disabled:opacity-40 hover:bg-slate-800 text-slate-200 inline-flex items-center gap-1"
          >
            <ChevronLeft className="w-3.5 h-3.5" />
            Önceki
          </button>
          <span className="px-2.5 py-1 rounded-lg bg-[#080e1e] border border-[#1e3358] text-cyan-300 font-semibold">
            {safePage} / {totalPages}
          </span>
          <button
            type="button"
            disabled={safePage >= totalPages}
            onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
            className="px-2.5 py-1 rounded-lg bg-[#131e36] border border-[#1e3358] disabled:opacity-40 hover:bg-slate-800 text-slate-200 inline-flex items-center gap-1"
          >
            Sonraki
            <ChevronRight className="w-3.5 h-3.5" />
          </button>
        </div>
      </div>
    </div>
  );
}
