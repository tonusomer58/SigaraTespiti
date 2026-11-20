import os
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from PIL import Image, ImageDraw, ImageFont

OUTPUT_DIR = "presentation_assets"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def get_font(size, bold=False):
    win_dir = os.environ.get('WINDIR', 'C:\\Windows')
    font_file = 'segoeuib.ttf' if bold else 'segoeui.ttf'
    font_path = os.path.join(win_dir, 'Fonts', font_file)
    if os.path.exists(font_path):
        return ImageFont.truetype(font_path, size)
    alt_file = 'arialbd.ttf' if bold else 'arial.ttf'
    alt_path = os.path.join(win_dir, 'Fonts', alt_file)
    if os.path.exists(alt_path):
        return ImageFont.truetype(alt_path, size)
    return ImageFont.load_default()

# 1. ARCHITECTURE DIAGRAM
def create_architecture_diagram():
    fig, ax = plt.subplots(figsize=(14, 7.5), dpi=200)
    fig.patch.set_facecolor('#0B132B')
    ax.set_facecolor('#0B132B')

    ax.text(6, 6.2, "GÖKBÖRÜ: UÇTAN UCA SİSTEM MİMARİSİ VE VERİ AKIŞI", fontsize=15, weight='bold', ha='center', color='#00E5FF')

    boxes = [
        (0.5, 3.8, 2.2, 1.8, "IP KAMERA ALTYAPISI\n(CCTV Gözetim)", "• 1080p/720p 25 FPS\n• H.264 / RTSP Yayını\n• Koridor, Merdiven, Giriş", "#16203A", "#00E5FF", "#00E5FF"),
        (3.4, 4.4, 2.5, 1.4, "CANLI AKIŞ PROXY\n(MediaMTX / go2rtc)", "• RTSP → WebRTC Dönüşümü\n• Gecikme < 250 ms\n• Web & Mobil Dağıtıcı", "#16203A", "#FFA726", "#FFA726"),
        (3.4, 1.8, 2.5, 2.2, "YAPAY ZEKÂ MOTORU\n(YOLOv11 + TensorRT)", "• Çift Sınıf: person + cig\n• Göreceli Y İzmarit Filtresi\n• ByteTrack ile track_id\n• 10 Ardışık Kare Kuralı", "#16203A", "#00F5D4", "#00F5D4"),
        (6.8, 2.2, 2.4, 2.4, "MERKEZİ BACKEND\n(FastAPI + PostgreSQL)", "• REST API & AsyncIO\n• Olay Veritabanı (Audit)\n• JWT & RBAC Güvenlik\n• 60 sn Cooldown Kontrolü", "#16203A", "#42A5F5", "#42A5F5"),
        (9.9, 4.6, 2.4, 1.3, "WEB YÖNETİM PANELİ\n(React.js)", "• Çoklu Kamera Grid\n• WebSocket Canlı Bildirim\n• Hatalı Tespit Geri Bildirimi", "#16203A", "#26C6DA", "#26C6DA"),
        (9.9, 2.9, 2.4, 1.3, "MOBİL UYGULAMA\n(Flutter + FCM)", "• Fotoğraflı Push Bildirim\n• Canlı WebRTC Yayını\n• İhlal Zaman Tüneli", "#16203A", "#AB47BC", "#AB47BC"),
        (9.9, 1.2, 2.4, 1.3, "ANLIK MESAJLAŞMA\n(Telegram Bot API)", "• Anlık Fotoğraflı Alarm\n• Kamera, Güven & Zaman\n• Hızlı Güvenlik Aksiyonu", "#16203A", "#29B6F6", "#29B6F6"),
    ]

    for x, y, w, h, title, sub, bg, border, tc in boxes:
        rect = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.1,rounding_size=0.15",
                                     facecolor=bg, edgecolor=border, linewidth=1.8)
        ax.add_patch(rect)
        ax.text(x + w/2, y + h - 0.35, title, fontsize=9, weight='bold', ha='center', va='center', color=tc)
        ax.text(x + 0.15, y + 0.2, sub, fontsize=8, ha='left', va='bottom', color='#CFD8DC', linespacing=1.3)

    ax.annotate("", xy=(3.3, 5.1), xytext=(2.8, 5.1), arrowprops=dict(arrowstyle="->", lw=2, color="#FFA726"))
    ax.text(3.05, 5.25, "RTSP", fontsize=8, weight='bold', ha='center', color='#FFA726')

    ax.annotate("", xy=(3.3, 3.0), xytext=(2.8, 4.2), arrowprops=dict(arrowstyle="->", lw=2, color="#00F5D4"))
    ax.text(2.9, 3.4, "Frame Decode", fontsize=7.5, weight='bold', ha='center', color='#00F5D4')

    ax.annotate("", xy=(9.8, 5.2), xytext=(6.0, 5.1), arrowprops=dict(arrowstyle="->", lw=2, color="#FFA726"))
    ax.text(7.9, 5.35, "WebRTC / HLS Canlı Akış (<250ms)", fontsize=8, weight='bold', ha='center', color='#FFA726')

    ax.annotate("", xy=(6.7, 3.2), xytext=(6.0, 3.0), arrowprops=dict(arrowstyle="->", lw=2, color="#00F5D4"))
    ax.text(6.35, 3.3, "HTTP POST\n(JPEG+JSON)", fontsize=7.5, weight='bold', ha='center', color='#00F5D4')

    ax.annotate("", xy=(9.8, 5.0), xytext=(9.3, 3.8), arrowprops=dict(arrowstyle="->", lw=1.8, color="#26C6DA"))
    ax.text(9.4, 4.2, "WebSocket", fontsize=7.5, weight='bold', color="#26C6DA")

    ax.annotate("", xy=(9.8, 3.5), xytext=(9.3, 3.4), arrowprops=dict(arrowstyle="->", lw=1.8, color="#AB47BC"))
    ax.text(9.4, 3.65, "FCM Push", fontsize=7.5, weight='bold', color="#AB47BC")

    ax.annotate("", xy=(9.8, 1.8), xytext=(9.3, 3.0), arrowprops=dict(arrowstyle="->", lw=1.8, color="#29B6F6"))
    ax.text(9.4, 2.1, "Bot API", fontsize=7.5, weight='bold', color="#29B6F6")

    ax.set_xlim(0, 12.8)
    ax.set_ylim(0.5, 6.8)
    ax.axis('off')
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "diagram_architecture.png"), dpi=200, bbox_inches='tight')
    plt.close()
    print("Created diagram_architecture.png")

