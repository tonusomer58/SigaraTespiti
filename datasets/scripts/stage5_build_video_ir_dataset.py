import glob
import os
import random
import shutil
import cv2
import numpy as np
import torch
from tqdm import tqdm
from ultralytics import YOLO

SEED = 42
random.seed(SEED)
np.random.seed(SEED)

STAGE2_DIR = "datasets/processed_stage2"
STAGE5_DIR = "datasets/processed_stage5"
VIDEO_TRAIN_DIR = "datasets/raw/video_train"

WEIGHTS_PERSON = "datasets/weights/yolo11m.pt"
WEIGHTS_SMK_EXT = "datasets/weights/yolo11m_smoking_best.pt"
WEIGHTS_STAGE3 = "runs/detect/stage3_final/weights/best.pt"

SCRATCH_DIR = r"C:\Users\tonus\.gemini\antigravity\brain\1cc2d4bf-cc4a-40fd-8c16-82a7b42a2cd9\scratch"
os.makedirs(SCRATCH_DIR, exist_ok=True)


def link_or_copy(src: str, dst: str):
    if os.path.exists(dst):
        return
    try:
        os.link(src, dst)
    except OSError:
        shutil.copy2(src, dst)


def box_iou_xywh(b1, b2):
    x1_min, y1_min = b1[0] - b1[2] / 2, b1[1] - b1[3] / 2
    x1_max, y1_max = b1[0] + b1[2] / 2, b1[1] + b1[3] / 2
    x2_min, y2_min = b2[0] - b2[2] / 2, b2[1] - b2[3] / 2
    x2_max, y2_max = b2[0] + b2[2] / 2, b2[1] + b2[3] / 2

    ix_min = max(x1_min, x2_min)
    iy_min = max(y1_min, y2_min)
    ix_max = min(x1_max, x2_max)
    iy_max = min(y1_max, y2_max)

    inter = max(0.0, ix_max - ix_min) * max(0.0, iy_max - iy_min)
    if inter <= 0:
        return 0.0
    a1 = (x1_max - x1_min) * (y1_max - y1_min)
    a2 = (x2_max - x2_min) * (y2_max - y2_min)
    return inter / max(1e-9, a1 + a2 - inter)


def cig_inside_person_upper(cig_xywh, person_boxes_xywh, y_rel_min=-0.05, y_rel_max=0.85):
    cx, cy = cig_xywh[0], cig_xywh[1]
    for px, py, pw, ph in person_boxes_xywh:
        if pw <= 1e-4 or ph <= 1e-4:
            continue
        x1, x2 = px - pw * 0.5, px + pw * 0.5
        y1 = py - ph * 0.5
        if (x1 - pw * 0.08) <= cx <= (x2 + pw * 0.08):
            y_rel = (cy - y1) / ph
            if y_rel_min <= y_rel <= y_rel_max:
                return True
    return False


def to_ir_nightvision(bgr: np.ndarray, clip_limit: float = 2.6, gamma: float = 1.0) -> np.ndarray:
    """Simulate monochrome IR cabin/CCTV footage (grayscale + CLAHE local contrast + mild gamma)."""
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    clahe = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=(8, 8))
    enhanced = clahe.apply(gray)
    if abs(gamma - 1.0) > 1e-3:
        inv_g = 1.0 / gamma
        table = np.array([((i / 255.0) ** inv_g) * 255 for i in range(256)], dtype=np.uint8)
        enhanced = cv2.LUT(enhanced, table)
    return cv2.cvtColor(enhanced, cv2.COLOR_GRAY2BGR)


def save_yolo_sample(out_img_dir, out_lbl_dir, stem, bgr, labels_xywh):
    img_path = os.path.join(out_img_dir, f"{stem}.jpg")
    lbl_path = os.path.join(out_lbl_dir, f"{stem}.txt")
    cv2.imwrite(img_path, bgr, [cv2.IMWRITE_JPEG_QUALITY, 93])
    with open(lbl_path, "w", encoding="utf-8") as f:
        for cls_id, xc, yc, w, h in labels_xywh:
            f.write(f"{cls_id} {xc:.6f} {yc:.6f} {w:.6f} {h:.6f}\n")


def read_yolo_labels(lbl_path):
    rows = []
    if not os.path.exists(lbl_path):
        return rows
    with open(lbl_path, "r", encoding="utf-8") as f:
        for line in f:
            parts = line.strip().split()
            if len(parts) == 5:
                rows.append((int(parts[0]), float(parts[1]), float(parts[2]), float(parts[3]), float(parts[4])))
    return rows


