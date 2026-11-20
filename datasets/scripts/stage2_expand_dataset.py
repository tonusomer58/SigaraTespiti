import os
import glob
import json
import math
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

STAGE1_DIR = "datasets/processed"
STAGE2_DIR = "datasets/processed_stage2"
RAW_DIR = "datasets/raw"

WEIGHTS_PERSON = "datasets/weights/yolo11m.pt"
WEIGHTS_SMK_EXT = "datasets/weights/yolo11m_smoking_best.pt"
WEIGHTS_STAGE1 = "runs/detect/stage1_teacher/weights/best.pt"

IMG_EXTS = (".jpg", ".jpeg", ".png", ".bmp", ".webp")


def box_iou(b1, b2):
    """b1, b2 in normalized xywh."""
    x1_min, y1_min = b1[0] - b1[2] / 2, b1[1] - b1[3] / 2
    x1_max, y1_max = b1[0] + b1[2] / 2, b1[1] + b1[3] / 2
    x2_min, y2_min = b2[0] - b2[2] / 2, b2[1] - b2[3] / 2
    x2_max, y2_max = b2[0] + b2[2] / 2, b2[1] + b2[3] / 2

    ix_min = max(x1_min, x2_min)
    iy_min = max(y1_min, y2_min)
    ix_max = min(x1_max, x2_max)
    iy_max = min(y1_max, y2_max)

    iw = max(0.0, ix_max - ix_min)
    ih = max(0.0, iy_max - iy_min)
    inter = iw * ih
    if inter <= 0:
        return 0.0
    a1 = (x1_max - x1_min) * (y1_max - y1_min)
    a2 = (x2_max - x2_min) * (y2_max - y2_min)
    return inter / max(1e-9, a1 + a2 - inter)


def cig_inside_person(cig_box, person_boxes):
    cx, cy = cig_box[0], cig_box[1]
    for pb in person_boxes:
        px, py, pw, ph = pb
        if (px - pw * 0.55) <= cx <= (px + pw * 0.55) and (py - ph * 0.55) <= cy <= (py + ph * 0.55):
            return True
    return False


def link_or_copy(src, dst):
    try:
        os.link(src, dst)
    except OSError:
        shutil.copy2(src, dst)


def copy_stage1_base():
    print("[1/5] Stage 1 temel veri seti Stage 2 dizinine sıfır ek disk alanıyla (hardlink) bağlanıyor...")
    if os.path.exists(STAGE2_DIR):
        shutil.rmtree(STAGE2_DIR)
    for split in ["train", "val", "test"]:
        s_img_dir = os.path.join(STAGE1_DIR, "images", split)
        d_img_dir = os.path.join(STAGE2_DIR, "images", split)
        s_lbl_dir = os.path.join(STAGE1_DIR, "labels", split)
        d_lbl_dir = os.path.join(STAGE2_DIR, "labels", split)
        os.makedirs(d_img_dir, exist_ok=True)
        os.makedirs(d_lbl_dir, exist_ok=True)
        for fn in os.listdir(s_img_dir):
            link_or_copy(os.path.join(s_img_dir, fn), os.path.join(d_img_dir, fn))
        for fn in os.listdir(s_lbl_dir):
            link_or_copy(os.path.join(s_lbl_dir, fn), os.path.join(d_lbl_dir, fn))


