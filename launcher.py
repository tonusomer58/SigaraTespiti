#!/usr/bin/env python3
"""
GOKBORU AI - Otomatik Paket Kurucu ve Uygulama Baslaticisi.

Gorevleri:
1. Proje icinde izole Python sanal ortami (.venv) olusturur / dogrular.
2. Uygulamayi calistirmak icin gereken tum paketleri kontrol eder,
   eksik olanlari (NVIDIA GPU varsa CUDA destekli PyTorch dahil) otomatik yukler.
3. Model agirlik dosyasinin (.pt/.onnx) varligini kontrol eder.
4. Port cakismasini yonetir, uygulamayi baslatir ve sunucu hazir oldugunda
   tarayiciyi otomatik acar.
"""

import argparse
import os
import re
import shutil
import socket
import subprocess
import sys
import threading
import time
import webbrowser
from typing import Dict, List, Optional, Tuple

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VENV_DIR = os.path.join(BASE_DIR, ".venv")
REQUIREMENTS_FILE = os.path.join(BASE_DIR, "requirements.txt")

# (import_adi, pip_paketi)
REQUIRED_MODULES: List[Tuple[str, str]] = [
    ("torch", "torch"),
    ("torchvision", "torchvision"),
    ("ultralytics", "ultralytics>=8.3.0"),
    ("cv2", "opencv-python>=4.9.0"),
    ("numpy", "numpy>=1.26.0"),
    ("fastapi", "fastapi>=0.111.0"),
    ("uvicorn", "uvicorn[standard]>=0.30.0"),
    ("websockets", "websockets>=12.0"),
    ("pydantic", "pydantic>=2.7.0"),
    ("pydantic_settings", "pydantic-settings>=2.2.0"),
    ("email_validator", "email-validator>=2.1.0"),
    ("sqlalchemy", "SQLAlchemy>=2.0.28"),
    ("httpx", "httpx>=0.27.0"),
    ("dotenv", "python-dotenv>=1.0.1"),
    ("multipart", "python-multipart>=0.0.9"),
    ("imageio_ffmpeg", "imageio-ffmpeg>=0.5.1"),
    ("lap", "lap>=0.5.12"),
    ("tqdm", "tqdm>=4.66.0"),
]

DEFAULT_WEIGHT_CANDIDATES: List[str] = [
    os.path.join("runs", "detect", "stage5_video_ir", "weights", "best.pt"),
    os.path.join("runs", "detect", "stage3_final", "weights", "best.pt"),
    os.path.join("runs", "detect", "stage1_teacher", "weights", "best.pt"),
]

TORCH_CUDA_INDEXES: List[Tuple[str, str]] = [
    ("CUDA 12.6", "https://download.pytorch.org/whl/cu126"),
    ("CUDA 12.4", "https://download.pytorch.org/whl/cu124"),
]


