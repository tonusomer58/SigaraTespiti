import argparse
import logging
import os
import shutil
import subprocess
import sys

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("gokboru.export_tensorrt")


def export_with_tensorrt_api(onnx_path: str, engine_path: str, imgsz: int = 800, min_batch: int = 1, opt_batch: int = 2, max_batch: int = 4) -> bool:
    """NVIDIA TensorRT Python SDK'sı ile doğrudan ONNX -> FP16 Engine dönüşümü."""
    try:
        import tensorrt as trt
    except ImportError:
        logger.warning("tensorrt Python modülü yüklü değil, alternatif yöntem deneniyor...")
        return False

    trt_logger = trt.Logger(trt.Logger.INFO)
    builder = trt.Builder(trt_logger)
    network_flags = 1 << int(trt.NetworkDefinitionCreationFlag.EXPLICIT_BATCH)
    network = builder.create_network(network_flags)
    parser = trt.OnnxParser(network, trt_logger)

    logger.info(f"ONNX modeli okunuyor: {onnx_path}")
    with open(onnx_path, "rb") as f:
        if not parser.parse(f.read()):
            for error in range(parser.num_errors):
                logger.error(f"ONNX Ayrıştırma Hatası: {parser.get_error(error)}")
            return False

    config = builder.create_builder_config()

    # FP16 Hassasiyeti Etkinleştir
    if builder.platform_has_fast_fp16:
        config.set_flag(trt.BuilderFlag.FP16)
        logger.info("TensorRT FP16 Donanım Hızlandırma Etkinleştirildi.")
    else:
        logger.warning("Bu GPU'da FP16 donanım desteği bulunamadı, FP32 kullanılacak.")

    # Bellek Havuzu Ayarı (2 GB)
    if hasattr(config, "set_memory_pool_limit"):
        config.set_memory_pool_limit(trt.MemoryPoolType.WORKSPACE, 2 << 30)

    # Çoklu Kamera Akışları İçin Dinamik Boyut Optimizasyon Profili
    profile = builder.create_optimization_profile()
    profile.set_shape(
        "images",
        (min_batch, 3, imgsz, imgsz),
        (opt_batch, 3, imgsz, imgsz),
        (max_batch, 3, imgsz, imgsz)
    )
    config.add_optimization_profile(profile)

    logger.info("TensorRT FP16 Motoru Derleniyor (Bu işlem birkaç dakika sürebilir)...")
    plan = builder.build_serialized_network(network, config)
    if plan is None:
        logger.error("TensorRT motoru derlenemedi!")
        return False

    os.makedirs(os.path.dirname(os.path.abspath(engine_path)), exist_ok=True)
    with open(engine_path, "wb") as f:
        f.write(plan)

    logger.info(f"TensorRT FP16 Motoru Başarıyla Kaydedildi: {engine_path}")
    return True


def export_with_trtexec(onnx_path: str, engine_path: str, imgsz: int = 800) -> bool:
    """NVIDIA trtexec CLI aracı ile dışa aktarma."""
    trtexec_bin = shutil.which("trtexec")
    if not trtexec_bin:
        # Standart Windows CUDA/TensorRT yolları kontrolü
        cuda_paths = [
            "C:\\Program Files\\NVIDIA GPU Computing Toolkit\\CUDA",
            "C:\\TensorRT\\bin"
        ]
        for cp in cuda_paths:
            candidate = os.path.join(cp, "trtexec.exe")
            if os.path.exists(candidate):
                trtexec_bin = candidate
                break

    if not trtexec_bin:
        logger.warning("trtexec komut satırı aracı bulunamadı.")
        return False

    cmd = [
        trtexec_bin,
        f"--onnx={onnx_path}",
        f"--saveEngine={engine_path}",
        "--fp16",
        f"--minShapes=images:1x3x{imgsz}x{imgsz}",
        f"--optShapes=images:2x3x{imgsz}x{imgsz}",
        f"--maxShapes=images:4x3x{imgsz}x{imgsz}",
        "--memPoolSize=workspace:2048M"
    ]
    logger.info(f"trtexec çalıştırılıyor: {' '.join(cmd)}")
    res = subprocess.run(cmd)
    return res.returncode == 0


def export_with_ultralytics(pt_path: str, imgsz: int = 800) -> bool:
    """Ultralytics YOLO .export(format='engine', half=True) arayüzü ile dışa aktarma."""
    try:
        from ultralytics import YOLO
        logger.info(f"Ultralytics ile TensorRT FP16 dışa aktarımı başlatılıyor: {pt_path}")
        model = YOLO(pt_path)
        model.export(format="engine", half=True, imgsz=imgsz, device=0)
        return True
    except Exception as e:
        logger.warning(f"Ultralytics TensorRT export başarısız: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(description="GÖKBÖRÜ YOLO11 best.onnx -> TensorRT FP16 Optimizatörü")
    parser.add_argument("--onnx", type=str, default="runs/detect/stage5_video_ir/weights/best.onnx", help="Girdi ONNX modeli")
    parser.add_argument("--pt", type=str, default="runs/detect/stage5_video_ir/weights/best.pt", help="Girdi PyTorch modeli")
    parser.add_argument("--output", type=str, default="runs/detect/stage5_video_ir/weights/best.engine", help="Çıktı TensorRT motoru")
    parser.add_argument("--imgsz", type=int, default=800, help="Girdi çözünürlüğü (800x800)")
    args = parser.parse_args()

    print("\n" + "=" * 70)
    print("GÖKBÖRÜ AI — TENSORRT FP16 MOTOR DÖNÜŞTÜRÜCÜ (İP 3.4)")
    print("=" * 70)
    print(f"  Girdi ONNX   : {args.onnx}")
    print(f"  Hedef Motor  : {args.output}")
    print(f"  Çözünürlük   : {args.imgsz}x{args.imgsz}")
    print(f"  Hassasiyet   : FP16 (Yarı Hassasiyet / Yüksek Hız)")
    print("=" * 70 + "\n")

    # 1. Yöntem: TensorRT Python API
    if os.path.exists(args.onnx):
        if export_with_tensorrt_api(args.onnx, args.output, imgsz=args.imgsz):
            print("\n[BAŞARILI] TensorRT FP16 motoru üretildi!")
            return

        # 2. Yöntem: trtexec CLI
        if export_with_trtexec(args.onnx, args.output, imgsz=args.imgsz):
            print("\n[BAŞARILI] trtexec ile TensorRT FP16 motoru üretildi!")
            return

    # 3. Yöntem: Ultralytics doğrudan PyTorch'tan Engine'e
    if os.path.exists(args.pt):
        if export_with_ultralytics(args.pt, imgsz=args.imgsz):
            print("\n[BAŞARILI] Ultralytics motoru üretildi!")
            return

    logger.info(
        "Bilgi: Bu ortamda NVIDIA TensorRT kütüphaneleri yüklü değilse, motor Docker derlemesinde "
        "(NVIDIA L4/T4/RTX GPU container) veya GPU sunucusunda bu betik ile derlenecektir."
    )


if __name__ == "__main__":
    main()
