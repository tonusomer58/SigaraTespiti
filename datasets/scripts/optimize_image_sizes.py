import glob
import os
import cv2
from tqdm import tqdm


def downscale_oversized(target_dir="datasets/processed", max_dim=1280):
    imgs = []
    for split in ["train", "val", "test"]:
        imgs.extend(glob.glob(os.path.join(target_dir, "images", split, "*")))

    resized = 0
    saved_bytes = 0
    for p in tqdm(imgs, desc=f"Optimizing {target_dir} (max_dim={max_dim})"):
        old_size = os.path.getsize(p)
        img = cv2.imread(p)
        if img is None:
            continue
        h, w = img.shape[:2]
        if max(h, w) > max_dim:
            scale = max_dim / max(h, w)
            nw, nh = int(round(w * scale)), int(round(h * scale))
            img_r = cv2.resize(img, (nw, nh), interpolation=cv2.INTER_AREA)
            # Normalized YOLO coordinates [cx, cy, bw, bh] are invariant to uniform aspect-preserving scaling
            cv2.imwrite(p, img_r, [cv2.IMWRITE_JPEG_QUALITY, 95])
            new_size = os.path.getsize(p)
            saved_bytes += max(0, old_size - new_size)
            resized += 1

    print(f"Optimize completed: {resized}/{len(imgs)} images resized, saved {saved_bytes / (1024*1024):.1f} MB.")


if __name__ == "__main__":
    downscale_oversized("datasets/processed", max_dim=1280)
