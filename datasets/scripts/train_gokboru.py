import argparse
import os
import torch
from ultralytics import YOLO


def main():
    parser = argparse.ArgumentParser(description="GÖKBÖRÜ Çift Sınıflı (person + cigarette) YOLO11 Eğitimi")
    parser.add_argument("--model", type=str, default="datasets/weights/yolo11s.pt", help="Başlangıç model ağırlığı")
    parser.add_argument("--data", type=str, default="datasets/processed/data.yaml", help="Birleşik data.yaml yolu")
    parser.add_argument("--epochs", type=int, default=30, help="Eğitim epoch sayısı")
    parser.add_argument("--batch", type=int, default=12, help="Batch boyutu (6GB VRAM için yolo11s=12, yolo11m=8)")
    parser.add_argument("--imgsz", type=int, default=640, help="Giriş çözünürlüğü")
    parser.add_argument("--workers", type=int, default=0, help="Windows düşük RAM güvenliği için varsayılan 0")
    parser.add_argument("--lr0", type=float, default=0.001, help="Başlangıç öğrenme oranı")
    parser.add_argument("--mosaic", type=float, default=1.0, help="Mosaic veri artırma olasılığı")
    parser.add_argument("--name", type=str, default="stage1_teacher", help="Çıktı klasör adı")
    args = parser.parse_args()

    if not torch.cuda.is_available():
        print("[UYARI] CUDA GPU algılanmadı! Eğitim CPU üzerinde çok yavaş ilerleyebilir.")
        device = "cpu"
    else:
        device = 0
        print(f"[GPU AKTİF] {torch.cuda.get_device_name(0)} ({torch.cuda.get_device_properties(0).total_memory / (1024**3):.1f} GB VRAM)")

    if not os.path.exists(args.data):
        raise FileNotFoundError(f"Veri seti config dosyası bulunamadı: {args.data}. Önce build_unified_dataset.py çalıştırın.")

    model = YOLO(args.model)
    results = model.train(
        data=args.data,
        epochs=args.epochs,
        patience=10,
        imgsz=args.imgsz,
        batch=args.batch,
        device=device,
        workers=args.workers,
        cache=False,
        optimizer="AdamW",
        lr0=args.lr0,
        lrf=0.01,
        cos_lr=True,
        warmup_epochs=3,
        # Küçük nesne (sigara) & CCTV ışık dayanıklılığı için veri artırma
        mosaic=args.mosaic,
        close_mosaic=8,
        mixup=0.1,
        hsv_h=0.015,
        hsv_s=0.6,
        hsv_v=0.4,
        degrees=10.0,
        translate=0.1,
        scale=0.5,
        fliplr=0.5,
        amp=True,
        project=os.path.abspath("runs/detect"),
        name=args.name,
        exist_ok=True,
    )
    print("\n[TAMAMLANDI] Eğitim tamamlandı. En iyi ağırlıklar:", os.path.join(os.path.abspath("runs/detect"), args.name, "weights", "best.pt"))


if __name__ == "__main__":
    main()
