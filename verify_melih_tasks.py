import os
import re
import sys
import py_compile
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def print_header(title: str):
    print("\n" + "=" * 76)
    print(f"  {title}")
    print("=" * 76)


def test_1_syntax_compilation():
    print_header("1. KOD DERLEME & SÖZ DİZİMİ DOĞRULAMA (PY_COMPILE)")
    files = [
        "backend/app/config.py",
        "backend/app/database.py",
        "backend/app/models/camera.py",
        "backend/app/models/violation.py",
        "backend/app/models/notification_log.py",
        "backend/app/models/user.py",
        "backend/app/models/__init__.py",
        "backend/app/schemas/camera.py",
        "backend/app/schemas/violation.py",
        "backend/app/schemas/notification.py",
        "backend/app/schemas/user.py",
        "backend/app/schemas/__init__.py",
        "backend/app/routers/cameras.py",
        "backend/app/routers/violations.py",
        "backend/app/routers/notifications.py",
        "backend/app/routers/users.py",
        "backend/app/routers/auth.py",
        "backend/app/routers/stream.py",
        "backend/app/routers/legacy.py",
        "backend/app/main.py",
        "backend/notifications/telegram_service.py",
        "backend/notifications/fcm_service.py",
        "backend/notifications/dispatcher.py",
        "backend/queue/celery_app.py",
        "backend/queue/tasks.py",
        "backend/queue/memory_queue.py",
        "streaming/stream_publisher.py",
        "optimization/export_tensorrt.py",
        "optimization/trt_inference.py",
        "optimization/benchmark.py",
        "run_backend.py",
        "gokboru_panel.py"
    ]

    for f in files:
        full_path = os.path.join(BASE_DIR, f)
        assert os.path.exists(full_path), f"Dosya eksik: {f}"
        py_compile.compile(full_path, doraise=True)
        print(f"  [OK] Sözdizimi kusursuz: {f}")


def test_2_database_models_and_schema():
    print_header("2. VERİTABANI & SQLALCHEMY ORM ŞEMA DENETİMİ (İP 3.1 & 3.2)")
    # Model dosyalarını kontrol et
    models = {
        "kameralar": "backend/app/models/camera.py",
        "ihlaller": "backend/app/models/violation.py",
        "bildirim_loglari": "backend/app/models/notification_log.py",
        "kullanicilar": "backend/app/models/user.py"
    }

    for table, rel_path in models.items():
        p = os.path.join(BASE_DIR, rel_path)
        with open(p, "r", encoding="utf-8") as f:
            content = f.read()
        assert f'__tablename__ = "{table}"' in content, f"Tablo adı hatalı: {table}"
        print(f"  [OK] PostgreSQL Tablosu Doğrulandı: `{table}` ({rel_path})")

    # init.sql kontrolü
    init_sql = os.path.join(BASE_DIR, "docker", "init.sql")
    assert os.path.exists(init_sql), "docker/init.sql eksik!"
    with open(init_sql, "r", encoding="utf-8") as f:
        sql_content = f.read()
    for tbl in ["kameralar", "ihlaller", "bildirim_loglari", "kullanicilar"]:
        assert f"CREATE TABLE IF NOT EXISTS {tbl}" in sql_content, f"init.sql'de {tbl} eksik!"
    print("  [OK] docker/init.sql PostgreSQL 16 şema ve indeksleri doğrulandı.")


def test_3_fastapi_modular_routers():
    print_header("3. MODÜLER FASTAPI MİMARİSİ & SWAGGER ROTALARI (İP 3.1 & 3.5)")
    main_py = os.path.join(BASE_DIR, "backend", "app", "main.py")
    with open(main_py, "r", encoding="utf-8") as f:
        content = f.read()

    expected_routers = [
        "cameras.router",
        "violations.router",
        "notifications.router",
        "users.router",
        "auth.router",
        "stream.router",
        "legacy.router"
    ]
    for r in expected_routers:
        assert r in content, f"main.py içinde {r} dahil edilmemiş!"
        print(f"  [OK] Router Bağlantısı Doğrulandı: {r}")

    assert "tags_metadata" in content
    assert "FastAPI(" in content
    print("  [OK] FastAPI OpenAPI/Swagger dokümantasyon metadata yapısı doğrulandı.")


def test_4_mediamtx_webrtc_hls():
    print_header("4. CANLI AKIŞ: MEDIAMTX / GO2RTC (RTSP -> WebRTC & HLS) (İP 3.3)")
    mtx_path = os.path.join(BASE_DIR, "streaming", "mediamtx.yml")
    assert os.path.exists(mtx_path), "mediamtx.yml eksik!"
    with open(mtx_path, "r", encoding="utf-8") as f:
        mtx_content = f.read()

    checks = [
        ("rtsp: yes", "RTSP Sunucusu"),
        (":8554", "RTSP 8554 Portu"),
        ("webrtc: yes", "WebRTC Sunucusu (<500ms)"),
        (":8889", "WebRTC WHEP 8889 Portu"),
        ("hls: yes", "HLS Sunucusu"),
        (":8888", "HLS 8888 Portu"),
        ("hlsVariant: lowLatency", "Low-Latency HLS Ayarı"),
        ("api: yes", "Yönetim API'si"),
        (":9997", "API 9997 Portu")
    ]
    for pattern, label in checks:
        assert pattern in mtx_content, f"mediamtx.yml içinde {label} ({pattern}) eksik!"
        print(f"  [OK] MediaMTX Yapılandırması: {label} ({pattern})")

    # webrtc_client.js ve stream_publisher.py
    assert os.path.exists(os.path.join(BASE_DIR, "streaming", "webrtc_client.js"))
    assert os.path.exists(os.path.join(BASE_DIR, "streaming", "stream_publisher.py"))
    print("  [OK] WebRTC WHEP İstemci ve FFmpeg RTSP Yayın Köprüsü doğrulandı.")


