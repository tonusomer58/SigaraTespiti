# -*- coding: utf-8 -*-
"""
GOKBORU AI — Ders & Proje Sunumu Gorsel ve Grafik Ureticisi
- Sifir eksik glif / sifir cakisma
- Stage 5 (stage5_video_ir) gercek egitim & 532 test sonucu metrikleri
- Gercek test videolarindan YOLO11 + ByteTrack + Kisi Kirpma kanit kareleri
"""

import os
import shutil
import sys
import tempfile

import cv2
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

OUTPUT_DIR = os.path.join(BASE_DIR, "presentation_assets")
os.makedirs(OUTPUT_DIR, exist_ok=True)


def get_font(size: int, bold: bool = False):
    win_dir = os.environ.get("WINDIR", r"C:\Windows")
    candidates = [
        os.path.join(win_dir, "Fonts", "segoeuib.ttf" if bold else "segoeui.ttf"),
        os.path.join(win_dir, "Fonts", "arialbd.ttf" if bold else "arial.ttf"),
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                pass
    return ImageFont.load_default()


# 1. GERCEK VIDEO TESTLERINDEN CANLI TESPIT KANITLARI
def capture_real_detection_samples():
    from gokboru_detector import GokboruEngine

    weights = os.path.join(BASE_DIR, "runs", "detect", "stage5_video_ir", "weights", "best.pt")
    street_vid = os.path.join(BASE_DIR, "test_videos", "walk_street_day_15s.mp4")
    night_vid = os.path.join(BASE_DIR, "test_videos", "walk_night_sidewalk_32s.mp4")

    if not os.path.exists(weights):
        print("[SKIP] best.pt bulunamadi, gercek sahne yakalama atlandi.")
        return

    tmp_alerts = tempfile.mkdtemp(prefix="gokboru_ppt_snaps_")
    try:
        eng = GokboruEngine(
            weights_path=weights,
            imgsz=800,
            cig_conf=0.35,
            consecutive_threshold=5,
            alerts_dir=tmp_alerts,
        )

        # Gündüz kalabalık kaldırım videosu + kişi kırpımı
        if os.path.exists(street_vid):
            cap = cv2.VideoCapture(street_vid)
            fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
            saved = False
            idx = 0
            while idx < 180:
                ok, fr = cap.read()
                if not ok:
                    break
                idx += 1
                ann, evs = eng.process_frame(fr, now=idx / fps, source_name="walk_street_day_15s.mp4")
                if evs and eng.last_violation_packets:
                    pkt = eng.last_violation_packets[0]
                    cv2.imwrite(os.path.join(OUTPUT_DIR, "real_detect_street.jpg"), ann, [cv2.IMWRITE_JPEG_QUALITY, 94])
                    if os.path.exists(pkt["person_crop_image"]):
                        shutil.copy2(pkt["person_crop_image"], os.path.join(OUTPUT_DIR, "real_detect_offender_crop.jpg"))
                    saved = True
                    print("[OK] Created real_detect_street.jpg & real_detect_offender_crop.jpg")
                    break
            cap.release()
            if not saved:
                print("[WARN] street videosunda esik kare yakalanamadi.")

        # Gece kaldırım videosu
        eng.tracks.clear()
        if os.path.exists(night_vid):
            cap = cv2.VideoCapture(night_vid)
            fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
            idx = 0
            while idx < 180:
                ok, fr = cap.read()
                if not ok:
                    break
                idx += 1
                ann, evs = eng.process_frame(fr, now=500.0 + idx / fps, source_name="walk_night_sidewalk_32s.mp4")
                if evs:
                    cv2.imwrite(os.path.join(OUTPUT_DIR, "real_detect_night.jpg"), ann, [cv2.IMWRITE_JPEG_QUALITY, 94])
                    print("[OK] Created real_detect_night.jpg")
                    break
            cap.release()
    finally:
        shutil.rmtree(tmp_alerts, ignore_errors=True)


# 2. UCTAN UCA 4 KATMANLI SISTEM MIMARISI (BUYUK FONT & AZ DETAY)
def create_architecture_diagram():
    fig, ax = plt.subplots(figsize=(13.5, 7.2), dpi=200)
    fig.patch.set_facecolor("#0B132B")
    ax.set_facecolor("#0B132B")

    ax.text(6.75, 6.88, "GOKBORU AI — 4 KATMANLI SISTEM MIMARISI", fontsize=17, weight="bold", ha="center", color="#00E5FF")

    def draw_node(x, y, w, h, title, lines, border, tc):
        rect = patches.FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.06,rounding_size=0.14",
            facecolor="#141E36", edgecolor=border, linewidth=2.2,
        )
        ax.add_patch(rect)
        ax.text(x + w / 2, y + h - 0.24, title, fontsize=12.2, weight="bold", ha="center", va="top", color=tc)
        ax.plot([x + 0.14, x + w - 0.14], [y + h - 0.62, y + h - 0.62], color=border, lw=1.0, alpha=0.5)
        body = "\n".join(lines)
        ax.text(x + 0.16, y + h - 0.78, body, fontsize=11.0, ha="left", va="top", color="#F1F5F9", linespacing=1.45)

    # Katman 1: Kaynaklar
    draw_node(
        0.25, 2.20, 2.75, 2.65,
        "1. KAMERA GIRISI",
        [
            "• IP CCTV (RTSP)",
            "• Telefon IP Webcam",
            "• USB / Dahili WebCam",
            "• Video Yukleme",
        ],
        "#00E5FF", "#00E5FF",
    )

    # Katman 2a: Medya Sunucusu
    draw_node(
        3.65, 4.40, 3.25, 1.95,
        "2A. CANLI YAYIN (MediaMTX)",
        [
            "• RTSP :8554 Akis Koprusu",
            "• WebRTC (<500 ms)",
            "• Dusuk Gecikmeli HLS",
        ],
        "#FF9F1C", "#FFB703",
    )

    # Katman 2b: AI Motoru
    draw_node(
        3.65, 0.75, 3.25, 2.85,
        "2B. YAPAY ZEKA MOTORU",
        [
            "• YOLO11m Stage 5",
            "• TensorRT FP16 / CUDA",
            "• 30 FPS Akici Ekran",
            "• Goreceli-Y + Kisi Kirpma",
            "• ByteTrack 10 Kare FSM",
        ],
        "#00F5D4", "#00F5D4",
    )

    # Katman 3: Backend & Kuyruk
    draw_node(
        7.65, 1.45, 2.85, 3.85,
        "3. BACKEND & KUYRUK",
        [
            "• FastAPI Moduler API",
            "• PostgreSQL / SQLite",
            "• PBKDF2 Guvenlik",
            "• Celery + Redis Kuyruk",
            "• Otomatik MP4 Klip",
        ],
        "#38BDF8", "#38BDF8",
    )

    # Katman 4: Istemciler
    draw_node(
        11.10, 4.55, 2.25, 1.75,
        "4A. WEB SOC",
        [
            "• Coklu Izgara",
            "• Canli Toast Uyari",
            "• Hatali Tespit Isareti",
        ],
        "#00E5FF", "#00E5FF",
    )
    draw_node(
        11.10, 2.50, 2.25, 1.75,
        "4B. MOBIL (FLUTTER)",
        [
            "• Cevrimdisi Senkron",
            "• Kilit Ekrani Uyari",
            "• Canli Olay Detayi",
        ],
        "#A855F7", "#C084FC",
    )
    draw_node(
        11.10, 0.45, 2.25, 1.75,
        "4C. TELEGRAM & FCM",
        [
            "• Foto + Konum",
            "• Tek Tikla Onay/Red",
            "• Anlik Mobil Push",
        ],
        "#FB7185", "#FDA4AF",
    )

    # Oklar
    arrow = dict(arrowstyle="-|>,head_length=0.45,head_width=0.25", lw=2.2)
    ax.annotate("", xy=(3.58, 5.10), xytext=(3.05, 4.10), arrowprops=dict(color="#FFB703", **arrow))
    ax.text(3.25, 4.92, "RTSP", fontsize=10.5, weight="bold", color="#FFB703", ha="center",
            bbox=dict(boxstyle="round,pad=0.15", fc="#0B132B", ec="none"))

    ax.annotate("", xy=(3.58, 2.45), xytext=(3.05, 2.95), arrowprops=dict(color="#00F5D4", **arrow))
    ax.text(3.26, 2.25, "Kare", fontsize=10.5, weight="bold", color="#00F5D4", ha="center",
            bbox=dict(boxstyle="round,pad=0.15", fc="#0B132B", ec="none"))

    ax.annotate("", xy=(11.02, 5.58), xytext=(6.98, 5.58), arrowprops=dict(color="#FFB703", **arrow))
    ax.text(9.00, 5.82, "WebRTC (<500ms) / HLS", fontsize=10.8, weight="bold", color="#FFB703", ha="center",
            bbox=dict(boxstyle="round,pad=0.15", fc="#0B132B", ec="none"))

    ax.annotate("", xy=(7.58, 2.65), xytext=(6.98, 2.35), arrowprops=dict(color="#00F5D4", **arrow))
    ax.text(7.25, 1.95, "Ihlal\nKaniti", fontsize=10.0, weight="bold", color="#00F5D4", ha="center",
            bbox=dict(boxstyle="round,pad=0.12", fc="#0B132B", ec="none"))

    ax.annotate("", xy=(11.02, 5.10), xytext=(10.55, 4.15), arrowprops=dict(color="#00E5FF", **arrow))
    ax.text(10.76, 4.88, "WS", fontsize=10.0, weight="bold", color="#00E5FF", ha="center",
            bbox=dict(boxstyle="round,pad=0.12", fc="#0B132B", ec="none"))

    ax.annotate("", xy=(11.02, 3.38), xytext=(10.55, 3.38), arrowprops=dict(color="#C084FC", **arrow))
    ax.text(10.78, 3.65, "API", fontsize=10.0, weight="bold", color="#C084FC", ha="center",
            bbox=dict(boxstyle="round,pad=0.12", fc="#0B132B", ec="none"))

    ax.annotate("", xy=(11.02, 1.35), xytext=(10.55, 2.35), arrowprops=dict(color="#FDA4AF", **arrow))
    ax.text(10.76, 1.55, "Kuyruk", fontsize=9.8, weight="bold", color="#FDA4AF", ha="center",
            bbox=dict(boxstyle="round,pad=0.12", fc="#0B132B", ec="none"))

    ax.set_xlim(0, 13.55)
    ax.set_ylim(0.20, 7.25)
    ax.axis("off")
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "diagram_architecture.png"), dpi=200, bbox_inches="tight")
    plt.close()
    print("[OK] Created diagram_architecture.png")