def configure_console() -> None:
    """Windows konsolunda Turkce karakterlerin sorunsuz gorunmesini saglar."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


def clean_proxy_environment() -> None:
    """Windows ve kurumsal proxy (407 Proxy Authentication Required) engellerini temizler."""
    os.environ["NO_PROXY"] = "*"
    os.environ["no_proxy"] = "*"
    for var in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"):
        os.environ.pop(var, None)


def print_banner() -> None:
    print("=" * 72)
    print("  GOKBORU AI - OTOMATIK KURULUM VE UYGULAMA BASLATICISI")
    print("=" * 72)


def log_info(msg: str) -> None:
    print(f"[BILGI] {msg}", flush=True)


def log_ok(msg: str) -> None:
    print(f"[TAMAM] {msg}", flush=True)


def log_warn(msg: str) -> None:
    print(f"[UYARI] {msg}", flush=True)


def log_err(msg: str) -> None:
    print(f"[HATA]  {msg}", flush=True)


def get_venv_python(venv_dir: str = VENV_DIR) -> str:
    if os.name == "nt":
        return os.path.join(venv_dir, "Scripts", "python.exe")
    return os.path.join(venv_dir, "bin", "python")


def ensure_venv(use_system_python: bool = False) -> str:
    """Hedef Python calistirilabilir dosyasini dondurur; gerekirse .venv olusturur."""
    if use_system_python:
        log_info(f"Sistem Python ortami kullaniliyor: {sys.executable}")
        return sys.executable

    venv_py = get_venv_python(VENV_DIR)
    if os.path.exists(venv_py):
        # Sanal ortamin gercekten calisip calismadigini dogrula
        probe = subprocess.run(
            [venv_py, "-c", "import sys; print(sys.version.split()[0])"],
            capture_output=True,
            text=True,
        )
        if probe.returncode == 0:
            log_ok(f"Sanal ortam hazir (.venv - Python {probe.stdout.strip()})")
            return venv_py
        log_warn("Mevcut .venv bozuk gorunuyor, yeniden olusturuluyor...")
        shutil.rmtree(VENV_DIR, ignore_errors=True)

    venv_args = [sys.executable, "-m", "venv"]
    # Sistem Python'da GPU destekli PyTorch kuruluysa gereksiz ~2.6 GB indirmeyi onlemek icin paylas
    has_sys_cuda_torch = subprocess.run(
        [sys.executable, "-c", "import torch, ultralytics; assert torch.cuda.is_available()"],
        capture_output=True,
    ).returncode == 0
    if has_sys_cuda_torch:
        log_info("Sistemde CUDA destekli PyTorch algilandi; .venv sistem paketleriyle olusturuluyor...")
        venv_args.append("--system-site-packages")
    venv_args.append(VENV_DIR)

    log_info("Izole Python sanal ortami (.venv) olusturuluyor...")
    res = subprocess.run(venv_args)
    if res.returncode != 0 or not os.path.exists(venv_py):
        log_warn("Sanal ortam (.venv) olusturulamadi; sistem Python ortamina geciliyor.")
        return sys.executable

    # pip'in .venv icinde mevcut oldugundan emin ol
    pip_check = subprocess.run([venv_py, "-m", "pip", "--version"], capture_output=True)
    if pip_check.returncode != 0:
        log_info("Sanal ortamda pip yukleniyor (ensurepip)...")
        subprocess.run([venv_py, "-m", "ensurepip", "--upgrade"], check=False)

    log_ok("Sanal ortam (.venv) basariyla olusturuldu.")
    return venv_py


def detect_nvidia_gpu() -> Optional[str]:
    """NVIDIA GPU mevcutsa model adini dondurur."""
    if not shutil.which("nvidia-smi"):
        return None
    try:
        res = subprocess.run(
            ["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"],
            capture_output=True,
            text=True,
            timeout=5,
        )
        if res.returncode == 0:
            gpu_name = res.stdout.strip().splitlines()[0].strip()
            if gpu_name:
                return gpu_name
    except Exception:
        pass
    return None


def find_missing_modules(python_exe: str) -> List[Tuple[str, str]]:
    """Tek bir hizli alt surecte eksik Python modullerini tespit eder."""
    mod_names = [m[0] for m in REQUIRED_MODULES]
    check_code = (
        "import importlib.util, json, sys; "
        "mods = json.loads(sys.argv[1]); "
        "missing = [m for m in mods if importlib.util.find_spec(m) is None]; "
        "print(json.dumps(missing))"
    )
    import json

    res = subprocess.run(
        [python_exe, "-c", check_code, json.dumps(mod_names)],
        capture_output=True,
        text=True,
    )
    if res.returncode != 0:
        return list(REQUIRED_MODULES)

    try:
        missing_names = set(json.loads(res.stdout.strip()))
    except Exception:
        return list(REQUIRED_MODULES)

    return [(mod, pkg) for mod, pkg in REQUIRED_MODULES if mod in missing_names]


def run_pip(python_exe: str, pip_args: List[str]) -> bool:
    clean_proxy_environment()
    base_flags = ["--retries", "5", "--timeout", "30"] if pip_args and pip_args[0] == "install" else []
    cmd = [python_exe, "-m", "pip", *pip_args[:1], *base_flags, *pip_args[1:]]
    res = subprocess.run(cmd, env=os.environ.copy())
    return res.returncode == 0


def install_torch(python_exe: str, force_cpu: bool = False) -> bool:
    """NVIDIA GPU varsa CUDA destekli PyTorch, yoksa standart CPU PyTorch kurar."""
    gpu_name = None if force_cpu else detect_nvidia_gpu()
    if gpu_name:
        log_info(f"NVIDIA GPU algilandi: {gpu_name}")
        for label, index_url in TORCH_CUDA_INDEXES:
            log_info(f"PyTorch ({label}) kuruluyor...")
            if run_pip(
                python_exe,
                ["install", "torch", "torchvision", "--index-url", index_url],
            ):
                log_ok(f"PyTorch ({label}) basariyla kuruldu.")
                return True
            log_warn(f"PyTorch ({label}) kurulamadi, sonraki secenek deneniyor...")

        log_warn("CUDA paketleri kurulamadi, standart PyPI PyTorch kuruluyor...")
    else:
        log_info("PyTorch (CPU) kuruluyor...")

    return run_pip(python_exe, ["install", "torch", "torchvision"])


def ensure_dependencies(
    python_exe: str,
    force_reinstall: bool = False,
    force_cpu: bool = False,
) -> bool:
    """Eksik bagimliliklari kontrol eder ve otomatik kurar."""
    missing = list(REQUIRED_MODULES) if force_reinstall else find_missing_modules(python_exe)
    if not missing:
        log_ok("Tum gerekli paketler zaten kurulu.")
        return True

    missing_labels = ", ".join(mod for mod, _ in missing)
    log_info(f"Eksik paketler tespit edildi: {missing_labels}")
    log_info("Otomatik kurulum baslatiliyor (ilk kurulum internet hizina gore birkac dakika surebilir)...")

    # pip guncelleme (hata verse bile devam et)
    subprocess.run(
        [python_exe, "-m", "pip", "install", "--upgrade", "pip"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        env=os.environ.copy(),
    )

    missing_mod_set = {mod for mod, _ in missing}

    # 1) PyTorch + Torchvision
    if force_reinstall or "torch" in missing_mod_set or "torchvision" in missing_mod_set:
        if not install_torch(python_exe, force_cpu=force_cpu):
            log_err("PyTorch kurulumu basarisiz oldu. Internet baglantinizi kontrol edin.")
            return False

    # 2) Diger paketler (panel ve detector icin gereken cekirdek paketler)
    other_missing = [pkg for mod, pkg in missing if mod not in ("torch", "torchvision")]
    if other_missing:
        log_info(f"Eksik paketler kuruluyor: {', '.join(other_missing)}")
        pip_cmd = ["install", "--upgrade", *other_missing] if force_reinstall else ["install", *other_missing]
        if not run_pip(python_exe, pip_cmd):
            log_err("Paket kurulumu sirasinda hata olustu.")
            return False

    # 3) Kurulum sonrasi dogrulama
    still_missing = find_missing_modules(python_exe)
    if still_missing:
        log_err(
            "Su paketler kurulum sonrasinda hala bulunamiyor: "
            + ", ".join(m for m, _ in still_missing)
        )
        return False

    # Cihaz bilgisi ozeti
    info_res = subprocess.run(
        [
            python_exe,
            "-c",
            "import torch; print('CUDA aktif (' + torch.cuda.get_device_name(0) + ')' if torch.cuda.is_available() else 'CPU modu')",
        ],
        capture_output=True,
        text=True,
    )
    device_msg = info_res.stdout.strip() if info_res.returncode == 0 else "Bilinmiyor"
    log_ok(f"Tum paketler dogrulandi. Calisma cihazi: {device_msg}")
    return True


def resolve_weights_path(extra_args: List[str]) -> Optional[str]:
    """Komut satiri veya varsayilan adaylardan model agirlik yolunu bulur."""
    for idx, arg in enumerate(extra_args):
        if arg == "--weights" and idx + 1 < len(extra_args):
            custom = extra_args[idx + 1]
            full = custom if os.path.isabs(custom) else os.path.join(BASE_DIR, custom)
            return full if os.path.exists(full) else None
        if arg.startswith("--weights="):
            custom = arg.split("=", 1)[1]
            full = custom if os.path.isabs(custom) else os.path.join(BASE_DIR, custom)
            return full if os.path.exists(full) else None

    for rel in DEFAULT_WEIGHT_CANDIDATES:
        full = os.path.join(BASE_DIR, rel)
        if os.path.exists(full):
            return full
    return None


def extract_port(extra_args: List[str], default_port: int = 8000) -> int:
    for idx, arg in enumerate(extra_args):
        if arg == "--port" and idx + 1 < len(extra_args):
            try:
                return int(extra_args[idx + 1])
            except ValueError:
                return default_port
        if arg.startswith("--port="):
            try:
                return int(arg.split("=", 1)[1])
            except ValueError:
                return default_port
    return default_port


def is_port_in_use(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.4)
        return s.connect_ex(("127.0.0.1", port)) == 0


def kill_processes_on_port(port: int) -> int:
    """Windows'ta belirtilen portu dinleyen surecleri sonlandirir."""
    if os.name != "nt":
        return 0
    res = subprocess.run(["netstat", "-ano"], capture_output=True, text=True)
    if res.returncode != 0:
        return 0

    pids = set()
    pattern = re.compile(rf":{port}\s+.*LISTENING\s+(\d+)\s*$", re.IGNORECASE)
    for line in res.stdout.splitlines():
        m = pattern.search(line)
        if m:
            pid = int(m.group(1))
            if pid != os.getpid() and pid > 0:
                pids.add(pid)

    killed = 0
    for pid in pids:
        log_info(f"Eski sunucu sureci kapatiliyor (PID {pid})...")
        r = subprocess.run(
            ["taskkill", "/F", "/PID", str(pid)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        if r.returncode == 0:
            killed += 1
    if killed:
        time.sleep(1.0)
    return killed


def open_browser_when_ready(port: int, stop_event: threading.Event, timeout_sec: float = 90.0) -> None:
    """Sunucu portu dinlemeye basladigi anda tarayiciyi acar."""
    url = f"http://localhost:{port}"
    deadline = time.time() + timeout_sec
    while not stop_event.is_set() and time.time() < deadline:
        if is_port_in_use(port):
            log_ok(f"Panel hazir! Tarayici aciliyor: {url}")
            webbrowser.open(url)
            return
        time.sleep(0.5)


def main() -> int:
    configure_console()
    clean_proxy_environment()

    parser = argparse.ArgumentParser(
        description="GOKBORU AI Otomatik Paket Kurucu ve Uygulama Baslaticisi"
    )
    parser.add_argument(
        "--mode",
        choices=("panel", "backend", "detector"),
        default="panel",
        help="Calistirilacak uygulama modu: panel, backend (Moduler DB+API) veya detector (CLI)",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Web panel portu (varsayilan: 8000)",
    )
    parser.add_argument(
        "--check-only",
        action="store_true",
        help="Yalnizca ortami ve eksik paketleri kur/dogrula, uygulamayi baslatma",
    )
    parser.add_argument(
        "--reinstall",
        action="store_true",
        help="Tum bagimliliklari yeniden kur/guncelle",
    )
    parser.add_argument(
        "--system-python",
        action="store_true",
        help=".venv yerine sistem Python ortamini kullan",
    )
    parser.add_argument(
        "--cpu",
        action="store_true",
        help="NVIDIA GPU olsa bile PyTorch CPU surumunu kur",
    )
    parser.add_argument(
        "--no-browser",
        action="store_true",
        help="Panel baslatildiginda tarayiciyi otomatik acma",
    )

    args, extra_args = parser.parse_known_args()
    port = extract_port(extra_args, default_port=args.port)

    print_banner()

    # 1. Sanal ortam hazirligi
    python_exe = ensure_venv(use_system_python=args.system_python)

    # 2. Bagimlilik kontrolu ve otomatik kurulum
    if not ensure_dependencies(
        python_exe,
        force_reinstall=args.reinstall,
        force_cpu=args.cpu,
    ):
        return 1

    if args.check_only:
        log_ok("Ortam ve paket kontrolu tamamlandi (--check-only).")
        return 0

    # 3. Model agirlik dosyasi kontrolu
    weights_found = resolve_weights_path(extra_args)
    if not weights_found:
        print()
        log_warn("Egitilmis model agirlik dosyasi (best.pt) bulunamadi!")
        print("  Beklenen konumlar:")
        for rel in DEFAULT_WEIGHT_CANDIDATES:
            print(f"    - {os.path.join(BASE_DIR, rel)}")
        print("  Not: Egitilmis model agirliginizi yukaridaki yollardan birine yerlestirin")
        print("       veya '--weights <dosya_yolu>' parametresiyle baslatin.")
        print()
        return 2

    log_ok(f"Model agirligi bulundu: {os.path.relpath(weights_found, BASE_DIR)}")

    # 4. Web sunucu modu ise port kontrolu
    if args.mode in ("panel", "backend") and is_port_in_use(port):
        log_warn(f"Port {port} zaten kullaniliyor (GOKBORU Paneli acik olabilir).")
        choice = input(
            "  [Y] Eski sunucuyu kapatip yeniden baslat (varsayilan) | [A] Yalnizca tarayiciyi ac | [I] Iptal: "
        ).strip().lower()
        if choice == "a":
            webbrowser.open(f"http://localhost:{port}")
            return 0
        if choice == "i":
            return 0
        kill_processes_on_port(port)

    # 5. Uygulamayi baslat
    env: Dict[str, str] = os.environ.copy()
    env["PYTHONUNBUFFERED"] = "1"
    env.setdefault(
        "OPENCV_FFMPEG_CAPTURE_OPTIONS",
        "rtsp_transport;tcp|fflags;nobuffer|flags;low_delay|timeout;4000000",
    )

    if args.mode in ("panel", "backend"):
        target_name = "gokboru_panel.py" if args.mode == "panel" else "run_backend.py"
        target_script = os.path.join(BASE_DIR, target_name)
        cmd = [python_exe, "-u", target_script]
        has_port_arg = any(a == "--port" or a.startswith("--port=") for a in extra_args)
        if not has_port_arg:
            cmd.extend(["--port", str(port)])
        cmd.extend(extra_args)
    else:
        target_script = os.path.join(BASE_DIR, "gokboru_detector.py")
        cmd = [python_exe, "-u", target_script, *extra_args]

    print("-" * 72)
    log_info(f"Uygulama baslatiliyor: {os.path.basename(target_script)}")
    if args.mode in ("panel", "backend"):
        log_info(f"Web Panel Adresi : http://localhost:{port}")
    log_info("Durdurmak icin bu pencereyi kapatin veya Ctrl+C tuslarina basin.")
    print("-" * 72)

    stop_event = threading.Event()
    if args.mode in ("panel", "backend") and not args.no_browser:
        t = threading.Thread(
            target=open_browser_when_ready,
            args=(port, stop_event),
            daemon=True,
        )
        t.start()

    try:
        proc = subprocess.run(cmd, env=env, cwd=BASE_DIR)
        return proc.returncode
    except KeyboardInterrupt:
        print("\n[BILGI] Uygulama kullanici tarafindan durduruldu.")
        return 0
    finally:
        stop_event.set()


if __name__ == "__main__":
    sys.exit(main())
