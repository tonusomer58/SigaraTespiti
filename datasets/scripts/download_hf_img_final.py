import os
import glob
import hashlib
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed
from tqdm import tqdm

TREE_BASE = "https://huggingface.co/api/datasets/ccclllwww/smoking_img_final/tree/main/images"
DL_BASE = "https://huggingface.co/datasets/ccclllwww/smoking_img_final/resolve/main"
OUT_DIR = "datasets/raw/hf_smoking_img_final"


def collect_existing_hashes():
    hashes = set()
    for root, _, files in os.walk("datasets/raw"):
        if "hf_smoking_img_final" in root:
            continue
        for f in files:
            if f.lower().endswith((".jpg", ".jpeg", ".png")):
                h = hashlib.md5()
                with open(os.path.join(root, f), "rb") as fp:
                    for chunk in iter(lambda: fp.read(65536), b""):
                        h.update(chunk)
                hashes.add(h.hexdigest())
    return hashes


def download_one(sub_path, rel_class, existing_hashes):
    fname = os.path.basename(sub_path)
    dst_dir = os.path.join(OUT_DIR, rel_class)
    os.makedirs(dst_dir, exist_ok=True)
    dst_path = os.path.join(dst_dir, fname)

    if os.path.exists(dst_path) and os.path.getsize(dst_path) > 500:
        return "exists"

    url = f"{DL_BASE}/{sub_path}"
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
    print("[1/3] Mevcut tüm ham görsellerin MD5 özetleri çıkarılıyor...")
    existing_hashes = collect_existing_hashes()
    print(f"      Mevcut benzersiz görsel havuzu: {len(existing_hashes)}")

    print("[2/3] HuggingFace smoking_img_final dosya ağacı çekiliyor...")
    tasks = []
    for sub in ["train/smoking", "train/not_smoking", "test/smoking", "test/not_smoking"]:
        r = requests.get(f"{TREE_BASE}/{sub}", timeout=30)
        r.raise_for_status()
        cls_name = "smoking" if sub.endswith("/smoking") else "notsmoking"
        for item in r.json():
            if item.get("type") == "file":
                tasks.append((item["path"], cls_name))
    print(f"      Toplam aday dosya: {len(tasks)}")

    print("[3/3] Görseller indiriliyor ve MD5 duplikeleri eleniyor (16 thread)...")
    counts = {"downloaded": 0, "duplicate": 0, "exists": 0, "http_err": 0, "err": 0}
    with ThreadPoolExecutor(max_workers=16) as ex:
        futures = [ex.submit(download_one, sp, cn, existing_hashes) for sp, cn in tasks]
        for fut in tqdm(as_completed(futures), total=len(futures), desc="HF smoking_img_final"):
            res = fut.result()
            counts[res] = counts.get(res, 0) + 1

    smk_n = len(glob.glob(os.path.join(OUT_DIR, "smoking", "*")))
    neg_n = len(glob.glob(os.path.join(OUT_DIR, "notsmoking", "*")))
    print("\n" + "=" * 65)
    print("HF SMOKING_IMG_FINAL İNDİRME SONUCU")
    print("=" * 65)
    print("İstatistikler:", counts)
    print(f"Yeni benzersiz Smoking görseli      : {smk_n}")
    print(f"Yeni benzersiz Hard Negative görseli: {neg_n}")


if __name__ == "__main__":
    main()
