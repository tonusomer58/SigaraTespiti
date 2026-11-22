/**
 * GÖKBÖRÜ AI — MediaMTX WebRTC (WHEP) Ultra Düşük Gecikmeli Oynatıcı
 * Melih Başaran — İP 3.3
 * Hedef Gecikme: < 300 - 500 ms
 */

class GokboruWebRTCPlayer {
  constructor(videoElement, whepUrl) {
    this.videoElement = videoElement;
    this.whepUrl = whepUrl;
    this.pc = null;
    this.isRunning = false;
  }

  async start() {
    this.stop();
    this.isRunning = true;

    // WebRTC PeerConnection oluştur
    this.pc = new RTCPeerConnection({
      iceServers: [
        { urls: "stun:stun.l.google.com:19302" },
        { urls: "stun:stun1.l.google.com:19302" }
      ]
    });

    // Medya izleyicisi ekle
    this.pc.addTransceiver("video", { direction: "recvonly" });
    this.pc.addTransceiver("audio", { direction: "recvonly" });

    this.pc.ontrack = (event) => {
      if (this.videoElement && event.streams && event.streams[0]) {
        this.videoElement.srcObject = event.streams[0];
        this.videoElement.play().catch(e => console.warn("Otomatik oynatma engellendi:", e));
      }
    };

    this.pc.oniceconnectionstatechange = () => {
      console.log("[WebRTC] ICE Bağlantı Durumu:", this.pc.iceConnectionState);
    };

    try {
      // 1. SDP Offer oluştur
      const offer = await this.pc.createOffer();
      await this.pc.setLocalDescription(offer);

      // ICE gathering tamamlanana kadar kısa bekleme
      await new Promise((resolve) => {
        if (this.pc.iceGatheringState === "complete") {
          resolve();
        } else {
          const checkState = () => {
            if (this.pc.iceGatheringState === "complete") {
              this.pc.removeEventListener("icegatheringstatechange", checkState);
              resolve();
            }
          };
          this.pc.addEventListener("icegatheringstatechange", checkState);
          setTimeout(resolve, 600); // 600ms timeout
        }
      });

      // 2. WHEP uç noktasına HTTP POST yap
      const response = await fetch(this.whepUrl, {
        method: "POST",
        headers: {
          "Content-Type": "application/sdp"
        },
        body: this.pc.localDescription.sdp
      });

      if (!response.ok) {
        throw new Error(`WHEP sunucu yanıt hatası: ${response.status} ${response.statusText}`);
      }

      // 3. SDP Answer al ve ayarla
      const answerSdp = await response.text();
      await this.pc.setRemoteDescription({
        type: "answer",
        sdp: answerSdp
      });

      console.log("[WebRTC] WebRTC WHEP akışı başarıyla bağlandı (<500ms gecikme).");
    } catch (err) {
      console.error("[WebRTC] Bağlantı kurulamadı, MJPEG fallback moduna dönülüyor:", err);
      this.stop();
      throw err;
    }
  }

  stop() {
    this.isRunning = false;
    if (this.pc) {
      this.pc.close();
      this.pc = null;
    }
    if (this.videoElement) {
      this.videoElement.srcObject = null;
    }
  }
}

if (typeof window !== "undefined") {
  window.GokboruWebRTCPlayer = GokboruWebRTCPlayer;
}
