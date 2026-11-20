import os
import glob
import random
import shutil
import cv2
import torch
from tqdm import tqdm
from ultralytics import YOLO

SEED = 42
random.seed(SEED)

RAW_DIR = "datasets/raw"
PROC_DIR = "datasets/processed"
WEIGHTS_PERSON = "datasets/weights/yolo11m.pt"
WEIGHTS_SMOKING = "datasets/weights/yolo11m_smoking_best.pt"

IMG_EXTS = (".jpg", ".jpeg", ".png", ".bmp", ".webp")


def reset_processed_dir():
    if os.path.exists(PROC_DIR):
        shutil.rmtree(PROC_DIR)
    for split in ["train", "val", "test"]:
        os.makedirs(os.path.join(PROC_DIR, "images", split), exist_ok=True)
        os.makedirs(os.path.join(PROC_DIR, "labels", split), exist_ok=True)


def write_sample(src_img_path, out_stem, split, lines):
    ext = os.path.splitext(src_img_path)[1].lower()
    if ext not in IMG_EXTS:
        ext = ".jpg"
    dst_img = os.path.join(PROC_DIR, "images", split, f"{out_stem}{ext}")
    dst_lbl = os.path.join(PROC_DIR, "labels", split, f"{out_stem}.txt")
    shutil.copy2(src_img_path, dst_img)
    with open(dst_lbl, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + ("\n" if lines else ""))


def detect_persons_batch(model, img_paths, conf=0.25, batch_size=16):
    """Run YOLO11m person detection (COCO class 0) in batches on GPU."""
    person_map = {}
    for i in tqdm(range(0, len(img_paths), batch_size), desc="Person auto-labeling (GPU)"):
        batch = img_paths[i : i + batch_size]
        results = model.predict(batch, classes=[0], conf=conf, imgsz=640, verbose=False)
        for p, res in zip(batch, results):
            boxes = []
            if res.boxes is not None and len(res.boxes) > 0:
                for xywhn in res.boxes.xywhn.cpu().tolist():
                    cx, cy, bw, bh = xywhn
                    boxes.append(f"0 {cx:.6f} {cy:.6f} {bw:.6f} {bh:.6f}")
            person_map[p] = boxes
    return person_map


def read_remapped_cig_labels(lbl_path, target_cls=1):
    lines = []
    if not os.path.exists(lbl_path):
        return lines
    with open(lbl_path, "r", encoding="utf-8") as f:
        for line in f:
            parts = line.strip().split()
            if len(parts) >= 5:
                cx, cy, w, h = map(float, parts[1:5])
                # Clamp to valid [0, 1] range
                cx = max(0.0, min(1.0, cx))
                cy = max(0.0, min(1.0, cy))
                w = max(0.001, min(1.0, w))
                h = max(0.001, min(1.0, h))
                lines.append(f"{target_cls} {cx:.6f} {cy:.6f} {w:.6f} {h:.6f}")
    return lines


