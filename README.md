# GÖKBÖRÜ — Gerçek Zamanlı Tütün Kullanımı Tespiti ve Erken Uyarı Sistemi

**GÖKBÖRÜ**, kamusal alanlar, kapalı koridorlar ve araç içi/dış mekân kameraları için geliştirilmiş derin öğrenme tabanlı gerçek zamanlı sigara/tütün kullanım tespit ve erken uyarı motorudur.

Sistem yalnızca nesne tespiti yapmakla kalmaz; **çift sınıflı YOLO11 (`person` + `cigarette`)**, **ByteTrack çoklu kişi takibi**, **Göreceli-Y (Relative-Y) İzmarit Filtresi** ve **kademeli sönümlemeli 10 kare doğrulama + 60 saniye cooldown durum makinesi (FSM)** bileşenlerini birleştirerek yerdeki izmaritleri, telefon kenarlarını ve kızılötesi (IR) parlamalarını eler.

---

## Temel Mimari ve Algoritmalar

```mermaid
flowchart LR
    A[Video / RTSP / Kamera] --> B[YOLO11m @ 800px\nperson + cigarette]
    B --> C[ByteTrack\nÇoklu Kişi Takibi]
    C --> D[Göreceli-Y Filtresi\nY_rel ∈ -0.05 .. 0.85]
    D --> E[FSM Karar Motoru\n10 Kare + 60s Cooldown]
    E -->|İhlal Onayı| F[JPEG Kanıt + İşaretli Video + Alarm Logu]
```

### 1. Göreceli-Y (Relative-Y) İzmarit Filtresi
`datasets/scripts/stage4_verify_gokboru.py` ve `gokboru_detector.py` içinde çalışan geometrik eşleştirme mantığı, sigaranın merkez koordinatını $(C_x, C_y)$ tespit edilen kişi kutusu $[x_{\min}, y_{\min}, x_{\max}, y_{\max}]$ içinde doğrular:

$$Y_{\text{rel}} = \frac{C_y - y_{\min}}{y_{\max} - y_{\min}}$$

- **Yatay Kapsama:** Sigara merkezi $x_{\min} - 0.08w \le C_x \le x_{\max} + 0.08w$ aralığında olmalıdır.
- **Dikey Filtre (Alt %15 Zemin Kesme Çizgisi):** Yalnızca $-0.05 \le Y_{\text{rel}} \le 0.85$ bandındaki tespitler aktif kullanım sayılır; yerde/zeminde duran izmaritler ($Y_{\text{rel}} > 0.85$) ve insandan bağımsız nesneler anında elenir.

### 2. Zamansal FSM (`IDLE` → `TRACKING` → `TRIGGERED` → `COOLDOWN`)
Tek karelik parazitleri bastırmak ve hareket bulanıklığında zincirin kopmasını önlemek için her `track_id` için bağımsız durum makinesi çalışır:
- Aktif eşleşmede sayaç artar (`consecutive_frames += 1`).
- Eşleşme kaçırılan tekil karelerde sayaç sıfırlanmak yerine kademeli sönümlenir (`max(0, consecutive_frames - 1)`), sayacın `0`'a inmesiyle `IDLE` durumuna dönülür.
- Sayaç `10` kareye ulaştığında (`--consec`) alarm tetiklenir, kanıt JPEG karesi kaydedilir ve aynı kişi için `60` saniye `COOLDOWN` uygulanır.

---

## Aşamalı Eğitim ve Veri Hattı (Stage 1 → Stage 5)

Model tek seferde değil, kademeli doğruluk artırımıyla eğitilmiştir:

