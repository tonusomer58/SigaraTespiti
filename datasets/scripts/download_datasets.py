import os
import sys
import subprocess
import zipfile
import requests
from tqdm import tqdm

RAW_DIR = "datasets/raw"
WEIGHTS_DIR = "datasets/weights"
UNRAR_EXE = r"C:\Program Files\WinRAR\UnRAR.exe"

ROBOFLOW_DATASETS = [
    {
        "name": "roboflow_smoking_v4",
        "api_url": "https://api.roboflow.com/ahmad-essam-gvgib/smooking-detection/4/yolov8?api_key=wAFpXIOS5YhwXaos60c3",
        "fallback_url": "https://app.roboflow.com/ds/JQOs6OSBdA?key=7gkAz6smNH",
        "dest_dir": os.path.join(RAW_DIR, "roboflow_smoking_v4"),
        "archive_name": "roboflow_smoking_v4.zip",
        "desc": "Roboflow Universe Smoking Detection Dataset (v4, YOLO bbox, ~193 MB)"
    },
    {
        "name": "roboflow_csir7",
        "api_url": "https://api.roboflow.com/vjti-tu8hq/csir-7/4/yolov8?api_key=3O5GpJQtFoHTAf8ybvfT",
        "fallback_url": "https://app.roboflow.com/ds/65t2LXIi3B?key=0ppczz1VIX",
        "dest_dir": os.path.join(RAW_DIR, "roboflow_csir7"),
        "archive_name": "roboflow_csir7.zip",
        "desc": "Roboflow CSIR-7 Smoker Detection Dataset (v4, YOLO bbox, ~23 MB)"
    }
]

DIRECT_DATASETS = [
    {
        "name": "mendeley_cigdet",
        "url": "https://data.mendeley.com/public-files/datasets/6hyrr8typ7/files/24e3327e-155e-4565-ab44-8b45dc6445ee/file_downloaded",
        "dest_dir": os.path.join(RAW_DIR, "mendeley_cigdet"),
        "archive_name": "mendeley_cigdet.zip",
        "desc": "Mendeley CigDet (Cigarette Detection, 557 YOLO bbox images, ~35 MB)"
    },
    {
        "name": "mendeley_smoking_vs_notsmoking",
        "url": "https://data.mendeley.com/public-files/datasets/7b52hhzs3r/files/a3adcf62-1ef4-40cc-bd87-0111ac9260e2/file_downloaded",
        "dest_dir": os.path.join(RAW_DIR, "mendeley_smoking_vs_notsmoking"),
        "archive_name": "mendeley_smoking_vs_notsmoking.rar",
        "desc": "Mendeley Smoking vs Not-Smoking (2400 raw images incl. 1200 hard negatives, ~651 MB)"
    },
    {
        "name": "mendeley_smoker_detection",
        "url": "https://data.mendeley.com/public-files/datasets/j45dj8bgfc/files/c386d8e9-2b49-4ade-ae3b-fb2f63815eaf/file_downloaded",
        "dest_dir": os.path.join(RAW_DIR, "mendeley_smoker_detection"),
        "archive_name": "mendeley_smoker_detection.rar",
        "desc": "Mendeley Smoker Detection (1120 images, 560 smoking + 560 hard negatives, ~66 MB)"
    }
]

MODELS = [
    {
        "name": "yolo11m_smoking_best.pt",
        "url": "https://huggingface.co/Enos-123/smoking-detection/resolve/main/best.pt",
        "dest": os.path.join(WEIGHTS_DIR, "yolo11m_smoking_best.pt"),
        "desc": "YOLO11-Medium Fine-tuned Smoking Detection Weights (~38.6 MB)"
    },
    {
        "name": "yolo11_smoking_best.onnx",
        "url": "https://raw.githubusercontent.com/alihassanml/Smoking-detection-yolo11/main/best.onnx",
        "dest": os.path.join(WEIGHTS_DIR, "yolo11_smoking_best.onnx"),
        "desc": "YOLO11 Real-time Smoking Detection ONNX Model (~12.2 MB)"
    },
    {
        "name": "yolov8n_cig_last.onnx",
        "url": "https://raw.githubusercontent.com/Leviathanlzx/cgr_detection/main/models/last.onnx",
        "dest": os.path.join(WEIGHTS_DIR, "yolov8n_cig_last.onnx"),
        "desc": "YOLOv8n Cigarette Detection ONNX Reference Model (~12.2 MB)"
    },
    {
        "name": "yolo11n.pt",
        "url": "https://github.com/ultralytics/assets/releases/download/v8.3.0/yolo11n.pt",
        "dest": os.path.join(WEIGHTS_DIR, "yolo11n.pt"),
        "desc": "Ultralytics YOLO11n Base COCO Model (~5.4 MB)"
    },
    {
        "name": "yolo11s.pt",
        "url": "https://github.com/ultralytics/assets/releases/download/v8.3.0/yolo11s.pt",
        "dest": os.path.join(WEIGHTS_DIR, "yolo11s.pt"),
        "desc": "Ultralytics YOLO11s Base COCO Model (~18.4 MB)"
    },
    {
        "name": "yolo11m.pt",
        "url": "https://github.com/ultralytics/assets/releases/download/v8.3.0/yolo11m.pt",
        "dest": os.path.join(WEIGHTS_DIR, "yolo11m.pt"),
        "desc": "Ultralytics YOLO11m Base COCO Model (~38.8 MB)"
    }
]


