import React, { useState } from "react";
import { Download, Film, Play, RefreshCw, X } from "lucide-react";

export default function RecordingsArchive({ clips, onRefresh }) {
  const [activeClip, setActiveClip] = useState(null);

  return (
    <div className="bg-[#0f172a] border border-[#1e3358] rounded-xl p-4 space-y-4">
      <div className="flex items-center justify-between gap-2">
        <div>
          <h2 className="text-base font-bold text-slate-100">
            Video Kayıt Arşivi (İhlal Klipleri + Manuel &amp; Telefon Kayıtları)
          </h2>
          <p className="text-xs text-slate-400">
            Toplam {(clips || []).length} kayıtlı H.264 video dosyası
          </p>
        </div>
        <button
          type="button"
          onClick={onRefresh}
          className="px-3 py-1.5 rounded-lg bg-[#131e36] hover:bg-slate-800 border border-[#1e3358] text-xs font-semibold text-slate-200 inline-flex items-center gap-1.5 transition"
        >
          <RefreshCw className="w-3.5 h-3.5 text-cyan-400" />
          Yenile
        </button>
      </div>

      {!clips || clips.length === 0 ? (
        <div className="py-12 text-center text-xs text-slate-500 border border-dashed border-[#1e3358] rounded-xl">
          Henüz kayıtlı video bulunmuyor. Canlı yayında kayıt başlatabilir veya video yükleyebilirsiniz.
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-3">
          {clips.map((c, idx) => (
            <div
              key={`${c.url}_${idx}`}
              className="bg-[#131e36] border border-[#1e3358] rounded-xl p-3.5 flex flex-col justify-between gap-3"
            >
              <div>
                <div className="flex items-center gap-2 text-slate-100 font-bold text-xs">
                  <Film className="w-4 h-4 text-sky-400 shrink-0" />
                  <span className="truncate">{c.title}</span>
                </div>
                <div className="text-[11px] text-slate-400 mt-1">
                  {c.timestamp} • {c.size_mb} MB •{" "}
                  <span className="text-cyan-300 uppercase">{c.kind}</span>
                </div>
              </div>
              <div className="flex items-center gap-2">
                <button
                  type="button"
                  onClick={() => setActiveClip(c)}
                  className="flex-1 py-1.5 px-3 rounded-lg bg-sky-600 hover:bg-sky-500 text-white text-xs font-semibold inline-flex items-center justify-center gap-1.5 transition"
                >
                  <Play className="w-3.5 h-3.5" />
                  Oynat
                </button>
                <a
                  href={c.url}
                  download={c.filename}
                  className="py-1.5 px-3 rounded-lg bg-[#080e1e] hover:bg-slate-800 border border-[#1e3358] text-slate-200 text-xs font-semibold inline-flex items-center gap-1 transition"
                >
                  <Download className="w-3.5 h-3.5" />
                  İndir
                </a>
              </div>
            </div>
          ))}
        </div>
      )}

      {activeClip && (
        <div
          className="fixed inset-0 z-50 bg-black/80 backdrop-blur-sm flex items-center justify-center p-4"
          onClick={() => setActiveClip(null)}
        >
          <div
            className="bg-[#0f172a] border border-cyan-400/60 rounded-2xl max-w-4xl w-full p-4 space-y-3"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-center justify-between">
              <strong className="text-sm text-slate-100">{activeClip.title}</strong>
              <button
                type="button"
                onClick={() => setActiveClip(null)}
                className="p-1.5 rounded-lg bg-[#131e36] hover:bg-slate-700 text-slate-300"
              >
                <X className="w-4 h-4" />
              </button>
            </div>
            <video
              src={activeClip.url}
              controls
              autoPlay
              playsInline
              className="w-full max-h-[72vh] rounded-xl bg-black"
            />
          </div>
        </div>
      )}
    </div>
  );
}