| Aşama | Betik | Açıklama |
| :--- | :--- | :--- |
| **Veri İndirme** | `datasets/scripts/download_datasets.py`, `download_coco_hard_negatives.py`, `download_hf_extra.py` | Roboflow, Mendeley ve COCO hard-negative (telefon, şişe, kupa vb.) verilerinin indirilmesi ve ayıklanması |
| **Stage 1 (Taban)** | `datasets/scripts/build_unified_dataset.py` | Çift sınıflı (`0: person`, `1: cigarette`) taban eğitim setinin oluşturulması |
| **Stage 2 (Genişletme)** | `datasets/scripts/stage2_expand_dataset.py` | Çift öğretmen mutabakatı (`IoU >= 0.35`), zor negatif madenciliği ve 2x2/3x3 CCTV sentetik sahneler (`7,535` görsel) |
| **Stage 3 (Ana Model)** | `datasets/scripts/train_gokboru.py` | `YOLO11m` (`imgsz=800`, `25` epoch) ana model eğitimi (`runs/detect/stage3_final`) |
| **Stage 4 (Doğrulama & ONNX)** | `datasets/scripts/stage4_verify_gokboru.py` | Görünmeyen `532` test görseli üzerinde Ham YOLO vs GÖKBÖRÜ kıyası ve ONNX dışa aktarımı |
| **Stage 5 (Video + IR İnce Ayar)** | `datasets/scripts/stage5_build_video_ir_dataset.py` | Sabit `val (729)` ve `test (532)` korunarak `+700` monokrom/IR simülasyonu, `+260` video zor negatif (telefon kenarı, kulak/saç, kahve) ve `+284` çift öğretmen mutabakatlı pozitif video karesi eklenerek toplam **`7,518` train** görseliyle `stage5_video_ir` (`10` epoch, `lr0=0.00025`) ince ayarı |

---

## Performans ve Doğrulama Sonuçları

### Sabit `532` Görünmeyen Test Görseli (`imgsz=800`, `conf=0.35`)
`251` pozitif ve `281` hard-negatif görsel (`1,592` nesne örneği) üzerindeki ölçüm:

| Metrik | Stage 3 (`stage3_final`) | Stage 5 (`stage5_video_ir`) |
| :--- | :---: | :---: |
| **Genel `mAP@0.5`** | `0.8638` | **`0.8741`** |
| **Genel `mAP@0.5:0.95`** | `0.5082` | **`0.5101`** |
| **`cigarette` Sınıfı (P / R / `mAP@0.5`)** | `0.883 / 0.844 / 0.881` | **`0.912 / 0.849 / 0.903`** |
| **Ham YOLO Alarm (P / R / FP Rate)** | `97.4% / 91.2% / 2.14% (6/281)` | **`98.3% / 92.0% / 1.42% (4/281)`** |
| **GÖKBÖRÜ Göreceli-Y (P / R / FP Rate)** | `97.8% / 89.6% / 1.78% (5/281)` | **`98.7% / 90.4% / 1.07% (3/281)`** |

### Ham Test Videoları Üzerinde Sonuçlar (`gokboru_detector.py` — Stage 5)
Eğitimden tamamen bağımsız `12` gerçek video üzerinde yapılan testlerde **`8/8` sigara/yürüyüş videosu doğru alarm üretti**, **`4/4` negatif video + sürücü IR negatif kesiti `0` yanlış alarm** verdi:

- **Karışık Sürücü İçi IR + Gündüz (`driver_test_video.mp4`, `--stride 2`):** `31.2 FPS`, IR el/yüz/küpe kesitlerinde `0` yanlış alarm, gerçek sigara sahnesinde `106.5s` (`conf=0.74`, `Y_rel=0.47`).
- **Yürüyüş Anı Sigara Testleri (`3/3` Doğru):**
  - Gece kaldırım yürüyüşü (`walk_night_sidewalk_32s.mp4`): `47.2 FPS` — `2.5s` (`conf=0.76`, `Y_rel=0.64`)
  - Gece karanlık yol yürüyüşü (`walk_road_night_25s.mp4`): `45.7 FPS` — `0.5s` (`conf=0.71`) ve `24.3s` (`conf=0.61`)
  - Gündüz kalabalık kaldırım (`walk_street_day_15s.mp4`): `42.0 FPS` — `0.6s` (`conf=0.72`, `Y_rel=0.53`)
