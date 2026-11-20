import os
import json
import shutil
import zipfile
import requests
from tqdm import tqdm

TEMP_DIR = "datasets/raw/coco_temp"
OUT_DIR = "datasets/raw/coco_hard_negatives"
OUT_IMG_DIR = os.path.join(OUT_DIR, "images")
OUT_LBL_DIR = os.path.join(OUT_DIR, "labels")

VAL2017_URL = "http://images.cocodataset.org/zips/val2017.zip"
ANN2017_URL = "http://images.cocodataset.org/annotations/annotations_trainval2017.zip"

# COCO category IDs for objects frequently confused with cigarettes or held near face/hands
CONFUSING_CAT_IDS = {
    44: "bottle",
    46: "wine glass",
    47: "cup",
    48: "fork",
    49: "knife",
    50: "spoon",
    52: "banana",
    53: "apple",
    54: "sandwich",
    77: "cell phone",
    84: "book",
    90: "toothbrush",
}


def download_file(url, target_path, desc):
    os.makedirs(os.path.dirname(target_path), exist_ok=True)
    if os.path.exists(target_path) and os.path.getsize(target_path) > 10 * 1024 * 1024:
        print(f"[MEVCUT] {desc} zaten indirilmiş.")
        return target_path

    part_path = target_path + ".part"
    print(f"\n[İNDİRİLİYOR] {desc}...")
    headers = {"User-Agent": "Mozilla/5.0"}
    with requests.get(url, stream=True, headers=headers, timeout=60) as r:
        r.raise_for_status()
        total_size = int(r.headers.get("content-length", 0))
        with open(part_path, "wb") as f, tqdm(
            desc=os.path.basename(target_path),
            total=total_size,
            unit="B",
            unit_scale=True,
            unit_divisor=1024,
        ) as bar:
            for chunk in r.iter_content(chunk_size=131072):
                if chunk:
                    f.write(chunk)
                    bar.update(len(chunk))
    if os.path.exists(target_path):
        os.remove(target_path)
    os.replace(part_path, target_path)
    return target_path


def main():
    os.makedirs(TEMP_DIR, exist_ok=True)
    os.makedirs(OUT_IMG_DIR, exist_ok=True)
    os.makedirs(OUT_LBL_DIR, exist_ok=True)

    ann_zip = download_file(ANN2017_URL, os.path.join(TEMP_DIR, "annotations_trainval2017.zip"), "COCO 2017 Ground-Truth Etiketleri (~241 MB)")
    val_zip = download_file(VAL2017_URL, os.path.join(TEMP_DIR, "val2017.zip"), "COCO 2017 Val Görselleri (~777 MB)")

    print("[İŞLENİYOR] instances_val2017.json okunuyor...")
    with zipfile.ZipFile(ann_zip, "r") as zf:
        with zf.open("annotations/instances_val2017.json") as f:
            coco = json.load(f)

    images_by_id = {im["id"]: im for im in coco["images"]}
    person_boxes_by_img = {}
    confusing_cats_by_img = {}

    for ann in coco["annotations"]:
        if ann.get("iscrowd", 0) == 1:
            continue
        img_id = ann["image_id"]
        cat_id = ann["category_id"]
        if cat_id == 1:  # person
            person_boxes_by_img.setdefault(img_id, []).append(ann["bbox"])
        elif cat_id in CONFUSING_CAT_IDS:
            confusing_cats_by_img.setdefault(img_id, set()).add(CONFUSING_CAT_IDS[cat_id])

    selected_ids = []
    handheld_count = 0
    distant_crowd_count = 0

    for img_id, p_boxes in person_boxes_by_img.items():
        im = images_by_id[img_id]
        w, h = im["width"], im["height"]
        if w < 200 or h < 200:
            continue

        # Criterion 1: Person holding/near confusing object (phone, cup, fork, toothbrush, etc.)
        if img_id in confusing_cats_by_img:
            selected_ids.append(img_id)
            handheld_count += 1
            continue

        # Criterion 2: Distant CCTV-like multi-person scene (>= 2 people with small/medium height)
        rel_heights = [b[3] / h for b in p_boxes]
        if len(p_boxes) >= 2 and min(rel_heights) < 0.65:
            selected_ids.append(img_id)
            distant_crowd_count += 1

    print(f"[SEÇİLDİ] Toplam {len(selected_ids)} adet Hard Negative / Uzak Mesafe İnsan görseli seçildi:")
    print(f"  - Elde/yüzde yanıltıcı nesne (telefon, bardak, çatal, diş fırçası vb.): {handheld_count}")
    print(f"  - Uzak mesafe çoklu insan (CCTV simülasyonu): {distant_crowd_count}")

    extracted = 0
    with zipfile.ZipFile(val_zip, "r") as zf:
        for img_id in tqdm(selected_ids, desc="COCO Hard Negatives çıkarılıyor"):
            im = images_by_id[img_id]
            fname = im["file_name"]
            w, h = im["width"], im["height"]
            zip_member = f"val2017/{fname}"

            out_img = os.path.join(OUT_IMG_DIR, f"coco_{fname}")
            out_lbl = os.path.join(OUT_LBL_DIR, f"coco_{os.path.splitext(fname)[0]}.txt")

            try:
                with zf.open(zip_member) as src, open(out_img, "wb") as dst:
                    shutil.copyfileobj(src, dst)
            except KeyError:
                continue

            # Write ground-truth Class 0 (person) labels in YOLO format; cigarette (Class 1) is absent
            lines = []
            for x, y, bw, bh in person_boxes_by_img[img_id]:
                cx = max(0.0, min(1.0, (x + bw / 2.0) / w))
                cy = max(0.0, min(1.0, (y + bh / 2.0) / h))
                nw = max(0.0, min(1.0, bw / w))
                nh = max(0.0, min(1.0, bh / h))
                if nw > 0.01 and nh > 0.01:
                    lines.append(f"0 {cx:.6f} {cy:.6f} {nw:.6f} {nh:.6f}")

            with open(out_lbl, "w", encoding="utf-8") as lf:
                lf.write("\n".join(lines) + ("\n" if lines else ""))
            extracted += 1

    print(f"[TEMİZLİK] Geçici COCO arşivleri siliniyor ({TEMP_DIR})...")
    shutil.rmtree(TEMP_DIR, ignore_errors=True)
    print(f"[TAMAMLANDI] {extracted} adet doğrulanmış COCO Hard Negative görseli ve insan etiketleri hazırlandı: {OUT_DIR}")


if __name__ == "__main__":
    main()