# 2. RELATIVE Y FILTER DIAGRAM
def create_relative_y_filter_diagram():
    fig, ax = plt.subplots(figsize=(10, 6.8), dpi=200)
    fig.patch.set_facecolor('#0B132B')
    ax.set_facecolor('#0B132B')

    ax.text(5, 6.2, "GÖRECELİ Y YÜKSEKLİĞİ VE İZMARİT FİLTRESİ ÇALIŞMA PRENSİBİ", fontsize=12, weight='bold', ha='center', color='#00E5FF')

    cam_rect = patches.Rectangle((0.5, 0.5), 9.0, 5.2, linewidth=1.5, edgecolor='#2D3B55', facecolor='#131A29')
    ax.add_patch(cam_rect)
    ax.text(0.7, 5.4, "KAMERA AKIŞI: CAM_03 (B Blok Doğu Koridoru)", fontsize=8.5, color='#94A3B8', weight='bold')

    person_rect = patches.Rectangle((2.0, 1.0), 3.0, 3.8, linewidth=2.5, edgecolor='#00E676', facecolor='#1A2C38', alpha=0.85)
    ax.add_patch(person_rect)
    ax.text(2.3, 4.6, "person #104 (Güven: %94)", fontsize=8.5, weight='bold', color='#00E676', bbox=dict(facecolor='#111927', edgecolor='#00E676', boxstyle='round,pad=0.2'))

    head = patches.Circle((3.5, 4.0), 0.35, facecolor='#2E4057')
    body = patches.Rectangle((3.2, 2.2), 0.6, 1.5, facecolor='#2E4057')
    left_leg = patches.Rectangle((3.2, 1.0), 0.25, 1.2, facecolor='#2E4057')
    right_leg = patches.Rectangle((3.55, 1.0), 0.25, 1.2, facecolor='#2E4057')
    ax.add_patch(head)
    ax.add_patch(body)
    ax.add_patch(left_leg)
    ax.add_patch(right_leg)

    foot_zone = patches.Rectangle((2.0, 1.0), 3.0, 0.57, linewidth=1.5, edgecolor='#FF5252', facecolor='#FF5252', alpha=0.35, hatch='//')
    ax.add_patch(foot_zone)
    ax.text(5.1, 1.25, "← Alt %15 Ayak/Zemin Dilimi: Yerdeki İzmarit Eleme Bölgesi (Y_rel > 0.85)", fontsize=8, color='#FF5252', weight='bold')

    cig_active = patches.Rectangle((3.55, 3.1), 0.3, 0.2, linewidth=2, edgecolor='#FFD600', facecolor='#FFD600', alpha=0.7)
    ax.add_patch(cig_active)
    ax.text(3.3, 3.75, "cigarette (Güven: %89)\nY_rel = 0.35 < 0.85\n[KABUL: Aktif Tütün]", fontsize=7.5, weight='bold', color='#FFD600', bbox=dict(facecolor='#111927', edgecolor='#FFD600', boxstyle='round,pad=0.2'))

    cig_butt1 = patches.Rectangle((2.6, 1.15), 0.25, 0.15, linewidth=2, edgecolor='#FF5252', facecolor='#FF5252', alpha=0.7)
    ax.add_patch(cig_butt1)
    ax.text(1.2, 1.7, "cigarette (Güven: %84)\nY_rel = 0.92 > 0.85\n[ELENDİ: Yerdeki İzmarit]", fontsize=7.5, weight='bold', color='#FF5252', bbox=dict(facecolor='#111927', edgecolor='#FF5252', boxstyle='round,pad=0.2'))

    cig_butt2 = patches.Rectangle((6.5, 0.8), 0.3, 0.15, linewidth=2, edgecolor='#FF5252', facecolor='#FF5252', alpha=0.7)
    ax.add_patch(cig_butt2)
    ax.text(6.0, 1.8, "cigarette (Güven: %81)\nİnsan Kutusu Dışında\n[ELENDİ: Yerdeki İzmarit]", fontsize=7.5, weight='bold', color='#FF5252', bbox=dict(facecolor='#111927', edgecolor='#FF5252', boxstyle='round,pad=0.2'))

    math_box = patches.FancyBboxPatch((5.4, 2.3), 3.9, 2.8, boxstyle="round,pad=0.1,rounding_size=0.15", facecolor='#16203A', edgecolor='#00E5FF', linewidth=1.5)
    ax.add_patch(math_box)
    ax.text(5.6, 4.85, "MATEMATİKSEL FİLTRE KURALLARI", fontsize=8.5, weight='bold', color='#00E5FF')
    ax.text(5.6, 4.35, "1. Bbox Kapsama:\n   (X1 <= x_c <= X2) ve (Y1 <= y_c <= Y2)", fontsize=7.5, color='#EDF2F4')
    ax.text(5.6, 3.65, "2. Göreceli Y Formülü:\n   Y_rel = (y_c - Y1) / (Y2 - Y1)", fontsize=7.5, color='#EDF2F4')
    ax.text(5.6, 2.95, "3. Karar Mantığı:\n   • Y_rel > 0.85  -> YERDEKİ İZMARİT (ELE)\n   • Y_rel <= 0.85 -> AKTİF KULLANIM (KABUL)", fontsize=7.5, weight='bold', color='#00F5D4')

    ax.set_xlim(0, 10)
    ax.set_ylim(0.2, 6.6)
    ax.axis('off')
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "diagram_relative_y_filter.png"), dpi=200, bbox_inches='tight')
    plt.close()
    print("Created diagram_relative_y_filter.png")

