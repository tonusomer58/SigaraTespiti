import React from "react";
import { AlertTriangle, CheckCircle2, Eye, ShieldOff, X } from "lucide-react";

/**
 * İP 5.3: WebSocket Üzerinden Anlık Sesli/Görsel Pop-Up İhlal Bildirimleri
 */
export default function ViolationToast({ toasts, onDismiss, onInspect, onQuickFlag }) {
  if (!toasts || toasts.length === 0) return null;

  return (
    <div className="fixed top-4 right-4 z-50 flex flex-col gap-2.5 w-[350px] max-w-[calc(100vw-2rem)]">
      {toasts.map((toast) => (
        <div
          key={toast.toastId}
          className="animate-slide-in bg-[#0f172a]/95 backdrop-blur-md border border-red-500/80 shadow-[0_0_25px_rgba(239,68,68,0.3)] rounded-xl p-3 text-xs"
        >
          <div className="flex items-start justify-between gap-2">
            <div className="flex items-center gap-2 text-red-400 font-bold">
              <span className="p-1 rounded-lg bg-red-500/20">
                <AlertTriangle className="w-4 h-4 animate-pulse" />
              </span>
              <div>
                <div>YENİ İHLAL TESPİT EDİLDİ</div>
                <div className="text-[11px] font-normal text-slate-400">
                  {toast.event.camera_name} • {toast.event.timestamp}
                </div>
              </div>
            </div>
            <button
              type="button"
              onClick={() => onDismiss(toast.toastId)}
              className="text-slate-400 hover:text-white p-0.5"
            >
              <X className="w-4 h-4" />
            </button>
          </div>

          <div className="mt-2.5 flex gap-2.5 items-center">
            {toast.event.snapshot_url && (
              <img
                src={toast.event.person_crop_url || toast.event.snapshot_url}
                alt="İhlal Kanıtı"
                onClick={() => onInspect(toast.event)}
                className="w-20 h-16 object-cover rounded-lg border border-red-500/40 cursor-pointer shrink-0 bg-black"
              />
            )}
            <div className="text-slate-300 space-y-0.5 leading-snug">
              <div>
                <b>Track #{toast.event.track_id}</b> •{" "}
                <span className="text-red-300 font-bold">
                  %{Math.round((toast.event.conf || 0) * 100)} Güven
                </span>
              </div>
              <div className="text-[11px] text-slate-400">
                Y_rel: {toast.event.y_rel} • {toast.event.crowd_person_count || 1} kişi
              </div>
            </div>
          </div>

          <div className="mt-2.5 flex items-center gap-1.5">
            <button
              type="button"
              onClick={() => {
                onInspect(toast.event);
                onDismiss(toast.toastId);
              }}
              className="flex-1 py-1.5 px-2 rounded-lg bg-sky-600 hover:bg-sky-500 text-white font-semibold inline-flex items-center justify-center gap-1 transition"
            >
              <Eye className="w-3.5 h-3.5" />
              Detay
            </button>
            <button
              type="button"
              onClick={() => {
                onQuickFlag(toast.event.id, "DISPATCHED");
                onDismiss(toast.toastId);
              }}
              className="py-1.5 px-2 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white font-semibold inline-flex items-center gap-1 transition"
              title="Güvenlik Devriyesine İlet"
            >
              <CheckCircle2 className="w-3.5 h-3.5" />
              İlet
            </button>
            <button
              type="button"
              onClick={() => {
                onQuickFlag(toast.event.id, "FALSE_POSITIVE");
                onDismiss(toast.toastId);
              }}
              className="py-1.5 px-2 rounded-lg bg-slate-700 hover:bg-slate-600 text-slate-200 font-semibold inline-flex items-center gap-1 transition"
              title="Hatalı Tespit Olarak İşaretle"
            >
              <ShieldOff className="w-3.5 h-3.5" />
              Hatalı
            </button>
          </div>
        </div>
      ))}
    </div>
  );
}
