# -*- coding: utf-8 -*-
"""
GÖKBÖRÜ Proje Sunumu Grafik & Mockup Üretici
Yüksek Çözünürlüklü ve Modern UI/UX Standartlarında Görseller
"""

import os
from PIL import Image, ImageDraw, ImageFont

OUTPUT_DIR = "presentation_assets"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def get_font(size, bold=False):
    font_names = [
        "C:\\Windows\\Fonts\\segoeuib.ttf" if bold else "C:\\Windows\\Fonts\\segoeui.ttf",
        "C:\\Windows\\Fonts\\calibrib.ttf" if bold else "C:\\Windows\\Fonts\\calibri.ttf",
        "C:\\Windows\\Fonts\\arialbd.ttf" if bold else "C:\\Windows\\Fonts\\arial.ttf"
    ]
    for fn in font_names:
        if os.path.exists(fn):
            try:
                return ImageFont.truetype(fn, size)
            except Exception:
                pass
    return ImageFont.load_default()

# 1. WEB DASHBOARD MOCKUP (HIGH-RES 1600x1000)
def create_mockup_web_dashboard():
    w, h = 1600, 1000
    img = Image.new('RGB', (w, h), color='#0B1120')
    draw = ImageDraw.Draw(img)

    f_title = get_font(22, bold=True)
    f_sub = get_font(15, bold=False)
    f_nav = get_font(16, bold=True)
    f_badge = get_font(14, bold=True)
    f_body = get_font(14, bold=False)
    f_small = get_font(13, bold=False)

    # Browser Window Chrome (MacOS/Windows Dark style)
    draw.rectangle([(0, 0), (w, 42)], fill='#0F172A')
    draw.line([(0, 42), (w, 42)], fill='#1E293B', width=2)
    # Window controls
    draw.ellipse([(18, 14), (32, 28)], fill='#EF4444')
    draw.ellipse([(42, 14), (56, 28)], fill='#F59E0B')
    draw.ellipse([(66, 14), (80, 28)], fill='#10B981')
    # URL bar
    draw.rounded_rectangle([(240, 8), (1360, 34)], radius=8, fill='#1E293B', outline='#334155', width=1)
    draw.text((260, 12), "🔒 https://gokboru-security.app/dashboard/live-grid  •  WebSocket: CONNECTED (14ms)", font=f_small, fill='#38BDF8')

    # Top App Navbar
    draw.rectangle([(0, 44), (w, 114)], fill='#131D33')
    draw.line([(0, 114), (w, 114)], fill='#00F5D4', width=2)
    draw.text((30, 62), "GÖKBÖRÜ AI", font=f_title, fill='#00F5D4')
    draw.text((220, 68), "Kamusal Alan Tütün Tespiti & Çok Kanallı Erken Uyarı Konsolu", font=f_sub, fill='#94A3B8')

    # Top stats pills
    pills = [
        ("16/16 Kamera Çevrimiçi", '#059669', '#34D399'),
        ("1 Kritik İhlal Algılandı", '#DC2626', '#F87171'),
        ("TensorRT FP16: 31.4 FPS", '#0284C7', '#38BDF8'),
        ("Yürütücü: Ömer Tonus", '#4F46E5', '#818CF8')
    ]
    px = 860
    for text, bg, tc in pills:
        draw.rounded_rectangle([(px, 62), (px + 170, 96)], radius=6, fill=bg)
        draw.text((px + 12, 70), text, font=f_small, fill='#FFFFFF')
        px += 180

    # Left Sidebar
    draw.rectangle([(0, 116), (260, h - 45)], fill='#0D1527')
    draw.line([(260, 116), (260, h - 45)], fill='#1E293B', width=2)

    menu_items = [
        ("● Canlı Grid (4 Kamera)", True),
        ("⚠ Aktif İhlaller (1)", False),
        ("📋 İhlal Geçmişi & Audit Log", False),
        ("🎯 Göreceli Y İzmarit Filtresi", False),
        ("🔁 Hatalı Tespit Geri Bildirim", False),
        ("⚙ Kamera & RTSP Ayarları", False),
        ("📊 Sistem İstatistikleri", False)
    ]
    my = 140
    for item_text, is_active in menu_items:
        bg = '#1E293B' if is_active else '#0D1527'
        tc = '#00F5D4' if is_active else '#94A3B8'
        if is_active:
            draw.rounded_rectangle([(15, my), (245, my + 44)], radius=8, fill=bg, outline='#00F5D4', width=1)
        else:
            draw.rounded_rectangle([(15, my), (245, my + 44)], radius=8, fill=bg)
        draw.text((30, my + 11), item_text, font=f_nav, fill=tc)
        my += 56

    # Main 2x2 Camera Grid (Clean & High-tech)
    # Cam 1 (Violation Active)
    c1_rect = [(290, 140), (880, 520)]
    draw.rounded_rectangle(c1_rect, radius=10, fill='#070D19', outline='#EF4444', width=3)
    draw.rounded_rectangle([(290, 140), (880, 180)], radius=8, fill='#991B1B')
    draw.text((305, 148), "● CANLI — CAM_01: B Blok 2. Kat Doğu Koridoru (İHLAL TESPİTİ!)", font=f_badge, fill='#FFFFFF')
    draw.text((790, 148), "30 FPS", font=f_small, fill='#FECACA')

    # Bounding boxes on Cam 1
    draw.rectangle([(510, 220), (700, 480)], outline='#10B981', width=3)
    draw.text((515, 225), "person #104 (%94)", font=f_badge, fill='#10B981')
    draw.rectangle([(580, 300), (625, 330)], outline='#EF4444', width=3)
    draw.text((580, 280), "cigarette (%91.4)", font=f_badge, fill='#EF4444')
    draw.text((305, 490), "Göreceli Y: 0.38 (Eşik: 0.85)  |  10/10 Ardışık Kare Onaylandı", font=f_small, fill='#38BDF8')

    # Cam 2 (Normal)
    c2_rect = [(910, 140), (1500, 520)]
    draw.rounded_rectangle(c2_rect, radius=10, fill='#070D19', outline='#334155', width=1)
    draw.rounded_rectangle([(910, 140), (1500, 180)], radius=8, fill='#1E293B')
    draw.text((925, 148), "● CANLI — CAM_02: Ana Giriş Turnikeleri", font=f_badge, fill='#94A3B8')
    draw.text((1420, 148), "NORMAL", font=f_small, fill='#34D399')
    draw.rectangle([(1100, 250), (1220, 470)], outline='#10B981', width=1)
    draw.text((1105, 255), "person #105 (%96)", font=f_small, fill='#10B981')

    # Cam 3 (Normal)
    c3_rect = [(290, 545), (880, 925)]
    draw.rounded_rectangle(c3_rect, radius=10, fill='#070D19', outline='#334155', width=1)
    draw.rounded_rectangle([(290, 545), (880, 585)], radius=8, fill='#1E293B')
    draw.text((305, 553), "● CANLI — CAM_03: Merdiven Boşluğu A", font=f_badge, fill='#94A3B8')
    draw.text((800, 553), "NORMAL", font=f_small, fill='#34D399')

    # Cam 4 (Normal)
    c4_rect = [(910, 545), (1500, 925)]
    draw.rounded_rectangle(c4_rect, radius=10, fill='#070D19', outline='#334155', width=1)
    draw.rounded_rectangle([(910, 545), (1500, 585)], radius=8, fill='#1E293B')
    draw.text((925, 553), "● CANLI — CAM_04: Otopark Asansör Önü", font=f_badge, fill='#94A3B8')
    draw.text((1420, 553), "NORMAL", font=f_small, fill='#34D399')

    # Floating WebSocket Toast Card (Top right of Cam 1)
    draw.rounded_rectangle([(1060, 195), (1570, 400)], radius=12, fill='#181528', outline='#EF4444', width=2)
    draw.rounded_rectangle([(1060, 195), (1570, 235)], radius=10, fill='#B91C1C')
    draw.text((1080, 203), "🚨 YENİ İHLAL BİLDİRİMİ (WebSocket Pub/Sub)", font=f_badge, fill='#FFFFFF')
    draw.text((1080, 245), "Konum: B Blok 2. Kat Doğu Koridoru  |  Kamera: CAM_01", font=f_body, fill='#FFFFFF')
    draw.text((1080, 272), "Tespit: Kişi #104  |  Tütün Güven Skoru: %91.4", font=f_body, fill='#FCA5A5')
    draw.text((1080, 298), "Doğrulama: 10/10 Kare Kesintisiz  |  Cooldown: 60s Başladı", font=f_body, fill='#38BDF8')

    # Action Buttons on Toast
    draw.rounded_rectangle([(1080, 335), (1310, 380)], radius=6, fill='#334155')
    draw.text((1095, 347), "❓ Hatalı Tespit İşaretle", font=f_small, fill='#F1F5F9')

    draw.rounded_rectangle([(1330, 335), (1550, 380)], radius=6, fill='#059669')
    draw.text((1345, 347), "📸 Fotoğrafı Büyüt", font=f_small, fill='#FFFFFF')

    # Bottom Status Telemetry Bar
    draw.rectangle([(0, h - 45), (w, h)], fill='#0F172A')
    draw.line([(0, h - 45), (w, h - 45)], fill='#1E293B', width=1)
    draw.text((30, h - 33), "GÖKBÖRÜ AI Core: YOLOv11 + ByteTrack  |  MediaMTX WebRTC Canlı Akış (240 ms)  |  PostgreSQL & FastAPI Online  |  FCM Push Servisi Hazır", font=f_small, fill='#00F5D4')

    img.save(os.path.join(OUTPUT_DIR, "mockup_web_dashboard.png"), quality=95)
    print("Regenerated mockup_web_dashboard.png in high resolution cleanly")