# 3. STATE MACHINE DIAGRAM
def create_state_machine_diagram():
    fig, ax = plt.subplots(figsize=(10, 5.0), dpi=200)
    fig.patch.set_facecolor('#0B132B')
    ax.set_facecolor('#0B132B')

    ax.text(5, 4.6, "BYTETRACK 10 ARDIŞIK KARE DOĞRULAMA VE COOLDOWN DURUM MAKİNESİ", fontsize=11, weight='bold', ha='center', color='#00E5FF')

    states = [
        (0.6, 2.0, 1.8, 1.4, "1. IDLE (Normal)", "Kişi takipte\nSigara yok\nSayaç = 0", "#16203A", "#00E5FF", "#00E5FF"),
        (3.2, 2.0, 1.8, 1.4, "2. TRACKING", "Aktif sigara var\nSayaç artıyor\n(1 <= N <= 9)", "#16203A", "#FFA726", "#FFA726"),
        (5.8, 2.0, 1.8, 1.4, "3. TRIGGERED", "N == 10 Doğrulandı!\nFotoğraf kaydet\nBildirim fırlat", "#16203A", "#FF5252", "#FF5252"),
        (8.4, 2.0, 1.8, 1.4, "4. COOLDOWN", "60 saniye bekle\nAynı kişiye bildirim\nsusturuldu", "#16203A", "#00F5D4", "#00F5D4"),
    ]

    for x, y, w, h, title, sub, bg, border, tc in states:
        rect = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.1,rounding_size=0.15", facecolor=bg, edgecolor=border, linewidth=1.8)
        ax.add_patch(rect)
        ax.text(x + w/2, y + h - 0.35, title, fontsize=8, weight='bold', ha='center', va='center', color=tc)
        ax.text(x + w/2, y + 0.25, sub, fontsize=7, ha='center', va='center', color='#CFD8DC')

    ax.annotate("", xy=(3.1, 2.7), xytext=(2.5, 2.7), arrowprops=dict(arrowstyle="->", lw=2, color="#00F5D4"))
    ax.text(2.8, 2.9, "Tütün tespit", fontsize=7, weight='bold', ha='center', color='#00F5D4')

    ax.annotate("", xy=(1.5, 1.9), xytext=(4.1, 1.9), arrowprops=dict(arrowstyle="->", lw=1.8, color="#FF5252", connectionstyle="arc3,rad=0.35"))
    ax.text(2.8, 1.1, "Tespit kesilirse:\nSayaç = 0 (Parazit elendi)", fontsize=7, weight='bold', ha='center', color='#FF5252')

    ax.annotate("", xy=(5.7, 2.7), xytext=(5.1, 2.7), arrowprops=dict(arrowstyle="->", lw=2, color="#FFA726"))
    ax.text(5.4, 2.9, "10. Kare", fontsize=7, weight='bold', ha='center', color='#FFA726')

    ax.annotate("", xy=(8.3, 2.7), xytext=(7.7, 2.7), arrowprops=dict(arrowstyle="->", lw=2, color="#FF5252"))
    ax.text(8.0, 2.9, "Bildir", fontsize=7, weight='bold', ha='center', color='#FF5252')

    ax.annotate("", xy=(1.5, 3.5), xytext=(9.3, 3.5), arrowprops=dict(arrowstyle="->", lw=1.8, color="#00E5FF", connectionstyle="arc3,rad=-0.35"))
    ax.text(5.4, 4.25, "60 saniye süre dolduğunda sayaç sıfırlanır ve izleme moduna dönülür", fontsize=7.5, weight='bold', ha='center', color='#00E5FF')

    ax.set_xlim(0, 10.8)
    ax.set_ylim(0.5, 5.0)
    ax.axis('off')
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "diagram_state_machine.png"), dpi=200, bbox_inches='tight')
    plt.close()
    print("Created diagram_state_machine.png")