def resolve_roboflow_url(api_url, fallback_url):
    try:
        r = requests.get(api_url, timeout=15)
        if r.status_code == 200:
            data = r.json()
            link = data.get("export", {}).get("link") or data.get("yolov8", {}).get("link")
            if link:
                return link
    except Exception as e:
        print(f"[UYARI] Roboflow API sorgusu başarısız ({e}), yedek link deneniyor.")
    return fallback_url


def download_file(url, target_path, desc):
    os.makedirs(os.path.dirname(target_path), exist_ok=True)
    if os.path.exists(target_path):
        size_mb = os.path.getsize(target_path) / (1024 * 1024)
        if size_mb > 0.5:
            print(f"[MEVCUT] {desc} zaten tam indirilmiş: {size_mb:.2f} MB")
            return target_path
        else:
            os.remove(target_path)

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
    size_mb = os.path.getsize(target_path) / (1024 * 1024)
    print(f"[TAMAMLANDI] {target_path} kaydedildi ({size_mb:.2f} MB)")
    return target_path


def extract_archive(archive_path, extract_dir):
    if os.path.exists(extract_dir) and any(os.scandir(extract_dir)):
        print(f"[MEVCUT] {extract_dir} zaten çıkartılmış.")
        return

    os.makedirs(extract_dir, exist_ok=True)
    print(f"[AÇILIYOR] {archive_path} -> {extract_dir}")
    if archive_path.lower().endswith(".zip"):
        with zipfile.ZipFile(archive_path, "r") as zip_ref:
            zip_ref.extractall(extract_dir)
    elif archive_path.lower().endswith(".rar"):
        if not os.path.exists(UNRAR_EXE):
            raise FileNotFoundError(f"UnRAR bulunamadı: {UNRAR_EXE}")
        res = subprocess.run(
            [UNRAR_EXE, "x", "-o+", "-idq", archive_path, extract_dir + os.sep],
            capture_output=True,
            text=True,
        )
        if res.returncode != 0:
            raise RuntimeError(f"UnRAR hatası (kod {res.returncode}): {res.stderr}")
    else:
        raise ValueError(f"Desteklenmeyen arşiv formatı: {archive_path}")
    print(f"[BAŞARILI] {extract_dir} klasörüne açıldı.")


def main():
    os.makedirs(RAW_DIR, exist_ok=True)
    os.makedirs(WEIGHTS_DIR, exist_ok=True)

    print("=" * 75)
    print("GÖKBÖRÜ TÜTÜN TESPİTİ - TAM KAPSAMLI VERİ SETİ & MODEL İNDİRME MOTORU")
    print("=" * 75)

    # 1. Roboflow Datasets
    for d in ROBOFLOW_DATASETS:
        archive_path = os.path.join(RAW_DIR, d["archive_name"])
        try:
            url = resolve_roboflow_url(d["api_url"], d["fallback_url"])
            download_file(url, archive_path, d["desc"])
            extract_archive(archive_path, d["dest_dir"])
        except Exception as e:
            print(f"[HATA] {d['name']} işlenirken hata oluştu: {e}")

    # 2. Direct / Mendeley Datasets
    for d in DIRECT_DATASETS:
        archive_path = os.path.join(RAW_DIR, d["archive_name"])
        try:
            download_file(d["url"], archive_path, d["desc"])
            extract_archive(archive_path, d["dest_dir"])
        except Exception as e:
            print(f"[HATA] {d['name']} işlenirken hata oluştu: {e}")

    # 3. Pretrained & Base Model Weights
    for m in MODELS:
        try:
            download_file(m["url"], m["dest"], m["desc"])
        except Exception as e:
            print(f"[HATA] {m['name']} indirilirken hata oluştu: {e}")

    # 4. Inspect & Summarize Everything Downloaded
    print("\n" + "=" * 75)
    print("İNDİRİLEN VERİ SETLERİNİN DETAYLI ENVANTERİ")
    print("=" * 75)

    all_datasets = ROBOFLOW_DATASETS + DIRECT_DATASETS
    total_images = 0
    total_labels = 0
    img_extensions = (".jpg", ".jpeg", ".png", ".bmp", ".webp")

    for d in all_datasets:
        dest = d["dest_dir"]
        if not os.path.exists(dest):
            print(f"\n--- {d['name']}: BULUNAMADI ---")
            continue
        print(f"\n--- {d['name']} ---")
        yaml_path = os.path.join(dest, "data.yaml")
        if os.path.exists(yaml_path):
            with open(yaml_path, "r", encoding="utf-8", errors="ignore") as yf:
                print("  data.yaml:")
                for line in yf:
                    if line.strip():
                        print("    " + line.strip())

        ds_imgs = 0
        ds_lbls = 0
        for root, _, files in os.walk(dest):
            imgs = [f for f in files if f.lower().endswith(img_extensions)]
            lbls = [f for f in files if f.lower().endswith(".txt") and "readme" not in f.lower() and "classes" not in f.lower()]
            if imgs or lbls:
                rel = os.path.relpath(root, dest)
                if imgs:
                    print(f"  [{rel}] -> {len(imgs)} görsel")
                if lbls:
                    print(f"  [{rel}] -> {len(lbls)} etiket (.txt)")
                ds_imgs += len(imgs)
                ds_lbls += len(lbls)
        print(f"  Toplam: {ds_imgs} görsel, {ds_lbls} etiket dosyası")
        total_images += ds_imgs
        total_labels += ds_lbls

    print("\n" + "=" * 75)
    print(f"GENEL TOPLAM: {total_images} görsel ve {total_labels} YOLO etiket dosyası indirildi!")
    print("=" * 75)


if __name__ == "__main__":
    main()