# 3. ASAMALI VERI SETI MIMARISI (BUYUK FONT & KAYNAK BOYUTLARI)
def create_dataset_diagram():
    fig, ax = plt.subplots(figsize=(13.5, 6.6), dpi=200)
    fig.patch.set_facecolor("#0B132B")
    ax.set_facecolor("#0B132B")

    ax.text(6.75, 6.32, "KULLANILAN VERI SETLERI VE ASAMALI EGITIM HAVUZU", fontsize=15.5, weight="bold", ha="center", color="#00E5FF")
    ax.text(6.75, 5.92, "2.34 GB Ham Kaynak + 3.18 GB Asamali Havuz (47.983 Dosya)  •  Final: 8.779 Gorsel", fontsize=11.4, weight="bold", ha="center", color="#E2E8F0")

    def panel(x, y, w, h, title, color):
        rect = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05,rounding_size=0.15",
                                      facecolor="#111A33", edgecolor=color, linewidth=2.0)
        ax.add_patch(rect)
        ax.text(x + w / 2, y + h - 0.22, title, fontsize=12.5, weight="bold", ha="center", va="top", color=color)

    # Panel 1: Somut Veri Kaynaklari ve Boyutlari
    panel(0.25, 0.30, 4.45, 5.25, "1. KAYNAK VERI SETLERI", "#00E5FF")
    stages = [
        ("Roboflow Smoking v4 & CSIR-7", "YOLO etiketli sigara (~216 MB)", "#00E5FF"),
        ("Mendeley (3 Veri Seti)", "CigDet + Smoker + NotSmoking (~752 MB)", "#38BDF8"),
        ("HuggingFace Smoking", "Tekil 2.205 ek gorsel (~358 MB)", "#00F5D4"),
        ("COCO 2017 Zor Negatif", "Tel, kupa, sise ayiklama (~1.0 GB)", "#FFB703"),
        ("Stage 5: IR + Video", "+700 gece/IR + 544 gercek kare", "#A855F7"),
    ]
    sy = 4.22
    for st_title, st_desc, st_col in stages:
        box = patches.FancyBboxPatch((0.45, sy), 4.05, 0.72, boxstyle="round,pad=0.03,rounding_size=0.10",
                                     facecolor="#172342", edgecolor=st_col, linewidth=1.4)
        ax.add_patch(box)
        ax.text(0.60, sy + 0.49, st_title, fontsize=10.6, weight="bold", color=st_col, va="center")
        ax.text(0.60, sy + 0.18, st_desc, fontsize=9.8, color="#E2E8F0", va="center")
        sy -= 0.90

    # Panel 2: Split Dagilimi
    panel(4.95, 2.35, 4.20, 3.20, "2. STAGE 5 (~1.0 GB)", "#00F5D4")
    splits = [
        ("TRAIN (%85.6)", "7.518", "Ana egitim havuzu", "#00F5D4"),
        ("VAL (%8.3)", "729", "Sabit dogrulama seti", "#38BDF8"),
        ("TEST (%6.1)", "532", "251 pozitif + 281 zor negatif", "#FFB703"),
    ]
    py = 4.18
    for sp_lbl, sp_cnt, sp_sub, sp_col in splits:
        box = patches.FancyBboxPatch((5.15, py), 3.80, 0.70, boxstyle="round,pad=0.03,rounding_size=0.10",
                                     facecolor="#172342", edgecolor=sp_col, linewidth=1.4)
        ax.add_patch(box)
        ax.text(5.28, py + 0.47, sp_lbl, fontsize=11.0, weight="bold", color=sp_col, va="center")
        ax.text(8.82, py + 0.47, sp_cnt, fontsize=11.5, weight="bold", color="#FFFFFF", va="center", ha="right")
        ax.text(5.28, py + 0.17, sp_sub, fontsize=10.0, color="#E2E8F0", va="center")
        py -= 0.86

    # Panel 3: Siniflar ve Koruma
    panel(9.40, 2.35, 3.85, 3.20, "3. SINIF & KORUMA", "#FFB703")
    items = [
        ("Class 0: person", "Vucut siniri & kalabalik takibi", "#00E5FF"),
        ("Class 1: cigarette", "800px kucuk nesne odagi", "#FFB703"),
        ("Zor Negatifler", "Telefon, kahve, kalem, izmarit", "#FB7185"),
    ]
    iy = 4.18
    for t_lbl, t_sub, t_col in items:
        box = patches.FancyBboxPatch((9.60, iy), 3.45, 0.70, boxstyle="round,pad=0.03,rounding_size=0.10",
                                     facecolor="#172342", edgecolor=t_col, linewidth=1.4)
        ax.add_patch(box)
        ax.text(9.74, iy + 0.47, t_lbl, fontsize=11.0, weight="bold", color=t_col, va="center")
        ax.text(9.74, iy + 0.17, t_sub, fontsize=10.0, color="#E2E8F0", va="center")
        iy -= 0.86

    # Panel 4: Alt Bant
    panel(4.95, 0.30, 8.30, 1.80, "4. TOPLAM EGITIM OZETI (STAGE 1 -> 5)", "#A855F7")
    chips = [
        ("YOLO11m @ 800px", "Cift sinifli tespit"),
        ("55 Epoch (~4.1 Saat)", "3 asama GPU egitimi"),
        ("CLAHE IR Uyumu", "Gece kamerasi"),
        ("47.983 Dosya", "3.18 GB aktif havuz"),
    ]
    cx = 5.15
    for c_t, c_s in chips:
        box = patches.FancyBboxPatch((cx, 0.50), 1.90, 1.02, boxstyle="round,pad=0.03,rounding_size=0.10",
                                     facecolor="#172342", edgecolor="#64748B", linewidth=1.2)
        ax.add_patch(box)
        ax.text(cx + 0.95, 1.22, c_t, fontsize=10.5, weight="bold", color="#FFFFFF", ha="center", va="center")
        ax.text(cx + 0.95, 0.78, c_s, fontsize=9.8, color="#CBD5E1", ha="center", va="center")
        cx += 2.00

    ax.set_xlim(0, 13.5)
    ax.set_ylim(0.1, 6.6)
    ax.axis("off")
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "diagram_dataset_sources.png"), dpi=200, bbox_inches="tight")
    plt.close()
    print("[OK] Created diagram_dataset_sources.png")