def pseudo_label_extra_sources(person_model, s1_model, ext_model):
    print("\n[2/5] Çift Öğretmen Uzlaşması (Ensemble Consensus) ile ek veriler etiketleniyor...")
    cigdet_json = os.path.join(RAW_DIR, "cigdet_filenames.json")
    if os.path.exists(cigdet_json):
        cigdet_names = set(json.load(open(cigdet_json)))
    else:
        cigdet_names = set(
            os.path.basename(p).lower()
            for p in glob.glob(os.path.join(RAW_DIR, "mendeley_cigdet", "**", "*"), recursive=True)
            if p.lower().endswith(IMG_EXTS)
        )

    # Unused Mendeley smoking images (not already in CigDet) + ALL HF images scanned via strict dual-teacher consensus
    # Note: ccclllwww/smoking_classification had swapped/noisy folder labels (0/1), so we NEVER trust its folder label as negative!
    mendeley_smk = []
    for sub in ["training_data/smoking", "validation_data/smoking"]:
        for p in glob.glob(os.path.join(RAW_DIR, "mendeley_smoking_vs_notsmoking", "dataset", sub, "*")):
            if p.lower().endswith(IMG_EXTS) and os.path.basename(p).lower() not in cigdet_names:
                mendeley_smk.append(p)

    hf_candidates = [
        p for p in (
            glob.glob(os.path.join(RAW_DIR, "hf_smoking_classification", "smoking", "*"))
            + glob.glob(os.path.join(RAW_DIR, "hf_smoking_classification", "notsmoking", "*"))
        )
        if p.lower().endswith(IMG_EXTS)
    ]

    all_extra_smk = sorted(mendeley_smk + hf_candidates)
    print(f"      Taranacak ek aday görsel (sıkı çift öğretmen uzlaşması için): {len(all_extra_smk)} (Mendeley: {len(mendeley_smk)}, HF: {len(hf_candidates)})")

    added_pos = 0
    batch_size = 16
    for i in tqdm(range(0, len(all_extra_smk), batch_size), desc="Strict Consensus Pseudo-Labeling"):
        batch = all_extra_smk[i : i + batch_size]
        res_p = person_model.predict(batch, classes=[0], conf=0.35, imgsz=640, verbose=False)
        res_s1 = s1_model.predict(batch, classes=[1], conf=0.40, imgsz=640, verbose=False)
        res_ext = ext_model.predict(batch, classes=[0], conf=0.40, imgsz=640, verbose=False)

        for idx_in_b, img_path in enumerate(batch):
            p_boxes = res_p[idx_in_b].boxes.xywhn.cpu().tolist() if res_p[idx_in_b].boxes is not None else []
            if not p_boxes:
                continue

            s1_boxes = []
            if res_s1[idx_in_b].boxes is not None:
                for b, c in zip(res_s1[idx_in_b].boxes.xywhn.cpu().tolist(), res_s1[idx_in_b].boxes.conf.cpu().tolist()):
                    s1_boxes.append((b, c))

            ext_boxes = []
            if res_ext[idx_in_b].boxes is not None:
                for b, c in zip(res_ext[idx_in_b].boxes.xywhn.cpu().tolist(), res_ext[idx_in_b].boxes.conf.cpu().tolist()):
                    ext_boxes.append((b, c))

            # STRICT consensus: BOTH teachers must detect the same cigarette (IoU >= 0.35) inside a person box
            accepted_cigs = []
            for b1, c1 in s1_boxes:
                if not cig_inside_person(b1, p_boxes):
                    continue
                if any(box_iou(b1, b2) >= 0.35 for b2, _ in ext_boxes):
                    accepted_cigs.append(b1)

            if not accepted_cigs:
                continue

            lines = [f"0 {b[0]:.6f} {b[1]:.6f} {b[2]:.6f} {b[3]:.6f}" for b in p_boxes]
            lines += [f"1 {b[0]:.6f} {b[1]:.6f} {b[2]:.6f} {b[3]:.6f}" for b in accepted_cigs]

            stem = f"pseudo_smk_{added_pos:05d}"
            ext = os.path.splitext(img_path)[1].lower()
            shutil.copy2(img_path, os.path.join(STAGE2_DIR, "images", "train", f"{stem}{ext}"))
            with open(os.path.join(STAGE2_DIR, "labels", "train", f"{stem}.txt"), "w", encoding="utf-8") as f:
                f.write("\n".join(lines) + "\n")
            added_pos += 1

    print(f"      [SONUÇ] Sıkı Çift Öğretmen Uzlaşması ile Eklenen Temiz Pozitif: {added_pos}")
    return added_pos, 0