# 2. MOBILE LOCKSCREEN MOCKUP (PROPORTIONAL 500x1000)
def create_mobile_lockscreen_mockup():
    w, h = 500, 1000
    img = Image.new('RGB', (w, h), color='#0B1120')
    draw = ImageDraw.Draw(img)

    f_clock = get_font(68, bold=True)
    f_date = get_font(16, bold=False)
    f_app = get_font(13, bold=True)
    f_title = get_font(15, bold=True)
    f_body = get_font(13, bold=False)
    f_small = get_font(12, bold=False)
    f_btn = get_font(13, bold=True)

    # Smartphone Bezel & Dynamic Island
    draw.rounded_rectangle([(8, 8), (w - 8, h - 8)], radius=42, outline='#334155', width=6)
    draw.rounded_rectangle([(175, 22), (325, 52)], radius=15, fill='#000000')

    # Lockscreen Time and Date
    draw.text((170, 110), "11:04", font=f_clock, fill='#FFFFFF')
    draw.text((160, 190), "Pazar, 15 Kasım 2026", font=f_date, fill='#94A3B8')

    # Rich Push Notification Card (FCM BigPictureStyle)
    notif_top = 260
    draw.rounded_rectangle([(24, notif_top), (w - 24, notif_top + 400)], radius=20, fill='#1E293B', outline='#FF5722', width=2)

    draw.text((44, notif_top + 16), "🚨 GÖKBÖRÜ ERKEN UYARI SİSTEMİ", font=f_app, fill='#FF6B35')
    draw.text((400, notif_top + 16), "Şimdi", font=f_small, fill='#94A3B8')

    draw.text((44, notif_top + 48), "AKTİF TÜTÜN KULLANIMI TESPİT EDİLDİ!", font=f_title, fill='#FFFFFF')
    draw.text((44, notif_top + 78), "Kamera: CAM_01 (B Blok 2. Kat Doğu Koridoru)\nGüven Skoru: %91.4 | Kişi ID: #104\nDoğrulama: 10 Ardışık Kare Kesintisiz Onaylandı", font=f_body, fill='#CBD5E1')

    # Inner snapshot photo area
    snap_box = [(44, notif_top + 155), (w - 44, notif_top + 315)]
    draw.rounded_rectangle(snap_box, radius=10, fill='#0F172A', outline='#475569', width=1)
    # Bounding boxes
    draw.rectangle([(160, notif_top + 175), (290, notif_top + 300)], outline='#00F5D4', width=2)
    draw.text((165, notif_top + 180), "person #104", font=f_small, fill='#00F5D4')
    draw.rectangle([(210, notif_top + 215), (245, notif_top + 240)], outline='#EF4444', width=2)
    draw.text((205, notif_top + 200), "cig %91", font=f_small, fill='#EF4444')
    draw.text((55, notif_top + 290), "📸 İhlal Anı Fotoğrafı (JPEG)", font=f_small, fill='#38BDF8')

    # Action Buttons
    draw.rounded_rectangle([(44, notif_top + 335), (230, notif_top + 375)], radius=8, fill='#0284C7')
    draw.text((70, notif_top + 346), "▶ Canlı Yayına Git", font=f_btn, fill='#FFFFFF')

    draw.rounded_rectangle([(250, notif_top + 335), (w - 44, notif_top + 375)], radius=8, fill='#DC2626')
    draw.text((275, notif_top + 346), "🚨 Müdahale Bildir", font=f_btn, fill='#FFFFFF')

    # Home Indicator bar
    draw.rounded_rectangle([(180, h - 25), (320, h - 19)], radius=3, fill='#64748B')

    img.save(os.path.join(OUTPUT_DIR, "mockup_mobile_lockscreen.png"), quality=95)
    print("Regenerated mockup_mobile_lockscreen.png cleanly")

if __name__ == "__main__":
    create_mockup_web_dashboard()
    create_mobile_lockscreen_mockup()

