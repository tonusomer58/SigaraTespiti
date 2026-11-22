import { useEffect, useRef, useState } from "react";

/**
 * /ws WebSocket bağlantısını otomatik yeniden bağlanma ile yönetir.
 * Telemetri, anlık ihlal pop-up'ı, klip hazır ve durum güncelleme olaylarını iletir.
 */
export function useWebSocket({ onTelemetry, onViolation, onClipReady, onViolationUpdated, onRecordingSaved }) {
  const [wsConnected, setWsConnected] = useState(false);
  const handlersRef = useRef({
    onTelemetry,
    onViolation,
    onClipReady,
    onViolationUpdated,
    onRecordingSaved,
  });

  useEffect(() => {
    handlersRef.current = {
      onTelemetry,
      onViolation,
      onClipReady,
      onViolationUpdated,
      onRecordingSaved,
    };
  }, [onTelemetry, onViolation, onClipReady, onViolationUpdated, onRecordingSaved]);

  useEffect(() => {
    let ws = null;
    let reconnectTimer = null;
    let unmounted = false;

    const connect = () => {
      if (unmounted) return;
      const proto = window.location.protocol === "https:" ? "wss" : "ws";
      const url = `${proto}://${window.location.host}/ws`;

      try {
        ws = new WebSocket(url);
      } catch {
        reconnectTimer = setTimeout(connect, 2500);
        return;
      }

      ws.onopen = () => {
        if (!unmounted) setWsConnected(true);
      };

      ws.onmessage = (ev) => {
        try {
          const msg = JSON.parse(ev.data);
          const h = handlersRef.current;
          if (msg.type === "telemetry" && h.onTelemetry) {
            h.onTelemetry(msg);
          } else if (msg.type === "violation" && h.onViolation) {
            h.onViolation(msg.event);
          } else if (msg.type === "clip_ready" && h.onClipReady) {
            h.onClipReady(msg);
          } else if (msg.type === "violation_updated" && h.onViolationUpdated) {
            h.onViolationUpdated(msg.event);
          } else if (msg.type === "recording_saved" && h.onRecordingSaved) {
            h.onRecordingSaved(msg);
          }
        } catch {
          // geçersiz json yoksay
        }
      };

      ws.onclose = () => {
        if (!unmounted) {
          setWsConnected(false);
          reconnectTimer = setTimeout(connect, 2500);
        }
      };

      ws.onerror = () => {
        if (ws) ws.close();
      };
    };

    connect();

    return () => {
      unmounted = true;
      if (reconnectTimer) clearTimeout(reconnectTimer);
      if (ws) ws.close();
    };
  }, []);

  return { wsConnected };
}