# 4. WEB DASHBOARD MOCKUP (CLEAN TYPOGRAPHY, ZERO BROKEN GLYPHS)
def create_web_dashboard_mockup():
    img = Image.new('RGB', (1200, 750), color='#0D1322')
    draw = ImageDraw.Draw(img)

    f_title = get_font(16, bold=True)
    f_sub = get_font(12, bold=False)
    f_nav = get_font(12, bold=True)
    f_badge = get_font(11, bold=True)
    f_body = get_font(11, bold=False)
    f_small = get_font(10, bold=False)

    # Top Navbar
    draw.rectangle([(0, 0), (1200, 52)], fill='#151F32')
    draw.line([(0, 52), (1200, 52)], fill='#00E5FF', width=2)
    draw.text((25, 14), "GÖKBÖRÜ AKILLI GÜVENLİK YÖNETİM PANELİ", font=f_title, fill='#00E5FF')
    draw.text((820, 16), "Canlı Akış: 4 Kamera  |  WebSocket: BAĞLI  |  15.11.2026 10:45", font=f_sub, fill='#94A3B8')

    # Left Sidebar (Clean text icons, zero missing glyphs)
    draw.rectangle([(0, 54), (200, 750)], fill='#101726')
    menu_items = [
        ("[CANLI] Canlı İzleme (Grid)", True),
        ("[UYARI] Anlık İhlaller (3)", False),
        ("[LOG] Olay Geçmişi", False),
        ("[AYAR] Kamera Ayarları", False),
        ("[RAPOR] İstatistik & Rapor", False),
        ("[ÇIKIŞ] Operatör Çıkış", False)
    ]
    y = 75
    for item_text, is_active in menu_items:
        bg = '#1C2942' if is_active else '#101726'
        tc = '#00E5FF' if is_active else '#94A3B8'
        draw.rounded_rectangle([(10, y), (190, y + 36)], radius=6, fill=bg)
        draw.text((20, y + 8), item_text, font=f_nav, fill=tc)
        y += 46

    # Camera Grid (2x2)
    # Cam 1 (Violation Active)
    draw.rounded_rectangle([(220, 75), (630, 360)], radius=8, fill='#0A0F1A', outline='#FF3B30', width=2)
    draw.rounded_rectangle([(220, 75), (630, 105)], radius=6, fill='#B71C1C')
    draw.text((230, 81), "● CANLI — CAM_01: B Blok 2. Kat Koridoru (İHLAL TESPİTİ!)", font=f_badge, fill='#FFFFFF')
    
    draw.rectangle([(380, 140), (510, 330)], outline='#00E676', width=2)
    draw.text((385, 145), "person #104 (Güven: %94)", font=f_small, fill='#00E676')
    draw.rectangle([(430, 195), (460, 215)], outline='#FF3B30', width=2)
    draw.text((430, 180), "cigarette (%91)", font=f_small, fill='#FF3B30')

    # Cam 2
    draw.rounded_rectangle([(650, 75), (1060, 360)], radius=8, fill='#0A0F1A', outline='#2D3B55', width=1)
    draw.rounded_rectangle([(650, 75), (1060, 105)], radius=6, fill='#151F32')
    draw.text((660, 81), "● CANLI — CAM_02: Giriş Turnikeleri (Normal)", font=f_badge, fill='#94A3B8')
    draw.rectangle([(750, 150), (830, 320)], outline='#00E676', width=1)
    draw.text((755, 155), "person #105", font=f_small, fill='#00E676')

    # Cam 3
    draw.rounded_rectangle([(220, 380), (630, 665)], radius=8, fill='#0A0F1A', outline='#2D3B55', width=1)
    draw.rounded_rectangle([(220, 380), (630, 410)], radius=6, fill='#151F32')
    draw.text((230, 386), "● CANLI — CAM_03: Merdiven Boşluğu A (Normal)", font=f_badge, fill='#94A3B8')

    # Cam 4
    draw.rounded_rectangle([(650, 380), (1060, 665)], radius=8, fill='#0A0F1A', outline='#2D3B55', width=1)
    draw.rounded_rectangle([(650, 380), (1060, 410)], radius=6, fill='#151F32')
    draw.text((660, 386), "● CANLI — CAM_04: Otopark Asansör Önü (Normal)", font=f_badge, fill='#94A3B8')

    # Toast Notification on top right
    draw.rounded_rectangle([(750, 80), (1175, 230)], radius=10, fill='#1C1628', outline='#FF3B30', width=2)
    draw.rounded_rectangle([(750, 80), (1175, 112)], radius=8, fill='#8E0000')
    draw.text((765, 87), "[!] YENİ İHLAL BİLDİRİMİ (WebSocket)", font=f_badge, fill='#FFFFFF')
    draw.text((765, 120), "Konum: B Blok 2. Kat Koridoru | Kamera: CAM_01", font=f_body, fill='#FFFFFF')
    draw.text((765, 140), "Tespit: person #104 | Tütün Güven Skoru: %91.4", font=f_body, fill='#FF8A80')
    draw.text((765, 160), "Doğrulama: 10 Ardışık Kare Kesintisiz | Y_rel: 0.38", font=f_body, fill='#80D8FF')

    # Buttons in Toast
    draw.rounded_rectangle([(765, 185), (945, 215)], radius=5, fill='#37474F')
    draw.text((775, 192), "[?] Hatalı Tespit İşaretle", font=f_small, fill='#ECEFF1')

    draw.rounded_rectangle([(965, 185), (1155, 215)], radius=5, fill='#00C853')
    draw.text((985, 192), "[+] Fotoğrafı Büyüt", font=f_small, fill='#FFFFFF')

    # Bottom Status Bar
    draw.rectangle([(200, 715), (1200, 750)], fill='#151F32')
    draw.text((220, 724), "Sistem Durumu: Çıkarım Hızı: 28.4 FPS (TensorRT FP16)  |  Ağ Gecikmesi: 240 ms (WebRTC)  |  Toplam İhlal: 3", font=f_small, fill='#00E5FF')

    img.save(os.path.join(OUTPUT_DIR, "mockup_web_dashboard.png"))
    print("Created mockup_web_dashboard.png cleanly")

