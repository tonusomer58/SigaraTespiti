import os
import math
from PIL import Image, ImageDraw, ImageFont

def create_relative_y_filter_diagram():
    W, H = 1800, 1200
    img = Image.new('RGBA', (W, H), (11, 19, 43, 255))
    draw = ImageDraw.Draw(img)

    # Load system fonts
    try:
        font_title = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 36)
        font_subtitle = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 22)
        font_h1 = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 26)
        font_h2 = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 20)
        font_body = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 18)
        font_bold = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 18)
        font_small = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 15)
        font_small_b = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 15)
        font_mono = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 20)
        font_mono_b = ImageFont.truetype("C:/Windows/Fonts/consolab.ttf", 22)
    except:
        font_title = font_subtitle = font_h1 = font_h2 = font_body = font_bold = font_small = font_small_b = font_mono = font_mono_b = ImageFont.load_default()

    # Colors
    c_bg = (11, 19, 43, 255)
    c_card_bg = (19, 31, 56, 255)
    c_card_border = (38, 59, 102, 255)
    c_cyan = (0, 229, 255, 255)
    c_green = (0, 230, 118, 255)
    c_red = (255, 61, 87, 255)
    c_orange = (255, 145, 0, 255)
    c_white = (248, 250, 252, 255)
    c_muted = (148, 163, 184, 255)

    # Subtle background grid lines
    for x in range(0, W, 60):
        draw.line([(x, 0), (x, H)], fill=(16, 28, 58, 120), width=1)
    for y in range(0, H, 60):
        draw.line([(0, y), (W, y)], fill=(16, 28, 58, 120), width=1)

    # Top Header Banner
    draw.rounded_rectangle([40, 30, W - 40, 100], radius=12, fill=(15, 25, 50, 240), outline=c_cyan, width=2)
    # REC dot
    draw.ellipse([65, 55, 85, 75], fill=c_red)
    draw.text((95, 52), "CANLI CCTV ANALİZİ // GÖRECELİ Y İZMARİT FİLTRELEME MOTORU", font=font_title, fill=c_white)
    # Right telemetry tags
    meta_text = "CAM_04 (B-Blok)  |  28.4 FPS [TensorRT FP16]  |  CPU Gecikmesi: 0.18 ms"
    draw.text((W - 680, 58), meta_text, font=font_mono, fill=c_cyan)

    # LEFT PANEL: Camera Viewport (x: 40 to 920, y: 120 to 1160)
    vp_x0, vp_y0, vp_x1, vp_y1 = 40, 120, 920, 1160
    draw.rounded_rectangle([vp_x0, vp_y0, vp_x1, vp_y1], radius=16, fill=(13, 20, 38, 255), outline=(30, 48, 85, 255), width=2)

    # CCTV Viewport Label
    draw.rounded_rectangle([vp_x0 + 20, vp_y0 + 15, vp_x0 + 440, vp_y0 + 50], radius=8, fill=(20, 35, 65, 230), outline=(0, 229, 255, 180), width=1)
    draw.text((vp_x0 + 35, vp_y0 + 21), "KORİDOR GÜVENLİK KAMERASI GÖRÜŞÜ", font=font_small_b, fill=c_cyan)

    # Perspective floor lines
    draw.line([(vp_x0, 850), (vp_x1, 850)], fill=(28, 44, 78, 200), width=2)
    draw.line([(vp_x0 + 100, vp_y1), (vp_x0 + 350, 850)], fill=(22, 36, 66, 180), width=1)
    draw.line([(vp_x1 - 100, vp_y1), (vp_x1 - 350, 850)], fill=(22, 36, 66, 180), width=1)

    # PERSON BOUNDING BOX
    # Bbox: [x: 160, y: 220, w: 460, h: 860]
    p_x0, p_y0, p_w, p_h = 160, 220, 460, 860
    p_x1, p_y1 = p_x0 + p_w, p_y0 + p_h
    split_y = int(p_y0 + p_h * 0.85)  # 220 + 731 = 951 (85% line)

    # Outer person box glow / border
    draw.rounded_rectangle([p_x0, p_y0, p_x1, p_y1], radius=10, fill=None, outline=c_green, width=3)

    # Person Label Badge at top-left of bbox
    draw.rounded_rectangle([p_x0, p_y0 - 36, p_x0 + 260, p_y0], radius=6, fill=c_green)
    draw.text((p_x0 + 12, p_y0 - 30), "person #104  [0.94]", font=font_bold, fill=(10, 20, 30, 255))

    # UPPER 85% ZONE (Active Smoking Zone: 0.00 <= Y_rel <= 0.85)
    # Transparent green/cyan tint
    overlay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ov_draw = ImageDraw.Draw(overlay)
    ov_draw.rectangle([p_x0 + 3, p_y0 + 3, p_x1 - 3, split_y], fill=(0, 230, 118, 32))
    # LOWER 15% ZONE (Foot/Ground Zone: 0.85 < Y_rel <= 1.00)
    ov_draw.rectangle([p_x0 + 3, split_y, p_x1 - 3, p_y1 - 3], fill=(255, 61, 87, 50))
    # Red diagonal stripes in lower 15%
    for stripe_x in range(p_x0 - 50, p_x1 + 50, 25):
        ov_draw.line([(stripe_x, split_y), (stripe_x + 50, p_y1)], fill=(255, 61, 87, 100), width=2)
    img = Image.alpha_composite(img, overlay)
    draw = ImageDraw.Draw(img)

    # 85% Split Line (Dashed Orange Line)
    dash_len = 10
    curr_x = p_x0
    while curr_x < p_x1:
        draw.line([(curr_x, split_y), (min(curr_x + dash_len, p_x1), split_y)], fill=c_orange, width=3)
        curr_x += dash_len * 2

    # Split line tag
    draw.rounded_rectangle([p_x1 + 15, split_y - 18, p_x1 + 250, split_y + 18], radius=6, fill=(25, 35, 60, 240), outline=c_orange, width=1)
    draw.text((p_x1 + 25, split_y - 10), "◄ Y_rel = 0.85 EŞİK HATTI", font=font_small_b, fill=c_orange)

    # Stylized Human Silhouette inside box
    # Head
    head_cx, head_cy, head_r = p_x0 + p_w // 2, p_y0 + 100, 48
    draw.ellipse([head_cx - head_r, head_cy - head_r, head_cx + head_r, head_cy + head_r], fill=(45, 65, 105, 230), outline=(70, 95, 150, 255), width=2)
    # Neck & Torso
    draw.rounded_rectangle([head_cx - 32, head_cy + head_r - 5, head_cx + 32, head_cy + head_r + 25], radius=4, fill=(45, 65, 105, 230))
    draw.rounded_rectangle([head_cx - 90, head_cy + head_r + 25, head_cx + 90, p_y0 + 520], radius=16, fill=(40, 58, 95, 230), outline=(60, 85, 135, 255), width=2)
    # Left Arm (Resting)
    draw.line([(head_cx - 90, head_cy + head_r + 35), (head_cx - 120, p_y0 + 380), (head_cx - 110, p_y0 + 520)], fill=(40, 58, 95, 255), width=28)
    # Right Arm (Raised to Face / Mouth with Cigarette!)
    draw.line([(head_cx + 90, head_cy + head_r + 35), (head_cx + 140, p_y0 + 320), (head_cx + 45, p_y0 + 140)], fill=(40, 58, 95, 255), width=26)
    # Legs down to p_y1
    draw.line([(head_cx - 45, p_y0 + 520), (head_cx - 50, p_y1 - 30)], fill=(32, 48, 80, 255), width=36)
    draw.line([(head_cx + 45, p_y0 + 520), (head_cx + 50, p_y1 - 30)], fill=(32, 48, 80, 255), width=36)
    # Shoes
    draw.ellipse([head_cx - 80, p_y1 - 38, head_cx - 20, p_y1 - 8], fill=(20, 30, 50, 255))
    draw.ellipse([head_cx + 20, p_y1 - 38, head_cx + 80, p_y1 - 8], fill=(20, 30, 50, 255))

    # --- DETECTION 1: ACTIVE CIGARETTE IN HAND/MOUTH (UPPER 85%) ---
    # Box around mouth/hand: x=p_x0+280, y=p_y0+115, w=80, h=55
    c1_x0, c1_y0, c1_w, c1_h = p_x0 + 265, p_y0 + 115, 85, 55
    c1_x1, c1_y1 = c1_x0 + c1_w, c1_y0 + c1_h
    c1_cy = (c1_y0 + c1_y1) // 2
    y_rel_1 = (c1_cy - p_y0) / p_h  # around 0.16

    draw.rectangle([c1_x0, c1_y0, c1_x1, c1_y1], outline=c_red, width=3)
    draw.rectangle([c1_x0, c1_y0 - 24, c1_x0 + 120, c1_y0], fill=c_red)
    draw.text((c1_x0 + 6, c1_y0 - 22), "cigarette: 0.92", font=font_small_b, fill=c_white)
    # Glowing center point
    draw.ellipse([c1_x0 + c1_w//2 - 6, c1_cy - 6, c1_x0 + c1_w//2 + 6, c1_cy + 6], fill=c_orange)

    # Acceptance Callout Bubble to the left
    call1_box = [vp_x0 + 15, p_y0 + 80, p_x0 - 20, p_y0 + 185]
    draw.rounded_rectangle(call1_box, radius=8, fill=(18, 38, 32, 240), outline=c_green, width=2)
    draw.text((call1_box[0] + 12, call1_box[1] + 10), "✓ AKTİF TÜTÜN TESPİTİ", font=font_bold, fill=c_green)
    draw.text((call1_box[0] + 12, call1_box[1] + 35), f"• Bbox İçi: Evet (Kişi Kapsamında)", font=font_small, fill=c_white)
    draw.text((call1_box[0] + 12, call1_box[1] + 58), f"• Y_rel = {y_rel_1:.2f}  (≤ 0.85 Eşik)", font=font_small_b, fill=c_cyan)
    draw.text((call1_box[0] + 12, call1_box[1] + 80), "➔ KARAR: ONAYLANDI (Sayaç +1)", font=font_small_b, fill=c_green)
    # Arrow to detection
    draw.line([(call1_box[2], p_y0 + 135), (c1_x0 - 5, c1_cy)], fill=c_green, width=2)

    # --- DETECTION 2: FLOOR CIGARETTE BUTT IN LOWER 15% (AYAK/ZEMİN) ---
    c2_x0, c2_y0, c2_w, c2_h = p_x0 + 180, p_y1 - 55, 75, 45
    c2_x1, c2_y1 = c2_x0 + c2_w, c2_y0 + c2_h
    c2_cy = (c2_y0 + c2_y1) // 2
    y_rel_2 = (c2_cy - p_y0) / p_h  # around 0.96 > 0.85

    draw.rectangle([c2_x0, c2_y0, c2_x1, c2_y1], outline=c_orange, width=2)
    draw.rectangle([c2_x0, c2_y0 - 22, c2_x0 + 115, c2_y0], fill=c_orange)
    draw.text((c2_x0 + 6, c2_y0 - 20), "cigarette: 0.84", font=font_small_b, fill=(10, 20, 30, 255))
    draw.ellipse([c2_x0 + c2_w//2 - 5, c2_cy - 5, c2_x0 + c2_w//2 + 5, c2_cy + 5], fill=c_red)

    # Rejection Callout Bubble to the left
    call2_box = [vp_x0 + 15, p_y1 - 130, p_x0 - 20, p_y1 - 25]
    draw.rounded_rectangle(call2_box, radius=8, fill=(45, 20, 25, 240), outline=c_red, width=2)
    draw.text((call2_box[0] + 12, call2_box[1] + 10), "✗ ZEMİN İZMARİTİ ELENDİ", font=font_bold, fill=c_red)
    draw.text((call2_box[0] + 12, call2_box[1] + 35), f"• Bbox İçi: Evet (Ayak Bölgesi)", font=font_small, fill=c_white)
    draw.text((call2_box[0] + 12, call2_box[1] + 58), f"• Y_rel = {y_rel_2:.2f}  (> 0.85 Alt Dilim)", font=font_small_b, fill=c_orange)
    draw.text((call2_box[0] + 12, call2_box[1] + 80), "➔ KARAR: ELENDİ (Yoksay)", font=font_small_b, fill=c_red)
    # Arrow to detection
    draw.line([(call2_box[2], p_y1 - 78), (c2_x0 - 5, c2_cy)], fill=c_red, width=2)

    # --- DETECTION 3: ISOLATED GROUND BUTT (OUTSIDE PERSON BBOX) ---
    c3_x0, c3_y0, c3_w, c3_h = 740, 1010, 80, 50
    c3_x1, c3_y1 = c3_x0 + c3_w, c3_y0 + c3_h
    c3_cy = (c3_y0 + c3_y1) // 2

    draw.rectangle([c3_x0, c3_y0, c3_x1, c3_y1], outline=(180, 90, 240, 255), width=2)
    draw.rectangle([c3_x0, c3_y0 - 22, c3_x0 + 115, c3_y0], fill=(180, 90, 240, 255))
    draw.text((c3_x0 + 6, c3_y0 - 20), "cigarette: 0.81", font=font_small_b, fill=(10, 20, 30, 255))

    # Rejection tag for outside butt
    call3_box = [660, 915, 900, 995]
    draw.rounded_rectangle(call3_box, radius=8, fill=(45, 20, 35, 240), outline=(200, 100, 255, 255), width=1)
    draw.text((call3_box[0] + 12, call3_box[1] + 8), "✗ KİŞİ DIŞI STATİK İZMARİT", font=font_small_b, fill=(230, 160, 255, 255))
    draw.text((call3_box[0] + 12, call3_box[1] + 32), "• (Cx, Cy) ∉ person Bbox", font=font_small, fill=c_white)
    draw.text((call3_box[0] + 12, call3_box[1] + 54), "➔ KARAR: ANINDA ELENDİ", font=font_small_b, fill=c_red)
    draw.line([(780, 995), (780, c3_y0 - 25)], fill=(200, 100, 255, 255), width=1)

    # Zone Legend at viewport bottom
    draw.rounded_rectangle([vp_x0 + 20, vp_y1 - 65, vp_x0 + 440, vp_y1 - 20], radius=8, fill=(18, 30, 55, 230), outline=(0, 229, 255, 120), width=1)
    draw.ellipse([vp_x0 + 35, vp_y1 - 48, vp_x0 + 51, vp_y1 - 32], fill=c_green)
    draw.text((vp_x0 + 60, vp_y1 - 48), "Üst %85: Aktif Bölge", font=font_small, fill=c_white)
    draw.ellipse([vp_x0 + 240, vp_y1 - 48, vp_x0 + 256, vp_y1 - 32], fill=c_red)
    draw.text((vp_x0 + 265, vp_y1 - 48), "Alt %15: Ayak/Zemin", font=font_small, fill=c_white)

    # RIGHT PANEL: Mathematical Algorithm & Architecture (x: 950 to 1760)
    rp_x0, rp_y0, rp_x1, rp_y1 = 950, 120, 1760, 1160

    # Card 1: Mathematical Formula Card
    c1_top, c1_bot = 120, 360
    draw.rounded_rectangle([rp_x0, c1_top, rp_x1, c1_bot], radius=14, fill=c_card_bg, outline=c_cyan, width=2)
    draw.text((rp_x0 + 30, c1_top + 20), "1. MATEMATİKSEL NORMALİZASYON FORMÜLÜ", font=font_h1, fill=c_cyan)
    draw.text((rp_x0 + 30, c1_top + 60), "Tespit edilen sigaranın dikey konumu, kişinin boyuna göre normalize edilir:", font=font_body, fill=c_muted)

    # Formula Display Box
    draw.rounded_rectangle([rp_x0 + 30, c1_top + 95, rp_x1 - 30, c1_top + 175], radius=8, fill=(12, 22, 44, 255), outline=(0, 229, 255, 120), width=1)
    draw.text((rp_x0 + 60, c1_top + 115), "Y_rel  =  ( C_y  -  P_ymin )  /  ( P_ymax  -  P_ymin )", font=font_mono_b, fill=(0, 255, 200, 255))
    draw.text((rp_x0 + 60, c1_top + 148), "Burada C_y: Sigara merkez Y koordinatı, [P_ymin, P_ymax]: Kişi dikey sınırları", font=font_small, fill=c_muted)

    draw.text((rp_x0 + 30, c1_top + 195), "Normalize Değer Aralığı:  0.00  ≤  Y_rel  ≤  1.00", font=font_bold, fill=c_white)

    # Card 2: 3-Stage Decision Tree Card
    c2_top, c2_bot = 380, 870
    draw.rounded_rectangle([rp_x0, c2_top, rp_x1, c2_bot], radius=14, fill=c_card_bg, outline=c_green, width=2)
    draw.text((rp_x0 + 30, c2_top + 20), "2. ÜÇ AŞAMALI FİLTRELEME VE KARAR MODELİ", font=font_h1, fill=c_green)

    rules = [
        ("AŞAMA 1: Geometrik Kapsama (Spatial Inclusion)",
         "(C_x, C_y) noktası herhangi bir person kutusunun içinde mi?",
         "• HAYIR  ➔  Zemin/Masa üzerindeki statik izmarit  ➔  RED (0 ms / Anında Elenir)",
         "• EVET   ➔  Aşama 2'ye aktar (Göreceli Y analizi yapılır)",
         c_cyan),
        ("AŞAMA 2: Alt %15 Ayak Dilimi Kontrolü (Ground Margin)",
         "Y_rel > 0.85 (Kişi kutusunun en alt %15'lik ayak dilimi mi?)",
         "• EVET   ➔  Kişinin bastığı/yanındaki yerde duran izmarit  ➔  RED (Elenir)",
         "• HAYIR  ➔  Aşama 3'e aktar (Aktif dilim onaylandı)",
         c_orange),
        ("AŞAMA 3: Aktif Tütün Teyidi (0.00 ≤ Y_rel ≤ 0.85)",
         "Sigara kişinin baş, göğüs veya el hizasında aktif olarak bulunuyor.",
         "• SONUÇ  ➔  AKTİF TÜTÜN KULLANIMI KABUL EDİLDİ!",
         "• EYLEM  ➔  ByteTrack takipçisine gönder, 'İhlal Sayacı +1' artır.",
         c_green)
    ]

    curr_y = c2_top + 65
    for r_title, r_desc, r_out1, r_out2, r_col in rules:
        draw.rounded_rectangle([rp_x0 + 25, curr_y, rp_x1 - 25, curr_y + 135], radius=10, fill=(14, 25, 48, 255), outline=r_col, width=1)
        draw.text((rp_x0 + 40, curr_y + 12), r_title, font=font_h2, fill=r_col)
        draw.text((rp_x0 + 40, curr_y + 40), r_desc, font=font_body, fill=c_white)
        draw.text((rp_x0 + 40, curr_y + 68), r_out1, font=font_bold if "RED" in r_out1 else font_body, fill=c_red if "RED" in r_out1 else c_white)
        draw.text((rp_x0 + 40, curr_y + 95), r_out2, font=font_bold if "KABUL" in r_out2 or "EYLEM" in r_out2 else font_body, fill=c_green if "KABUL" in r_out2 or "EYLEM" in r_out2 else c_cyan)
        curr_y += 155

    # Card 3: Key Performance & System Benefits
    c3_top, c3_bot = 890, 1160
    draw.rounded_rectangle([rp_x0, c3_top, rp_x1, c3_bot], radius=14, fill=c_card_bg, outline=(255, 145, 0, 255), width=2)
    draw.text((rp_x0 + 30, c3_top + 18), "3. TEKNİK KAZANIMLAR VE SİSTEM PERFORMANSI", font=font_h1, fill=c_orange)

    metrics = [
        ("%99.2", "Yalancı Pozitif Eleme", "Yerdeki statik izmaritlerin alarmları sıfırlandı."),
        ("< 0.2 ms", "CPU Karar Gecikmesi", "Karmaşık yapay zeka yerine saf analitik geometri."),
        ("Sıfır", "Ek GPU / Model Yükü", "Poz kestirimi (Pose Estimation) ihtiyacını kaldırdı.")
    ]

    for m_idx, (m_val, m_title, m_desc) in enumerate(metrics):
        box_w = (rp_x1 - rp_x0 - 80) // 3
        b_x0 = rp_x0 + 30 + m_idx * (box_w + 10)
        draw.rounded_rectangle([b_x0, c3_top + 60, b_x0 + box_w, c3_bot - 20], radius=8, fill=(13, 24, 46, 255), outline=(40, 65, 110, 255), width=1)
        draw.text((b_x0 + 15, c3_top + 75), m_val, font=font_title, fill=c_cyan if m_idx != 0 else c_green)
        draw.text((b_x0 + 15, c3_top + 125), m_title, font=font_bold, fill=c_white)
        draw.text((b_x0 + 15, c3_top + 155), m_desc, font=font_small, fill=c_muted)

    out_path = "presentation_assets/diagram_relative_y_filter.png"
    img.save(out_path, "PNG", quality=95)
    print(f"SUCCESS: Relative Y diagram generated at {out_path} ({W}x{H})")

if __name__ == "__main__":
    create_relative_y_filter_diagram()