- **Diğer Pozitif Sahneler (`4/4` Doğru):** Açık alan e-sigara (`16.9s`, `conf=0.46`), düşük ışık daktilo sahnesi (`0.4s`, `conf=0.69`), yakın çekim koyu sigara (`0.3s`, `conf=0.47`), yağmurlu cam gece (`11.8s`, `conf=0.61`).
- **Zor Negatif Videolar (`4/4` Temiz — `0` Alarm):** Karanlık koridor yürüyüşü, kalabalık yaya geçidi, ofis kahve bardağı + kalemlik, yüze yakın akıllı telefon görüşmesi.
- **ONNX Runtime Doğrulaması:** `runs/detect/stage5_video_ir/weights/best.onnx` (`76.8 MB`, `800x800`) dışa aktarıldı ve `onnxruntime-gpu 1.26.0` (`CUDAExecutionProvider`) üzerinde çıkarımı doğrulandı.

---

## Kurulum ve Çalıştırma

### 1. Tek Tıkla Otomatik Kurulum ve Başlatma (Önerilen)
Eksik tüm Python paketlerini (NVIDIA GPU algılanırsa CUDA destekli PyTorch dahil) `.venv` sanal ortamına otomatik kurup paneli başlatmak için:

- **Windows (Çift Tık):** `GOKBORU_Panel_Baslat.bat` dosyasını çalıştırın.
- **Komut Satırı:**
```powershell
# Otomatik kurulum + Web & Mobil Paneli başlatma
python launcher.py

# Yalnızca ortamı ve eksik paketleri kur/doğrula (sunucuyu başlatmadan)
python launcher.py --check-only

# CLI tespit motorunu otomatik kurulumla başlatma
python launcher.py --mode detector --source 0
```

#### Manuel Ortam Kurulumu
```powershell
pip install -r requirements.txt
```

> **Not:** Final eğitimli ağırlık dosyası (`runs/detect/stage5_video_ir/weights/best.pt`, `38.6 MB`) ve varsayılan hafif demo klipleri (`walk_night_sidewalk_32s.mp4`, `walk_street_day_15s.mp4`, `corridor_walking_neg_14s.mp4`) depoya **dahil edilmiştir**; `git clone` sonrası ek indirme yapmadan doğrudan `GOKBORU_Panel_Baslat.bat` veya `python launcher.py` ile çalıştırabilirsiniz. Büyük veri setleri (`datasets/raw/`, `datasets/processed*/`), `best.onnx` (`76.8 MB`) ve ağır test/çıktı videoları `.gitignore` kapsamındadır.

### 2. Web & Mobil Canlı İzleme Paneli (`gokboru_panel.py` — Sunum ve IP Kamera Modu)

Telefonunuzu canlı IP kameraya dönüştürmek veya çektiğiniz telefon kayıtlarını hem **Web** hem **Mobil** arayüzde canlı tespit/oynatma ile göstermek için:

```powershell
# Android IP Webcam Wi-Fi akışı ile canlı paneli başlatma
python gokboru_panel.py --source http://192.168.1.45:8080/video --port 8000

# Veya örnek videoyla başlatıp arayüz içinden telefon kamerasına/kaydına geçme
python gokboru_panel.py --port 8000
```

- **Masaüstü Web Paneli:** `http://localhost:8000`
- **Telefon / Mobil Paneli (Aynı Wi-Fi veya Hotspot üzerinde):** `http://<PC_IP>:8000/mobile` *(başlatma çıktısında otomatik gösterilir)*
- **Desteklenen Özellikler:** Düşük gecikmeli canlı MJPEG yayın (`/stream`), WebSocket canlı alarm + ByteTrack sayaç akışı (`/ws`), otomatik pre/post H.264 `.mp4` ihlal klibi kaydı, tek tuşla **Canlı Kayıt Başlat/Durdur (REC)**, tarayıcıdan telefon videosu yükleme ve anında yapay zekâ analizi (`/api/upload-video`), **Hatalı Tespit / Güvenlik Devriyesine İlet** işaretleme.