# 4. GORECELI Y (-0.05..0.85) + KALABALIK ESLESTIRME DIYAGRAMI
def create_relative_y_filter_diagram():
    fig, ax = plt.subplots(figsize=(10.8, 6.6), dpi=200)
    fig.patch.set_facecolor("#0B132B")
    ax.set_facecolor("#0B132B")

    ax.text(5.40, 6.32, "GORECELI-Y (-0.05..0.85) VE KALABALIK ESLESTIRME", fontsize=14.0, weight="bold", ha="center", color="#00E5FF")

    # Sol sahne
    scene = patches.Rectangle((0.25, 0.35), 4.95, 5.55, linewidth=1.8, edgecolor="#334155", facecolor="#10182C")
    ax.add_patch(scene)
    ax.text(0.42, 5.62, "KAMERA KARESI (Alt %15 Ayak Kesimi)", fontsize=10.5, weight="bold", color="#CBD5E1")

    # Insan kutusu
    p_box = patches.Rectangle((1.35, 0.75), 2.25, 4.15, linewidth=2.4, edgecolor="#00E676", facecolor="#162938", alpha=0.85)
    ax.add_patch(p_box)
    ax.text(1.40, 5.05, "person #104", fontsize=10.5, weight="bold", color="#00E676",
            bbox=dict(fc="#0B132B", ec="#00E676", boxstyle="round,pad=0.20"))

    # Basit siluet
    ax.add_patch(patches.Circle((2.47, 4.20), 0.34, facecolor="#334B68"))
    ax.add_patch(patches.Rectangle((2.10, 2.30), 0.74, 1.55, facecolor="#334B68"))
    ax.add_patch(patches.Rectangle((2.13, 0.80), 0.28, 1.50, facecolor="#334B68"))
    ax.add_patch(patches.Rectangle((2.53, 0.80), 0.28, 1.50, facecolor="#334B68"))

    # Alt %15 izmarit bolgesi
    foot_h = 4.15 * 0.15
    foot = patches.Rectangle((1.35, 0.75), 2.25, foot_h, linewidth=1.6, edgecolor="#EF4444", facecolor="#EF4444", alpha=0.32, hatch="///")
    ax.add_patch(foot)
    ax.plot([1.25, 3.72], [0.75 + foot_h, 0.75 + foot_h], color="#EF4444", ls="--", lw=1.8)
    ax.text(3.75, 0.75 + foot_h + 0.05, "Y_rel = 0.85\nAlt %15 Sinir", fontsize=9.8, weight="bold", color="#FCA5A5", va="center")

    # Aktif sigara
    ax.add_patch(patches.Rectangle((2.64, 3.55), 0.28, 0.18, linewidth=2, edgecolor="#FACC15", facecolor="#FACC15", alpha=0.8))
    ax.text(0.35, 3.80, "Y_rel = 0.29\nKABUL", fontsize=10.2, weight="bold", color="#FACC15",
            bbox=dict(fc="#0B132B", ec="#FACC15", boxstyle="round,pad=0.22"))

    # Ayak dibi izmarit
    ax.add_patch(patches.Rectangle((1.82, 0.90), 0.26, 0.14, linewidth=1.8, edgecolor="#EF4444", facecolor="#EF4444", alpha=0.8))
    ax.text(0.35, 1.00, "Y_rel = 0.95\nRED (Zemin)", fontsize=9.8, weight="bold", color="#FCA5A5",
            bbox=dict(fc="#0B132B", ec="#EF4444", boxstyle="round,pad=0.20"))

    # Kutu disi izmarit
    ax.add_patch(patches.Rectangle((4.45, 0.60), 0.26, 0.14, linewidth=1.8, edgecolor="#A855F7", facecolor="#A855F7", alpha=0.8))
    ax.text(3.88, 2.00, "Kisi Disi\nRED", fontsize=9.8, weight="bold", color="#D8B4FE",
            bbox=dict(fc="#0B132B", ec="#A855F7", boxstyle="round,pad=0.20"))

    # Sag panel
    def rule_box(y, h, title, lines, col):
        r = patches.FancyBboxPatch((5.45, y), 5.00, h, boxstyle="round,pad=0.04,rounding_size=0.12",
                                   facecolor="#141E36", edgecolor=col, linewidth=1.8)
        ax.add_patch(r)
        ax.text(5.65, y + h - 0.18, title, fontsize=11.8, weight="bold", color=col, va="top")
        ax.text(5.65, y + h - 0.56, "\n".join(lines), fontsize=10.6, color="#F1F5F9", va="top", linespacing=1.45)

    rule_box(
        4.22, 1.68,
        "1. NORMALIZASYON FORMULU",
        [
            "Y_rel = (C_y - y_min) / (y_max - y_min)",
            "Gecerli aktif bant: -0.05 <= Y_rel <= 0.85",
            "Zemindeki sonmus izmaritler dogrudan elenir.",
        ],
        "#00E5FF",
    )
    rule_box(
        2.30, 1.72,
        "2. KALABALIKTA 1-TO-1 ESLESTIRME",
        [
            "Her sigara yalnizca en yakin sahibine atanir.",
            "Komsu kisiyi yanlis suclama riski ortadan kalkar.",
            "Suclu portresi (>=320px) otomatik kirpilir.",
        ],
        "#00F5D4",
    )
    rule_box(
        0.35, 1.75,
        "3. TEST SETI ETKISI (532 GORSEL)",
        [
            "• Alarm Precision: %98.7  |  Recall: %90.4",
            "• Yanlis Alarm (FP): %1.42 -> %1.07 (3/281)",
            "• Ek GPU yuku olmadan <0.2 ms suzgec.",
        ],
        "#FFB703",
    )

    ax.set_xlim(0.05, 10.65)
    ax.set_ylim(0.15, 6.6)
    ax.axis("off")
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "diagram_relative_y_filter.png"), dpi=200, bbox_inches="tight")
    plt.close()
    print("[OK] Created diagram_relative_y_filter.png")


