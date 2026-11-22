import React from "react";
import {
  Activity,
  AlertTriangle,
  Bell,
  BellOff,
  Radio,
  ShieldAlert,
  Smartphone,
} from "lucide-react";

export default function Header({
  connected,
  connectionMsg,
  fps,
  totalViolations,
  soundEnabled,
  onToggleSound,
  mediaMtxOnline,
}) {
  return (
    <header className="bg-[#0b1326] border-b border-[#1e3358] px-5 py-3 flex items-center justify-between gap-3 flex-wrap">
      <div className="flex items-center gap-3">
        <div className="bg-gradient-to-br from-cyan-400/20 to-blue-500/20 border border-[#00e5ff] text-[#00e5ff] font-extrabold px-3 py-1.5 rounded-lg tracking-wider text-sm flex items-center gap-2 shadow-[0_0_15px_rgba(0,229,255,0.15)]">
          <ShieldAlert className="w-4 h-4" />
          GÖKBÖRÜ AI
        </div>
        <div>
          <h1 className="font-bold text-[15px] text-slate-100 leading-tight">
            Gerçek Zamanlı Tütün Tespiti &amp; SOC Yönetim Konsolu
          </h1>
          <p className="text-xs text-slate-400">
            YOLO11m (Stage 5 Video+IR) • ByteTrack • Göreceli-Y • MediaMTX WebRTC/HLS • React + Tailwind
          </p>
        </div>
      </div>

      <div className="flex items-center gap-2 flex-wrap">
        <span
          className={`px-3 py-1.5 rounded-full text-xs font-semibold border inline-flex items-center gap-1.5 ${
            connected
              ? "border-emerald-500/40 text-emerald-300 bg-emerald-500/10"
              : "border-red-500/40 text-red-300 bg-red-500/10"
          }`}
        >
          <span
            className={`w-2 h-2 rounded-full ${
              connected ? "bg-emerald-400 animate-pulse" : "bg-red-400"
            }`}
          />
          {connectionMsg || (connected ? "Canlı Bağlı" : "Beklemede")}
        </span>

        <span
          className={`px-3 py-1.5 rounded-full text-xs font-semibold border inline-flex items-center gap-1.5 ${
            mediaMtxOnline
              ? "border-cyan-400/40 text-cyan-300 bg-cyan-500/10"
              : "border-slate-700 text-slate-400 bg-[#131e36]"
          }`}
          title="MediaMTX WebRTC / HLS Akış Sunucusu Durumu"
        >
          <Radio className="w-3.5 h-3.5" />
          MediaMTX: {mediaMtxOnline ? "Aktif" : "MJPEG Modu"}
        </span>

        <span className="px-3 py-1.5 rounded-full text-xs font-semibold border border-red-500/50 text-red-300 bg-red-500/15 inline-flex items-center gap-1.5">
          <AlertTriangle className="w-3.5 h-3.5" />
          {totalViolations} İhlal
        </span>

        <span className="px-3 py-1.5 rounded-full text-xs font-semibold border border-sky-400/40 text-sky-300 bg-sky-500/15 inline-flex items-center gap-1.5">
          <Activity className="w-3.5 h-3.5" />
          {Number(fps || 0).toFixed(1)} FPS
        </span>

        <button
          type="button"
          onClick={onToggleSound}
          className={`px-3 py-1.5 rounded-full text-xs font-semibold border inline-flex items-center gap-1.5 transition ${
            soundEnabled
              ? "border-amber-400/50 text-amber-300 bg-amber-500/15 hover:bg-amber-500/25"
              : "border-slate-600 text-slate-400 bg-[#131e36] hover:text-slate-200"
          }`}
          title={soundEnabled ? "Sesli İhlal Uyarısını Kapat" : "Sesli İhlal Uyarısını Aç"}
        >
          {soundEnabled ? <Bell className="w-3.5 h-3.5" /> : <BellOff className="w-3.5 h-3.5" />}
          {soundEnabled ? "Ses Açık" : "Sessiz"}
        </button>

        <a
          href="/mobile"
          target="_blank"
          rel="noreferrer"
          className="px-3 py-1.5 rounded-full text-xs font-semibold border border-[#00e5ff] text-[#00e5ff] bg-[#131e36] hover:bg-cyan-500/15 inline-flex items-center gap-1.5 transition"
        >
          <Smartphone className="w-3.5 h-3.5" />
          Mobil Panel
        </a>
      </div>
    </header>
  );
}