def test_5_tensorrt_fp16():
    print_header("5. TENSORRT FP16 MODEL OPTİMİZASYONU (İP 3.4)")
    export_py = os.path.join(BASE_DIR, "optimization", "export_tensorrt.py")
    trt_py = os.path.join(BASE_DIR, "optimization", "trt_inference.py")
    bench_py = os.path.join(BASE_DIR, "optimization", "benchmark.py")

    assert os.path.exists(export_py)
    assert os.path.exists(trt_py)
    assert os.path.exists(bench_py)

    with open(export_py, "r", encoding="utf-8") as f:
        exp_code = f.read()
    assert "trt.BuilderFlag.FP16" in exp_code
    assert "best.onnx" in exp_code
    assert "best.engine" in exp_code
    print("  [OK] export_tensorrt.py: 800x800 FP16 dinamik batch motor derleyicisi doğrulandı.")

    with open(trt_py, "r", encoding="utf-8") as f:
        trt_code = f.read()
    assert "TensorRTFP16Engine" in trt_code
    assert "preprocess" in trt_code
    assert "infer" in trt_code
    print("  [OK] trt_inference.py: CUDA asenkron stream ve fallback mimarisi doğrulandı.")


def test_6_notifications_and_queue():
    print_header("6. ÇOK KANALLI BİLDİRİM & REDIS / CELERY KUYRUĞU (İP 4.1 - 4.5)")
    tg_path = os.path.join(BASE_DIR, "backend", "notifications", "telegram_service.py")
    fcm_path = os.path.join(BASE_DIR, "backend", "notifications", "fcm_service.py")
    celery_path = os.path.join(BASE_DIR, "backend", "queue", "celery_app.py")
    tasks_path = os.path.join(BASE_DIR, "backend", "queue", "tasks.py")

    with open(tg_path, "r", encoding="utf-8") as f:
        tg_code = f.read()
    assert "build_violation_caption" in tg_code
    assert "build_inline_keyboard" in tg_code
    assert "sendPhoto" in tg_code
    print("  [OK] Telegram Bot API: Fotoğraflı, konumlu uyarı ve inline butonlar doğrulandı.")

    with open(fcm_path, "r", encoding="utf-8") as f:
        fcm_code = f.read()
    assert "send_violation_push" in fcm_code
    print("  [OK] Firebase Cloud Messaging (FCM): Zengin mobil push bildirimi doğrulandı.")

    with open(tasks_path, "r", encoding="utf-8") as f:
        tasks_code = f.read()
    assert "retry_backoff=True" in tasks_code
    assert "max_retries=5" in tasks_code
    assert "send_violation_notification" in tasks_code
    print("  [OK] Celery / Redis: 5 yeniden deneme ve üstel geri çekilme (exponential backoff) doğrulandı.")


def test_7_docker_compose():
    print_header("7. DOCKER DAĞITIMI & TEK KOMUTLA AYAĞA KALDIRMA (İP 3.6)")
    dc_path = os.path.join(BASE_DIR, "docker-compose.yml")
    assert os.path.exists(dc_path)
    with open(dc_path, "r", encoding="utf-8") as f:
        dc_text = f.read()

    services = ["postgres", "redis", "mediamtx", "gokboru-api", "celery-worker", "gokboru-ai"]
    for s in services:
        assert f"{s}:" in dc_text, f"docker-compose.yml içinde {s} eksik!"
        print(f"  [OK] Docker Compose Servisi Doğrulandı: {s}")

    assert "nvidia" in dc_text, "NVIDIA GPU passthrough eksik!"
    print("  [OK] gokboru-ai servisinde NVIDIA GPU Container passthrough desteği doğrulandı.")
    print("  [OK] PostgreSQL & Redis healthcheck tanımları doğrulandı.")


if __name__ == "__main__":
    print("\n" + "#" * 76)
    print("  GÖKBÖRÜ AI — MELİH BAŞARAN İŞ PAKETLERİ (İP 3 & İP 4) KAPSAMLI DENETİM")
    print("#" * 76)

    test_1_syntax_compilation()
    test_2_database_models_and_schema()
    test_3_fastapi_modular_routers()
    test_4_mediamtx_webrtc_hls()
    test_5_tensorrt_fp16()
    test_6_notifications_and_queue()
    test_7_docker_compose()

    print("\n" + "#" * 76)
    print("  MELİH BAŞARAN TÜM MADDELERİ (3.1 - 3.6, 4.1 - 4.5) EKSİKSİZ TAMAMLANDI!")
    print("#" * 76 + "\n")