# 5. MOBILE LOCKSCREEN MOCKUP
def create_mobile_lockscreen_mockup():
    w, h = 450, 850
    img = Image.new('RGB', (w, h), color='#121620')
    draw = ImageDraw.Draw(img)

    f_clock = get_font(52, bold=True)
    f_date = get_font(13, bold=False)
    f_app = get_font(11, bold=True)
    f_title = get_font(13, bold=True)
    f_body = get_font(11, bold=False)
    f_small = get_font(10, bold=False)
    f_btn = get_font(11, bold=True)

    # Phone Bezel
    draw.rounded_rectangle([(6, 6), (w - 6, h - 6)], radius=36, outline='#334155', width=5)
    draw.rounded_rectangle([(160, 18), (290, 44)], radius=13, fill='#000000')

    draw.text((160, 95), "10:45", font=f_clock, fill='#FFFFFF')
    draw.text((150, 160), "Pazar, 15 Kasım 2026", font=f_date, fill='#94A3B8')

    notif_top = 225
    draw.rounded_rectangle([(20, notif_top), (w - 20, notif_top + 340)], radius=16, fill='#1E293B', outline='#FF5722', width=2)

    draw.text((36, notif_top + 14), "[!] GÖKBÖRÜ ERKEN UYARI SİSTEMİ", font=f_app, fill='#FF6B35')
    draw.text((365, notif_top + 14), "Şimdi", font=f_small, fill='#94A3B8')

    draw.text((36, notif_top + 42), "AKTİF TÜTÜN KULLANIMI TESPİT EDİLDİ!", font=f_title, fill='#FFFFFF')
    draw.text((36, notif_top + 68), "Kamera: CAM_01 (B Blok 2. Kat Koridoru)\nGüven Skoru: %91.4 | Kişi ID: #104\nDoğrulama: 10 Ardışık Kare Onaylandı", font=f_body, fill='#CBD5E1')

    draw.rounded_rectangle([(36, notif_top + 138), (w - 36, notif_top + 278)], radius=8, fill='#0F172A', outline='#475569', width=1)
    draw.rectangle([(140, notif_top + 155), (260, notif_top + 270)], outline='#00F5D4', width=2)
    draw.text((145, notif_top + 160), "person #104", font=f_small, fill='#00F5D4')
    draw.rectangle([(185, notif_top + 195), (215, notif_top + 215)], outline='#FF3B30', width=2)
    draw.text((180, notif_top + 180), "cig %91", font=f_small, fill='#FF3B30')
    draw.text((45, notif_top + 256), "[FOTO] İhlal Karesi (GÖKBÖRÜ AI)", font=f_small, fill='#38BDF8')

    # Buttons
    draw.rounded_rectangle([(36, notif_top + 292), (200, notif_top + 326)], radius=6, fill='#0284C7')
    draw.text((55, notif_top + 300), "[▶] Canlı Yayına Git", font=f_btn, fill='#FFFFFF')

    draw.rounded_rectangle([(220, notif_top + 292), (414, notif_top + 326)], radius=6, fill='#DC2626')
    draw.text((235, notif_top + 300), "[!] Güvenliği Yönlendir", font=f_btn, fill='#FFFFFF')

    draw.rounded_rectangle([(160, h - 22), (290, h - 17)], radius=3, fill='#64748B')

    img.save(os.path.join(OUTPUT_DIR, "mockup_mobile_lockscreen.png"))
    print("Created mockup_mobile_lockscreen.png cleanly")

