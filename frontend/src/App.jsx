import React, { useCallback, useEffect, useState } from "react";
import { AlertTriangle, CheckCircle2, Eye, Film, ShieldOff } from "lucide-react";
import Header from "./components/Header.jsx";
import Sidebar from "./components/Sidebar.jsx";
import LiveCameraGrid from "./components/LiveCameraGrid.jsx";
import ViolationsTable from "./components/ViolationsTable.jsx";
import ViolationDetailModal from "./components/ViolationDetailModal.jsx";
import ViolationToast from "./components/ViolationToast.jsx";
import RecordingsArchive from "./components/RecordingsArchive.jsx";
import CameraManager from "./components/CameraManager.jsx";
import { api, normalizeViolation } from "./services/api.js";
import { useWebSocket } from "./hooks/useWebSocket.js";
import { playViolationAlarm } from "./utils/sound.js";

export default function App() {
  const [activeTab, setActiveTab] = useState("live");
  const [soundEnabled, setSoundEnabled] = useState(true);

  // Telemetri & Sistem Durumu
  const [connected, setConnected] = useState(false);
  const [connectionMsg, setConnectionMsg] = useState("Bağlanıyor...");
  const [fps, setFps] = useState(0);
  const [isRecording, setIsRecording] = useState(false);
  const [activeTracks, setActiveTracks] = useState([]);
  const [mobileUrl, setMobileUrl] = useState(`${window.location.origin}/mobile`);
  const [presetVideos, setPresetVideos] = useState([]);
  const [sourceInput, setSourceInput] = useState("");
  const [cigConf, setCigConf] = useState(0.35);
  const [consec, setConsec] = useState(10);
  const [uploadStatus, setUploadStatus] = useState("");
  const [mediaMtxOnline, setMediaMtxOnline] = useState(false);

  // Veriler
  const [cameras, setCameras] = useState([]);
  const [cameraMode, setCameraMode] = useState("legacy");
  const [events, setEvents] = useState([]);
  const [clips, setClips] = useState([]);

  // Etkileşim Durumları
  const [selectedEvent, setSelectedEvent] = useState(null);
  const [toasts, setToasts] = useState([]);

  const loadAllLists = useCallback(async () => {
    try {
      const [vData, rList, cData] = await Promise.all([
        api.getViolations({ page: 1, pageSize: 200 }),
        api.getRecordings().catch(() => []),
        api.getCameras(),
      ]);
      setEvents(vData.items || []);
      setClips(rList || []);
      setCameras(cData.cameras || []);
      setCameraMode(cData.mode || "legacy");
    } catch {
      // bağlantı hazır değilse sessizce geç
    }
  }, []);

  useEffect(() => {
    const init = async () => {
      try {
        const st = await api.getStatus();
        setSourceInput(st.source || "");
        if (st.cig_conf !== undefined) setCigConf(st.cig_conf);
        if (st.consec !== undefined) setConsec(st.consec);
        if (st.mobile_urls && st.mobile_urls.length > 0) {
          setMobileUrl(st.mobile_urls[0]);
        }
        setPresetVideos(st.preset_videos || []);
        setConnected(!!st.connected);
        setConnectionMsg(st.connection_msg || (st.connected ? "Canlı" : "Beklemede"));
        setFps(st.fps || 0);
      } catch {
        setConnectionMsg("Sunucu bekleniyor...");
      }

      const mtx = await api.getMediaMtxStatus();
      setMediaMtxOnline(!!mtx?.online);
      await loadAllLists();
    };
    init();
  }, [loadAllLists]);

  const dismissToast = useCallback((toastId) => {
    setToasts((prev) => prev.filter((t) => t.toastId !== toastId));
  }, []);

  // WebSocket Canlı Akış & Pop-Up İhlal Bildirimi (İP 5.3)
  useWebSocket({
    onTelemetry: (msg) => {
      setConnected(!!msg.connected);
      setConnectionMsg(msg.connection_msg || (msg.connected ? "Canlı" : "Beklemede"));
      setFps(Number(msg.fps || 0));
      setIsRecording(!!msg.is_recording);
      setActiveTracks(msg.active_tracks || []);
    },
    onViolation: (rawEvent) => {
      const ev = normalizeViolation(rawEvent);
      if (!ev) return;

      setEvents((prev) => {
        if (prev.some((x) => x.id === ev.id)) return prev;
        return [ev, ...prev];
      });

      if (soundEnabled) {
        playViolationAlarm();
      }

      const toastId = `${ev.id}_${Date.now()}`;
      setToasts((prev) => [{ toastId, event: ev }, ...prev].slice(0, 4));
      setTimeout(() => {
        setToasts((prev) => prev.filter((t) => t.toastId !== toastId));
      }, 12000);
    },
    onClipReady: (msg) => {
      setEvents((prev) =>
        prev.map((x) => (x.id === msg.alert_id ? { ...x, clip_url: msg.clip_url } : x))
      );
      if (msg.recording) {
        setClips((prev) => {
          const exists = prev.some((c) => c.id === msg.recording.id || c.url === msg.recording.url);
          return exists ? prev : [msg.recording, ...prev];
        });
      }
    },
    onViolationUpdated: (rawEvent) => {
      const ev = normalizeViolation(rawEvent);
      if (!ev) return;
      setEvents((prev) => prev.map((x) => (x.id === ev.id ? { ...x, ...ev } : x)));
      setSelectedEvent((prev) => (prev && prev.id === ev.id ? { ...prev, ...ev } : prev));
    },
    onRecordingSaved: () => {
      api.getRecordings().then(setClips).catch(() => {});
    },
  });

  // İP 5.6: Operatör İşaretleme / Hatalı Tespit Geri Bildirimi
  const handleFlagViolation = async (alertId, status, operatorNotes = "") => {
    const res = await api.flagViolation(alertId, status, operatorNotes);
    if (res?.event) {
      setEvents((prev) =>
        prev.map((x) =>
          x.id === alertId
            ? { ...x, ...res.event, status, operator_notes: operatorNotes || x.operator_notes }
            : x
        )
      );
      setSelectedEvent((prev) =>
        prev && prev.id === alertId
          ? { ...prev, ...res.event, status, operator_notes: operatorNotes || prev.operator_notes }
          : prev
      );
    }
    return res;
  };

  const handleConnectSource = async (overrideSource) => {
    const src = (overrideSource ?? sourceInput).trim();
    if (!src) return;
    await api.switchSource(src);
  };

  const handleConfigChange = async (newConf, newConsec) => {
    setCigConf(newConf);
    setConsec(newConsec);
    try {
      await api.updateConfig(newConf, newConsec);
    } catch {
      // ignore if backend not running engine
    }
  };

  const handleToggleRecord = async () => {
    if (isRecording) {
      await api.stopRecording();
    } else {
      await api.startRecording();
    }
    const rList = await api.getRecordings().catch(() => []);
    setClips(rList);
  };

  const handleUploadVideo = async (file) => {
    setUploadStatus(`Yükleniyor ve yapay zekâ analizi yapılıyor (${file.name})...`);
    try {
      const data = await api.uploadVideo(file, 2);
      if (data.ok && data.recording) {
        setUploadStatus(`Tamamlandı: ${data.recording.title}`);
        await loadAllLists();
      } else {
        setUploadStatus("Video işlenemedi.");
      }
    } catch (err) {
      setUploadStatus("Yükleme hatası: " + err.message);
    }
  };

  const handleClearHistory = async () => {
    await api.clearHistory();
    await loadAllLists();
  };

  const handleCreateCamera = async (payload) => {
    await api.createCamera(payload);
    await loadAllLists();
  };

  const handleToggleCamera = async (id) => {
    await api.toggleCamera(id);
    await loadAllLists();
  };

  const handleDeleteCamera = async (id) => {
    await api.deleteCamera(id);
    await loadAllLists();
  };

  return (
    <div className="min-h-screen flex flex-col bg-[#080d1a] text-slate-200">
      <Header
        connected={connected}
        connectionMsg={connectionMsg}
        fps={fps}
        totalViolations={events.length}
        soundEnabled={soundEnabled}
        onToggleSound={() => setSoundEnabled((s) => !s)}
        mediaMtxOnline={mediaMtxOnline}
      />

      {/* Canlı Pop-Up İhlal Bildirimleri (İP 5.3) */}
      <ViolationToast
        toasts={toasts}
        onDismiss={dismissToast}
        onInspect={(ev) => setSelectedEvent(ev)}
        onQuickFlag={(id, st) => handleFlagViolation(id, st)}
      />

      {/* Ana 3 Sütunlu SOC Yerleşimi */}
      <div className="flex-1 grid grid-cols-1 lg:grid-cols-[240px_1fr_340px] gap-3.5 p-3.5">
        <Sidebar
          activeTab={activeTab}
          onTabChange={setActiveTab}
          violationCount={events.length}
          clipCount={clips.length}
          cameraCount={cameras.length}
          mobileUrl={mobileUrl}
        />

        <main className="min-w-0">
          {activeTab === "live" && (
            <LiveCameraGrid
              cameras={cameras}
              sourceInput={sourceInput}
              onSourceInputChange={setSourceInput}
              onConnectSource={handleConnectSource}
              onStopStream={() => api.stopStream()}
              presetVideos={presetVideos}
              cigConf={cigConf}
              consec={consec}
              onConfigChange={handleConfigChange}
              isRecording={isRecording}
              onToggleRecord={handleToggleRecord}
              onUploadVideo={handleUploadVideo}
              uploadStatus={uploadStatus}
              activeTracks={activeTracks}
            />
          )}

          {activeTab === "violations" && (
            <ViolationsTable
              events={events}
              cameras={cameras}
              onSelectEvent={(ev) => setSelectedEvent(ev)}
              onQuickFlag={(id, st) => handleFlagViolation(id, st)}
              onClearHistory={handleClearHistory}
              onRefresh={loadAllLists}
            />
          )}

          {activeTab === "recordings" && (
            <RecordingsArchive clips={clips} onRefresh={loadAllLists} />
          )}

          {activeTab === "cameras" && (
            <CameraManager
              cameras={cameras}
              cameraMode={cameraMode}
              onCreateCamera={handleCreateCamera}
              onToggleCamera={handleToggleCamera}
              onDeleteCamera={handleDeleteCamera}
            />
          )}
        </main>

        {/* Sağ Sütun: Anlık WebSocket İhlal Akışı & Son Kayıtlar */}
        <section className="flex flex-col gap-3.5 lg:max-h-[calc(100vh-92px)] lg:overflow-y-auto pr-0.5">
          <div className="bg-[#0f172a] border border-[#1e3358] rounded-xl p-3.5">
            <div className="flex items-center justify-between mb-2.5">
              <h3 className="text-xs font-bold uppercase tracking-wider text-[#00e5ff] flex items-center gap-1.5">
                <AlertTriangle className="w-3.5 h-3.5 text-red-400" />
                Anlık İhlal Akışı (WebSocket)
              </h3>
              <button
                type="button"
                onClick={() => setActiveTab("violations")}
                className="text-[11px] text-slate-400 hover:text-[#00e5ff]"
              >
                Tüm Tablo →
              </button>
            </div>

            {events.length === 0 ? (
              <p className="text-xs text-slate-500">Henüz ihlal tetiklenmedi.</p>
            ) : (
              <div className="space-y-2.5">
                {events.slice(0, 6).map((ev) => (
                  <div
                    key={ev.id}
                    className={`bg-[#131e36] border rounded-xl p-2.5 text-xs transition ${
                      ev.status === "FALSE_POSITIVE"
                        ? "border-slate-600/50 opacity-65"
                        : ev.status === "DISPATCHED"
                        ? "border-emerald-500/60"
                        : "border-red-500/50"
                    }`}
                  >
                    <div className="flex items-center justify-between font-bold text-[11px]">
                      <span className="text-slate-100">
                        Track #{ev.track_id} • %{Math.round((ev.conf || 0) * 100)}
                      </span>
                      <span
                        className={
                          ev.status === "FALSE_POSITIVE"
                            ? "text-slate-400"
                            : ev.status === "DISPATCHED"
                            ? "text-emerald-400"
                            : "text-red-400"
                        }
                      >
                        {ev.status === "FALSE_POSITIVE"
                          ? "HATALI TESPİT"
                          : ev.status === "DISPATCHED"
                          ? "DEVRİYEDE"
                          : "AKTİF İHLAL"}
                      </span>
                    </div>

                    {ev.snapshot_url && (
                      <img
                        src={ev.person_crop_url || ev.snapshot_url}
                        alt="Kanıt"
                        onClick={() => setSelectedEvent(ev)}
                        className="w-full h-28 object-cover rounded-lg my-2 cursor-pointer bg-black border border-[#1e3358]"
                      />
                    )}

                    <div className="text-[11px] text-slate-400 leading-relaxed">
                      {ev.timestamp} • Y_rel: {ev.y_rel}
                      <div className="truncate">{ev.camera_name}</div>
                    </div>

                    <div className="mt-2 flex items-center gap-1.5">
                      <button
                        type="button"
                        onClick={() => setSelectedEvent(ev)}
                        className="flex-1 py-1 px-2 rounded-md bg-sky-600 hover:bg-sky-500 text-white text-[11px] font-semibold inline-flex items-center justify-center gap-1"
                      >
                        <Eye className="w-3 h-3" />
                        Detay
                      </button>
                      <button
                        type="button"
                        onClick={() => handleFlagViolation(ev.id, "DISPATCHED")}
                        className="py-1 px-2 rounded-md bg-emerald-600 hover:bg-emerald-500 text-white text-[11px] font-semibold"
                        title="Devriyeye İlet"
                      >
                        <CheckCircle2 className="w-3.5 h-3.5" />
                      </button>
                      <button
                        type="button"
                        onClick={() => handleFlagViolation(ev.id, "FALSE_POSITIVE")}
                        className="py-1 px-2 rounded-md bg-slate-700 hover:bg-slate-600 text-slate-200 text-[11px] font-semibold"
                        title="Hatalı Tespit"
                      >
                        <ShieldOff className="w-3.5 h-3.5" />
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          <div className="bg-[#0f172a] border border-[#1e3358] rounded-xl p-3.5">
            <h3 className="text-xs font-bold uppercase tracking-wider text-sky-300 mb-2.5 flex items-center gap-1.5">
              <Film className="w-3.5 h-3.5" />
              Son Video Kayıtları
            </h3>
            {clips.length === 0 ? (
              <p className="text-xs text-slate-500">Henüz video kaydı yok.</p>
            ) : (
              <div className="space-y-2">
                {clips.slice(0, 4).map((c, idx) => (
                  <div
                    key={`${c.url}_${idx}`}
                    className="bg-[#131e36] border border-[#1e3358] rounded-lg p-2.5 text-xs"
                  >
                    <div className="font-semibold text-slate-100 truncate">{c.title}</div>
                    <div className="text-[11px] text-slate-400 mt-0.5">
                      {c.timestamp} ({c.size_mb} MB)
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </section>
      </div>

      {/* Olay Detay & Hatalı Tespit Geri Bildirim Modalı (İP 5.5 & 5.6) */}
      <ViolationDetailModal
        event={selectedEvent}
        onClose={() => setSelectedEvent(null)}
        onFlag={handleFlagViolation}
      />
    </div>
  );
}