def main():
    device = "cuda:0" if torch.cuda.is_available() else "cpu"
    print(f"[BİLGİ] Kullanılan cihaz: {device}")
    if device.startswith("cuda"):
        print(f"[GPU] {torch.cuda.get_device_name(0)}")

    reset_processed_dir()
    person_model = YOLO(WEIGHTS_PERSON)
    person_model.to(device)

    stats = {
        "train": {"pos": 0, "neg": 0, "person_boxes": 0, "cig_boxes": 0},
        "val": {"pos": 0, "neg": 0, "person_boxes": 0, "cig_boxes": 0},
        "test": {"pos": 0, "neg": 0, "person_boxes": 0, "cig_boxes": 0},
    }
    skipped = {"rf_no_person": 0, "cigdet_no_person": 0, "notsmoking_no_person": 0}

    # =========================================================================
    # 1. ROBOFLOW SMOKING V4 (DEDUPLICATED UNIQUE BASE IMAGES)
    # =========================================================================
    print("\n--- 1. Roboflow Smoking v4 işleniyor (duplike temizliği + person etiketleme) ---")
    rf_dir = os.path.join(RAW_DIR, "roboflow_smoking_v4")

    # Deduplicate train images by base stem before _jpg.rf. or _png.rf.
    rf_train_all = sorted(glob.glob(os.path.join(rf_dir, "train", "images", "*")))
    seen_bases = set()
    rf_train_unique = []
    for p in rf_train_all:
        bn = os.path.basename(p)
        base = bn.split("_jpg.rf.")[0].split("_png.rf.")[0].split("_jpeg.rf.")[0]
        if base not in seen_bases:
            seen_bases.add(base)
            rf_train_unique.append(p)

    rf_valid_all = sorted(glob.glob(os.path.join(rf_dir, "valid", "images", "*")))
    random.shuffle(rf_valid_all)
    half_val = len(rf_valid_all) // 2
    rf_splits = (
        [(p, "train") for p in rf_train_unique]
        + [(p, "val") for p in rf_valid_all[:half_val]]
        + [(p, "test") for p in rf_valid_all[half_val:]]
    )

    rf_paths = [p for p, _ in rf_splits]
    rf_persons = detect_persons_batch(person_model, rf_paths, conf=0.25)

    for idx, (img_path, split) in enumerate(rf_splits):
        src_split = "train" if split == "train" else "valid"
        lbl_name = os.path.splitext(os.path.basename(img_path))[0] + ".txt"
        lbl_path = os.path.join(rf_dir, src_split, "labels", lbl_name)

        cig_lines = read_remapped_cig_labels(lbl_path, target_cls=1)
        p_lines = rf_persons.get(img_path, [])

        # Exclude non-human posters / isolated ashtray shots with zero person detected
        if len(p_lines) == 0:
            skipped["rf_no_person"] += 1
            continue
        if len(cig_lines) == 0:
            continue

        all_lines = p_lines + cig_lines
        write_sample(img_path, f"rfv4_{idx:05d}", split, all_lines)
        stats[split]["pos"] += 1
        stats[split]["person_boxes"] += len(p_lines)
        stats[split]["cig_boxes"] += len(cig_lines)

    # =========================================================================
    # 2. MENDELEY CIGDET (HUMAN-VERIFIED TIGHT CIGARETTE BOUNDING BOXES)
    # =========================================================================
    print("\n--- 2. Mendeley CigDet işleniyor ---")
    cigdet_dir = os.path.join(RAW_DIR, "mendeley_cigdet", "CigDet_dataset")
    cd_train_imgs = sorted([
        p for p in glob.glob(os.path.join(cigdet_dir, "train", "*"))
        if p.lower().endswith(IMG_EXTS)
    ])
    cd_test_imgs = sorted([
        p for p in glob.glob(os.path.join(cigdet_dir, "test", "*"))
        if p.lower().endswith(IMG_EXTS)
    ])
    random.shuffle(cd_train_imgs)
    cd_val_n = int(len(cd_train_imgs) * 0.2)
    cd_splits = (
        [(p, "train") for p in cd_train_imgs[cd_val_n:]]
        + [(p, "val") for p in cd_train_imgs[:cd_val_n]]
        + [(p, "test") for p in cd_test_imgs]
    )

    cd_persons = detect_persons_batch(person_model, [p for p, _ in cd_splits], conf=0.25)
    for idx, (img_path, split) in enumerate(cd_splits):
        lbl_path = os.path.splitext(img_path)[0] + ".txt"
        cig_lines = read_remapped_cig_labels(lbl_path, target_cls=1)
        p_lines = cd_persons.get(img_path, [])
        if len(p_lines) == 0:
            skipped["cigdet_no_person"] += 1
            continue
        if len(cig_lines) == 0:
            continue
        write_sample(img_path, f"cigdet_{idx:04d}", split, p_lines + cig_lines)
        stats[split]["pos"] += 1
        stats[split]["person_boxes"] += len(p_lines)
        stats[split]["cig_boxes"] += len(cig_lines)

    # =========================================================================
    # 3. MENDELEY HARD NEGATIVES (NOT-SMOKING: PHONE, WATER, INHALER, NAIL-BITING)
    # =========================================================================
    print("\n--- 3. Mendeley Not-Smoking (Hard Negatives) işleniyor ---")
    ms_dir = os.path.join(RAW_DIR, "mendeley_smoking_vs_notsmoking", "dataset")
    ns_train = sorted([p for p in glob.glob(os.path.join(ms_dir, "training_data", "notsmoking", "*")) if p.lower().endswith(IMG_EXTS)])
    ns_val = sorted([p for p in glob.glob(os.path.join(ms_dir, "validation_data", "notsmoking", "*")) if p.lower().endswith(IMG_EXTS)])

    random.shuffle(ns_train)
    random.shuffle(ns_val)
    ns_tr_cut = int(len(ns_train) * 0.85)
    ns_va_cut = len(ns_val) // 2

    ns_splits = (
        [(p, "train") for p in ns_train[:ns_tr_cut]]
        + [(p, "val") for p in ns_train[ns_tr_cut:]]
        + [(p, "val") for p in ns_val[:ns_va_cut]]
        + [(p, "test") for p in ns_val[ns_va_cut:]]
    )

    ns_persons = detect_persons_batch(person_model, [p for p, _ in ns_splits], conf=0.30)
    for idx, (img_path, split) in enumerate(ns_splits):
        p_lines = ns_persons.get(img_path, [])
        if len(p_lines) == 0:
            skipped["notsmoking_no_person"] += 1
            continue
        write_sample(img_path, f"mendeley_neg_{idx:04d}", split, p_lines)
        stats[split]["neg"] += 1
        stats[split]["person_boxes"] += len(p_lines)

    # =========================================================================
    # 4. COCO 2017 HARD NEGATIVES & DISTANT CROWD PERSONS
    # =========================================================================
    print("\n--- 4. COCO 2017 Hard Negatives & Uzak Mesafe İnsanlar işleniyor ---")
    coco_dir = os.path.join(RAW_DIR, "coco_hard_negatives")
    coco_imgs = sorted([p for p in glob.glob(os.path.join(coco_dir, "images", "*")) if p.lower().endswith(IMG_EXTS)])
    random.shuffle(coco_imgs)

    n_coco = len(coco_imgs)
    c_tr = int(n_coco * 0.75)
    c_va = int(n_coco * 0.90)
    coco_splits = (
        [(p, "train") for p in coco_imgs[:c_tr]]
        + [(p, "val") for p in coco_imgs[c_tr:c_va]]
        + [(p, "test") for p in coco_imgs[c_va:]]
    )

    for idx, (img_path, split) in enumerate(coco_splits):
        stem = os.path.splitext(os.path.basename(img_path))[0]
        lbl_path = os.path.join(coco_dir, "labels", f"{stem}.txt")
        if not os.path.exists(lbl_path):
            continue
        with open(lbl_path, "r", encoding="utf-8") as lf:
            p_lines = [l.strip() for l in lf if l.strip()]
        if not p_lines:
            continue
        write_sample(img_path, stem, split, p_lines)
        stats[split]["neg"] += 1
        stats[split]["person_boxes"] += len(p_lines)

    # =========================================================================
    # 5. WRITE data.yaml
    # =========================================================================
    abs_proc = os.path.abspath(PROC_DIR).replace("\\", "/")
    yaml_content = f"""path: {abs_proc}
train: images/train
val: images/val
test: images/test

nc: 2
names:
  0: person
  1: cigarette
"""
    with open(os.path.join(PROC_DIR, "data.yaml"), "w", encoding="utf-8") as yf:
        yf.write(yaml_content)

    # =========================================================================
    # 6. SUMMARY REPORT
    # =========================================================================
    print("\n" + "=" * 75)
    print("GÖKBÖRÜ ÇİFT SINIFLI (PERSON + CIGARETTE) BİRLEŞİK VERİ SETİ RAPORU")
    print("=" * 75)
    print("Atlanan (insan bulunamayan poster/izmarit vb.) görseller:", skipped)
    total_imgs = 0
    for split in ["train", "val", "test"]:
        s = stats[split]
        tot = s["pos"] + s["neg"]
        total_imgs += tot
        print(
            f"  {split.upper():5s}: {tot:4d} görsel "
            f"(Pozitif Sigara: {s['pos']:4d} | Hard Negative: {s['neg']:4d}) "
            f"| person kutusu: {s['person_boxes']:5d} | cigarette kutusu: {s['cig_boxes']:4d}"
        )
    print(f"\nTOPLAM TEMİZ, SIZINTISIZ, ÇİFT SINIFLI VERİ SETİ: {total_imgs} GÖRSEL")
    print(f"data.yaml kaydedildi: {os.path.join(PROC_DIR, 'data.yaml')}")


if __name__ == "__main__":
    main()