# 6. MOBILE LIVE APP MOCKUP
def create_mobile_live_app_mockup():
    w, h = 450, 850
    img = Image.new('RGB', (w, h), color='#0F172A')
    draw = ImageDraw.Draw(img)

    f_top = get_font(12, bold=True)
    f_badge = get_font(11, bold=True)
    f_body = get_font(10.5, bold=False)
    f_small = get_font(9.5, bold=False)
    f_btn = get_font(12, bold=True)

    draw.rounded_rectangle([(6, 6), (w - 6, h - 6)], radius=36, outline='#334155', width=5)
    draw.rounded_rectangle([(160, 18), (290, 44)], radius=13, fill='#000000')

    draw.rectangle([(10, 52), (w - 10, 95)], fill='#1E293B')
    draw.text((25, 65), "← Olay Detayı & Canlı Yayın", font=f_top, fill='#FFFFFF')
    draw.rounded_rectangle([(350, 62), (425, 87)], radius=5, fill='#DC2626')
    draw.text((362, 66), "● CANLI", font=f_badge, fill='#FFFFFF')

    draw.rectangle([(20, 110), (w - 20, 360)], fill='#020617', outline='#00E5FF', width=2)
    draw.rectangle([(150, 140), (280, 330)], outline='#00E676', width=2)
    draw.text((155, 145), "person #104 (%94)", font=f_small, fill='#00E676')
    draw.rectangle([(200, 195), (230, 215)], outline='#FF3B30', width=2)
    draw.text((200, 180), "cigarette (%91)", font=f_small, fill='#FF3B30')
    draw.text((30, 340), "CAM_01 | 1080p@28 FPS | WebRTC: 210ms", font=f_small, fill='#38BDF8')

    card_top = 375
    draw.rounded_rectangle([(20, card_top), (w - 20, card_top + 235)], radius=12, fill='#1E293B', outline='#334155', width=1)
    draw.text((35, card_top + 14), "İHLAL METADATA VE DOĞRULAMA", font=f_badge, fill='#38BDF8')
    draw.text((35, card_top + 40), "• Kamera Adı: CAM_01 (B Blok 2. Kat Koridoru)", font=f_body, fill='#E2E8F0')
    draw.text((35, card_top + 65), "• Zaman Damgası: 15.11.2026 - 10:45:12", font=f_body, fill='#E2E8F0')
    draw.text((35, card_top + 90), "• Takip Kimliği: track_id #104", font=f_body, fill='#E2E8F0')
    draw.text((35, card_top + 115), "• Tütün Skoru: 0.91 (YOLOv11 En İyi Öznitelik)", font=f_body, fill='#E2E8F0')
    draw.text((35, card_top + 140), "• Göreceli Y Oranı: 0.38 (İzmarit eşiği <0.85 KABUL)", font=f_body, fill='#00F5D4')
    draw.text((35, card_top + 165), "• Zamansal Doğrulama: 10/10 Kare Kesintisiz", font=f_body, fill='#00F5D4')
    draw.text((35, card_top + 190), "• Cooldown Durumu: Aktif (Kalan: 48 sn)", font=f_body, fill='#FFA726')

    draw.rounded_rectangle([(20, card_top + 250), (w - 20, card_top + 300)], radius=8, fill='#DC2626')
    draw.text((125, card_top + 265), "[!] GÜVENLİK DEVRİYESİNE İLET", font=f_btn, fill='#FFFFFF')

    draw.rounded_rectangle([(20, card_top + 310), (w - 20, card_top + 355)], radius=8, fill='#334155')
    draw.text((140, card_top + 324), "[?] Hatalı Alarm Bildir", font=f_btn, fill='#CBD5E1')

    draw.rounded_rectangle([(160, h - 22), (290, h - 17)], radius=3, fill='#64748B')

    img.save(os.path.join(OUTPUT_DIR, "mockup_mobile_live_app.png"))
    print("Created mockup_mobile_live_app.png cleanly")