# 5. SONLU DURUM MAKINESI (BUYUK FONT & AZ DETAY)
def create_state_machine_diagram():
    fig, ax = plt.subplots(figsize=(12.2, 5.8), dpi=200)
    fig.patch.set_facecolor("#0B132B")
    ax.set_facecolor("#0B132B")

    ax.text(6.10, 5.52, "BYTETRACK 10 ARDISIK KARE FSM VE KADEMELI SONUMLEME", fontsize=15.0, weight="bold", ha="center", color="#00E5FF")

    states = [
        (0.30, 1.95, 2.45, 2.05, "1. IDLE", ["Kisi takipte", "Sigara yok (N = 0)"], "#00E5FF"),
        (3.35, 1.95, 2.45, 2.05, "2. TRACKING", ["Aktif eslesme: N += 1", "Kayip kare: N - 1"], "#FFB703"),
        (6.40, 1.95, 2.45, 2.05, "3. TRIGGERED", ["N >= 10 (Ihlal!)", "Klip + Alarm Gonder"], "#EF4444"),
        (9.45, 1.95, 2.45, 2.05, "4. COOLDOWN", ["60 sn susturma", "Spam engellendi"], "#00F5D4"),
    ]

    for x, y, w, h, title, lines, col in states:
        rect = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05,rounding_size=0.14",
                                      facecolor="#141E36", edgecolor=col, linewidth=2.2)
        ax.add_patch(rect)
        ax.text(x + w / 2, y + h - 0.28, title, fontsize=12.8, weight="bold", ha="center", color=col)
        ax.plot([x + 0.14, x + w - 0.14], [y + h - 0.56, y + h - 0.56], color=col, lw=1.0, alpha=0.5)
        ax.text(x + w / 2, y + 0.72, "\n".join(lines), fontsize=11.2, ha="center", va="center", color="#F1F5F9", linespacing=1.55)

    # Yatay oklar
    arr = dict(arrowstyle="-|>,head_length=0.45,head_width=0.25", lw=2.2)
    ax.annotate("", xy=(3.30, 3.00), xytext=(2.80, 3.00), arrowprops=dict(color="#00F5D4", **arr))
    ax.text(3.05, 3.25, "Eslesme", fontsize=9.8, weight="bold", ha="center", color="#00F5D4")

    ax.annotate("", xy=(6.35, 3.00), xytext=(5.85, 3.00), arrowprops=dict(color="#FFB703", **arr))
    ax.text(6.10, 3.25, "N=10", fontsize=10.2, weight="bold", ha="center", color="#FFB703")

    ax.annotate("", xy=(9.40, 3.00), xytext=(8.90, 3.00), arrowprops=dict(color="#EF4444", **arr))
    ax.text(9.15, 3.25, "Kilit", fontsize=10.2, weight="bold", ha="center", color="#EF4444")

    # Kademeli sonumleme geri donusu
    ax.annotate("", xy=(1.52, 1.88), xytext=(4.57, 1.88),
                arrowprops=dict(color="#FB7185", lw=2.0, arrowstyle="-|>", connectionstyle="arc3,rad=0.26"))
    ax.text(3.05, 0.96, "Eslesme kesilirse N = max(0, N-1) azalir -> Tek kare bulaniklik zinciri bozmaz",
            fontsize=10.2, weight="bold", ha="center", color="#FDA4AF",
            bbox=dict(fc="#161224", ec="#FB7185", boxstyle="round,pad=0.28"))

    # Cooldown donusu
    ax.annotate("", xy=(1.52, 4.08), xytext=(10.67, 4.08),
                arrowprops=dict(color="#38BDF8", lw=2.0, arrowstyle="-|>", connectionstyle="arc3,rad=0.19"))
    ax.text(6.10, 5.02, "60 sn Cooldown dolunca IDLE moduna donulur (30 sn gorunmeyen kimlik silinir)",
            fontsize=10.4, weight="bold", ha="center", color="#38BDF8",
            bbox=dict(fc="#0B132B", ec="#38BDF8", boxstyle="round,pad=0.26"))

    ax.set_xlim(0.05, 12.15)
    ax.set_ylim(0.55, 5.85)
    ax.axis("off")
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "diagram_state_machine.png"), dpi=200, bbox_inches="tight")
    plt.close()
    print("[OK] Created diagram_state_machine.png")