def draw_preview_tile(bgr, labels_xywh, title_text, color=(0, 255, 0)):
    vis = bgr.copy()
    h, w = vis.shape[:2]
    for cls_id, xc, yc, bw, bh in labels_xywh:
        x1 = int((xc - bw / 2) * w)
        y1 = int((yc - bh / 2) * h)
        x2 = int((xc + bw / 2) * w)
        y2 = int((yc + bh / 2) * h)
        c = (0, 229, 255) if cls_id == 0 else color
        cv2.rectangle(vis, (x1, y1), (x2, y2), c, 2)
    vis = cv2.resize(vis, (320, 180))
    cv2.putText(vis, title_text[:34], (6, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (255, 255, 0), 1)
    return vis


def main():
    if os.path.exists(STAGE5_DIR):
        shutil.rmtree(STAGE5_DIR)
    for split in ("train", "val", "test"):
        os.makedirs(os.path.join(STAGE5_DIR, "images", split), exist_ok=True)
        os.makedirs(os.path.join(STAGE5_DIR, "labels", split), exist_ok=True)

    print("[1/5] Stage 2 taban veri seti NTFS hardlink ile kopyalanıyor (val/test birebir sabit)...")
    base_counts = {}
    for split in ("train", "val", "test"):
        imgs = glob.glob(os.path.join(STAGE2_DIR, "images", split, "*"))
        base_counts[split] = len(imgs)
        for p in imgs:
            bn = os.path.basename(p)
            stem = os.path.splitext(bn)[0]
            link_or_copy(p, os.path.join(STAGE5_DIR, "images", split, bn))
            lbl_src = os.path.join(STAGE2_DIR, "labels", split, f"{stem}.txt")
            lbl_dst = os.path.join(STAGE5_DIR, "labels", split, f"{stem}.txt")
            if os.path.exists(lbl_src):
                link_or_copy(lbl_src, lbl_dst)
            else:
                open(lbl_dst, "w").close()
    print(f"      Taban sayılar -> train={base_counts['train']}, val={base_counts['val']}, test={base_counts['test']}")

    tr_img_dir = os.path.join(STAGE5_DIR, "images", "train")
    tr_lbl_dir = os.path.join(STAGE5_DIR, "labels", "train")

    # 2. IR-Domain Simulation from Clean GT Stage 2 Training Images
    print("[2/5] Mevcut eğitim setinden IR/Monokrom gece görüşü simülasyonu üretiliyor (350 pozitif + 350 negatif)...")
    pos_candidates, neg_candidates = [], []
    for p in sorted(glob.glob(os.path.join(STAGE2_DIR, "images", "train", "*"))):
        bn = os.path.basename(p)
        if bn.startswith("cctv_syn"):
            continue
        stem = os.path.splitext(bn)[0]
        rows = read_yolo_labels(os.path.join(STAGE2_DIR, "labels", "train", f"{stem}.txt"))
        has_cig = any(r[0] == 1 for r in rows)
        has_person = any(r[0] == 0 for r in rows)
        if has_cig and has_person:
            pos_candidates.append((p, rows))
        elif (not has_cig) and has_person:
            neg_candidates.append((p, rows))

    random.shuffle(pos_candidates)
    random.shuffle(neg_candidates)
    sel_ir_pos = pos_candidates[:350]
    sel_ir_neg = neg_candidates[:350]

    ir_gt_added = 0
    for tag, batch in [("irgt_pos", sel_ir_pos), ("irgt_neg", sel_ir_neg)]:
        for idx, (src_p, rows) in enumerate(batch):
            bgr = cv2.imread(src_p)
            if bgr is None:
                continue
            ir_img = to_ir_nightvision(
                bgr,
                clip_limit=random.uniform(2.0, 3.4),
                gamma=random.uniform(0.80, 1.20),
            )
            save_yolo_sample(tr_img_dir, tr_lbl_dir, f"{tag}_{idx:04d}", ir_img, rows)
            ir_gt_added += 1
    print(f"      IR/Monokrom GT eklendi: {ir_gt_added} görsel")

    # Load GPU models for video labeling & hard-mining
    device = 0 if torch.cuda.is_available() else "cpu"
    person_model = YOLO(WEIGHTS_PERSON)
    stage3_model = YOLO(WEIGHTS_STAGE3)
    ext_model = YOLO(WEIGHTS_SMK_EXT)
    ext_cig_ids = [k for k, v in ext_model.names.items() if "cig" in str(v).lower()]
    if not ext_cig_ids:
        ext_cig_ids = [0]
    print(f"      External teacher cigarette class IDs: {ext_cig_ids} from {ext_model.names}")

    # 3. Negative Video Mining (RGB + IR-converted) from disjoint training videos
    print("[3/5] Eğitim negatif videolarından (telefon/saç-kulak/kahve) RGB + IR zor negatif kareler çıkarılıyor...")
    neg_videos = [
        ("neg_phone_123s.mp4", 12, 160),
        ("neg_coffee_20s.mp4", 4, 50),
        ("neg_coffeesip_9s.mp4", 3, 50),
    ]
    neg_preview_tiles = []
    vid_neg_added = 0
    vid_neg_hard_fps = 0

    for vn, stride, max_keep in neg_videos:
        vp = os.path.join(VIDEO_TRAIN_DIR, vn)
        cap = cv2.VideoCapture(vp)
        candidates_hard = []
        candidates_even = []
        f_idx = 0
        while True:
            ok, fr = cap.read()
            if not ok:
                break
            if f_idx % stride == 0:
                ir_fr = to_ir_nightvision(fr, clip_limit=2.8, gamma=0.95)
                for mode, im in [("rgb", fr), ("ir", ir_fr)]:
                    r3 = stage3_model.predict(im, imgsz=800, conf=0.20, device=device, verbose=False)[0]
                    fp_conf = 0.0
                    if r3.boxes is not None and len(r3.boxes) > 0:
                        fp_conf = max(
                            [cf for cl, cf in zip(r3.boxes.cls.int().cpu().tolist(), r3.boxes.conf.cpu().tolist()) if cl == 1],
                            default=0.0,
                        )
                    if fp_conf >= 0.20:
                        candidates_hard.append((fp_conf, f_idx, mode, im))
                    else:
                        candidates_even.append((f_idx, mode, im))
            f_idx += 1
        cap.release()

        candidates_hard.sort(key=lambda x: -x[0])
        chosen = [(fi, md, im, f"FP={fc:.2f}") for fc, fi, md, im in candidates_hard[: max_keep // 2 + 20]]
        vid_neg_hard_fps += len(candidates_hard)
        need_more = max(0, max_keep - len(chosen))
        if need_more > 0 and candidates_even:
            step = max(1, len(candidates_even) // need_more)
            for fi, md, im in candidates_even[::step][:need_more]:
                chosen.append((fi, md, im, "clean"))

        for k, (fi, md, im, note) in enumerate(chosen):
            rp = person_model.predict(im, imgsz=640, conf=0.35, classes=[0], device=device, verbose=False)[0]
            labels = []
            if rp.boxes is not None and len(rp.boxes) > 0:
                for xywhn in rp.boxes.xywhn.cpu().tolist():
                    labels.append((0, xywhn[0], xywhn[1], xywhn[2], xywhn[3]))
            stem = f"vidneg_{os.path.splitext(vn)[0]}_{md}_{fi:05d}"
            save_yolo_sample(tr_img_dir, tr_lbl_dir, stem, im, labels)
            vid_neg_added += 1
            if len(neg_preview_tiles) < 16 and (note != "clean" or k % 15 == 0):
                neg_preview_tiles.append(draw_preview_tile(im, labels, f"{vn[:9]} {md} {note}", color=(0, 0, 255)))
        print(f"      {vn}: hard_fp_candidates={len(candidates_hard)}, kept={len(chosen)}")

    # 4. Positive Multi-Person Video Tagging via Strict Dual-Teacher Consensus
    print("[4/5] Pozitif video (pos_people_smoking_278s.mp4) çift öğretmen mutabakatı ile etiketleniyor...")
    pos_vp = os.path.join(VIDEO_TRAIN_DIR, "pos_people_smoking_278s.mp4")
    cap = cv2.VideoCapture(pos_vp)
    tot_pos_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    pos_preview_tiles = []
    vid_pos_rgb = 0
    vid_pos_ir = 0

    for f_idx in tqdm(range(0, tot_pos_frames, 15), desc="Video Pos Tagging"):
        cap.set(cv2.CAP_PROP_POS_FRAMES, f_idx)
        ok, fr = cap.read()
        if not ok:
            break
        rp = person_model.predict(fr, imgsz=640, conf=0.40, classes=[0], device=device, verbose=False)[0]
        person_boxes = rp.boxes.xywhn.cpu().tolist() if (rp.boxes is not None and len(rp.boxes) > 0) else []
        if not person_boxes:
            continue

        r3 = stage3_model.predict(fr, imgsz=800, conf=0.45, device=device, verbose=False)[0]
        rext = ext_model.predict(fr, imgsz=640, conf=0.30, device=device, verbose=False)[0]

        s3_cigs = []
        if r3.boxes is not None and len(r3.boxes) > 0:
            for cl, cf, xywhn in zip(r3.boxes.cls.int().cpu().tolist(), r3.boxes.conf.cpu().tolist(), r3.boxes.xywhn.cpu().tolist()):
                if cl == 1 and cf >= 0.45:
                    s3_cigs.append((cf, xywhn))

        ext_cigs = []
        if rext.boxes is not None and len(rext.boxes) > 0:
            for cl, xywhn in zip(rext.boxes.cls.int().cpu().tolist(), rext.boxes.xywhn.cpu().tolist()):
                if cl in ext_cig_ids:
                    ext_cigs.append(xywhn)

        accepted_cigs = []
        for cf, cb in s3_cigs:
            if not cig_inside_person_upper(cb, person_boxes):
                continue
            agreed = any(box_iou_xywh(cb, eb) >= 0.40 for eb in ext_cigs)
            if agreed or cf >= 0.72:
                accepted_cigs.append(cb)

        if not accepted_cigs:
            continue

        labels = [(0, pb[0], pb[1], pb[2], pb[3]) for pb in person_boxes]
        for cb in accepted_cigs:
            labels.append((1, cb[0], cb[1], cb[2], cb[3]))

        save_yolo_sample(tr_img_dir, tr_lbl_dir, f"vidpos_rgb_{f_idx:05d}", fr, labels)
        vid_pos_rgb += 1
        if len(pos_preview_tiles) < 16 and vid_pos_rgb % 10 == 1:
            pos_preview_tiles.append(draw_preview_tile(fr, labels, f"vidpos frame={f_idx} c={len(accepted_cigs)}"))

        # Add IR-simulated version every 3rd accepted positive frame so IR detector keeps high recall on real smoking!
        if vid_pos_rgb % 3 == 0:
            ir_fr = to_ir_nightvision(fr, clip_limit=2.5, gamma=0.95)
            save_yolo_sample(tr_img_dir, tr_lbl_dir, f"vidpos_ir_{f_idx:05d}", ir_fr, labels)
            vid_pos_ir += 1

    cap.release()

    # Save visual audit grids
    for grid_name, tiles in [("stage5_pos_video_tags_check.jpg", pos_preview_tiles), ("stage5_neg_ir_check.jpg", neg_preview_tiles)]:
        if tiles:
            cols = 4
            rows = (len(tiles) + cols - 1) // cols
            while len(tiles) < rows * cols:
                tiles.append(np.zeros((180, 320, 3), dtype=np.uint8))
            g = np.vstack([np.hstack(tiles[r * cols : (r + 1) * cols]) for r in range(rows)])
            out_p = os.path.join(SCRATCH_DIR, grid_name)
            cv2.imwrite(out_p, g)
            print("      Audit preview saved:", out_p)

    # 5. Write Stage 5 data.yaml
    yaml_path = os.path.join(STAGE5_DIR, "data.yaml")
    abs_root = os.path.abspath(STAGE5_DIR).replace("\\", "/")
    with open(yaml_path, "w", encoding="utf-8") as f:
        f.write(f"path: {abs_root}\n")
        f.write("train: images/train\n")
        f.write("val: images/val\n")
        f.write("test: images/test\n\n")
        f.write("nc: 2\n")
        f.write("names:\n")
        f.write("  0: person\n")
        f.write("  1: cigarette\n")

    final_tr = len(glob.glob(os.path.join(tr_img_dir, "*")))
    print("\n" + "=" * 70)
    print(f"STAGE 5 VIDEO + IR VERİ SETİ HAZIR: {STAGE5_DIR}")
    print(f"  Taban Train          : {base_counts['train']}")
    print(f"  + IR/Monokrom GT     : {ir_gt_added}")
    print(f"  + Video Zor Negatif  : {vid_neg_added} (tespit edilen ham aday FP: {vid_neg_hard_fps})")
    print(f"  + Video Pozitif RGB  : {vid_pos_rgb}")
    print(f"  + Video Pozitif IR   : {vid_pos_ir}")
    print(f"  TOPLAM TRAIN         : {final_tr} | VAL: {base_counts['val']} | TEST: {base_counts['test']}")
    print("=" * 70)


if __name__ == "__main__":
    main()
