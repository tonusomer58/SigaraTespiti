import argparse
from datetime import datetime
import json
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
        enable_roi_zoom: bool = True,
        roi_conf_min: float = 0.40,
        roi_max_persons: int = 4,
    ):
        if not os.path.exists(weights_path):
            for fallback in (
                "runs/detect/stage5_video_ir/weights/best.engine",
                "runs/detect/stage5_video_ir/weights/best.onnx",
                "runs/detect/stage5_video_ir/weights/best.pt",
                "runs/detect/stage3_final/weights/best.pt",
                "runs/detect/stage1_teacher/weights/best.pt",
            ):
                if os.path.exists(fallback):
                    weights_path = fallback
                    break
            else:
                raise FileNotFoundError(f"Model ağırlığı bulunamadı: {weights_path}")

        self.device = 0 if torch.cuda.is_available() else "cpu"
        if self.device != "cpu":
            torch.backends.cudnn.benchmark = True

        # GPU mevcutsa ve best.pt yanında derlenmiş TensorRT FP16 (.engine) varsa otomatik öncelik ver
        original_weights = weights_path
        if self.device != "cpu" and str(weights_path).lower().endswith(".pt"):
            sibling_engine = os.path.splitext(weights_path)[0] + ".engine"
            if os.path.exists(sibling_engine):
                try:
                    import tensorrt  # noqa: F401
                    weights_path = sibling_engine
                except ImportError:
                    pass

        self.weights_path = weights_path
        self.is_tensorrt = str(weights_path).lower().endswith(".engine")
        self.is_onnx = str(weights_path).lower().endswith(".onnx")

        if self.is_tensorrt:
            try:
                self.model = YOLO(weights_path, task="detect")
                self.backend_label = "TensorRT FP16 (CUDA)"
                # Statik TensorRT motoru 800x800 derlendiyse imgsz'yi motorla eşle
                imgsz = 800
                print(f"[BILGI] TensorRT FP16 Donanım Hızlandırma Motoru Yüklendi: {weights_path}")
            except Exception as exc:
                print(f"[UYARI] TensorRT motoru yüklenemedi ({exc}), PyTorch modeline dönülüyor: {original_weights}")
                self.weights_path = original_weights
                self.is_tensorrt = False
                self.model = YOLO(original_weights)
                self.backend_label = "PyTorch CUDA" if self.device != "cpu" else "PyTorch CPU"
        elif self.is_onnx:
            self.model = YOLO(weights_path, task="detect")
            self.backend_label = "ONNX Runtime"
        else:
            self.model = YOLO(weights_path)
            self.backend_label = "PyTorch CUDA" if self.device != "cpu" else "PyTorch CPU"
        self.imgsz = imgsz
        self.person_conf = person_conf
        self.cig_conf = cig_conf
        self.y_rel_min = y_rel_min
        self.y_rel_max = y_rel_max
        self.consecutive_threshold = consecutive_threshold
        self.cooldown_seconds = cooldown_seconds
        self.alerts_dir = alerts_dir
        self.enable_roi_zoom = enable_roi_zoom
        self.roi_conf_min = roi_conf_min
        self.roi_max_persons = roi_max_persons
        os.makedirs(self.alerts_dir, exist_ok=True)
        self.tracks: Dict[int, TrackState] = {}
        self.last_violation_packets: List[Dict] = []
        self.last_overlays: List[Dict] = []

    @staticmethod
    def draw_overlays(frame, overlays: List[Dict]):
        """Draw cached detection/FSM overlays onto a live frame in-place (<0.3 ms)."""
        if not overlays:
            return frame
        fh, fw = frame.shape[:2]
        for ov in overlays:
            sw, sh = ov.get("src_wh", (fw, fh))
            sx = fw / float(max(1, sw))
            sy = fh / float(max(1, sh))
            px1, py1, px2, py2 = ov["p_box"]
            px1, py1, px2, py2 = int(px1 * sx), int(py1 * sy), int(px2 * sx), int(py2 * sy)
            color = ov["color"]
            cv2.rectangle(frame, (px1, py1), (px2, py2), color, 2)
            cv2.putText(frame, ov["label"], (px1, max(20, py1 - 8)), cv2.FONT_HERSHEY_SIMPLEX, 0.55, color, 2)
            cig = ov.get("cig")
            if cig is not None:
                cx1, cy1, cx2, cy2 = cig["box"]
                cx1, cy1, cx2, cy2 = int(cx1 * sx), int(cy1 * sy), int(cx2 * sx), int(cy2 * sy)
                cv2.rectangle(frame, (cx1, cy1), (cx2, cy2), (0, 255, 0), 2)
                cv2.putText(frame, cig["label"], (cx1, max(15, cy1 - 6)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
        return frame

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

    def assign_cigs_to_persons(
        self, persons: List[Tuple[Optional[int], List[float], float]], cigs: List[Tuple[float, float, float, float, float]]
    ) -> Dict[int, Tuple[float, float, float, float, float, float]]:
        """Assign each detected cigarette to its single best owner person (prevents neighbor stealing in crowds)."""
        assigned: Dict[int, Tuple[float, float, float, float, float, float]] = {}
        for cx1, cy1, cx2, cy2, c_conf in cigs:
            cig_cx = (cx1 + cx2) / 2.0
            cig_cy = (cy1 + cy2) / 2.0
            best_idx = None
            best_score = None
            best_y_rel = 0.0

            for idx, (_, p_box, _) in enumerate(persons):
                px1, py1, px2, py2 = p_box
                pw = px2 - px1
                ph = py2 - py1
                if pw <= 1 or ph <= 1:
                    continue
                if not ((px1 - pw * 0.08) <= cig_cx <= (px2 + pw * 0.08)):
                    continue
                y_rel = (cig_cy - py1) / ph
                if not (self.y_rel_min <= y_rel <= self.y_rel_max):
                    continue

                strict_inside = 0 if (px1 <= cig_cx <= px2) else 1
                horiz_dist = abs(cig_cx - (px1 + px2) / 2.0) / pw
                vert_dist = abs(y_rel - 0.30)
                score = (strict_inside, horiz_dist + 0.4 * vert_dist)
                if best_score is None or score < best_score:
                    best_score = score
                    best_idx = idx
                    best_y_rel = y_rel

            if best_idx is not None:
                prev = assigned.get(best_idx)
                if prev is None or c_conf > prev[4]:
                    assigned[best_idx] = (cx1, cy1, cx2, cy2, c_conf, best_y_rel)
        return assigned

    @staticmethod
    def save_offender_crop(annotated_frame, p_box: List[float], out_path: str) -> str:
        """Crop the offending person with comfortable margin and upscale tiny crowd cutouts for readability."""
        h, w = annotated_frame.shape[:2]
        px1, py1, px2, py2 = map(float, p_box)
        pw, ph = px2 - px1, py2 - py1
        pad_x = max(16.0, pw * 0.16)
        pad_y = max(20.0, ph * 0.12)
        x1 = max(0, int(px1 - pad_x))
        y1 = max(0, int(py1 - pad_y))
        x2 = min(w, int(px2 + pad_x))
        y2 = min(h, int(py2 + pad_y))
        crop = annotated_frame[y1:y2, x1:x2]
        if crop.size > 0 and crop.shape[1] < 280:
            scale = min(3.0, 320.0 / max(1, crop.shape[1]))
            crop = cv2.resize(crop, (int(crop.shape[1] * scale), int(crop.shape[0] * scale)), interpolation=cv2.INTER_CUBIC)
        cv2.imwrite(out_path, crop, [cv2.IMWRITE_JPEG_QUALITY, 94])
        return out_path

    def process_frame(self, frame, now: Optional[float] = None, source_name: str = "live"):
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

        cig_owners = self.assign_cigs_to_persons(persons, cigs)
        fh_src, fw_src = frame.shape[:2]

        # Distant / full-body Person-ROI zoom fallback:
        # When a person occupies a small portion of a wide/compressed frame, a cigarette can shrink to
        # <12 px and drop below full-frame resolution. Running a single batched pass on upper-body crops
        # recovers small distant cigarettes while keeping Göreceli-Y + 10-frame FSM intact.
        if self.enable_roi_zoom and persons:
            roi_candidates = []
            for p_idx, (tid, p_box, _) in enumerate(persons):
                if p_idx in cig_owners:
                    continue
                track_key = tid if tid is not None else -1
                st_existing = self.tracks.get(track_key)
                if st_existing is not None and st_existing.state == "COOLDOWN" and now < st_existing.cooldown_until:
                    continue
                px1, py1, px2, py2 = p_box
                pw, ph = px2 - px1, py2 - py1
                if pw >= 48.0 and ph >= 110.0 and (pw < fw_src * 0.48 or ph < fh_src * 0.72):
                    roi_candidates.append((pw * ph, px1, py1, px2, py2, pw, ph))

            if roi_candidates:
                roi_candidates.sort(key=lambda item: item[0], reverse=True)
                crops = []
                offsets = []
                for _, px1, py1, px2, py2, pw, ph in roi_candidates[: self.roi_max_persons]:
                    cx1 = max(0, int(px1 - 0.15 * pw))
                    cy1 = max(0, int(py1 - 0.08 * ph))
                    cx2 = min(fw_src, int(px2 + 0.15 * pw))
                    cy2 = min(fh_src, int(py1 + self.y_rel_max * ph))
                    crop = frame[cy1:cy2, cx1:cx2]
                    if crop.size > 0:
                        crops.append(crop)
                        offsets.append((cx1, cy1))

                if crops:
                    if self.is_tensorrt:
                        # Statik batch=1 TensorRT motoru için ROI kırpmalarını tekil olarak (imgsz=self.imgsz) çalıştır
                        roi_res_list = []
                        for single_crop in crops:
                            r_single = self.model.predict(
                                single_crop,
                                imgsz=self.imgsz,
                                conf=max(self.cig_conf, self.roi_conf_min),
                                classes=[1],
                                device=self.device,
                                verbose=False,
                            )
                            if r_single:
                                roi_res_list.append(r_single[0])
                    else:
                        roi_res_list = self.model.predict(
                            crops,
                            imgsz=640,
                            conf=max(self.cig_conf, self.roi_conf_min),
                            classes=[1],
                            device=self.device,
                            verbose=False,
                        )
                    added_roi_cigs = False
                    for r_crop, (ox, oy) in zip(roi_res_list, offsets):
                        if r_crop.boxes is not None and len(r_crop.boxes) > 0:
                            for bx, cf in zip(r_crop.boxes.xyxy.cpu().tolist(), r_crop.boxes.conf.cpu().tolist()):
                                cigs.append((bx[0] + ox, bx[1] + oy, bx[2] + ox, bx[3] + oy, float(cf)))
                                added_roi_cigs = True
                    if added_roi_cigs:
                        cig_owners = self.assign_cigs_to_persons(persons, cigs)

        triggered_events = []
        pending_packets = []
        overlays: List[Dict] = []
        annotated = frame.copy()

        for p_idx, (tid, p_box, p_conf) in enumerate(persons):
            track_key = tid if tid is not None else -1
            st = self.tracks.setdefault(track_key, TrackState())
            st.last_seen = now

            if st.state == "COOLDOWN" and now >= st.cooldown_until:
                st.state = "IDLE"
                st.consecutive_frames = 0

            matched_cig = cig_owners.get(p_idx)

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
                        pending_packets.append((track_key, p_box, matched_cig, alert_path))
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

            cig_ov = None
            if matched_cig is not None:
                cx1, cy1, cx2, cy2, c_conf, y_rel = map(float, matched_cig)
                cig_lbl = f"CIG {c_conf:.2f} Y={y_rel:.2f}"
                cv2.rectangle(annotated, (int(cx1), int(cy1)), (int(cx2), int(cy2)), (0, 255, 0), 2)
                cv2.putText(
                    annotated,
                    cig_lbl,
                    (int(cx1), max(15, int(cy1) - 6)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (0, 255, 0),
                    2,
                )
                cig_ov = {"box": (int(cx1), int(cy1), int(cx2), int(cy2)), "label": cig_lbl}

            overlays.append({
                "src_wh": (fw_src, fh_src),
                "p_box": (px1, py1, px2, py2),
                "color": box_color,
                "label": label,
                "cig": cig_ov,
            })

            if st.state == "TRIGGERED":
                st.state = "COOLDOWN"

        self.last_overlays = overlays

        # Save full evidence + cropped offender portrait + Telegram-ready JSON metadata
        self.last_violation_packets = []
        for track_key, p_box, matched_cig, alert_path in pending_packets:
            cv2.imwrite(alert_path, annotated, [cv2.IMWRITE_JPEG_QUALITY, 94])
            stem = os.path.splitext(alert_path)[0]
            person_crop_path = f"{stem}_person.jpg"
            self.save_offender_crop(annotated, p_box, person_crop_path)

            c_conf = float(matched_cig[4])
            y_rel = float(matched_cig[5])
            ts_iso = datetime.now().isoformat(timespec="seconds")
            packet = {
                "timestamp": ts_iso,
                "source": source_name,
                "track_id": track_key,
                "confidence": round(c_conf, 3),
                "y_rel": round(y_rel, 3),
                "crowd_person_count": len(persons),
                "person_bbox_xyxy": [round(float(x), 1) for x in p_box],
                "cig_bbox_xyxy": [round(float(x), 1) for x in matched_cig[:4]],
                "full_image": alert_path,
                "person_crop_image": person_crop_path,
                "telegram_caption": (
                    f"GOKBORU IHLAL ALARMI\n"
                    f"Kisi Takip ID: #{track_key} (Sahnedeki Kisi: {len(persons)})\n"
                    f"Guven Skoru: %{int(round(c_conf * 100))} | Goreceli-Y: {y_rel:.2f}\n"
                    f"Kaynak: {source_name} | Zaman: {ts_iso}"
                ),
            }
            json_path = f"{stem}_telegram.json"
            with open(json_path, "w", encoding="utf-8") as jf:
                json.dump(packet, jf, ensure_ascii=False, indent=2)
            packet["telegram_json"] = json_path
            self.last_violation_packets.append(packet)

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
    parser.add_argument("--no-roi-zoom", action="store_true", help="Uzak kişi ROI yakınlaştırma yedeğini kapat")
    parser.add_argument("--headless", action="store_true", help="Pencere açmadan çalıştır")
    args = parser.parse_args()

    engine = GokboruEngine(
        weights_path=args.weights,
        imgsz=args.imgsz,
        cig_conf=args.cig_conf,
        consecutive_threshold=args.consec,
        alerts_dir=args.alerts_dir,
        enable_roi_zoom=not args.no_roi_zoom,
    )
    src = int(args.source) if args.source.isdigit() else args.source
    cap = cv2.VideoCapture(src)
    if not cap.isOpened():
        raise RuntimeError(f"Video kaynağı açılamadı: {args.source}")

    writer = None
    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    if args.save_video:
        out_dir = os.path.dirname(os.path.abspath(args.save_video))
        if out_dir:
            os.makedirs(out_dir, exist_ok=True)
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
            annotated, events = engine.process_frame(frame, now=sim_now, source_name=os.path.basename(str(args.source)))
            for idx_ev, (tid, cig_info, alert_path) in enumerate(events):
                total_alarms += 1
                t_sec = frame_idx / fps
                pkt = engine.last_violation_packets[idx_ev] if idx_ev < len(engine.last_violation_packets) else {}
                crop_p = pkt.get("person_crop_image", "")
                crowd_n = pkt.get("crowd_person_count", "-")
                print(
                    f"[ALARM #{total_alarms} | {t_sec:5.1f}s (Kare {frame_idx})] "
                    f"track_id={tid} | kalabalik={crowd_n} kisi | conf={cig_info[4]:.2f} | Y_rel={cig_info[5]:.2f} | "
                    f"Sahne: {alert_path} | Kisi Resmi: {crop_p}"
                )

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
