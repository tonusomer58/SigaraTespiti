import React, { useState } from "react";
import {
  AlertOctagon,
  Camera,
  Check,
  Copy,
  Film,
  LayoutGrid,
  Smartphone,
} from "lucide-react";

export default function Sidebar({
  activeTab,
  onTabChange,
  violationCount,
  clipCount,
  cameraCount,
  mobileUrl,
}) {
  const [copied, setCopied] = useState(false);

  const navItems = [
    {
      id: "live",
      label: "Çoklu Kamera Gridi",
      icon: LayoutGrid,
      badge: cameraCount > 0 ? cameraCount : null,
      badgeCls: "bg-cyan-600",
    },
    {
      id: "violations",
      label: "İhlal Arşivi & Tablo",
      icon: AlertOctagon,
      badge: violationCount,
      badgeCls: "bg-red-600",
    },
    {
      id: "recordings",
      label: "Video Kayıt Arşivi",
      icon: Film,
      badge: clipCount,
      badgeCls: "bg-sky-600",
    },
    {
      id: "cameras",
      label: "Kamera Yönetimi",
      icon: Camera,
      badge: null,
      badgeCls: "bg-slate-600",
    },
  ];

  const handleCopy = () => {
    if (!mobileUrl) return;
    navigator.clipboard?.writeText(mobileUrl).catch(() => {});
    setCopied(true);
    setTimeout(() => setCopied(false), 1800);
  };

  return (
    <aside className="bg-[#0f172a] border border-[#1e3358] rounded-xl p-3.5 flex flex-col justify-between gap-4">
      <div>
        <div className="text-[11px] font-semibold uppercase tracking-wider text-slate-500 px-2 mb-2">
          Konsol Modülleri
        </div>
        <nav className="space-y-1.5">
          {navItems.map((item) => {
            const Icon = item.icon;
            const active = activeTab === item.id;
            return (
              <button
                key={item.id}
                type="button"
                onClick={() => onTabChange(item.id)}
                className={`w-full text-left px-3 py-2.5 rounded-lg text-[13px] font-medium flex items-center justify-between transition border ${
                  active
                    ? "bg-cyan-400/10 border-cyan-400/40 text-slate-100"
                    : "bg-transparent border-transparent text-slate-400 hover:bg-cyan-400/5 hover:text-slate-200"
                }`}
              >
                <span className="flex items-center gap-2.5">
                  <Icon className={`w-4 h-4 ${active ? "text-[#00e5ff]" : "text-slate-400"}`} />
                  {item.label}
                </span>
                {item.badge !== null && (
                  <span
                    className={`${item.badgeCls} text-white text-[11px] font-bold px-2 py-0.5 rounded-full`}
                  >
                    {item.badge}
                  </span>
                )}
              </button>
            );
          })}
        </nav>

        <div className="mt-5 p-3 rounded-xl bg-[#0b1326] border border-dashed border-cyan-400/60 text-xs">
          <div className="font-bold text-[#00e5ff] flex items-center gap-1.5">
            <Smartphone className="w-3.5 h-3.5" />
            Telefondan Canlı Erişim
          </div>
          <p className="text-slate-400 mt-1 leading-relaxed">
            Aynı Wi-Fi ağındaki telefondan Mobil Paneli açmak için:
          </p>
          <code className="block my-2 px-2 py-1.5 bg-[#060a14] rounded-md text-[#00e5ff] break-all text-[11px]">
            {mobileUrl || "Yükleniyor..."}
          </code>
          <button
            type="button"
            onClick={handleCopy}
            className="w-full py-1.5 px-2.5 rounded-lg bg-sky-600 hover:bg-sky-500 text-white font-semibold text-xs inline-flex items-center justify-center gap-1.5 transition"
          >
            {copied ? <Check className="w-3.5 h-3.5" /> : <Copy className="w-3.5 h-3.5" />}
            {copied ? "Kopyalandı" : "Mobil Adresi Kopyala"}
          </button>

          <hr className="border-[#1e3358] my-3" />
          <div className="font-bold text-amber-400">IP Webcam / RTSP İpucu</div>
          <p className="text-slate-400 mt-1 leading-relaxed">
            Android <b>IP Webcam</b> → <i>Start Server</i> sonrası adresi kaynak kutusuna yazın:
          </p>
          <code className="block mt-1.5 px-2 py-1 bg-[#060a14] rounded text-amber-300 text-[11px] break-all">
            http://TELEFON_IP:8080/video
          </code>
        </div>
      </div>

      <div className="text-[11px] text-slate-500 px-1 pt-2 border-t border-[#1e3358]/60">
        İP 5 • Emirhan Koç — React + Tailwind SOC Konsolu
      </div>
    </aside>
  );
}
