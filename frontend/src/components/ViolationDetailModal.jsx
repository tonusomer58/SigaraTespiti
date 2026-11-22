import React, { useEffect, useState } from "react";
import {
  AlertTriangle,
  CheckCircle2,
  Database,
  Film,
  Image as ImageIcon,
  ShieldCheck,
  ShieldOff,
  X,
} from "lucide-react";

const FP_REASONS = [
  "Yerdeki İzmarit",
  "Telefon / Kalem Kenarı",
  "Kızılötesi (IR) Parlaması",
  "Kahve Bardağı / Şişe",
  "Hareket Bulanıklığı",
];

/**
 * İP 5.5 & 5.6: Olay Detay Modalı & Hatalı Tespit Geri Bildirimi
 * Operatörün 'Hatalı Tespit / Yanlış Alarm' işaretlemesini ve notunu doğrudan
 * Melih'in backend veritabanına (POST /api/v1/violations/{id}/flag) kaydeder.
 */
export default function ViolationDetailModal({ event, onClose, onFlag }) {
  const [notes, setNotes] = useState("");
  const [saving, setSaving] = useState(false);
  const [feedbackMsg, setFeedbackMsg] = useState("");
  const [viewMode, setViewMode] = useState("images"); // images | clip

  useEffect(() => {
    if (event) {
      setNotes(event.operator_notes || "");
      setFeedbackMsg("");
      setViewMode(event.clip_url ? "images" : "images");
    }
  }, [event]);

  if (!event) return null;

  const handleAction = async (status) => {
    setSaving(true);
    setFeedbackMsg("");
    try {
      const res = await onFlag(event.id, status, notes.trim());
      if (status === "FALSE_POSITIVE") {
        setFeedbackMsg(
          `Veritabanına 'HATALI TESPİT (Zor-Negatif Havuzu)' olarak kaydedildi (${res?.mode === "v1" ? "PostgreSQL v1" : "Panel"}).`
        );
      } else if (status === "DISPATCHED") {
        setFeedbackMsg("İhlal 'DEVRİYEYE İLETİLDİ' olarak güncellendi.");
      } else {
        setFeedbackMsg("İhlal 'DOĞRULANDI (CONFIRMED)' olarak güncellendi.");
      }
    } catch (err) {
      setFeedbackMsg("Kaydedilirken hata oluştu: " + err.message);
    } finally {
      setSaving(false);
    }
  };

  return (
    <div
      className="fixed inset-0 z-50 bg-black/80 backdrop-blur-sm flex items-center justify-center p-4"
      onClick={onClose}
    >
      <div
        className="bg-[#0f172a] border border-[#00e5ff]/60 rounded-2xl max-w-4xl w-full max-h-[92vh] overflow-y-auto p-5 shadow-2xl space-y-4"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Başlık */}
        <div className="flex items-start justify-between gap-3 border-b border-[#1e3358] pb-3">
          <div>
            <div className="flex items-center gap-2">
              <AlertTriangle className="w-5 h-5 text-red-400" />
              <h3 className="text-base font-bold text-slate-100">
                Olay Detayı — Track #{event.track_id}
              </h3>
              <span className="px-2 py-0.5 rounded-full text-[11px] font-bold bg-red-500/20 text-red-300 border border-red-500/40">
                %{Math.round((event.conf || 0) * 100)} Güven
              </span>
            </div>
            <p className="text-xs text-slate-400 mt-1 font-mono">
              ID: {event.id} • {event.timestamp} • {event.camera_name}
              {event.camera_location ? ` (${event.camera_location})` : ""}
            </p>
          </div>
          <button
            type="button"
            onClick={onClose}
            className="p-1.5 rounded-lg bg-[#131e36] hover:bg-slate-700 text-slate-300 transition"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        {/* Görsel / Klip Sekme Geçişi */}
        {event.clip_url && (
          <div className="flex gap-2">
            <button
              type="button"
              onClick={() => setViewMode("images")}
              className={`px-3 py-1.5 rounded-lg text-xs font-semibold inline-flex items-center gap-1.5 border ${
                viewMode === "images"
                  ? "bg-cyan-500/20 border-cyan-400/50 text-[#00e5ff]"
                  : "bg-[#131e36] border-[#1e3358] text-slate-400"
              }`}
            >
              <ImageIcon className="w-3.5 h-3.5" />
              Kanıt Fotoğrafları
            </button>
            <button
              type="button"
              onClick={() => setViewMode("clip")}
              className={`px-3 py-1.5 rounded-lg text-xs font-semibold inline-flex items-center gap-1.5 border ${
                viewMode === "clip"
                  ? "bg-cyan-500/20 border-cyan-400/50 text-[#00e5ff]"
                  : "bg-[#131e36] border-[#1e3358] text-slate-400"
              }`}
            >
              <Film className="w-3.5 h-3.5" />
              H.264 İhlal Klibi
            </button>
          </div>
        )}

        {/* Medya Önizleme */}
        {viewMode === "clip" && event.clip_url ? (
          <video
            src={event.clip_url}
            controls
            autoPlay
            playsInline
            className="w-full max-h-[420px] rounded-xl bg-black border border-[#1e3358]"
          />
        ) : (
          <div
            className={`grid gap-3 ${
              event.person_crop_url ? "grid-cols-1 md:grid-cols-3" : "grid-cols-1"
            }`}
          >
            <div className={event.person_crop_url ? "md:col-span-2" : ""}>
              <div className="text-[11px] text-slate-400 mb-1">Tam Sahne Kanıt Karesi</div>
              {event.snapshot_url ? (
                <img
                  src={event.snapshot_url}
                  alt="Tam Sahne"
                  className="w-full max-h-[340px] object-contain rounded-xl bg-black border border-[#1e3358]"
                />
              ) : (
                <div className="h-48 rounded-xl bg-black/50 border border-[#1e3358] flex items-center justify-center text-xs text-slate-500">
                  Kanıt görseli yok
                </div>
              )}
            </div>
            {event.person_crop_url && (
              <div>
                <div className="text-[11px] text-red-300 mb-1">
                  İhlal Eden Kişi Yakın Çekim
                </div>
                <img
                  src={event.person_crop_url}
                  alt="Kişi Kırpımı"
                  className="w-full max-h-[340px] object-contain rounded-xl bg-[#070c17] border border-red-500/40"
                />
              </div>
            )}
          </div>
        )}

        {/* Telemetri Özeti */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-2.5 text-xs">
          <div className="bg-[#131e36] border border-[#1e3358] rounded-lg p-2.5">
            <div className="text-slate-400 text-[11px]">Göreceli-Y (Y_rel)</div>
            <div className="font-bold text-slate-100 mt-0.5">{event.y_rel}</div>
          </div>
          <div className="bg-[#131e36] border border-[#1e3358] rounded-lg p-2.5">
            <div className="text-slate-400 text-[11px]">Karedeki Kişi Sayısı</div>
            <div className="font-bold text-slate-100 mt-0.5">{event.crowd_person_count || 1}</div>
          </div>
          <div className="bg-[#131e36] border border-[#1e3358] rounded-lg p-2.5">
            <div className="text-slate-400 text-[11px]">Mevcut Durum</div>
            <div className="font-bold text-[#00e5ff] mt-0.5">{event.status}</div>
          </div>
          <div className="bg-[#131e36] border border-[#1e3358] rounded-lg p-2.5">
            <div className="text-slate-400 text-[11px]">Kaynak</div>
            <div className="font-bold text-slate-100 mt-0.5 truncate" title={event.source}>
              {event.source}
            </div>
          </div>
        </div>

        {/* İP 5.6: Operatör Geri Bildirimi & Zor-Negatif Havuzu Kaydı */}
        <div className="bg-[#131e36] border border-[#1e3358] rounded-xl p-3.5 space-y-3">
          <div className="flex items-center justify-between gap-2">
            <h4 className="text-xs font-bold text-slate-100 flex items-center gap-1.5">
              <Database className="w-4 h-4 text-[#00e5ff]" />
              Operatör Kararı &amp; Hatalı Tespit Geri Bildirimi (Zor-Negatif Havuzu)
            </h4>
            <span className="text-[11px] text-slate-400">
              POST /api/v1/violations/{event.id}/flag
            </span>
          </div>

          <div className="flex flex-wrap gap-1.5">
            {FP_REASONS.map((reason) => (
              <button
                key={reason}
                type="button"
                onClick={() =>
                  setNotes((prev) =>
                    prev.includes(reason) ? prev : prev ? `${prev}, ${reason}` : reason
                  )
                }
                className="px-2.5 py-1 rounded-full text-[11px] bg-[#080e1e] hover:bg-slate-800 border border-[#1e3358] text-slate-300 transition"
              >
                + {reason}
              </button>
            ))}
          </div>

          <textarea
            rows={2}
            value={notes}
            onChange={(e) => setNotes(e.target.value)}
            placeholder="Operatör notu (ör. 'Yerdeki izmarit / telefon kenarı — Stage 6 zor-negatif eğitimine ekle')..."
            className="w-full bg-[#080e1e] border border-[#1e3358] focus:border-cyan-400 focus:outline-none rounded-lg px-3 py-2 text-xs text-slate-100"
          />

          {feedbackMsg && (
            <div className="text-xs text-emerald-300 bg-emerald-500/10 border border-emerald-500/30 rounded-lg px-3 py-2 flex items-center gap-1.5">
              <CheckCircle2 className="w-4 h-4 shrink-0" />
              {feedbackMsg}
            </div>
          )}

          <div className="flex flex-wrap items-center gap-2 pt-1">
            <button
              type="button"
              disabled={saving}
              onClick={() => handleAction("DISPATCHED")}
              className="px-4 py-2 rounded-lg bg-emerald-600 hover:bg-emerald-500 disabled:opacity-50 text-white text-xs font-semibold inline-flex items-center gap-1.5 transition"
            >
              <ShieldCheck className="w-4 h-4" />
              Güvenlik Devriyesine İlet
            </button>
            <button
              type="button"
              disabled={saving}
              onClick={() => handleAction("CONFIRMED")}
              className="px-4 py-2 rounded-lg bg-sky-600 hover:bg-sky-500 disabled:opacity-50 text-white text-xs font-semibold inline-flex items-center gap-1.5 transition"
            >
              <CheckCircle2 className="w-4 h-4" />
              İhlali Doğrula
            </button>
            <button
              type="button"
              disabled={saving}
              onClick={() => handleAction("FALSE_POSITIVE")}
              className="px-4 py-2 rounded-lg bg-amber-600 hover:bg-amber-500 disabled:opacity-50 text-white text-xs font-semibold inline-flex items-center gap-1.5 transition"
            >
              <ShieldOff className="w-4 h-4" />
              Hatalı Tespit / Yanlış Alarm Kaydet
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
