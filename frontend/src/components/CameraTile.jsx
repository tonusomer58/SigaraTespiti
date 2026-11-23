import React, { useEffect, useRef, useState } from "react";
import Hls from "hls.js";
import { Maximize2, Minimize2, Radio, RefreshCw, VideoOff } from "lucide-react";

/**
 * Tekil Kamera Akış Hücresi (İP 5.2)
 * Protokol Önceliği (Auto modunda):
 *   1. MediaMTX WebRTC (WHEP <500ms) -> RTCPeerConnection
 *   2. MediaMTX HLS (.m3u8) -> hls.js / native Safari HLS
 *   3. Yerel MJPEG (/stream) -> gokboru_panel.py fallback
 */
export default function CameraTile({
  camera,
  isPrimary = false,
  isFocused = false,
  onToggleFocus,
  streamNonce = 0,
}) {
  const videoRef = useRef(null);
  const pcRef = useRef(null);
  const hlsRef = useRef(null);
  const localStreamRef = useRef(null);

  const isLocalWebcam =
    camera.stream_key === "webcam" && !camera.mjpeg_url;

  const getDefaultProto = () =>
    isLocalWebcam ? "webcam" : camera.mjpeg_url && !camera.webrtc_url ? "mjpeg" : "auto";

  const [protocolPref, setProtocolPref] = useState(getDefaultProto); // auto | webrtc | hls | mjpeg | webcam | browser_cam
  const userSelectedRef = useRef(false);
  const [activeProto, setActiveProto] = useState("init");
  const [statusMsg, setStatusMsg] = useState("Bağlanıyor...");
  const [retryCount, setRetryCount] = useState(0);

  useEffect(() => {
    userSelectedRef.current = false;
    setProtocolPref(
      isLocalWebcam ? "webcam" : camera.mjpeg_url && !camera.webrtc_url ? "mjpeg" : "auto"
    );
  }, [camera.id, camera.stream_key, camera.webrtc_url, camera.mjpeg_url, isLocalWebcam]);

  const cleanupStreams = () => {
    if (localStreamRef.current) {
      try {
        localStreamRef.current.getTracks().forEach((t) => t.stop());
      } catch {
        // ignore
      }
      localStreamRef.current = null;
    }
    if (pcRef.current) {
      try {
        pcRef.current.close();
      } catch {
        // ignore
      }
      pcRef.current = null;
    }
    if (hlsRef.current) {
      try {
        hlsRef.current.destroy();
      } catch {
        // ignore
      }
      hlsRef.current = null;
    }
    if (videoRef.current) {
      videoRef.current.srcObject = null;
      videoRef.current.removeAttribute("src");
    }
  };

  useEffect(() => {
    let cancelled = false;

    const startHls = () => {
      if (cancelled) return;
      if (!camera.hls_url) {
        if (isPrimary || camera.mjpeg_url) {
          setActiveProto("mjpeg");
          setStatusMsg("MJPEG Canlı");
        } else {
          setActiveProto("offline");
          setStatusMsg("HLS/WebRTC akışı bulunamadı");
        }
        return;
      }

      const video = videoRef.current;
      if (!video) return;

      setActiveProto("hls");
      setStatusMsg("HLS Bağlanıyor...");

      if (Hls.isSupported()) {
        const hls = new Hls({
          lowLatencyMode: true,
          liveSyncDurationCount: 2,
          maxBufferLength: 6,
        });
        hlsRef.current = hls;
        hls.loadSource(camera.hls_url);
        hls.attachMedia(video);
        hls.on(Hls.Events.MANIFEST_PARSED, () => {
          if (!cancelled) {
            setStatusMsg("HLS Canlı");
            video.play().catch(() => {});
          }
        });
        hls.on(Hls.Events.ERROR, (_ev, data) => {
          if (data.fatal && !cancelled) {
            hls.destroy();
            hlsRef.current = null;
            if (isPrimary || camera.mjpeg_url) {
              setActiveProto("mjpeg");
              setStatusMsg("MJPEG Fallback");
            } else {
              setActiveProto("offline");
              setStatusMsg("Akış erişilemiyor (MediaMTX kapalı)");
            }
          }
        });
      } else if (video.canPlayType("application/vnd.apple.mpegurl")) {
        video.src = camera.hls_url;
        video.play().catch(() => {});
        setStatusMsg("HLS Native");
      } else if (isPrimary || camera.mjpeg_url) {
        setActiveProto("mjpeg");
        setStatusMsg("MJPEG Fallback");
      } else {
        setActiveProto("offline");
        setStatusMsg("Tarayıcı HLS desteklemiyor");
      }
    };

    const startWebRTC = async () => {
      if (cancelled) return;
      if (!camera.webrtc_url) {
        startHls();
        return;
      }

      setActiveProto("webrtc");
      setStatusMsg("WebRTC WHEP (<500ms)...");

      try {
        const pc = new RTCPeerConnection({
          iceServers: [{ urls: "stun:stun.l.google.com:19302" }],
        });
        pcRef.current = pc;
        pc.addTransceiver("video", { direction: "recvonly" });
        pc.addTransceiver("audio", { direction: "recvonly" });

        pc.ontrack = (event) => {
          if (videoRef.current && event.streams && event.streams[0]) {
            videoRef.current.srcObject = event.streams[0];
            videoRef.current.play().catch(() => {});
          }
        };

        const offer = await pc.createOffer();
        await pc.setLocalDescription(offer);

        await new Promise((resolve) => {
          if (pc.iceGatheringState === "complete") {
            resolve();
          } else {
            const onState = () => {
              if (pc.iceGatheringState === "complete") {
                pc.removeEventListener("icegatheringstatechange", onState);
                resolve();
              }
            };
            pc.addEventListener("icegatheringstatechange", onState);
            setTimeout(resolve, 600);
          }
        });

        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), 2500);
        const resp = await fetch(camera.webrtc_url, {
          method: "POST",
          headers: { "Content-Type": "application/sdp" },
          body: pc.localDescription.sdp,
          signal: controller.signal,
        });
        clearTimeout(timeoutId);

        if (!resp.ok) {
          throw new Error(`WHEP HTTP ${resp.status}`);
        }
        const answerSdp = await resp.text();
        if (cancelled) return;

        await pc.setRemoteDescription({ type: "answer", sdp: answerSdp });
        setStatusMsg("WebRTC <500ms");
      } catch {
        if (cancelled) return;
        cleanupStreams();
        if (protocolPref === "webrtc") {
          setActiveProto("offline");
          setStatusMsg("WebRTC WHEP erişilemiyor");
        } else {
          startHls();
        }
      }
    };

    cleanupStreams();

    if (!camera.is_active) {
      setActiveProto("offline");
      setStatusMsg("Kamera Pasif");
      return cleanupStreams;
    }

    if (protocolPref === "browser_cam") {
      setActiveProto("browser_cam");
      setStatusMsg("Tarayıcı WebCam...");
      if (navigator.mediaDevices && navigator.mediaDevices.getUserMedia) {
        navigator.mediaDevices
          .getUserMedia({ video: true, audio: false })
          .then((stream) => {
            if (cancelled) {
              stream.getTracks().forEach((t) => t.stop());
              return;
            }
            localStreamRef.current = stream;
            if (videoRef.current) {
              videoRef.current.srcObject = stream;
              videoRef.current.play().catch(() => {});
            }
            setStatusMsg("WebCam Canlı");
          })
          .catch(() => {
            if (!cancelled) {
              setActiveProto("webcam");
              setStatusMsg("WebCam MJPEG");
            }
          });
      } else {
        setActiveProto("webcam");
        setStatusMsg("WebCam MJPEG");
      }
      return () => {
        cancelled = true;
        cleanupStreams();
      };
    }

    if (protocolPref === "webcam" || (protocolPref === "auto" && isLocalWebcam)) {
      setActiveProto("webcam");
      setStatusMsg("WebCam Canlı");
    } else if (protocolPref === "mjpeg" || (protocolPref === "auto" && camera.mjpeg_url && !camera.webrtc_url)) {
      if (isPrimary || camera.mjpeg_url) {
        setActiveProto("mjpeg");
        setStatusMsg("MJPEG Canlı");
      } else {
        setActiveProto("offline");
        setStatusMsg("Bu kamera için MJPEG yok");
      }
    } else if (protocolPref === "hls") {
      startHls();
    } else {
      startWebRTC();
    }

    return () => {
      cancelled = true;
      cleanupStreams();
    };
  }, [camera.id, camera.webrtc_url, camera.hls_url, camera.is_active, isLocalWebcam, isPrimary, protocolPref, retryCount, streamNonce]);

  const mjpegSrc =
    activeProto === "webcam"
      ? `/stream/webcam?t=${streamNonce}_${retryCount}`
      : `${camera.mjpeg_url || "/stream"}?cam=${camera.id}&t=${streamNonce}_${retryCount}`;

  return (
    <div className="relative bg-[#050811] border border-[#1e3358] rounded-xl overflow-hidden flex flex-col group">
      {/* Üst Bilgi Şeridi */}
      <div className="px-3 py-1.5 bg-[#0b1326]/95 border-b border-[#1e3358]/80 flex items-center justify-between gap-2 text-xs">
        <div className="flex items-center gap-2 min-w-0">
          <span
            className={`w-2 h-2 rounded-full shrink-0 ${
              activeProto === "offline"
                ? "bg-slate-500"
                : activeProto === "webrtc"
                ? "bg-emerald-400 animate-pulse"
                : "bg-cyan-400 animate-pulse"
            }`}
          />
          <span className="font-bold text-slate-100 truncate">{camera.name}</span>
          {camera.location && (
            <span className="text-[11px] text-slate-400 truncate hidden sm:inline">
              • {camera.location}
            </span>
          )}
        </div>

        <div className="flex items-center gap-1.5 shrink-0">
          <span className="px-1.5 py-0.5 rounded bg-[#131e36] border border-[#1e3358] text-[10px] font-semibold text-cyan-300 uppercase">
            {statusMsg}
          </span>
          <select
            value={protocolPref}
            onChange={(e) => {
              userSelectedRef.current = true;
              setProtocolPref(e.target.value);
            }}
            className="bg-[#080e1e] border border-[#1e3358] text-[10px] text-slate-300 rounded px-1 py-0.5 focus:outline-none focus:border-cyan-400"
            title="Yayın Protokolü Seç"
          >
            <option value="auto">Auto</option>
            <option value="webcam">WebCam (PC)</option>
            <option value="browser_cam">Tarayıcı Cam</option>
            <option value="webrtc">WebRTC</option>
            <option value="hls">HLS</option>
            <option value="mjpeg">MJPEG</option>
          </select>
          <button
            type="button"
            onClick={() => setRetryCount((c) => c + 1)}
            className="p-1 rounded hover:bg-slate-800 text-slate-400 hover:text-cyan-300 transition"
            title="Akışı Yenile"
          >
            <RefreshCw className="w-3.5 h-3.5" />
          </button>
          {onToggleFocus && (
            <button
              type="button"
              onClick={() => onToggleFocus(camera.id)}
              className="p-1 rounded hover:bg-slate-800 text-slate-400 hover:text-cyan-300 transition"
              title={isFocused ? "Grid Görünümüne Dön" : "Tam Boyut Odakla"}
            >
              {isFocused ? (
                <Minimize2 className="w-3.5 h-3.5" />
              ) : (
                <Maximize2 className="w-3.5 h-3.5" />
              )}
            </button>
          )}
        </div>
      </div>

      {/* Video / MJPEG Alanı */}
      <div
        className={`relative w-full bg-black flex items-center justify-center ${
          isFocused ? "min-h-[420px] max-h-[600px]" : "aspect-video min-h-[190px]"
        }`}
      >
        {(activeProto === "webrtc" || activeProto === "hls" || activeProto === "browser_cam") && (
          <video
            ref={videoRef}
            autoPlay
            muted
            playsInline
            controls={isFocused && activeProto !== "browser_cam"}
            className="w-full h-full object-contain"
          />
        )}

        {(activeProto === "mjpeg" || activeProto === "webcam") && (
          <img
            src={mjpegSrc}
            alt={camera.name}
            className="w-full h-full object-contain"
            onError={() => {
              if (activeProto === "webcam") {
                setProtocolPref("mjpeg");
                setActiveProto("mjpeg");
                setStatusMsg("MJPEG Canlı");
                return;
              }
              setTimeout(() => setRetryCount((c) => c + 1), 2500);
            }}
          />
        )}

        {activeProto === "offline" && (
          <div className="flex flex-col items-center justify-center text-slate-500 p-4 text-center">
            <VideoOff className="w-8 h-8 mb-2 opacity-60" />
            <div className="text-xs font-semibold text-slate-400">{camera.name}</div>
            <div className="text-[11px] text-slate-500 mt-0.5">{statusMsg}</div>
            <div className="text-[10px] text-slate-600 mt-1 font-mono">
              key: {camera.stream_key || "cam1"}
            </div>
          </div>
        )}

        {/* Sol Alt Stream Key Etiketi */}
        <div className="absolute bottom-2 left-2 px-2 py-0.5 rounded bg-black/65 text-[10px] text-slate-300 font-mono flex items-center gap-1 backdrop-blur-sm">
          <Radio className="w-3 h-3 text-cyan-400" />
          {camera.stream_key || `cam${camera.id}`}
        </div>
      </div>
    </div>
  );
}
