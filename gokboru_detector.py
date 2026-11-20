import argparse
import os
import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

import cv2
import torch
from ultralytics import YOLO


@dataclass
class TrackState:
    state: str = "IDLE"  # IDLE | TRACKING | TRIGGERED | COOLDOWN
    consecutive_frames: int = 0
    cooldown_until: float = 0.0
    last_seen: float = field(default_factory=time.time)


class GokboruEngine:
    """
    GÖKBÖRÜ Çekirdek Tespit ve Erken Uyarı Motoru:
    - Çift sınıflı YOLO11 (0: person, 1: cigarette)
    - ByteTrack ile çoklu kişi takibi (track_id)
    - Göreceli Y (Relative-Y) İzmarit Filtresi (Bottom %15 zemin kesme çizgisi)
    - 10 Ardışık Kare Kuralı + 60 Saniye Cooldown FSM
    """

    def __init__(
        self,
        weights_path: str = "runs/detect/stage5_video_ir/weights/best.pt",
        imgsz: int = 800,
        person_conf: float = 0.30,
        cig_conf: float = 0.35,
        y_rel_min: float = -0.05,
        y_rel_max: float = 0.85,
        consecutive_threshold: int = 10,
        cooldown_seconds: float = 60.0,
        alerts_dir: str = "alerts",
    ):
        if not os.path.exists(weights_path):
            for fallback in (
                "runs/detect/stage3_final/weights/best.pt",
                "runs/detect/stage1_teacher/weights/best.pt",
            ):
                if os.path.exists(fallback):
                    weights_path = fallback
                    break
            else:
                raise FileNotFoundError(f"Model ağırlığı bulunamadı: {weights_path}")

        self.device = 0 if torch.cuda.is_available() else "cpu"
        self.model = YOLO(weights_path)
        self.imgsz = imgsz
        self.person_conf = person_conf
        self.cig_conf = cig_conf
        self.y_rel_min = y_rel_min
        self.y_rel_max = y_rel_max
        self.consecutive_threshold = consecutive_threshold
        self.cooldown_seconds = cooldown_seconds
        self.alerts_dir = alerts_dir
        os.makedirs(self.alerts_dir, exist_ok=True)
        self.tracks: Dict[int, TrackState] = {}

    def match_cig_to_person(
        self, person_xyxy: Tuple[float, float, float, float], cig_boxes: List[Tuple[float, float, float, float, float]]
    ) -> Optional[Tuple[float, float, float, float, float, float]]:
        px1, py1, px2, py2 = person_xyxy
        pw = px2 - px1
        ph = py2 - py1
        if pw <= 1 or ph <= 1:
            return None

        for cx1, cy1, cx2, cy2, c_conf in cig_boxes:
            cig_cx = (cx1 + cx2) / 2.0
            cig_cy = (cy1 + cy2) / 2.0
            if (px1 - pw * 0.08) <= cig_cx <= (px2 + pw * 0.08):
                y_rel = (cig_cy - py1) / ph
                if self.y_rel_min <= y_rel <= self.y_rel_max:
                    return (cx1, cy1, cx2, cy2, c_conf, y_rel)
        return None

    def process_frame(self, frame, now: Optional[float] = None):
        if now is None:
            now = time.time()

        results = self.model.track(
            frame,
            persist=True,
            tracker="bytetrack.yaml",
            conf=min(self.person_conf, self.cig_conf),
            imgsz=self.imgsz,
            device=self.device,
            verbose=False,
        )
        res = results[0]
        persons = []
        cigs = []

        if res.boxes is not None and len(res.boxes) > 0:
            ids = res.boxes.id.int().cpu().tolist() if res.boxes.id is not None else [None] * len(res.boxes)
            classes = res.boxes.cls.int().cpu().tolist()
            confs = res.boxes.conf.cpu().tolist()
            xyxys = res.boxes.xyxy.cpu().tolist()

            for tid, cls_id, cf, box in zip(ids, classes, confs, xyxys):
                if cls_id == 0 and cf >= self.person_conf:
                    persons.append((tid, box, cf))
                elif cls_id == 1 and cf >= self.cig_conf:
                    cigs.append((box[0], box[1], box[2], box[3], cf))

        triggered_events = []
        annotated = frame.copy()

        for tid, p_box, p_conf in persons:
            track_key = tid if tid is not None else -1
            st = self.tracks.setdefault(track_key, TrackState())
            st.last_seen = now

            if st.state == "COOLDOWN" and now >= st.cooldown_until:
                st.state = "IDLE"
                st.consecutive_frames = 0

            matched_cig = self.match_cig_to_person(tuple(p_box), cigs)

            if st.state != "COOLDOWN":
                if matched_cig is not None:
                    st.consecutive_frames += 1
                    st.state = "TRACKING"
                    if st.consecutive_frames >= self.consecutive_threshold:
                        st.state = "TRIGGERED"
                        st.cooldown_until = now + self.cooldown_seconds
                        alert_name = f"violation_id{track_key}_{int(now)}.jpg"
                        alert_path = os.path.join(self.alerts_dir, alert_name)
                        triggered_events.append((track_key, matched_cig, alert_path))
                else:
                    # Single-frame motion blur shouldn't wipe prior evidence immediately
                    st.consecutive_frames = max(0, st.consecutive_frames - 1)
                    st.state = "TRACKING" if st.consecutive_frames > 0 else "IDLE"

            # Draw bounding boxes and FSM state
            px1, py1, px2, py2 = map(int, p_box)
            box_color = (0, 229, 255)  # Cyan IDLE
            if st.state == "TRACKING":
                box_color = (53, 107, 255)  # Coral tracking
            elif st.state in ("TRIGGERED", "COOLDOWN"):
                box_color = (0, 0, 255)  # Red alert

            cv2.rectangle(annotated, (px1, py1), (px2, py2), box_color, 2)
            label = f"ID:{track_key} [{st.state} {st.consecutive_frames}/{self.consecutive_threshold}]"
            cv2.putText(annotated, label, (px1, max(20, py1 - 8)), cv2.FONT_HERSHEY_SIMPLEX, 0.55, box_color, 2)

            if matched_cig is not None:
                cx1, cy1, cx2, cy2, c_conf, y_rel = map(float, matched_cig)
                cv2.rectangle(annotated, (int(cx1), int(cy1)), (int(cx2), int(cy2)), (0, 255, 0), 2)
                cv2.putText(
                    annotated,
                    f"CIG {c_conf:.2f} Y={y_rel:.2f}",
                    (int(cx1), max(15, int(cy1) - 6)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (0, 255, 0),
                    2,
                )

            if st.state == "TRIGGERED":
                st.state = "COOLDOWN"

        # Save evidence snapshots after drawing boxes
        for track_key, _, alert_path in triggered_events:
            cv2.imwrite(alert_path, annotated)

        # Garbage-collect stale tracks unseen for >30s
        stale_keys = [k for k, v in self.tracks.items() if now - v.last_seen > 30.0]
        for k in stale_keys:
            del self.tracks[k]

        return annotated, triggered_events


def main():
    parser = argparse.ArgumentParser(description="GÖKBÖRÜ Canlı Video / RTSP / Kamera Tespit Motoru")
    parser.add_argument("--source", type=str, default="0", help="Video dosyası, RTSP URL veya kamera indeksi (0)")
    parser.add_argument("--weights", type=str, default="runs/detect/stage5_video_ir/weights/best.pt", help="Eğitilmiş model")
    parser.add_argument("--imgsz", type=int, default=800, help="Çıkarım çözünürlüğü")
    parser.add_argument("--cig-conf", type=float, default=0.35, help="Sigara güven eşiği")
    parser.add_argument("--consec", type=int, default=10, help="Ardışık kare eşiği")
    parser.add_argument("--stride", type=int, default=1, help="Kare atlama adımı (ör: 60fps video için 2)")
    parser.add_argument("--save-video", type=str, default="", help="Çıktı video yolu (opsiyonel)")
    parser.add_argument("--alerts-dir", type=str, default="alerts", help="İhlal kanıt görselleri klasörü")
    parser.add_argument("--headless", action="store_true", help="Pencere açmadan çalıştır")
    args = parser.parse_args()

    engine = GokboruEngine(
        weights_path=args.weights,
        imgsz=args.imgsz,
        cig_conf=args.cig_conf,
        consecutive_threshold=args.consec,
        alerts_dir=args.alerts_dir,
    )
    src = int(args.source) if args.source.isdigit() else args.source
    cap = cv2.VideoCapture(src)
    if not cap.isOpened():
        raise RuntimeError(f"Video kaynağı açılamadı: {args.source}")

    writer = None
    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    if args.save_video:
        w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        writer = cv2.VideoWriter(args.save_video, cv2.VideoWriter_fourcc(*"mp4v"), fps / max(1, args.stride), (w, h))

    frame_idx = 0
    processed = 0
    total_alarms = 0
    t_start = time.perf_counter()
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            frame_idx += 1
            if args.stride > 1 and (frame_idx - 1) % args.stride != 0:
                continue
            processed += 1
            sim_now = frame_idx / fps if not str(args.source).isdigit() else None
            annotated, events = engine.process_frame(frame, now=sim_now)
            for tid, cig_info, alert_path in events:
                total_alarms += 1
                t_sec = frame_idx / fps
                print(f"[ALARM #{total_alarms} | {t_sec:5.1f}s (Kare {frame_idx})] track_id={tid} | conf={cig_info[4]:.2f} | Y_rel={cig_info[5]:.2f} | Kanıt: {alert_path}")

            if writer is not None:
                writer.write(annotated)
            if not args.headless:
                cv2.imshow("GOKBORU Tutun Tespiti", annotated)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break
    finally:
        dt = time.perf_counter() - t_start
        print(f"\n[ÖZET] İşlenen kare: {processed} / {frame_idx} | Süre: {dt:.1f}s ({processed/max(1e-6, dt):.1f} FPS) | Toplam Alarm: {total_alarms}")
        cap.release()
        if writer is not None:
            writer.release()
        if not args.headless:
            cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
