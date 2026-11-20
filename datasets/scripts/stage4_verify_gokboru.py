import argparse
import glob
import os
import torch
from tqdm import tqdm
from ultralytics import YOLO


def check_gokboru_relative_y(person_boxes_xyxy, cig_boxes_xyxy, y_rel_min=-0.05, y_rel_max=0.85):
    """
    GÖKBÖRÜ Göreceli Y (Relative-Y) İzmarit Filtresi (Bottom %15 Ayak Seviyesi Kesme Çizgisi):
    H_person = y_p_max - y_p_min
    Y_rel = (y_cig_center - y_p_min) / H_person
    Sadece insan kutusu [x_min, x_max] içinde ve ayak/zemin bölgesi (alt %15, Y_rel > 0.85)
    üzerinde yer alan sigaraları aktif ihlal olarak kabul eder; yerdeki izmaritleri eler.
    """
    valid_cigs = []
    for cx1, cy1, cx2, cy2 in cig_boxes_xyxy:
        cig_cx = (cx1 + cx2) / 2.0
        cig_cy = (cy1 + cy2) / 2.0
        for px1, py1, px2, py2 in person_boxes_xyxy:
            pw = px2 - px1
            ph = py2 - py1
            if pw <= 1 or ph <= 1:
                continue
            if (px1 - pw * 0.08) <= cig_cx <= (px2 + pw * 0.08):
                y_rel = (cig_cy - py1) / ph
                if y_rel_min <= y_rel <= y_rel_max:
                    valid_cigs.append((cx1, cy1, cx2, cy2, y_rel))
                    break
    return valid_cigs


def main():
    parser = argparse.ArgumentParser(description="Stage 4: GÖKBÖRÜ Test Doğrulama ve ONNX Export")
    parser.add_argument("--weights", type=str, default="runs/detect/stage3_final/weights/best.pt", help="Model ağırlığı")
    parser.add_argument("--data", type=str, default="datasets/processed_stage2/data.yaml", help="Test data.yaml yolu")
    parser.add_argument("--imgsz", type=int, default=640, help="Değerlendirme çözünürlüğü")
    parser.add_argument("--conf", type=float, default=0.35, help="Sigara güven eşiği")
    parser.add_argument("--export-onnx", action="store_true", help="ONNX export al")
    args = parser.parse_args()

    if not os.path.exists(args.weights):
        raise FileNotFoundError(f"Model ağırlığı bulunamadı: {args.weights}")

    device = 0 if torch.cuda.is_available() else "cpu"
    model = YOLO(args.weights)

    print("\n[1/3] Standart YOLO Test Seti mAP Doğrulaması çalıştırılıyor...")
    metrics = model.val(data=args.data, split="test", imgsz=args.imgsz, device=device, workers=0)
    print(f"      mAP@0.5: {metrics.box.map50:.4f} | mAP@0.5:0.95: {metrics.box.map:.4f}")

    # Image-level Alarm Comparison: Raw YOLO vs GÖKBÖRÜ Relative-Y Filter
    print("\n[2/3] Görünmeyen Test Seti Üzerinde Ham YOLO vs GÖKBÖRÜ Göreceli-Y Filtresi Kıyaslanıyor...")
    test_img_dir = os.path.join(os.path.dirname(args.data), "images", "test")
    test_lbl_dir = os.path.join(os.path.dirname(args.data), "labels", "test")
    test_imgs = sorted(glob.glob(os.path.join(test_img_dir, "*")))

    raw_stats = {"tp": 0, "fp": 0, "tn": 0, "fn": 0}
    gokboru_stats = {"tp": 0, "fp": 0, "tn": 0, "fn": 0}

    for i in tqdm(range(0, len(test_imgs), 16), desc="Test Alarm Evaluation"):
        batch = test_imgs[i : i + 16]
        results = model.predict(batch, conf=0.25, imgsz=args.imgsz, device=device, verbose=False)
        for p, r in zip(batch, results):
            stem = os.path.splitext(os.path.basename(p))[0]
            lbl_p = os.path.join(test_lbl_dir, f"{stem}.txt")
            is_pos = False
            if os.path.exists(lbl_p):
                is_pos = any(l.startswith("1 ") for l in open(lbl_p) if l.strip())

            person_boxes = []
            cig_boxes = []
            if r.boxes is not None and len(r.boxes) > 0:
                for cls_id, conf_v, xyxy in zip(
                    r.boxes.cls.cpu().tolist(),
                    r.boxes.conf.cpu().tolist(),
                    r.boxes.xyxy.cpu().tolist(),
                ):
                    if int(cls_id) == 0 and conf_v >= 0.25:
                        person_boxes.append(xyxy)
                    elif int(cls_id) == 1 and conf_v >= args.conf:
                        cig_boxes.append(xyxy)

            raw_alarm = len(cig_boxes) > 0
            valid_cigs = check_gokboru_relative_y(person_boxes, cig_boxes)
            gok_alarm = len(valid_cigs) > 0

            for st, alarm in [(raw_stats, raw_alarm), (gokboru_stats, gok_alarm)]:
                if is_pos and alarm:
                    st["tp"] += 1
                elif not is_pos and alarm:
                    st["fp"] += 1
                elif not is_pos and not alarm:
                    st["tn"] += 1
                else:
                    st["fn"] += 1

    def report(name, s):
        neg_tot = max(1, s["fp"] + s["tn"])
        pos_tot = max(1, s["tp"] + s["fn"])
        fp_rate = (s["fp"] / neg_tot) * 100.0
        recall = (s["tp"] / pos_tot) * 100.0
        prec = (s["tp"] / max(1, s["tp"] + s["fp"])) * 100.0
        print(f"  {name:24s} -> Precision: {prec:5.1f}% | Recall: {recall:5.1f}% | Yanlış Alarm (FP Rate): {fp_rate:5.2f}% (FP={s['fp']}/{neg_tot})")

    print("\n" + "=" * 75)
    print("GÖKBÖRÜ TEST SONUÇLARI (532 GÖRÜNMEYEN TEST GÖRSELİ)")
    print("=" * 75)
    report("Ham YOLO (Filtresiz)", raw_stats)
    report("GÖKBÖRÜ (Göreceli-Y)", gokboru_stats)

    if args.export_onnx:
        print("\n[3/3] ONNX Dağıtım Modeli dışa aktarılıyor...")
        onnx_path = model.export(format="onnx", imgsz=args.imgsz, simplify=True)
        print(f"      ONNX kaydedildi: {onnx_path}")


if __name__ == "__main__":
    main()