def hard_negative_mining(s1_model):
    print("\n[3/5] Hard Negative Mining (Zor Örnek Madenciliği) çalıştırılıyor...")
    train_imgs = sorted(glob.glob(os.path.join(STAGE2_DIR, "images", "train", "*")))
    neg_imgs = []
    for p in train_imgs:
        stem = os.path.splitext(os.path.basename(p))[0]
        lbl = os.path.join(STAGE2_DIR, "labels", "train", f"{stem}.txt")
        if os.path.exists(lbl):
            content = open(lbl).read()
            if not any(line.startswith("1 ") for line in content.splitlines() if line.strip()):
                neg_imgs.append((p, lbl))

    hardest = 0
    batch_size = 16
    for i in tqdm(range(0, len(neg_imgs), batch_size), desc="Mining Stage 1 False Positives"):
        batch = neg_imgs[i : i + batch_size]
        paths = [x[0] for x in batch]
        res = s1_model.predict(paths, classes=[1], conf=0.22, imgsz=640, verbose=False)
        for (img_p, lbl_p), r in zip(batch, res):
            if r.boxes is not None and len(r.boxes) > 0:
                # Duplicate hardest false-positive trigger in train so Stage 3 cures it!
                ext = os.path.splitext(img_p)[1].lower()
                new_stem = f"hardmined_{hardest:05d}"
                shutil.copy2(img_p, os.path.join(STAGE2_DIR, "images", "train", f"{new_stem}{ext}"))
                shutil.copy2(lbl_p, os.path.join(STAGE2_DIR, "labels", "train", f"{new_stem}.txt"))
                hardest += 1
                if hardest >= 600:
                    break
        if hardest >= 600:
            break

    print(f"      [SONUÇ] Stage 1'i yanıltan {hardest} adet en zorlu negatif kare 2x ağırlıklandırıldı.")
    return hardest


def synthesize_cctv_distant_samples(target_count=1200):
    """
    Create realistic multi-scale CCTV-like scenes by placing 1 scaled-down smoking
    image + 3 COCO distant backgrounds into a 2x2 or 3x3 canvas, simulating 3-5m
    surveillance camera scale where cigarettes are 10-25px!
    """
    print(f"\n[4/5] {target_count} adet CCTV Uzak Mesafe Çoklu Ölçek sentetik sahne üretiliyor...")
    train_img_dir = os.path.join(STAGE2_DIR, "images", "train")
    train_lbl_dir = os.path.join(STAGE2_DIR, "labels", "train")

    pos_items = []
    bg_items = []
    for p in glob.glob(os.path.join(train_img_dir, "*")):
        bn = os.path.basename(p)
        if bn.startswith("cctv_syn_") or bn.startswith("hardmined_"):
            continue
        stem = os.path.splitext(bn)[0]
        lbl = os.path.join(train_lbl_dir, f"{stem}.txt")
        if not os.path.exists(lbl):
            continue
        lines = [l.strip() for l in open(lbl) if l.strip()]
        has_cig = any(l.startswith("1 ") for l in lines)
        if has_cig:
            pos_items.append((p, lines))
        elif bn.startswith("coco_"):
            bg_items.append((p, lines))

    if not pos_items or len(bg_items) < 3:
        print("      [UYARI] Yeterli pozitif veya arka plan görseli bulunamadı.")
        return 0

    CANVAS = 800
    created = 0
    for idx in tqdm(range(target_count), desc="CCTV Scale-Down Synthesis"):
        canvas = np.zeros((CANVAS, CANVAS, 3), dtype=np.uint8)
        # 2x2 or 3x3 grid randomly to vary cigarette pixel size from ~40% down to ~22% scale
        grid_n = 2 if (idx % 2 == 0) else 3
        cell = CANVAS // grid_n
        smk_cell = random.randint(0, grid_n * grid_n - 1)

        out_lines = []
        for g_idx in range(grid_n * grid_n):
            r_idx = g_idx // grid_n
            c_idx = g_idx % grid_n
            x0, y0 = c_idx * cell, r_idx * cell
            x1, y1 = x0 + cell, y0 + cell
            cw, ch = x1 - x0, y1 - y0

            if g_idx == smk_cell:
                src_p, src_lines = random.choice(pos_items)
            else:
                src_p, src_lines = random.choice(bg_items)

            img = cv2.imread(src_p)
            if img is None:
                continue
            img_r = cv2.resize(img, (cw, ch), interpolation=cv2.INTER_AREA)
            # Slight CCTV-like JPEG compression / contrast variation
            if g_idx == smk_cell and random.random() < 0.5:
                alpha = random.uniform(0.82, 1.15)
                beta = random.randint(-15, 10)
                img_r = cv2.convertScaleAbs(img_r, alpha=alpha, beta=beta)

            canvas[y0:y1, x0:x1] = img_r
            for ln in src_lines:
                parts = ln.split()
                cls_id = int(parts[0])
                cx, cy, bw, bh = map(float, parts[1:5])
                ncx = (x0 + cx * cw) / CANVAS
                ncy = (y0 + cy * ch) / CANVAS
                nbw = (bw * cw) / CANVAS
                nbh = (bh * ch) / CANVAS
                if nbw > 0.006 and nbh > 0.006:
                    out_lines.append(f"{cls_id} {ncx:.6f} {ncy:.6f} {nbw:.6f} {nbh:.6f}")

        if not any(l.startswith("1 ") for l in out_lines):
            continue

        stem = f"cctv_syn_{created:05d}"
        cv2.imwrite(os.path.join(train_img_dir, f"{stem}.jpg"), canvas, [cv2.IMWRITE_JPEG_QUALITY, 92])
        with open(os.path.join(train_lbl_dir, f"{stem}.txt"), "w", encoding="utf-8") as lf:
            lf.write("\n".join(out_lines) + "\n")
        created += 1

    print(f"      [SONUÇ] {created} adet CCTV uzak mesafe çoklu ölçek görseli üretildi.")
    return created


