import React, { useState } from "react";
import {
  Circle,
  Grid2x2,
  Grid3x3,
  Link2,
  RefreshCw,
  Sliders,
  Square,
  SquareDot,
  Upload,
  Users,
} from "lucide-react";
import CameraTile from "./CameraTile.jsx";

export default function LiveCameraGrid({
  cameras,
  sourceInput,
  onSourceInputChange,
  onConnectSource,
  onStopStream,
  presetVideos,
  cigConf,
  consec,
  onConfigChange,
  isRecording,
  onToggleRecord,
  onUploadVideo,
  uploadStatus,
  activeTracks,
}) {
  const [gridMode, setGridMode] = useState("1x1"); // 1x1 | 2x2 | 3x3
  const [focusedCamId, setFocusedCamId] = useState(null);
  const [streamNonce, setStreamNonce] = useState(1);

  React.useEffect(() => {
    if (cameras && cameras.length > 1) {
      setGridMode((prev) => (prev === "1x1" ? "2x2" : prev));
    }
  }, [cameras?.length]);

  const slotCount = gridMode === "1x1" ? 1 : gridMode === "2x2" ? 4 : 9;

  // Eğer kayıtlı kamera sayısı grid boyutundan azsa, kalan slotlara pasif yer tutucu veya sadece mevcut kameraları göster
  const visibleCameras = (() => {
    if (focusedCamId !== null) {
      const found = cameras.find((c) => c.id === focusedCamId);
      if (found) return [found];
    }
    const list = cameras.slice(0, slotCount);
    if (list.length === 0) {
      return [
        {
          id: 1,
          name: "Ana Canlı Kamera (CAM-01)",
          location: "Varsayılan Akış",
          stream_key: "cam1",
          is_active: true,
          mjpeg_url: "/stream",
        },
      ];
    }
    return list;
  })();

  const gridClass =
    focusedCamId !== null || gridMode === "1x1"
      ? "grid-cols-1"
      : gridMode === "2x2"
      ? "grid-cols-1 md:grid-cols-2"
      : "grid-cols-1 md:grid-cols-2 xl:grid-cols-3";

  const handleToggleFocus = (camId) => {
    setFocusedCamId((prev) => (prev === camId ? null : camId));
  };

  return (
    <div className="bg-[#0f172a] border border-[#1e3358] rounded-xl p-4 space-y-4">
      {/* Üst Grid Kontrol Çubuğu */}
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <span className="text-xs font-bold uppercase tracking-wider text-slate-400">
            Çoklu Kamera İzleme Düzeni:
          </span>
          <div className="inline-flex rounded-lg bg-[#080e1e] border border-[#1e3358] p-0.5">
            {[
              { id: "1x1", label: "1x1", Icon: SquareDot },
              { id: "2x2", label: "2x2", Icon: Grid2x2 },
              { id: "3x3", label: "3x3", Icon: Grid3x3 },
            ].map(({ id, label, Icon }) => {
              const active = focusedCamId === null && gridMode === id;
              return (
                <button
                  key={id}
                  type="button"
                  onClick={() => {
                    setFocusedCamId(null);
                    setGridMode(id);
                  }}
                  className={`px-2.5 py-1 rounded-md text-xs font-semibold inline-flex items-center gap-1 transition ${
                    active
                      ? "bg-cyan-500/20 text-[#00e5ff] border border-cyan-400/40"
                      : "text-slate-400 hover:text-slate-200"
                  }`}
                >
                  <Icon className="w-3.5 h-3.5" />
                  {label}
                </button>
              );
            })}
          </div>
          <span className="text-xs text-slate-500">
            ({cameras.filter((c) => c.is_active).length} / {cameras.length} aktif kamera)
          </span>
        </div>

        <button
          type="button"
          onClick={() => setStreamNonce((n) => n + 1)}
          className="px-3 py-1.5 rounded-lg bg-[#131e36] hover:bg-slate-800 border border-[#1e3358] text-xs font-semibold text-slate-200 inline-flex items-center gap-1.5 transition"
        >
          <RefreshCw className="w-3.5 h-3.5 text-cyan-400" />
          Tüm Akışları Yenile
        </button>
      </div>

      {/* Çoklu Kamera Gridi (1x1 / 2x2 / 3x3) */}
      <div className={`grid ${gridClass} gap-3`}>
        {visibleCameras.map((cam, idx) => (
          <CameraTile
            key={cam.id}
            camera={cam}
            isPrimary={idx === 0}
            isFocused={focusedCamId === cam.id || gridMode === "1x1"}
            onToggleFocus={handleToggleFocus}
            streamNonce={streamNonce}
          />
        ))}
      </div>

      {/* Canlı Kaynak & Kayıt Araç Çubuğu */}
      <div className="flex flex-wrap items-center gap-2 pt-1">
        <input
          type="text"
          value={sourceInput}
          onChange={(e) => onSourceInputChange(e.target.value)}
          placeholder="http://192.168.1.45:8080/video veya rtsp://... veya 0 (Webcam)"
          className="flex-1 min-w-[220px] bg-[#080e1e] border border-[#1e3358] focus:border-cyan-400 focus:outline-none text-slate-100 px-3 py-2 rounded-lg text-xs"
        />
        <button
          type="button"
          onClick={() => {
            onConnectSource();
            setTimeout(() => setStreamNonce((n) => n + 1), 400);
          }}
          className="px-3.5 py-2 rounded-lg bg-sky-600 hover:bg-sky-500 border border-sky-400/50 text-white text-xs font-semibold inline-flex items-center gap-1.5 transition"
        >
          <Link2 className="w-3.5 h-3.5" />
          Kameraya Bağlan
        </button>

        <button
          type="button"
          onClick={onToggleRecord}
          className={`px-3.5 py-2 rounded-lg text-white text-xs font-semibold inline-flex items-center gap-1.5 border transition ${
            isRecording
              ? "bg-slate-600 hover:bg-slate-500 border-slate-400/50"
              : "bg-red-600 hover:bg-red-500 border-red-400/50"
          }`}
        >
          {isRecording ? (
            <>
              <Square className="w-3.5 h-3.5 fill-current" />
              Kaydı Durdur
            </>
          ) : (
            <>
              <Circle className="w-3.5 h-3.5 fill-current" />
              Canlı Kayıt Başlat
            </>
          )}
        </button>

        <label className="px-3.5 py-2 rounded-lg bg-emerald-600 hover:bg-emerald-500 border border-emerald-400/50 text-white text-xs font-semibold inline-flex items-center gap-1.5 cursor-pointer transition">
          <Upload className="w-3.5 h-3.5" />
          Video Yükle &amp; Analiz Et
          <input
            type="file"
            accept="video/*"
            className="hidden"
            onChange={(e) => {
              if (e.target.files?.[0]) {
                onUploadVideo(e.target.files[0]);
                e.target.value = "";
              }
            }}
          />
        </label>
      </div>

      {uploadStatus && (
        <div className="text-xs text-[#00e5ff] bg-cyan-500/10 border border-cyan-500/30 rounded-lg px-3 py-2">
          {uploadStatus}
        </div>
      )}

      {/* Alt Kontroller: Hazır Kaynaklar & Eşik Ayarları + Canlı ByteTrack FSM */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
        <div className="bg-[#131e36] border border-[#1e3358] rounded-xl p-3.5">
          <h4 className="text-[11px] font-bold uppercase tracking-wider text-slate-400 mb-2.5 flex items-center gap-1.5">
            <Sliders className="w-3.5 h-3.5 text-cyan-400" />
            Hazır Kaynaklar &amp; Algılama Eşikleri
          </h4>
          <div className="flex gap-2">
            <select
              defaultValue=""
              onChange={(e) => {
                if (e.target.value) {
                  onSourceInputChange(e.target.value);
                  onConnectSource(e.target.value);
                  setTimeout(() => setStreamNonce((n) => n + 1), 400);
                }
              }}
              className="flex-1 bg-[#080e1e] border border-[#1e3358] text-slate-200 px-2.5 py-1.5 rounded-lg text-xs"
            >
              <option value="">-- Hazır Kaynak Seçin --</option>
              <option value="0">Bilgisayar / Dahili Kamera (0)</option>
              <option value="1">Harici / Sanal Kamera (1)</option>
              <option value="2">Harici / Sanal Kamera (2)</option>
              <option value="3">DroidCam / Sanal Kamera (3)</option>
              {(presetVideos || []).map((v) => (
                <option key={v.value} value={v.value}>
                  Video: {v.label}
                </option>
              ))}
            </select>
            <button
              type="button"
              onClick={onStopStream}
              className="px-3 py-1.5 rounded-lg bg-slate-700 hover:bg-slate-600 text-xs font-semibold text-white transition"
            >
              Durdur
            </button>
          </div>

          <div className="mt-3 grid grid-cols-2 gap-3 text-xs">
            <label className="flex flex-col gap-1 text-slate-300">
              <span>
                Güven Eşiği: <b className="text-[#00e5ff]">{Number(cigConf).toFixed(2)}</b>
              </span>
              <input
                type="range"
                min="0.20"
                max="0.75"
                step="0.05"
                value={cigConf}
                onChange={(e) => onConfigChange(parseFloat(e.target.value), consec)}
                className="accent-cyan-400"
              />
            </label>
            <label className="flex flex-col gap-1 text-slate-300">
              <span>
                Kare Eşiği (FSM): <b className="text-[#00e5ff]">{consec}</b>
              </span>
              <input
                type="range"
                min="3"
                max="20"
                step="1"
                value={consec}
                onChange={(e) => onConfigChange(cigConf, parseInt(e.target.value, 10))}
                className="accent-cyan-400"
              />
            </label>
          </div>
        </div>

        <div className="bg-[#131e36] border border-[#1e3358] rounded-xl p-3.5">
          <h4 className="text-[11px] font-bold uppercase tracking-wider text-slate-400 mb-2.5 flex items-center gap-1.5">
            <Users className="w-3.5 h-3.5 text-amber-400" />
            Canlı ByteTrack Kişi &amp; FSM Sayaçları
          </h4>
          {!activeTracks || activeTracks.length === 0 ? (
            <div className="text-xs text-slate-500 py-2">Karede takip edilen aktif kişi bekleniyor...</div>
          ) : (
            <div className="space-y-2 max-h-[115px] overflow-y-auto pr-1">
              {activeTracks.map((t) => {
                const pct = Math.min(100, Math.round((t.frames / Math.max(1, t.threshold)) * 100));
                const triggered = t.state !== "IDLE" && t.frames >= t.threshold;
                return (
                  <div
                    key={t.track_id}
                    className="flex items-center justify-between gap-2 text-xs pb-1.5 border-b border-slate-800"
                  >
                    <span className="text-slate-200">
                      <b>ID:{t.track_id}</b>{" "}
                      <span className="text-slate-400">
                        [{t.state} {t.frames}/{t.threshold}]
                      </span>
                    </span>
                    <div className="w-28 h-2 bg-[#090e1c] rounded-full overflow-hidden">
                      <div
                        className={`h-full transition-all duration-200 ${
                          triggered ? "bg-red-500" : "bg-amber-400"
                        }`}
                        style={{ width: `${pct}%` }}
                      />
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
