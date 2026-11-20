import os
import json
import glob
import hashlib
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed
from tqdm import tqdm

HF_BASE = "https://huggingface.co/datasets/ccclllwww/smoking_classification/resolve/main/images"
META_URL = "https://huggingface.co/datasets/ccclllwww/smoking_classification/raw/main/metadata.jsonl"
OUT_DIR = "datasets/raw/hf_smoking_classification"


def md5_file(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def collect_existing_hashes():
    hashes = set()
    for root, _, files in os.walk("datasets/raw"):
        if "hf_smoking_classification" in root:
            continue
        for f in files:
            if f.lower().endswith((".jpg", ".jpeg", ".png")):
                hashes.add(md5_file(os.path.join(root, f)))
    return hashes


def download_one(item, existing_hashes):
    fname = item["file_name"]
    label = item["label"]  # 1 = smoking, 0 = not_smoking
    sub = "smoking" if label == 1 else "notsmoking"
    dst_dir = os.path.join(OUT_DIR, sub)
    os.makedirs(dst_dir, exist_ok=True)
    dst_path = os.path.join(dst_dir, fname)

    if os.path.exists(dst_path) and os.path.getsize(dst_path) > 1000:
        return "exists"

    url = f"{HF_BASE}/{fname}"
    try:
        r = requests.get(url, timeout=20)
        if r.status_code != 200:
            return "http_err"
        data = r.content
        h = hashlib.md5(data).hexdigest()
        if h in existing_hashes:
            return "duplicate"
        with open(dst_path, "wb") as f:
            f.write(data)
        return "downloaded"
    except Exception:
        return "err"


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    print("[1/3] Mevcut ham veri setlerindeki görsellerin MD5 özetleri çıkarılıyor...")
    existing_hashes = collect_existing_hashes()
    print(f"      Mevcut benzersiz görsel sayısı: {len(existing_hashes)}")

    print("[2/3] HuggingFace metadata.jsonl indiriliyor...")
    r = requests.get(META_URL, timeout=30)
    r.raise_for_status()
    items = [json.loads(line) for line in r.text.strip().splitlines() if line.strip()]
    print(f"      Toplam kayıt: {len(items)}")

    print("[3/3] Görseller çoklu iş parçacığı (16 thread) ile indiriliyor ve duplikeler eleniyor...")
    counts = {"downloaded": 0, "duplicate": 0, "exists": 0, "http_err": 0, "err": 0}
    with ThreadPoolExecutor(max_workers=16) as ex:
        futures = [ex.submit(download_one, it, existing_hashes) for it in items]
        for fut in tqdm(as_completed(futures), total=len(futures), desc="HF Smoking Classification"):
            res = fut.result()
            counts[res] = counts.get(res, 0) + 1

    smk_n = len(glob.glob(os.path.join(OUT_DIR, "smoking", "*")))
    neg_n = len(glob.glob(os.path.join(OUT_DIR, "notsmoking", "*")))
    print("\n" + "=" * 65)
    print("HF SMOKING CLASSIFICATION İNDİRME SONUCU")
    print("=" * 65)
    print("İstatistikler:", counts)
    print(f"Yeni eklenen benzersiz Smoking görseli    : {smk_n}")
    print(f"Yeni eklenen benzersiz Hard Negative görseli: {neg_n}")


if __name__ == "__main__":
    main()