def write_yaml_and_report():
    print("\n[5/5] Stage 2 data.yaml ve Final Envanter hazırlanıyor...")
    abs_dir = os.path.abspath(STAGE2_DIR).replace("\\", "/")
    with open(os.path.join(STAGE2_DIR, "data.yaml"), "w", encoding="utf-8") as yf:
        yf.write(f"""path: {abs_dir}
train: images/train
val: images/val
test: images/test

nc: 2
names:
  0: person
  1: cigarette
""")

    print("\n" + "=" * 75)
    print("STAGE 2 GENİŞLETİLMİŞ VERİ SETİ RAPORU")
    print("=" * 75)
    total = 0
    for split in ["train", "val", "test"]:
        imgs = glob.glob(os.path.join(STAGE2_DIR, "images", split, "*"))
        lbls = glob.glob(os.path.join(STAGE2_DIR, "labels", split, "*.txt"))
        pos = neg = pb = cb = 0
        for lp in lbls:
            lines = [l.strip() for l in open(lp) if l.strip()]
            p_cnt = sum(1 for l in lines if l.startswith("0 "))
            c_cnt = sum(1 for l in lines if l.startswith("1 "))
            pb += p_cnt
            cb += c_cnt
            if c_cnt > 0:
                pos += 1
            else:
                neg += 1
        total += len(imgs)
        print(f"  {split.upper():5s}: {len(imgs):5d} görsel (Pozitif: {pos:4d} | Hard Neg: {neg:4d}) | person: {pb:6d} | cigarette: {cb:5d}")
    print(f"\nGENEL TOPLAM STAGE 2 VERİ SETİ: {total} GÖRSEL")


from optimize_image_sizes import downscale_oversized


def main():
    if not os.path.exists(WEIGHTS_STAGE1):
        raise FileNotFoundError(f"Stage 1 ağırlığı bulunamadı: {WEIGHTS_STAGE1}. Önce Stage 1 eğitimini tamamlayın!")

    device = "cuda:0" if torch.cuda.is_available() else "cpu"
    person_model = YOLO(WEIGHTS_PERSON).to(device)
    s1_model = YOLO(WEIGHTS_STAGE1).to(device)
    ext_model = YOLO(WEIGHTS_SMK_EXT).to(device)

    copy_stage1_base()
    pseudo_label_extra_sources(person_model, s1_model, ext_model)
    hard_negative_mining(s1_model)
    synthesize_cctv_distant_samples(target_count=1500)
    downscale_oversized(STAGE2_DIR, max_dim=1280)
    write_yaml_and_report()


if __name__ == "__main__":
    main()