# 7. MOBILE TIMELINE MOCKUP
def create_mobile_timeline_mockup():
    w, h = 450, 850
    img = Image.new('RGB', (w, h), color='#0F172A')
    draw = ImageDraw.Draw(img)

    f_top = get_font(12, bold=True)
    f_badge = get_font(10.5, bold=True)
    f_body = get_font(10.5, bold=False)
    f_small = get_font(9.5, bold=False)

    draw.rounded_rectangle([(6, 6), (w - 6, h - 6)], radius=36, outline='#334155', width=5)
    draw.rounded_rectangle([(160, 18), (290, 44)], radius=13, fill='#000000')

    draw.rectangle([(10, 52), (w - 10, 95)], fill='#1E293B')
    draw.text((25, 65), "İhlal Geçmişi & Zaman Tüneli", font=f_top, fill='#FFFFFF')
    draw.text((370, 66), "[FİLTRE]", font=f_badge, fill='#38BDF8')

    draw.rounded_rectangle([(20, 105), (130, 133)], radius=14, fill='#0284C7')
    draw.text((30, 112), "Tüm Kameralar", font=f_small, fill='#FFFFFF')

    draw.rounded_rectangle([(140, 105), (210, 133)], radius=14, fill='#1E293B')
    draw.text((155, 112), "Bugün", font=f_small, fill='#94A3B8')

    draw.rounded_rectangle([(220, 105), (370, 133)], radius=14, fill='#1E293B')
    draw.text((230, 112), "Sadece Yüksek Güven (>%85)", font=f_small, fill='#94A3B8')

    events = [
        ("10:45", "CAM_01 — B Blok 2. Kat Koridoru", "%91", "Doğrulandı (10 Kare)", '#DC2626'),
        ("09:12", "CAM_03 — Merdiven Boşluğu A", "%88", "Doğrulandı (10 Kare)", '#DC2626'),
        ("Dün 17:30", "CAM_04 — Otopark Asansör Önü", "%93", "Doğrulandı (10 Kare)", '#DC2626'),
        ("Dün 14:15", "CAM_01 — B Blok 2. Kat Koridoru", "%86", "İncelendi (Müdahale)", '#F59E0B'),
    ]

    y = 150
    for t_time, t_cam, t_score, t_status, t_col in events:
        draw.rounded_rectangle([(20, y), (w - 20, y + 105)], radius=10, fill='#1E293B', outline='#334155', width=1)
        draw.rounded_rectangle([(32, y + 12), (100, y + 36)], radius=6, fill=t_col)
        draw.text((42, y + 16), t_time, font=f_badge, fill='#FFFFFF')

        draw.text((115, y + 16), t_cam, font=f_body, fill='#E2E8F0')
        draw.text((32, y + 48), f"Tütün Skoru: {t_score}  |  Durum: {t_status}", font=f_small, fill='#94A3B8')
        draw.text((32, y + 74), "[FOTO] İhlal Fotoğrafını ve Kaydı Görüntüle →", font=f_small, fill='#38BDF8')
        y += 120

    draw.rounded_rectangle([(160, h - 22), (290, h - 17)], radius=3, fill='#64748B')

    img.save(os.path.join(OUTPUT_DIR, "mockup_mobile_timeline.png"))
    print("Created mockup_mobile_timeline.png cleanly")