### 3. Modüler Backend, Canlı Akış & Çok Kanallı Bildirim Mimarisi (Melih Başaran — İP 3 & İP 4)

Sistem mimarisi, yüksek eşzamanlılık ve endüstriyel dağıtım için **PostgreSQL + SQLAlchemy ORM**, **MediaMTX WebRTC/HLS**, **TensorRT FP16 Optimizasyonu**, **Telegram Bot + FCM Push Bildirimleri** ve **Redis / Celery Kuyruğu** ile modüler FastAPI yapısına taşınmıştır:

```mermaid
flowchart TD
    Cam[IP Kamera / RTSP / Telefon] --> MediaMTX[MediaMTX Medya Sunucusu\nWebRTC & HLS <500ms]
    MediaMTX --> WebFront[Web SOC Paneli & Mobil]
    Cam --> AI[AI Engine\nTensorRT FP16 @ 800x800]
    AI -->|İhlal Doğrulandı| API[FastAPI Modüler Backend\nSwagger / OpenAPI 3.0]
    API --> DB[(PostgreSQL 16\nSQLAlchemy ORM)]
    API --> Redis[(Redis 7 Kuyruğu)]
    Redis --> Worker[Celery Worker\nExponential Backoff Retry]
    Worker --> TG[Telegram Bot API\nFotoğraf + Konum + Butonlar]
    Worker --> FCM[Firebase FCM SDK\nZengin Push Bildirimi]
    API -->|WebSocket| WebFront
```

#### Bileşenler ve Çalıştırma Komutları:
1. **Modüler FastAPI Backend Başlatma:**
   ```powershell
   python run_backend.py --port 8000
   ```
   - Swagger / OpenAPI Dokümantasyonu: `http://localhost:8000/docs`
   - ReDoc Dokümantasyonu: `http://localhost:8000/redoc`
   - Tablolar: `kameralar`, `ihlaller`, `bildirim_loglari`, `kullanicilar`

2. **RTSP → WebRTC / HLS Akış Sunucusu (MediaMTX):**
   - Yapılandırma: `streaming/mediamtx.yml` (Portlar: RTSP `8554`, WebRTC WHEP `8889` [<500ms], HLS `8888`, API `9997`)
   - Test Akış Köprüsü: `python streaming/stream_publisher.py --input test_videos/walk_night_sidewalk_32s.mp4 --stream-key cam1`

3. **TensorRT FP16 Optimizasyonu (`best.onnx` -> `best.engine`):**
   ```powershell
   # TensorRT FP16 derleme
   python optimization/export_tensorrt.py --onnx runs/detect/stage5_video_ir/weights/best.onnx --output runs/detect/stage5_video_ir/weights/best.engine
   # Model çıkarım benchmark kıyaslaması
   python optimization/benchmark.py
   ```

4. **Çok Kanallı Bildirim & Kuyruk (Telegram & FCM & Celery):**
   - `backend/notifications/telegram_service.py`: Çerçeveli JPEG fotoğraf, kamera konumu, saat ve inline aksiyon butonları (`[✅ İhlali Doğrula]`, `[❌ Yanlış Alarm]`).
   - `backend/notifications/fcm_service.py`: Mobil güvenlik ekiplerine anlık FCM Rich Push bildirimi.
   - `backend/queue/tasks.py`: Celery + Redis üzerinden 5 yeniden deneme ve üstel geri çekilme (`retry_backoff=True`) mekanizması.

5. **Docker Tek Komutla Dağıtım (`docker-compose.yml`):**
   ```bash
   docker compose up -d
   ```
   6 mikroservisi (PostgreSQL, Redis, MediaMTX, FastAPI Backend, Celery Worker ve NVIDIA GPU destekli AI Engine) tek hamlede ayağa kaldırır.

6. **Doğrulama ve Test Suite:**
   ```powershell
   python verify_melih_tasks.py
   ```

---