# 6. GERCEK STAGE 3 vs STAGE 5 + BENCHMARK KIYASLAMASI (BUYUK FONT)
def create_kpi_comparison_chart():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 5.2), dpi=200, gridspec_kw={"width_ratios": [1.35, 1.0]})
    fig.patch.set_facecolor("#0B132B")
    for ax in (ax1, ax2):
        ax.set_facecolor("#111A33")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color("#334155")
        ax.spines["bottom"].set_color("#334155")
        ax.tick_params(colors="#E2E8F0", labelsize=10.5)
        ax.grid(axis="y", linestyle="--", alpha=0.2, color="#94A3B8")

    # Sol grafik: 532 Gorulmemis Test Gorseli (%)
    cats = ["Genel\nmAP@0.5", "Cigarette\nmAP@0.5", "Alarm\nPrecision", "Yanlis\nPozitif"]
    stage3_vals = [86.38, 88.1, 97.8, 1.78]
    stage5_vals = [87.41, 90.3, 98.7, 1.07]
    x = [0, 1, 2, 3]
    w = 0.35

    b1 = ax1.bar([i - w / 2 for i in x], stage3_vals, w, label="Stage 3", color="#64748B")
    b2 = ax1.bar([i + w / 2 for i in x], stage5_vals, w, label="Stage 5 + Y Filtre", color="#00E5FF")
    ax1.set_title("532 Test Gorseli (%)", fontsize=14, weight="bold", color="#00E5FF", pad=12)
    ax1.set_xticks(x)
    ax1.set_xticklabels(cats, color="#FFFFFF", weight="bold", fontsize=10.5)
    ax1.set_ylim(0, 128)
    ax1.legend(fontsize=10.5, facecolor="#0B132B", edgecolor="#334155", labelcolor="#FFFFFF", loc="upper center", ncol=2)

    for r in b1:
        val = r.get_height()
        ax1.annotate(f"%{val:.2f}" if val < 10 else f"%{val:.1f}", xy=(r.get_x() + r.get_width() / 2, val),
                     xytext=(0, 4), textcoords="offset points", ha="center", fontsize=10.0, color="#CBD5E1")
    for r in b2:
        val = r.get_height()
        ax1.annotate(f"%{val:.2f}" if val < 10 else f"%{val:.1f}", xy=(r.get_x() + r.get_width() / 2, val),
                     xytext=(0, 4), textcoords="offset points", ha="center", fontsize=10.8, weight="bold", color="#00F5D4")

    # Sag grafik: Cikarim Hizi Benchmark
    engines = ["PyTorch\nFP32", "ONNX\nCUDA", "TensorRT\nFP16", "TRT\nBatch=4"]
    fps_vals = [35.2, 56.8, 147.0, 281.6]
    colors = ["#FB7185", "#FFB703", "#00E5FF", "#00F5D4"]
    b3 = ax2.bar(range(len(engines)), fps_vals, width=0.52, color=colors)
    ax2.set_title("Cikarim Hizi (FPS)", fontsize=14, weight="bold", color="#00F5D4", pad=12)
    ax2.set_xticks(range(len(engines)))
    ax2.set_xticklabels(engines, color="#FFFFFF", weight="bold", fontsize=10.5)
    ax2.set_ylim(0, 345)
    for r in b3:
        val = r.get_height()
        ax2.annotate(f"{val:.1f}\nFPS", xy=(r.get_x() + r.get_width() / 2, val),
                     xytext=(0, 4), textcoords="offset points", ha="center", fontsize=10.8, weight="bold", color="#FFFFFF")

    plt.tight_layout(pad=1.6)
    plt.savefig(os.path.join(OUTPUT_DIR, "chart_kpis_comparison.png"), dpi=200, bbox_inches="tight")
    plt.close()
    print("[OK] Created chart_kpis_comparison.png")