# 8. KPI COMPARISON CHART
def create_kpi_comparison_chart():
    fig, ax = plt.subplots(figsize=(10, 5.5), dpi=200)
    fig.patch.set_facecolor('#0B132B')
    ax.set_facecolor('#0B132B')

    categories = ['Yanlış Alarm (FP)', 'Tespit Doğruluğu\n(mAP@0.5)', 'İşleme Hızı\n(FPS)', 'Uçtan Uca\nGecikme']
    yolo_values = [28.4, 81.2, 11.2, 2.4]
    gokboru_values = [2.1, 95.8, 28.4, 0.48]

    x = [0, 1.2, 2.4, 3.6]
    width = 0.35

    rects1 = ax.bar([i - width/2 for i in x], yolo_values, width, label='Standart YOLO Yaklaşımı', color='#E63946', alpha=0.85)
    rects2 = ax.bar([i + width/2 for i in x], gokboru_values, width, label='GÖKBÖRÜ Doğrulama Motoru', color='#00E5FF', alpha=0.95)

    ax.set_title('Standart YOLO ile GÖKBÖRÜ Doğrulama Motoru Performans Kıyaslaması', fontsize=11, weight='bold', color='#00E5FF', pad=14)
    ax.set_xticks(x)
    ax.set_xticklabels(categories, fontsize=9, color='#FFFFFF', weight='bold')
    ax.tick_params(colors='#94A3B8')
    ax.legend(fontsize=9, facecolor='#16203A', edgecolor='#00E5FF', labelcolor='#FFFFFF')
    ax.grid(axis='y', linestyle='--', alpha=0.2, color='#94A3B8')

    for r in rects1:
        h = r.get_height()
        lbl = f"%{h}" if h > 5 else f"{h}s" if h < 3 else f"{h} FPS"
        ax.annotate(lbl, xy=(r.get_x() + r.get_width()/2, h), xytext=(0, 3), textcoords="offset points", ha='center', va='bottom', fontsize=8, color='#FF8A80')
    for r in rects2:
        h = r.get_height()
        lbl = f"%{h}" if h > 5 else f"{h}s" if h < 3 else f"{h} FPS"
        ax.annotate(lbl, xy=(r.get_x() + r.get_width()/2, h), xytext=(0, 3), textcoords="offset points", ha='center', va='bottom', fontsize=8.5, weight='bold', color='#00F5D4')

    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color('#2D3B55')
    ax.spines['bottom'].set_color('#2D3B55')

    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "chart_kpis_comparison.png"), dpi=200, bbox_inches='tight')
    plt.close()
    print("Created chart_kpis_comparison.png")

if __name__ == "__main__":
    create_architecture_diagram()
    create_relative_y_filter_diagram()
    create_state_machine_diagram()
    create_web_dashboard_mockup()
    create_mobile_lockscreen_mockup()
    create_mobile_live_app_mockup()
    create_mobile_timeline_mockup()
    create_kpi_comparison_chart()
    print("ALL GRAPHICS CREATED WITH ZERO MISSING GLYPHS!")