### 4. Canlı Video / Kamera / RTSP Çalıştırma (`gokboru_detector.py` — CLI)

```powershell
# Varsayılan web kamerası (source=0)
python gokboru_detector.py

# Video dosyası üzerinde (işaretli çıktı ve kanıt kaydı ile)
python gokboru_detector.py --source video.mp4 --save-video cikti.mp4 --alerts-dir alerts

# Yüksek FPS (60 fps) videoda kare atlamalı ve penceresiz (headless) çalıştırma
python gokboru_detector.py --source video.mp4 --stride 2 --headless

# Özel ağırlık veya ONNX / eşik parametreleriyle
python gokboru_detector.py --weights runs/detect/stage5_video_ir/weights/best.pt --imgsz 800 --cig-conf 0.35 --consec 10
```

| Argüman | Varsayılan | Açıklama |
| :--- | :--- | :--- |
| `--source` | `"0"` | Video yolu, RTSP adresi veya kamera indeksi |
| `--weights` | `runs/detect/stage5_video_ir/weights/best.pt` | Model ağırlık yolu (yoksa `stage3_final` / `stage1_teacher` fallback) |
| `--imgsz` | `800` | Çıkarım giriş çözünürlüğü |
| `--cig-conf` | `0.35` | `cigarette` sınıfı minimum güven eşiği |
| `--consec` | `10` | Alarm için gereken eşik kare sayısı |
| `--stride` | `1` | Kare atlama adımı (`60 fps` videolar için `2` önerilir) |
| `--save-video` | `""` | İşaretli `.mp4` çıktı yolu (opsiyonel) |
| `--alerts-dir` | `"alerts"` | İhlal anı kanıt JPEG dosyalarının kaydedileceği klasör |
| `--headless` | `False` | OpenCV önizleme penceresi açmadan çalıştırır |

---

## Depo Yapısı

```text
SigaraTespiti/
├── gokboru_detector.py                       # Ana tespit, ByteTrack, Göreceli-Y ve FSM motoru
├── gokboru_panel.py                          # FastAPI Web + Mobil canlı yayın, WebSocket ve H.264 kayıt sunucusu
├── web/
│   ├── index.html                            # Masaüstü SOC Web Yönetim Paneli
│   └── mobile.html                           # Mobil uyumlu izleme, alarm ve kayıt uygulaması (/mobile)
├── datasets/scripts/
│   ├── download_*.py                         # Roboflow, Mendeley, COCO, HuggingFace veri indirme betikleri
│   ├── optimize_image_sizes.py               # Görsel boyut/format optimizasyonu
│   ├── build_unified_dataset.py              # Stage 1 çift sınıflı birleşik veri seti oluşturucu
│   ├── stage2_expand_dataset.py              # Stage 2 çift öğretmen + sentetik CCTV veri genişletme
│   ├── stage5_build_video_ir_dataset.py      # Stage 5 video zor-negatif & IR domain veri oluşturucu
│   ├── train_gokboru.py                      # YOLO11 eğitim betiği
│   └── stage4_verify_gokboru.py              # Test seti mAP / Göreceli-Y ölçümü ve ONNX export
├── build_full_presentation.py                # Proje sunumu (.pptx) ve görsel diyagram oluşturucu
├── generate_reports.py                       # Ekip ödev dokümanları (.docx) üretim betiği
├── presentation_assets/                      # Diyagramlar, grafikler ve sunum görselleri
├── slide_exports/                            # Dışa aktarılmış 20 adet slayt önizlemesi
├── GOKBORU_Tutun_Tespiti_Proje_Sunumu_Guncel.pptx
└── Yazilim_Analizi_Proje_Odevi_*_Guncel.docx
```

---

## Proje Ekibi (`GÖKBÖRÜ` Takımı)
Mühendislik Fakültesi — Bilgisayar Mühendisliği Bölümü:
- **Ömer Tonus**
- **Melih Başaran**
- **Emirhan Koç**
- **Burak Akdemir**
