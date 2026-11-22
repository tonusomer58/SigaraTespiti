/**
 * GÖKBÖRÜ AI — Birleşik API İstemcisi (Emirhan Koç - İP 5)
 *
 * Hem Melih Başaran'ın modüler PostgreSQL/MediaMTX backend'i (/api/v1/*)
 * hem de bağımsız canlı izleme paneli (gokboru_panel.py -> /api/*) ile
 * geriye dönük tam uyumlu çalışır.
 */

async function fetchJson(url, options = {}) {
  const res = await fetch(url, options);
  if (!res.ok) {
    let detail = `${res.status} ${res.statusText}`;
    try {
      const errData = await res.json();
      if (errData?.detail) detail = typeof errData.detail === "string" ? errData.detail : JSON.stringify(errData.detail);
    } catch {
      // ignore json parse error
    }
    const err = new Error(detail);
    err.status = res.status;
    throw err;
  }
  if (res.status === 204) return null;
  return res.json();
}

export function normalizeViolation(raw) {
  if (!raw) return null;
  const ts = raw.timestamp || raw.created_at || "";
  const formattedTs =
    typeof ts === "string" && ts.includes("T")
      ? ts.replace("T", " ").slice(0, 19)
      : String(ts);

  return {
    id: raw.id,
    camera_id: raw.camera_id ?? 1,
    camera_name: raw.camera_name || raw.source || `Kamera #${raw.camera_id ?? 1}`,
    camera_location: raw.camera_location || "",
    track_id: raw.track_id ?? 0,
    conf: Number(raw.conf ?? 0),
    y_rel: raw.y_rel !== undefined && raw.y_rel !== null ? Number(raw.y_rel) : 0,
    crowd_person_count: Number(raw.crowd_person_count ?? 1),
    source: raw.source || raw.camera_name || "Bilinmeyen Kaynak",
    snapshot_url: raw.snapshot_url || "",
    person_crop_url: raw.person_crop_url || null,
    clip_url: raw.clip_url || null,
    status: (raw.status || "CONFIRMED").toUpperCase(),
    operator_notes: raw.operator_notes || "",
    telegram_caption: raw.telegram_caption || "",
    timestamp: formattedTs,
  };
}

export const api = {
  // Sistem durumu & telemetri özeti
  async getStatus() {
    return fetchJson("/api/status");
  },

  // Kameralar (Melih'in /api/v1/cameras uç noktası; yoksa tekil fallback)
  async getCameras() {
    try {
      const list = await fetchJson("/api/v1/cameras");
      if (Array.isArray(list) && list.length > 0) {
        return { mode: "v1", cameras: list };
      }
      return { mode: "v1", cameras: [] };
    } catch {
      return {
        mode: "legacy",
        cameras: [
          {
            id: 1,
            name: "Ana Canlı Akış (Kamera 1)",
            location: "Aktif Kaynak",
            rtsp_url: "0",
            stream_key: "cam1",
            is_active: true,
            webrtc_url: null,
            hls_url: null,
            mjpeg_url: "/stream",
          },
        ],
      };
    }
  },

  async createCamera(payload) {
    return fetchJson("/api/v1/cameras", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
  },

  async toggleCamera(cameraId) {
    return fetchJson(`/api/v1/cameras/${cameraId}/toggle`, { method: "POST" });
  },

  async deleteCamera(cameraId) {
    return fetchJson(`/api/v1/cameras/${cameraId}`, { method: "DELETE" });
  },

  async getMediaMtxStatus() {
    try {
      return await fetchJson("/api/v1/stream/mediamtx/status");
    } catch {
      return { online: false, message: "MediaMTX API erişilemiyor" };
    }
  },

  // İhlaller (Önce PostgreSQL v1 sayfalı uç nokta, olmazsa legacy /api/violations)
  async getViolations({ cameraId = "", status = "", minConf = 0, page = 1, pageSize = 50 } = {}) {
    try {
      const params = new URLSearchParams();
      if (cameraId) params.set("camera_id", String(cameraId));
      if (status) params.set("status", status);
      if (minConf > 0) params.set("min_conf", String(minConf));
      params.set("page", String(page));
      params.set("page_size", String(pageSize));

      const data = await fetchJson(`/api/v1/violations?${params.toString()}`);
      return {
        mode: "v1",
        total: data.total ?? (data.items || []).length,
        page: data.page ?? page,
        pageSize: data.page_size ?? pageSize,
        items: (data.items || []).map(normalizeViolation),
      };
    } catch {
      const legacy = await fetchJson("/api/violations");
      const all = (legacy.events || []).map(normalizeViolation);
      return {
        mode: "legacy",
        total: all.length,
        page: 1,
        pageSize: all.length || 50,
        items: all,
      };
    }
  },

  // İP 5.6: Hatalı Tespit / Operatör Geri Bildirimi (PostgreSQL + Legacy)
  async flagViolation(alertId, status, operatorNotes = "") {
    const body = JSON.stringify({
      status,
      operator_notes: operatorNotes || undefined,
    });
    try {
      const updated = await fetchJson(`/api/v1/violations/${encodeURIComponent(alertId)}/flag`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body,
      });
      return { ok: true, mode: "v1", event: normalizeViolation(updated) };
    } catch {
      const legacyRes = await fetchJson(`/api/violations/${encodeURIComponent(alertId)}/flag`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ status }),
      });
      return {
        ok: true,
        mode: "legacy",
        event: normalizeViolation(legacyRes.event),
      };
    }
  },

  async clearHistory() {
    return fetchJson("/api/clear-history", { method: "POST" });
  },

  // Kayıtlar & Canlı Akış Kontrolleri
  async getRecordings() {
    const data = await fetchJson("/api/recordings");
    return data.recordings || [];
  },

  async switchSource(source, opts = { stride: 1, loop: true, realtime: true }) {
    return fetchJson("/api/source", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ source, ...opts }),
    });
  },

  async stopStream() {
    return fetchJson("/api/stop", { method: "POST" });
  },

  async updateConfig(cig_conf, consec) {
    return fetchJson("/api/config", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ cig_conf, consec }),
    });
  },

  async startRecording() {
    return fetchJson("/api/record/start", { method: "POST" });
  },

  async stopRecording() {
    return fetchJson("/api/record/stop", { method: "POST" });
  },

  async uploadVideo(file, stride = 2) {
    return fetchJson(
      `/api/upload-video?filename=${encodeURIComponent(file.name)}&stride=${stride}`,
      {
        method: "POST",
        body: file,
      }
    );
  },
};
