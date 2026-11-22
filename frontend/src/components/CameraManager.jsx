import React, { useState } from "react";
import { Camera, Plus, Power, Trash2 } from "lucide-react";

/**
 * Melih Başaran'ın /api/v1/cameras CRUD uç noktalarıyla tam uyumlu Kamera Yönetim Ekranı.
 * Eklenen kameralar anında 2x2 / 3x3 çoklu kamera gridinde MediaMTX WebRTC/HLS olarak görünür.
 */
export default function CameraManager({ cameras, cameraMode, onCreateCamera, onToggleCamera, onDeleteCamera }) {
  const [name, setName] = useState("");
  const [location, setLocation] = useState("");
  const [rtspUrl, setRtspUrl] = useState("");
  const [streamKey, setStreamKey] = useState("");
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    if (!name.trim() || !rtspUrl.trim() || !streamKey.trim()) {
      setError("Kamera adı, RTSP/HTTP URL ve yayın anahtarı (stream_key) zorunludur.");
      return;
    }
    setSubmitting(true);
    try {
      await onCreateCamera({
        name: name.trim(),
        location: location.trim() || "Genel Alan",
        rtsp_url: rtspUrl.trim(),
        stream_key: streamKey.trim(),
        is_active: true,
      });
      setName("");
      setLocation("");
      setRtspUrl("");
      setStreamKey("");
    } catch (err) {
      setError(err.message || "Kamera eklenemedi (Modüler Backend /api/v1/cameras çalışıyor olmalı).");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="bg-[#0f172a] border border-[#1e3358] rounded-xl p-4 space-y-4">
      <div>
        <h2 className="text-base font-bold text-slate-100">
          Kamera Yönetimi &amp; MediaMTX Akış Anahtarları
        </h2>
        <p className="text-xs text-slate-400">
          {cameraMode === "v1"
            ? "Modüler PostgreSQL Backend (/api/v1/cameras) bağlı."
            : "Bağımsız canlı panel modundasınız; çoklu kamera kaydı için run_backend.py servisini kullanabilirsiniz."}
        </p>
      </div>

      {/* Yeni Kamera Ekleme Formu */}
      <form
        onSubmit={handleSubmit}
        className="bg-[#131e36] border border-[#1e3358] rounded-xl p-3.5 grid grid-cols-1 md:grid-cols-5 gap-2.5 text-xs"
      >
        <input
          type="text"
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder="Kamera Adı (ör. A Blok Giriş)"
          className="bg-[#080e1e] border border-[#1e3358] rounded-lg px-3 py-2 text-slate-100"
        />
        <input
          type="text"
          value={location}
          onChange={(e) => setLocation(e.target.value)}
          placeholder="Konum (ör. Zemin Kat)"
          className="bg-[#080e1e] border border-[#1e3358] rounded-lg px-3 py-2 text-slate-100"
        />
        <input
          type="text"
          value={rtspUrl}
          onChange={(e) => setRtspUrl(e.target.value)}
          placeholder="rtsp://192.168.1.100:554/ch0"
          className="bg-[#080e1e] border border-[#1e3358] rounded-lg px-3 py-2 text-slate-100"
        />
        <input
          type="text"
          value={streamKey}
          onChange={(e) => setStreamKey(e.target.value)}
          placeholder="stream_key (ör. cam2)"
          className="bg-[#080e1e] border border-[#1e3358] rounded-lg px-3 py-2 text-slate-100"
        />
        <button
          type="submit"
          disabled={submitting}
          className="px-3 py-2 rounded-lg bg-cyan-600 hover:bg-cyan-500 disabled:opacity-50 text-white font-semibold inline-flex items-center justify-center gap-1.5 transition"
        >
          <Plus className="w-4 h-4" />
          Kamera Ekle
        </button>
      </form>

      {error && (
        <div className="text-xs text-red-300 bg-red-500/10 border border-red-500/30 rounded-lg px-3 py-2">
          {error}
        </div>
      )}

      {/* Kayıtlı Kameralar Listesi */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
        {(cameras || []).map((cam) => (
          <div
            key={cam.id}
            className="bg-[#131e36] border border-[#1e3358] rounded-xl p-3.5 flex items-start justify-between gap-3 text-xs"
          >
            <div className="space-y-1 min-w-0">
              <div className="flex items-center gap-2">
                <Camera className="w-4 h-4 text-[#00e5ff] shrink-0" />
                <span className="font-bold text-slate-100 truncate">{cam.name}</span>
                <span
                  className={`px-2 py-0.5 rounded-full text-[10px] font-bold ${
                    cam.is_active
                      ? "bg-emerald-500/20 text-emerald-300"
                      : "bg-slate-700 text-slate-400"
                  }`}
                >
                  {cam.is_active ? "AKTİF" : "PASİF"}
                </span>
              </div>
              <div className="text-slate-400">Konum: {cam.location || "—"}</div>
              <div className="text-[11px] font-mono text-slate-400 truncate">
                RTSP: {cam.rtsp_url}
              </div>
              {cam.webrtc_url && (
                <div className="text-[11px] font-mono text-cyan-300 truncate">
                  WebRTC: {cam.webrtc_url}
                </div>
              )}
              {cam.hls_url && (
                <div className="text-[11px] font-mono text-sky-300 truncate">
                  HLS: {cam.hls_url}
                </div>
              )}
            </div>

            {cameraMode === "v1" && (
              <div className="flex flex-col gap-1.5 shrink-0">
                <button
                  type="button"
                  onClick={() => onToggleCamera(cam.id)}
                  className="p-1.5 rounded-lg bg-[#080e1e] hover:bg-slate-800 border border-[#1e3358] text-amber-300 transition"
                  title="Aktif/Pasif Yap"
                >
                  <Power className="w-3.5 h-3.5" />
                </button>
                <button
                  type="button"
                  onClick={() => onDeleteCamera(cam.id)}
                  className="p-1.5 rounded-lg bg-red-600/20 hover:bg-red-600/40 border border-red-500/30 text-red-300 transition"
                  title="Kamerayı Sil"
                >
                  <Trash2 className="w-3.5 h-3.5" />
                </button>
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