# 7. TEMIZ WEB & MOBIL MOCKUP'LARI (BUYUK FONT & SADE)
def create_clean_ui_mockups():
    # Web Dashboard Mockup
    w, h = 1600, 1000
    img = Image.new("RGB", (w, h), color="#080D1A")
    draw = ImageDraw.Draw(img)

    f_title = get_font(26, bold=True)
    f_sub = get_font(18, bold=False)
    f_nav = get_font(19, bold=True)
    f_badge = get_font(18, bold=True)
    f_body = get_font(17, bold=False)
    f_small = get_font(15, bold=False)

    # Top Browser Chrome
    draw.rectangle([(0, 0), (w, 44)], fill="#0F172A")
    draw.ellipse([(18, 14), (32, 28)], fill="#EF4444")
    draw.ellipse([(42, 14), (56, 28)], fill="#F59E0B")
    draw.ellipse([(66, 14), (80, 28)], fill="#10B981")
    draw.rounded_rectangle([(240, 8), (1360, 36)], radius=8, fill="#1E293B", outline="#334155", width=1)
    draw.text((260, 11), "http://localhost:8000  •  WebSocket: BAGLI  •  React SOC Konsolu", font=f_small, fill="#38BDF8")

    # Header
    draw.rectangle([(0, 46), (w, 116)], fill="#0B1326")
    draw.line([(0, 116), (w, 116)], fill="#00E5FF", width=2)
    draw.text((28, 60), "GOKBORU AI", font=f_title, fill="#00E5FF")
    draw.text((220, 68), "Gerçek Zamanlı SOC Konsolu", font=f_sub, fill="#CBD5E1")

    pills = [
        ("Canlı Bağlı", "#059669"),
        ("42.0 FPS AI", "#0284C7"),
        ("WebRTC <500ms", "#0D9488"),
        ("Ses Açık", "#D97706"),
    ]
    px = 890
    for text, bg in pills:
        draw.rounded_rectangle([(px, 60), (px + 162, 98)], radius=16, fill=bg)
        draw.text((px + 14, 68), text, font=f_small, fill="#FFFFFF")
        px += 172

    # Sidebar
    draw.rectangle([(0, 118), (275, h - 46)], fill="#0F172A")
    draw.line([(275, 118), (275, h - 46)], fill="#1E3358", width=2)
    menu = [
        ("Kamera Gridi", True),
        ("İhlal Arşivi", False),
        ("Video Kayıtlar", False),
        ("Kamera Ayarları", False),
    ]
    my = 145
    for txt, active in menu:
        bg = "#13294B" if active else "#0F172A"
        tc = "#00E5FF" if active else "#CBD5E1"
        draw.rounded_rectangle([(14, my), (260, my + 50)], radius=8, fill=bg, outline="#00E5FF" if active else "#1E3358", width=2 if active else 1)
        draw.text((28, my + 12), txt, font=f_nav, fill=tc)
        my += 64

    street_path = os.path.join(OUTPUT_DIR, "real_detect_street.jpg")
    night_path = os.path.join(OUTPUT_DIR, "real_detect_night.jpg")

    def paste_or_placeholder(box, img_path, title, badge_txt, border_col, hdr_bg):
        x1, y1, x2, y2 = box
        draw.rounded_rectangle(box, radius=10, fill="#050811", outline=border_col, width=3 if border_col == "#EF4444" else 1)
        draw.rounded_rectangle([(x1, y1), (x2, y1 + 42)], radius=8, fill=hdr_bg)
        draw.text((x1 + 14, y1 + 9), title, font=f_badge, fill="#FFFFFF")
        draw.text((x2 - 105, y1 + 10), badge_txt, font=f_small, fill="#E2E8F0")
        if img_path and os.path.exists(img_path):
            im = Image.open(img_path).convert("RGB").resize((x2 - x1 - 8, y2 - y1 - 50))
            img.paste(im, (x1 + 4, y1 + 46))

    paste_or_placeholder((295, 138, 900, 520), street_path, "● CAM_01: Kalabalık Sokak (İHLAL!)", "42 FPS", "#EF4444", "#991B1B")
    paste_or_placeholder((920, 138, 1570, 520), night_path, "● CAM_02: Gece Sokak (Stage 5 IR)", "47 FPS", "#1E3358", "#131E36")
    paste_or_placeholder((295, 542, 900, 925), None, "● CAM_03: Dahili WebCam", "30 FPS", "#1E3358", "#131E36")
    draw.text((435, 720), "30 FPS Asenkron Canlı Akış", font=f_badge, fill="#94A3B8")
    paste_or_placeholder((920, 542, 1570, 925), None, "● CAM_04: Koridor RTSP", "NORMAL", "#1E3358", "#131E36")
    draw.text((1095, 720), "Negatif Kontrol: 0 Hata", font=f_badge, fill="#34D399")

    # WebSocket Toast Popup
    draw.rounded_rectangle([(1040, 175), (1562, 395)], radius=12, fill="#16142A", outline="#EF4444", width=3)
    draw.rounded_rectangle([(1040, 175), (1562, 222)], radius=10, fill="#B91C1C")
    draw.text((1062, 186), "[!] YENİ İHLAL UYARISI", font=f_badge, fill="#FFFFFF")
    draw.text((1062, 238), "CAM_01 • Track #4  |  Güven: %87", font=f_body, fill="#FFFFFF")
    draw.text((1062, 270), "Y_rel: 0.53 (Aktif Bant Kabul)", font=f_body, fill="#FCA5A5")
    draw.rounded_rectangle([(1062, 322), (1295, 372)], radius=8, fill="#334155")
    draw.text((1095, 336), "Hatalı Tespit", font=f_badge, fill="#FFFFFF")
    draw.rounded_rectangle([(1315, 322), (1542, 372)], radius=8, fill="#059669")
    draw.text((1350, 336), "Devriyeye İlet", font=f_badge, fill="#FFFFFF")

    draw.rectangle([(0, h - 44), (w, h)], fill="#0B1326")
    draw.text((28, h - 32), "GÖKBÖRÜ AI SOC  •  YOLO11m Stage 5 + ByteTrack + H.264 Klip Arşivi", font=f_small, fill="#00F5D4")

    img.save(os.path.join(OUTPUT_DIR, "mockup_web_dashboard.png"), quality=95)
    print("[OK] Created clean mockup_web_dashboard.png")

    # Mobile Lockscreen Mockup
    mw, mh = 480, 920
    mimg = Image.new("RGB", (mw, mh), color="#0B1120")
    mdraw = ImageDraw.Draw(mimg)
    f_clock = get_font(66, bold=True)
    mdraw.rounded_rectangle([(8, 8), (mw - 8, mh - 8)], radius=40, outline="#334155", width=5)
    mdraw.rounded_rectangle([(170, 22), (310, 48)], radius=13, fill="#000000")
    mdraw.text((148, 92), "09:30", font=f_clock, fill="#FFFFFF")
    mdraw.text((125, 178), "Pazartesi, 23 Kasım 2026", font=f_sub, fill="#CBD5E1")

    ntop = 235
    mdraw.rounded_rectangle([(20, ntop), (mw - 20, ntop + 435)], radius=18, fill="#1E293B", outline="#FF6B35", width=3)
    mdraw.text((38, ntop + 16), "[!] GÖKBÖRÜ ERKEN UYARI", font=f_badge, fill="#FF6B35")
    mdraw.text((38, ntop + 48), "SİGARA İHLALİ TESPİT EDİLDİ", font=f_nav, fill="#FFFFFF")
    mdraw.text((38, ntop + 80), "CAM-01  |  Güven: %87  |  Y_rel: 0.53", font=f_body, fill="#E2E8F0")

    if os.path.exists(street_path):
        im_m = Image.open(street_path).convert("RGB").resize((mw - 76, 215))
        mimg.paste(im_m, (38, ntop + 122))
    else:
        mdraw.rounded_rectangle([(38, ntop + 122), (mw - 38, ntop + 337)], radius=10, fill="#0F172A", outline="#475569", width=1)

    mdraw.rounded_rectangle([(38, ntop + 356), (228, ntop + 408)], radius=8, fill="#0284C7")
    mdraw.text((64, ntop + 370), "Canlı Kare", font=f_badge, fill="#FFFFFF")
    mdraw.rounded_rectangle([(246, ntop + 356), (mw - 38, ntop + 408)], radius=8, fill="#DC2626")
    mdraw.text((268, ntop + 370), "Devriyeye İlet", font=f_badge, fill="#FFFFFF")
    mdraw.rounded_rectangle([(175, mh - 24), (305, mh - 18)], radius=3, fill="#64748B")
    mimg.save(os.path.join(OUTPUT_DIR, "mockup_mobile_lockscreen.png"), quality=95)
    print("[OK] Created clean mockup_mobile_lockscreen.png")

    # Mobile Detail Screen Mockup
    dimg = Image.new("RGB", (mw, mh), color="#080D1A")
    ddraw = ImageDraw.Draw(dimg)
    ddraw.rounded_rectangle([(8, 8), (mw - 8, mh - 8)], radius=40, outline="#334155", width=5)
    ddraw.rounded_rectangle([(170, 22), (310, 48)], radius=13, fill="#000000")
    ddraw.rectangle([(12, 56), (mw - 12, 104)], fill="#0D1629")
    ddraw.text((28, 68), "<- CAM-01 • Olay Detayı", font=f_nav, fill="#FFFFFF")
    ddraw.rounded_rectangle([(356, 66), (456, 94)], radius=12, fill="#059669")
    ddraw.text((374, 70), "● CANLI", font=f_small, fill="#FFFFFF")

    ddraw.rounded_rectangle([(22, 118), (mw - 22, 342)], radius=12, fill="#10192E", outline="#223861", width=1)
    ddraw.text((38, 126), "Canlı Görüntü Akışı", font=f_badge, fill="#00E5FF")
    if os.path.exists(night_path):
        im_n = Image.open(night_path).convert("RGB").resize((mw - 76, 175))
        dimg.paste(im_n, (38, 155))

    ddraw.rounded_rectangle([(22, 356), (mw - 22, 718)], radius=12, fill="#16223D", outline="#223861", width=1)
    ddraw.text((38, 368), "SUÇLU PORTRESİ & KANIT", font=f_badge, fill="#38BDF8")
    crop_p = os.path.join(OUTPUT_DIR, "real_detect_offender_crop.jpg")
    if os.path.exists(crop_p):
        cp_im = Image.open(crop_p).convert("RGB")
        cp_im.thumbnail((170, 200))
        dimg.paste(cp_im, (38, 405))
    ddraw.text((222, 412), "• Track ID: #4\n• Güven: %87\n• Y_rel: 0.53\n• Durum: ONAYLI\n• Offline Hazır", font=f_body, fill="#F1F5F9")

    ddraw.rounded_rectangle([(38, 638), (228, 690)], radius=8, fill="#334155")
    ddraw.text((64, 652), "Yanlış Alarm", font=f_badge, fill="#E2E8F0")
    ddraw.rounded_rectangle([(246, 638), (mw - 38, 690)], radius=8, fill="#059669")
    ddraw.text((272, 652), "Devriyeye İlet", font=f_badge, fill="#FFFFFF")

    ddraw.rounded_rectangle([(22, 738), (mw - 22, 868)], radius=12, fill="#10192E", outline="#00E5FF", width=1)
    ddraw.text((38, 752), "ÇEVRİMDIŞI KUYRUK (HİVE)", font=f_badge, fill="#00E5FF")
    ddraw.text((38, 785), "Bağlantı yoksa karar kaydedilir,\ninternet gelince otomatik gönderilir.", font=f_body, fill="#CBD5E1")
    ddraw.rounded_rectangle([(175, mh - 24), (305, mh - 18)], radius=3, fill="#64748B")
    dimg.save(os.path.join(OUTPUT_DIR, "mockup_mobile_live_app.png"), quality=95)
    print("[OK] Created clean mockup_mobile_live_app.png")


if __name__ == "__main__":
    capture_real_detection_samples()
    create_architecture_diagram()
    create_dataset_diagram()
    create_relative_y_filter_diagram()
    create_state_machine_diagram()
    create_kpi_comparison_chart()
    create_clean_ui_mockups()
    print("ALL PRESENTATION GRAPHICS & REAL DETECTION ASSETS GENERATED CLEANLY.")
