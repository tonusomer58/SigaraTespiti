# -*- coding: utf-8 -*-
"""
GÖKBÖRÜ AI — Ders Sunumu Üretici (20 İçerik Slaydı + 2 Örnek Video Slaydı = 22 Slayt)
Gerçek Stage 5 metrikleri, modüler backend/akış/bildirim mimarisi,
React SOC konsolu, Flutter mobil uygulaması ve E2E test sonuçlarıyla birebir uyumludur.
"""

import os
import pptx
from PIL import Image as PILImage
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

# --- RENK PALETİ (Koyu Modern SOC Teması — Yüksek Projeksiyon Kontrastı) ---
C_DARK_BG       = RGBColor(11, 19, 43)     # #0B132B Deep Navy
C_CARD_BG       = RGBColor(20, 30, 56)     # #141E38 Card Navy
C_CARD_BG_ALT   = RGBColor(15, 23, 42)     # #0F172A Slate
C_CYAN_ACCENT   = RGBColor(0, 229, 255)    # #00E5FF Electric Cyan
C_ORANGE_ACCENT = RGBColor(255, 138, 61)   # #FF8A3D Coral/Amber
C_GREEN_ACCENT  = RGBColor(0, 245, 212)    # #00F5D4 Neon Emerald
C_PURPLE_ACCENT = RGBColor(192, 132, 252)  # #C084FC Soft Purple
C_RED_ACCENT    = RGBColor(248, 113, 113)  # #F87171 Alert Red
C_TEXT_WHITE    = RGBColor(248, 250, 252)  # Crisp White
C_TEXT_MUTED    = RGBColor(214, 224, 238)  # Bright Readable Slate
C_BORDER_SUBTLE = RGBColor(55, 78, 122)    # Clear Card Border

FONT_HEADING = "Segoe UI"
FONT_BODY    = "Segoe UI"
TOTAL_SLIDES = 22


def create_presentation():
    prs = pptx.Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    def set_bg(slide, color=C_DARK_BG):
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
        bg.fill.solid()
        bg.fill.fore_color.rgb = color
        bg.line.fill.background()
        return bg

    def add_header(slide, category, title, subtitle=None):
        pill_w = min(9.2, max(3.8, len(category) * 0.135 + 0.6))
        pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.75), Inches(0.28), Inches(pill_w), Inches(0.34))
        pill.adjustments[0] = 0.35
        pill.fill.solid()
        pill.fill.fore_color.rgb = C_CARD_BG
        pill.line.color.rgb = C_CYAN_ACCENT
        pill.line.width = Pt(1.2)
        tf_p = pill.text_frame
        tf_p.word_wrap = False
        tf_p.margin_top = tf_p.margin_bottom = 0
        tf_p.vertical_anchor = MSO_ANCHOR.MIDDLE
        pp = tf_p.paragraphs[0]
        pp.text = category.upper()
        pp.font.name = FONT_HEADING
        pp.font.size = Pt(10.5)
        pp.font.bold = True
        pp.font.color.rgb = C_CYAN_ACCENT
        pp.alignment = PP_ALIGN.CENTER

        title_box = slide.shapes.add_textbox(Inches(0.75), Inches(0.68), Inches(11.833), Inches(0.90))
        tf = title_box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        p.text = title
        p.font.name = FONT_HEADING
        p.font.size = Pt(24)
        p.font.bold = True
        p.font.color.rgb = C_TEXT_WHITE

        if subtitle:
            p2 = tf.add_paragraph()
            p2.space_before = Pt(3)
            p2.text = subtitle
            p2.font.name = FONT_BODY
            p2.font.size = Pt(13)
            p2.font.color.rgb = C_TEXT_MUTED

        line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.75), Inches(1.62), Inches(11.833), Inches(0.02))
        line.fill.solid()
        line.fill.fore_color.rgb = C_BORDER_SUBTLE
        line.line.fill.background()

    def add_footer(slide, idx):
        fb = slide.shapes.add_textbox(Inches(0.75), Inches(7.04), Inches(10.5), Inches(0.32))
        tf = fb.text_frame
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        p.text = "GÖKBÖRÜ TAKIMI  |  Gerçek Zamanlı Tütün Tespiti ve Erken Uyarı Sistemi"
        p.font.name = FONT_BODY
        p.font.size = Pt(10.5)
        p.font.color.rgb = RGBColor(168, 182, 204)

        nb = slide.shapes.add_textbox(Inches(11.25), Inches(7.04), Inches(1.333), Inches(0.32))
        tn = nb.text_frame
        tn.margin_left = tn.margin_top = tn.margin_right = tn.margin_bottom = 0
        pn = tn.paragraphs[0]
        pn.text = f"{idx} / {TOTAL_SLIDES}"
        pn.font.name = FONT_HEADING
        pn.font.size = Pt(11)
        pn.font.bold = True
        pn.font.color.rgb = C_CYAN_ACCENT
        pn.alignment = PP_ALIGN.RIGHT

    def add_card(
        slide, left, top, width, height,
        title=None, body_lines=None,
        border_color=C_BORDER_SUBTLE, bg_color=C_CARD_BG,
        title_color=C_CYAN_ACCENT, font_size=14.5, title_size=16.0, space_pt=7.0,
    ):
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        card.adjustments[0] = 0.04 if width.inches > 4.5 else 0.06
        card.fill.solid()
        card.fill.fore_color.rgb = bg_color
        card.line.color.rgb = border_color
        card.line.width = Pt(1.4)

        tf = card.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.TOP
        tf.margin_left = Inches(0.22)
        tf.margin_right = Inches(0.22)
        tf.margin_top = Inches(0.20)
        tf.margin_bottom = Inches(0.14)

        has_content = False
        if title:
            p = tf.paragraphs[0]
            p.text = title
            p.font.name = FONT_HEADING
            p.font.size = Pt(title_size)
            p.font.bold = True
            p.font.color.rgb = title_color
            p.space_after = Pt(8)
            has_content = True

        if body_lines:
            for i, line_text in enumerate(body_lines):
                p = tf.paragraphs[0] if (not has_content and i == 0) else tf.add_paragraph()
                if has_content or i > 0:
                    p.space_before = Pt(space_pt if line_text else 2.0)

                cpos = line_text.find(": ")
                if 0 < cpos <= 46 and (line_text.startswith(("• ", "★ ", "1. ", "2. ", "3. ", "4. ", "5. ", "İP-", "R1", "R2", "R3", "R4")) or " | " in line_text[:cpos]):
                    r_bold = p.add_run()
                    r_bold.text = line_text[: cpos + 2]
                    r_bold.font.name = FONT_BODY
                    r_bold.font.size = Pt(font_size)
                    r_bold.font.bold = True
                    r_bold.font.color.rgb = title_color if line_text.startswith("★") else C_TEXT_WHITE

                    r_rest = p.add_run()
                    r_rest.text = line_text[cpos + 2 :]
                    r_rest.font.name = FONT_BODY
                    r_rest.font.size = Pt(font_size)
                    r_rest.font.bold = False
                    r_rest.font.color.rgb = C_TEXT_MUTED
                else:
                    p.text = line_text
                    p.font.name = FONT_BODY
                    p.font.size = Pt(font_size)
                    if line_text.startswith(("★", "[", "1.", "2.", "3.", "4.", "5.")):
                        p.font.color.rgb = C_TEXT_WHITE
                        p.font.bold = True
                    elif line_text.startswith("•"):
                        p.font.color.rgb = C_TEXT_WHITE
                    else:
                        p.font.color.rgb = C_TEXT_MUTED
                has_content = True
        return card

    def add_fitted_picture(slide, img_path, left, top, max_w, max_h, border_color=None):
        if not os.path.exists(img_path):
            return None
        with PILImage.open(img_path) as im:
            iw, ih = im.size
        box_w = max_w.inches
        box_h = max_h.inches
        scale = min(box_w / max(1, iw), box_h / max(1, ih))
        draw_w = iw * scale
        draw_h = ih * scale
        pos_x = left.inches + (box_w - draw_w) / 2.0
        pos_y = top.inches + (box_h - draw_h) / 2.0
        if border_color is not None:
            frame = slide.shapes.add_shape(
                MSO_SHAPE.ROUNDED_RECTANGLE,
                Inches(pos_x - 0.03),
                Inches(pos_y - 0.03),
                Inches(draw_w + 0.06),
                Inches(draw_h + 0.06),
            )
            frame.adjustments[0] = 0.02
            frame.fill.solid()
            frame.fill.fore_color.rgb = C_CARD_BG_ALT
            frame.line.color.rgb = border_color
            frame.line.width = Pt(1.2)
        return slide.shapes.add_picture(img_path, Inches(pos_x), Inches(pos_y), width=Inches(draw_w), height=Inches(draw_h))

    # =========================================================================
    # SLIDE 1: KAPAK
    # =========================================================================
    s1 = prs.slides.add_slide(blank_layout)
    set_bg(s1, C_DARK_BG)
    if os.path.exists("presentation_assets/ai_hero_soc.jpg"):
        s1.shapes.add_picture("presentation_assets/ai_hero_soc.jpg", Inches(0), Inches(0), width=Inches(13.333), height=Inches(7.5))

    hero = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.75), Inches(0.65), Inches(11.833), Inches(3.55))
    hero.adjustments[0] = 0.035
    hero.fill.solid()
    hero.fill.fore_color.rgb = C_DARK_BG
    hero.line.color.rgb = C_CYAN_ACCENT
    hero.line.width = Pt(1.8)
    htf = hero.text_frame
    htf.word_wrap = True
    htf.margin_left = htf.margin_right = Inches(0.5)
    htf.margin_top = Inches(0.35)

    p0 = htf.paragraphs[0]
    p0.text = "YAZILIM ANALİZİ VE TASARIMI DERSİ PROJE SUNUMU  •  GÖKBÖRÜ TAKIMI"
    p0.font.name = FONT_HEADING
    p0.font.size = Pt(14)
    p0.font.bold = True
    p0.font.color.rgb = C_CYAN_ACCENT

    p1 = htf.add_paragraph()
    p1.space_before = Pt(12)
    p1.text = "Kamusal ve Kapalı Alanlarda Derin Öğrenme Tabanlı\nGerçek Zamanlı Tütün Tespiti ve Erken Uyarı Sistemi"
    p1.font.name = FONT_HEADING
    p1.font.size = Pt(27)
    p1.font.bold = True
    p1.font.color.rgb = C_TEXT_WHITE

    p2 = htf.add_paragraph()
    p2.space_before = Pt(14)
    p2.text = "YOLO11m (Stage 5)  •  ByteTrack  •  Göreceli-Y Filtresi  •  FastAPI & MediaMTX  •  React SOC  •  Flutter"
    p2.font.name = FONT_BODY
    p2.font.size = Pt(13.5)
    p2.font.bold = True
    p2.font.color.rgb = C_GREEN_ACCENT

    members = [
        ("Ömer Tonus", "Proje Yürütücüsü & AI Lead", "[İP-1 & İP-2]", "YOLO11 Stage 5, Göreceli-Y & ByteTrack", C_CYAN_ACCENT),
        ("Melih Başaran", "Backend & Stream Lead", "[İP-3 & İP-4]", "FastAPI, MediaMTX, TensorRT & Bildirim", C_GREEN_ACCENT),
        ("Emirhan Koç", "Web Yönetim Paneli Lead", "[İP-5]", "React SOC Konsolu & Akıllı Başlatıcı", C_ORANGE_ACCENT),
        ("Burak Akdemir", "Mobil Uygulama Lead", "[İP-6]", "Flutter Saha Uygulaması & /mobile", C_PURPLE_ACCENT),
    ]
    for idx, (m_name, m_role, m_ip, m_focus, m_col) in enumerate(members):
        add_card(
            s1, Inches(0.75 + idx * 3.01), Inches(4.48), Inches(2.80), Inches(2.35),
            title=m_name,
            body_lines=[m_role, m_ip, m_focus],
            border_color=m_col,
            title_color=m_col,
            font_size=12.8,
            title_size=16.5,
            space_pt=6.0,
        )
    add_footer(s1, 1)

    # =========================================================================
    # SLIDE 2: PROBLEM TANIMI VE ENDÜSTRİYEL / YASAL İHTİYAÇ
    # =========================================================================
    s2 = prs.slides.add_slide(blank_layout)
    set_bg(s2, C_DARK_BG)
    add_header(
        s2, "BÖLÜM 1: PROBLEM VE GEREKÇE",
        "Kapalı ve Kamusal Alanlarda Tütün Tespiti İhtiyacı",
        "Mevzuat boşluğu, kısa tüketim süresi ve endüstriyel tesislerdeki yangın tehdidi",
    )
    add_card(
        s2, Inches(0.75), Inches(1.82), Inches(5.75), Inches(5.00),
        title="Saha Denetim Açmazı ve Mevzuat",
        body_lines=[
            "• 4207 & 5727 Sayılı Kanunlar: Hastane, okul, AVM ve kamu binalarında tütün tüketimi yasaktır.",
            "• Geç Müdahale Sorunu: Sigara içimi 2–3 dk sürerken güvenlik ihbara geç ulaşır.",
            "• Duman Sensörü Kısıtı: Yüksek tavanlarda duman dağılır, kimlik kanıtı oluşmaz.",
            "★ Temel Amaç: Anlık görsel tespit ile yüksek çözünürlüklü dijital kanıt üretmek.",
        ],
        border_color=C_CYAN_ACCENT,
        font_size=14.8,
        space_pt=11.0,
    )
    add_card(
        s2, Inches(6.80), Inches(1.82), Inches(5.78), Inches(2.25),
        title="Endüstriyel Tesisler ve İSG Riski",
        body_lines=[
            "• Yanıcı ve Kimyasal Alanlar: Kör noktadaki tek bir sigara yangın/patlama riski doğurur.",
            "• Mevcut CCTV Dönüşümü: Ek sensör maliyeti olmadan kameralara yapay zekâ kazandırılır.",
        ],
        border_color=C_ORANGE_ACCENT,
        title_color=C_ORANGE_ACCENT,
        font_size=14.2,
        space_pt=8.0,
    )
    add_fitted_picture(s2, "presentation_assets/ai_industrial_fire.jpg", Inches(6.80), Inches(4.22), Inches(5.78), Inches(2.60), border_color=C_BORDER_SUBTLE)
    add_footer(s2, 2)

    # =========================================================================
    # SLIDE 3: TEKNOLOJİK ZORLUKLAR VE GÖKBÖRÜ HİPOTEZİ
    # =========================================================================
    s3 = prs.slides.add_slide(blank_layout)
    set_bg(s3, C_DARK_BG)
    add_header(
        s3, "BÖLÜM 1: TEKNİK ÇÖZÜM VE ÖZGÜN DEĞER",
        "Klasik Modellerin Yanılgısı ve GÖKBÖRÜ Çözümü",
        "Sahadaki yanlış alarmları uzamsal ve zamansal filtrelerle ortadan kaldırmak",
    )
    add_card(
        s3, Inches(0.75), Inches(1.82), Inches(5.75), Inches(5.00),
        title="Standart Modeller Neden Yanılır?",
        body_lines=[
            "• Zemin İzmaritleri: Sadece sigara arayan modeller yerdeki izmarite sürekli sahte alarm üretir.",
            "• Benzer Çeldiriciler: Yüze yakın telefon, kalem, kahve bardağı ve IR parlamalar sigara sanılır.",
            "• Kalabalık Karmaşası: Yan yana yürüyen yayalarda gerçek içiciyi ayırt etmek zordur.",
            "★ Alarm Yorgunluğu: Sürekli yanlış uyarı veren sistemler operatörlerce kapatılır.",
        ],
        border_color=C_ORANGE_ACCENT,
        title_color=C_ORANGE_ACCENT,
        font_size=14.5,
        space_pt=10.5,
    )
    add_card(
        s3, Inches(6.80), Inches(1.82), Inches(5.78), Inches(5.00),
        title="GÖKBÖRÜ Çift Aşamalı Çözüm",
        body_lines=[
            "1. Çift Sınıflı YOLO11m: İnsan ve sigarayı 800px detayında gece/IR verisiyle birlikte tanır.",
            "2. Göreceli-Y + 1-to-1 Eşleme: Ayak/zemin bölgesini eler, sigarayı tek sahibine bağlar.",
            "3. ByteTrack + 10 Kare FSM: Anlık paraziti eler, 60 sn spam korumasıyla kesin alarm üretir.",
            "★ 532 Test Görseli Sonucu: %98.7 Alarm Keskinliği  |  %1.07 Yanlış Alarm.",
        ],
        border_color=C_GREEN_ACCENT,
        title_color=C_GREEN_ACCENT,
        font_size=14.5,
        space_pt=10.5,
    )
    add_footer(s3, 3)

    # =========================================================================
    # SLIDE 4: SİSTEM NASIL ÇALIŞIR? — SADE 4 ADIMLI AKIŞ
    # =========================================================================
    s4 = prs.slides.add_slide(blank_layout)
    set_bg(s4, C_DARK_BG)
    add_header(
        s4, "BÖLÜM 2: SİSTEM MİMARİSİ",
        "Sistem Nasıl Çalışır? — 4 Adımlı Akış",
        "Kameradan görüntü alınır, yapay zekâ doğrular, sunucu kanıtlar ve ekibe anında bildirir",
    )

    arch_steps = [
        (
            "1. Görüntü Alımı",
            C_CYAN_ACCENT,
            [
                "• Mevcut CCTV (RTSP)",
                "• Telefon Kamerası",
                "• Dahili WebCam",
                "• Kayıtlı Video",
                "★ Her kaynaktan canlı görüntü alınır.",
            ],
        ),
        (
            "2. Yapay Zekâ",
            C_GREEN_ACCENT,
            [
                "• Kişi + Sigara Tespiti (YOLO11m)",
                "• İzmarit Eleme (Göreceli-Y)",
                "• 10 Kare Onayı (ByteTrack)",
                "★ Sadece gerçek içici doğrulanır.",
            ],
        ),
        (
            "3. Sunucu & Kayıt",
            C_ORANGE_ACCENT,
            [
                "• Veritabanı Kaydı (FastAPI + DB)",
                "• Otomatik MP4 Delil Klibi",
                "• Suçlu Portre Kırpımı",
                "★ Kanıt paketi anında arşivlenir.",
            ],
        ),
        (
            "4. Anlık Uyarı",
            C_PURPLE_ACCENT,
            [
                "• Web SOC Paneli (Canlı Alarm)",
                "• Mobil Uygulama (Kilit Ekranı)",
                "• Telegram Bot (Tek Tık Onay)",
                "★ Güvenlik ekibi anında uyarılır.",
            ],
        ),
    ]

    step_w = 2.65
    step_gap = 0.41
    step_top = 1.90
    step_h = 3.55
    for idx, (st_title, st_col, st_lines) in enumerate(arch_steps):
        sx = 0.75 + idx * (step_w + step_gap)
        add_card(
            s4, Inches(sx), Inches(step_top), Inches(step_w), Inches(step_h),
            title=st_title,
            body_lines=st_lines,
            border_color=st_col,
            title_color=st_col,
            font_size=13.0,
            title_size=15.5,
            space_pt=8.0,
        )
        if idx < 3:
            arr_x = sx + step_w + 0.065
            arr = s4.shapes.add_shape(
                MSO_SHAPE.RIGHT_ARROW,
                Inches(arr_x), Inches(step_top + step_h / 2.0 - 0.19),
                Inches(0.28), Inches(0.38),
            )
            arr.fill.solid()
            arr.fill.fore_color.rgb = st_col
            arr.line.fill.background()

    add_card(
        s4, Inches(0.75), Inches(5.68), Inches(11.833), Inches(1.18),
        title="Neden Bu Mimari?",
        body_lines=[
            "• Canlı izleme (30 FPS) ile yapay zekâ ayrıştırılmıştır; ekran donmaz, ek sensör gerekmez ve Docker ile tek komutta kurulur.",
        ],
        border_color=C_CYAN_ACCENT,
        title_color=C_CYAN_ACCENT,
        font_size=13.8,
        title_size=14.8,
        space_pt=4.0,
    )
    add_footer(s4, 4)

    # =========================================================================
    # SLIDE 5: VERİ SETİ EVRİMİ (STAGE 1 -> STAGE 5)
    # =========================================================================
    s5 = prs.slides.add_slide(blank_layout)
    set_bg(s5, C_DARK_BG)
    add_header(
        s5, "BÖLÜM 3: YAPAY ZEKÂ VE VERİ SETLERİ",
        "Kullanılan Veri Setleri, Boyutları (3.18 GB) ve Kürasyon",
        "2.34 GB ham kaynak + 3.18 GB aşamalı veri havuzu (47.983 dosya) — Roboflow, Mendeley, HuggingFace & COCO 2017",
    )
    add_fitted_picture(s5, "presentation_assets/diagram_dataset_sources.png", Inches(0.75), Inches(1.80), Inches(11.83), Inches(5.05), border_color=C_BORDER_SUBTLE)
    add_footer(s5, 5)

    # =========================================================================
    # SLIDE 6: GÖRECELİ-Y FİLTRESİ VE KALABALIKTA KİŞİ KIRPMA
    # =========================================================================
    s6 = prs.slides.add_slide(blank_layout)
    set_bg(s6, C_DARK_BG)
    add_header(
        s6, "BÖLÜM 3: UZAMSAL ALGORİTMA",
        "Göreceli-Y İzmarit Filtresi ve Kişi Kırpma",
        "Zemindeki izmaritleri matematiksel eleyip kalabalıkta gerçek içicinin portresini çıkarma",
    )
    add_fitted_picture(s6, "presentation_assets/diagram_relative_y_filter.png", Inches(0.75), Inches(1.80), Inches(8.15), Inches(5.05), border_color=C_BORDER_SUBTLE)
    add_card(
        s6, Inches(9.10), Inches(1.80), Inches(3.48), Inches(5.05),
        title="Üretim Akışı",
        body_lines=[
            "• Zemin Elenir: Yalnızca gövde–baş bandı (-0.05..0.85) kabul edilir.",
            "• 1-to-1 Atama: Kalabalıkta her sigara yalnızca en yakın kişiye bağlanır.",
            "• 3’lü Kanıt Paketi:",
            "  1. Tam sahne ihlal karesi",
            "  2. Büyütülmüş suçlu portresi",
            "  3. Öncesi/sonrası MP4 video klip",
        ],
        border_color=C_GREEN_ACCENT,
        title_color=C_GREEN_ACCENT,
        font_size=13.8,
        title_size=15.5,
        space_pt=9.0,
    )
    add_footer(s6, 6)

    # =========================================================================
    # SLIDE 7: BYTETRACK + KADEMELİ SÖNÜMLEMELİ FSM
    # =========================================================================
    s7 = prs.slides.add_slide(blank_layout)
    set_bg(s7, C_DARK_BG)
    add_header(
        s7, "BÖLÜM 3: ZAMANSAL KARAR MOTORU",
        "ByteTrack Takibi ve Zamansal Karar Motoru",
        "Hareket bulanıklığına dayanıklı kademeli sayaç, 10 ardışık kare teyidi ve 60 sn Cooldown",
    )
    add_fitted_picture(s7, "presentation_assets/diagram_state_machine.png", Inches(0.75), Inches(1.78), Inches(11.83), Inches(3.30), border_color=C_BORDER_SUBTLE)
    add_card(
        s7, Inches(0.75), Inches(5.20), Inches(5.75), Inches(1.68),
        title="Kademeli Sönümleme Avantajı",
        body_lines=[
            "• Anlık bulanıklıkta sayaç sıfırlanmaz, yalnızca 1 azalır (N-1). Gerçek içici kaybolmaz; kısa parazitler 10’a ulaşamaz.",
        ],
        border_color=C_ORANGE_ACCENT,
        title_color=C_ORANGE_ACCENT,
        font_size=13.5,
        title_size=15.0,
        space_pt=4.0,
    )
    add_card(
        s7, Inches(6.80), Inches(5.20), Inches(5.78), Inches(1.68),
        title="Spam ve Bellek Koruması",
        body_lines=[
            "• Tetiklenen kişiye 60 sn Cooldown uygulanır; ekrandan çıkan kimlikler 30 sn sonra bellekten otomatik temizlenir.",
        ],
        border_color=C_CYAN_ACCENT,
        font_size=13.5,
        title_size=15.0,
        space_pt=4.0,
    )
    add_footer(s7, 7)

    # =========================================================================
    # SLIDE 8: CANLI AKIŞ OPTİMİZASYONU VE TENSORRT FP16 (MELİH BAŞARAN)
    # =========================================================================
    s8 = prs.slides.add_slide(blank_layout)
    set_bg(s8, C_DARK_BG)
    add_header(
        s8, "BÖLÜM 4: PERFORMANS MÜHENDİSLİĞİ",
        "Akıcı 30 FPS Yayın ve TensorRT FP16 Hızlandırma",
        "Donmasız canlı kamera deneyimi, sıfır gecikmeli IP Webcam ve 4× GPU çıkarım hız artışı",
    )
    add_card(
        s8, Inches(0.75), Inches(1.82), Inches(5.75), Inches(5.00),
        title="Donmasız Canlı İzleme Mimarisi",
        body_lines=[
            "• Ekran–AI Ayrıştırması: Kamera akışı ~30 FPS akar; tespit kutuları ekranı bekletmeden basılır.",
            "• Sıfır Kuyruklu IP Webcam: Wi-Fi tampon birikmesi boşaltılır, hep en taze kare işlenir.",
            "• Otomatik Delil Klip: İhlal öncesi ve 5 sn sonrası H.264 MP4 olarak kaydedilir.",
        ],
        border_color=C_CYAN_ACCENT,
        font_size=14.8,
        space_pt=12.0,
    )
    add_card(
        s8, Inches(6.80), Inches(1.82), Inches(5.78), Inches(5.00),
        title="GPU Çıkarım Hızı (800×800)",
        body_lines=[
            "• PyTorch FP32: 35.2 FPS (1 kamera).",
            "• ONNX Runtime CUDA: 56.8 FPS (2 kamera — yerel doğrulandı).",
            "• TensorRT FP16: 147.0 FPS (5 kamera — 4.2× hızlı).",
            "★ Batch=4 TensorRT FP16: 281.6 FPS (tek GPU ile 11 kamera).",
        ],
        border_color=C_GREEN_ACCENT,
        title_color=C_GREEN_ACCENT,
        font_size=14.8,
        space_pt=11.0,
    )
    add_footer(s8, 8)

    # =========================================================================
    # SLIDE 9: MODÜLER BACKEND, VERİTABANI & MEDIAMTX (İP 3 — MELİH BAŞARAN)
    # =========================================================================
    s9 = prs.slides.add_slide(blank_layout)
    set_bg(s9, C_DARK_BG)
    add_header(
        s9, "BÖLÜM 4: BACKEND & AKIŞ (İP 3 — MELİH BAŞARAN)",
        "FastAPI Sunucusu, Veritabanı ve MediaMTX Akışı",
        "Güvenli kimlik doğrulama, PostgreSQL/SQLite kalıcılığı ve ultra düşük gecikmeli yayın",
    )
    add_card(
        s9, Inches(0.75), Inches(1.82), Inches(5.75), Inches(5.00),
        title="Backend API & Veritabanı",
        body_lines=[
            "• Modüler REST API: Kamera, ihlal, bildirim, kullanıcı ve akış servisleri + Swagger /docs.",
            "• Çift DB Desteği: Üretimde PostgreSQL 16, yerelde sıfır kurulum SQLite fallback.",
            "• Güvenlik Katmanı: Tuzlu PBKDF2 parola şifreleme ve rol bazlı yetki (ADMIN/OPERATOR).",
        ],
        border_color=C_CYAN_ACCENT,
        font_size=14.8,
        space_pt=12.0,
    )
    add_card(
        s9, Inches(6.80), Inches(1.82), Inches(5.78), Inches(2.35),
        title="MediaMTX Canlı Yayın Sunucusu",
        body_lines=[
            "• WebRTC (<500 ms) & HLS: RTSP kamera yayınını tarayıcı ve mobile anlık dağıtır.",
        ],
        border_color=C_ORANGE_ACCENT,
        title_color=C_ORANGE_ACCENT,
        font_size=14.5,
        space_pt=8.0,
    )
    add_card(
        s9, Inches(6.80), Inches(4.35), Inches(5.78), Inches(2.47),
        title="Docker Compose (6 Servis)",
        body_lines=[
            "• Tek Komutla Kurulum: Postgres, Redis, MediaMTX, API, Celery Worker ve GPU AI servisi.",
        ],
        border_color=C_GREEN_ACCENT,
        title_color=C_GREEN_ACCENT,
        font_size=14.5,
        space_pt=8.0,
    )
    add_footer(s9, 9)

    # =========================================================================
    # SLIDE 10: ÇOK KANALLI BİLDİRİM & KUYRUK (İP 4 — MELİH BAŞARAN)
    # =========================================================================
    s10 = prs.slides.add_slide(blank_layout)
    set_bg(s10, C_DARK_BG)
    add_header(
        s10, "BÖLÜM 4: ÇOK KANALLI BİLDİRİM (İP 4 — MELİH BAŞARAN)",
        "Çok Kanallı Uyarı Sistemi ve Canlı Telegram Botu",
        "WebSocket yayını, etkileşimli Telegram bildirimi, mobil Push ve asenkron Celery kuyruğu",
    )
    add_card(
        s10, Inches(0.75), Inches(1.80), Inches(4.40), Inches(2.42),
        title="1. WebSocket (/ws)",
        body_lines=[
            "• Canlı Telemetri: Her 0.5 sn FPS ve aktif takip sayısı.",
            "• Anlık Uyarı: Yeni ihlal ve hazır klip anında panele düşer.",
        ],
        border_color=C_CYAN_ACCENT,
        font_size=13.4,
        title_size=15.0,
        space_pt=6.0,
    )
    add_card(
        s10, Inches(5.38), Inches(1.80), Inches(4.40), Inches(2.42),
        title="2. Telegram Bot (Canlı Kanıt →)",
        body_lines=[
            "• Zengin İhlal Mesajı: Fotoğraf, zaman, Track ID, güven ve Y_rel.",
            "• Tek Tıkla Müdahale: [İhlali Doğrula] / [Yanlış Alarm] butonları.",
        ],
        border_color=C_ORANGE_ACCENT,
        title_color=C_ORANGE_ACCENT,
        font_size=13.4,
        title_size=15.0,
        space_pt=6.0,
    )
    add_card(
        s10, Inches(0.75), Inches(4.42), Inches(4.40), Inches(2.44),
        title="3. Mobil Push (FCM)",
        body_lines=[
            "• Kilit Ekranı Uyarısı: Saha ekibine görselli öncelikli bildirim.",
            "• Güvenli Çalışma: Anahtar yoksa simülasyon modunda loglanır.",
        ],
        border_color=C_PURPLE_ACCENT,
        title_color=C_PURPLE_ACCENT,
        font_size=13.4,
        title_size=15.0,
        space_pt=6.0,
    )
    add_card(
        s10, Inches(5.38), Inches(4.42), Inches(4.40), Inches(2.44),
        title="4. Celery + Redis Kuyruğu",
        body_lines=[
            "• Kesintisiz Gönderim: Ağ hatasında 5× otomatik yeniden deneme.",
            "• Akıllı Yedek: Redis yoksa bellek içi kuyruk devreye girer.",
        ],
        border_color=C_GREEN_ACCENT,
        title_color=C_GREEN_ACCENT,
        font_size=13.4,
        title_size=15.0,
        space_pt=6.0,
    )
    add_fitted_picture(
        s10,
        "presentation_assets/real_telegram_bot_alert.jpg",
        Inches(10.02), Inches(1.80), Inches(2.56), Inches(5.06),
        border_color=C_ORANGE_ACCENT,
    )
    add_footer(s10, 10)

    # =========================================================================
    # SLIDE 11: REACT WEB SOC KONSOLU & AKTİF ÖĞRENME (İP 5 — EMİRHAN KOÇ)
    # =========================================================================
    s11 = prs.slides.add_slide(blank_layout)
    set_bg(s11, C_DARK_BG)
    add_header(
        s11, "BÖLÜM 5: WEB YÖNETİM PANELİ (İP 5 — EMİRHAN KOÇ)",
        "React Web Konsolu ve Active Learning Döngüsü",
        "Çoklu kamera ızgarası, canlı ayar kontrolü, ihlal arşivi ve model iyileştirme geri bildirimi",
    )
    add_fitted_picture(s11, "presentation_assets/mockup_web_dashboard.png", Inches(0.75), Inches(1.80), Inches(7.35), Inches(5.05), border_color=C_CYAN_ACCENT)
    add_card(
        s11, Inches(8.30), Inches(1.80), Inches(4.28), Inches(5.05),
        title="Operatör Yetenekleri",
        body_lines=[
            "• Çoklu Izgara: 1×1 / 2×2 / 3×3 kamera ve otomatik protokol seçimi.",
            "• Canlı Kontrol: Güven ve kare eşikleri anlık değiştirilir, video test edilir.",
            "• İhlal Arşivi: Tarih/kamera filtresi ve tek tıkla CSV raporlama.",
            "• Active Learning: 'Hatalı Tespit' kareleri yeni eğitime ayrılır.",
        ],
        border_color=C_CYAN_ACCENT,
        font_size=13.8,
        title_size=15.5,
        space_pt=10.0,
    )
    add_footer(s11, 11)

    # =========================================================================
    # SLIDE 12: TEK TIKLA KURULUM VE DAĞITIM (İP 5 — EMİRHAN KOÇ)
    # =========================================================================
    s12 = prs.slides.add_slide(blank_layout)
    set_bg(s12, C_DARK_BG)
    add_header(
        s12, "BÖLÜM 5: DAĞITIM VE BAŞLATICI (İP 5 — EMİRHAN KOÇ)",
        "Tek Tıkla Akıllı Başlatıcı ve Hafif Depo",
        "Kurulum sorunlarını ortadan kaldıran otomatik ortam yöneticisi ve hazır paketleme",
    )
    add_card(
        s12, Inches(0.75), Inches(1.82), Inches(5.75), Inches(5.00),
        title="Akıllı Başlatıcı (launcher.py)",
        body_lines=[
            "• Sıfır Kurulum Sürprizi: Sanal ortamı ve paketleri kurar; GPU PyTorch'u tekrar indirmeden paylaşır.",
            "• Ağ & Port Koruması: Kurumsal proxy hatasını temizler, boş portu açıp tarayıcıyı başlatır.",
            "• 3 Çalışma Modu: Canlı Panel, Tam Backend Sunucusu veya CLI Motoru.",
        ],
        border_color=C_CYAN_ACCENT,
        font_size=14.8,
        space_pt=12.0,
    )
    add_card(
        s12, Inches(6.80), Inches(1.82), Inches(5.78), Inches(5.00),
        title="Klonla ve Çalıştır Paketleme",
        body_lines=[
            "• Hafif Git Deposu: 3.18 GB veri havuzu dışarıda; final best.pt (38.6 MB) ve 3 demo klip depoya dahil.",
            "• Hazır Web Arayüzü: Derlenmiş web varlıkları sayesinde kullanıcıda Node.js kurulumu gerekmez.",
            "• Docker Compose: Üretim ortamı için tek komutla tüm altyapı ayağa kalkar.",
        ],
        border_color=C_GREEN_ACCENT,
        title_color=C_GREEN_ACCENT,
        font_size=14.8,
        space_pt=12.0,
    )
    add_footer(s12, 12)

    # =========================================================================
    # SLIDE 13: EĞİTİM EĞRİLERİ VE 532 TEST GÖRSELİ SONUÇLARI
    # =========================================================================
    s13 = prs.slides.add_slide(blank_layout)
    set_bg(s13, C_DARK_BG)
    add_header(
        s13, "BÖLÜM 6: MODEL BAŞARIMI (STAGE 5)",
        "Stage 5 Eğitim Eğrileri ve 532 Test Sonuçları",
        "251 Pozitif + 281 Zor Negatif görselde nesne tespiti başarımı ve yanlış alarm düşüşü",
    )
    add_fitted_picture(s13, "runs/detect/stage5_video_ir/results.png", Inches(0.75), Inches(1.78), Inches(6.05), Inches(2.90), border_color=C_BORDER_SUBTLE)
    add_fitted_picture(s13, "presentation_assets/chart_kpis_comparison.png", Inches(6.95), Inches(1.78), Inches(5.63), Inches(2.90), border_color=C_BORDER_SUBTLE)

    add_card(
        s13, Inches(0.75), Inches(4.82), Inches(5.75), Inches(2.05),
        title="Stage 3 → Stage 5 Gelişimi",
        body_lines=[
            "• Genel mAP@0.5: 0.864 → 0.874  |  Cigarette: 0.881 → 0.903",
            "• Toplam Eğitim: 55 epoch / ~4.1 saat (Stage 1→5, RTX 4050 GPU).",
        ],
        border_color=C_CYAN_ACCENT,
        font_size=13.8,
        title_size=15.5,
        space_pt=7.0,
    )
    add_card(
        s13, Inches(6.80), Inches(4.82), Inches(5.78), Inches(2.05),
        title="Göreceli-Y Filtresi Katkısı",
        body_lines=[
            "• Alarm Keskinliği: %98.7 Precision (%90.4 Recall).",
            "• Yanlış Alarm (FP): %1.07 (281 zor negatifte yalnızca 3 hata).",
        ],
        border_color=C_GREEN_ACCENT,
        title_color=C_GREEN_ACCENT,
        font_size=13.8,
        title_size=15.5,
        space_pt=7.0,
    )
    add_footer(s13, 13)

    # =========================================================================
    # SLIDE 14: HAM TEST VİDEOLARI VE GERÇEK SAHNE KANITLARI (12/12)
    # =========================================================================
    s14 = prs.slides.add_slide(blank_layout)
    set_bg(s14, C_DARK_BG)
    add_header(
        s14, "BÖLÜM 6: GERÇEK VİDEO DOĞRULAMASI",
        "12 Bağımsız Test Videosunda Gerçek Çıktılar",
        "Eğitimde görülmemiş gündüz kalabalık, gece sokak, IR kabin ve zor negatif videolar",
    )
    add_fitted_picture(s14, "presentation_assets/real_detect_street.jpg", Inches(0.75), Inches(1.80), Inches(5.10), Inches(3.00), border_color=C_CYAN_ACCENT)
    add_fitted_picture(s14, "presentation_assets/real_detect_offender_crop.jpg", Inches(5.98), Inches(1.80), Inches(2.25), Inches(3.00), border_color=C_RED_ACCENT)
    add_fitted_picture(s14, "presentation_assets/real_detect_night.jpg", Inches(8.38), Inches(1.80), Inches(4.20), Inches(3.00), border_color=C_GREEN_ACCENT)

    add_card(
        s14, Inches(0.75), Inches(4.95), Inches(5.75), Inches(1.92),
        title="8/8 Pozitif Video Doğru Alarm",
        body_lines=[
            "• Gece & Gündüz Sokak: 42–47 FPS hızda anında doğru alarm.",
            "• Gece IR Kabin: --stride 2 ile 31.2 FPS hatasız tespit.",
        ],
        border_color=C_CYAN_ACCENT,
        font_size=13.8,
        title_size=15.2,
        space_pt=7.0,
    )
    add_card(
        s14, Inches(6.80), Inches(4.95), Inches(5.78), Inches(1.92),
        title="4/4 Zor Negatif Videoda 0 Hata",
        body_lines=[
            "• Çeldiriciler: Telefon, kahve, kalem, karanlık koridor ve IR el — 0 yanlış alarm.",
            "• Uzak Kişi Yakınlaştırma: Tam boy kampüs videolarında %58–%60 güvenle doğru tespit.",
        ],
        border_color=C_GREEN_ACCENT,
        title_color=C_GREEN_ACCENT,
        font_size=13.8,
        title_size=15.2,
        space_pt=7.0,
    )
    add_footer(s14, 14)

    # =========================================================================
    # SLIDE 15: UÇTAN UCA DOĞRULAMA VE TEST SONUÇLARI
    # =========================================================================
    s15 = prs.slides.add_slide(blank_layout)
    set_bg(s15, C_DARK_BG)
    add_header(
        s15, "BÖLÜM 6: KALİTE GÜVENCE VE DOĞRULAMA",
        "Çok Katmanlı Doğrulama ve Test Sonuçları",
        "Yapay zekâ, backend, web ve mobil katmanlarında uçtan uca entegrasyon güvencesi",
    )
    add_card(
        s15, Inches(0.75), Inches(1.82), Inches(5.75), Inches(5.00),
        title="Gerçekleştirilen Testler (%100 Geçti)",
        body_lines=[
            "1. Yapay Zekâ & Video: 35 Python dosyası temiz; pozitifte kırpım + JSON, negatifte 0 hata.",
            "2. Backend & Güvenlik: Kamera CRUD, şifreli giriş (hatalı parolaya 401) ve bildirim logları geçti.",
            "3. Canlı Yayın & WebSocket: Snapshot, MJPEG, WebCam ve /ws akışı canlı doğrulandı.",
            "4. Web & Mobil: React build (3.54s), Flutter analiz (0 hata) ve 4/4 birim testi geçti.",
        ],
        border_color=C_GREEN_ACCENT,
        title_color=C_GREEN_ACCENT,
        font_size=14.2,
        space_pt=10.5,
    )
    add_card(
        s15, Inches(6.80), Inches(1.82), Inches(5.78), Inches(5.00),
        title="Çözülen Kritik Entegrasyon Sorunları",
        body_lines=[
            "• Mobil–Sunucu Şema Uyumu: WebSocket telemetri/ihlal ayrımı ve durum uçları eşitlendi.",
            "• Klip & Veritabanı Senkronu: Üretilen H.264 klip URL'leri ve telefon yüklemeleri DB'ye bağlandı.",
            "• Güvenlik & SDK Güncelliği: Sabit parola açığı, .local adresleme ve Dart SDK uyumu giderildi.",
        ],
        border_color=C_CYAN_ACCENT,
        font_size=14.2,
        space_pt=12.0,
    )
    add_footer(s15, 15)

    # =========================================================================
    # SLIDE 16: FLUTTER MOBİL UYGULAMA & MOBİL WEB (İP 6 — BURAK AKDEMİR)
    # =========================================================================
    s16 = prs.slides.add_slide(blank_layout)
    set_bg(s16, C_DARK_BG)
    add_header(
        s16, "BÖLÜM 5: MOBİL UYGULAMA & LAN (İP 6 — BURAK AKDEMİR)",
        "Flutter Saha Uygulaması ve Mobil Panel (/mobile)",
        "Kilit ekranından tek tıkla müdahale, suçlu portresi ve çevrimdışı onay senkronizasyonu",
    )
    add_fitted_picture(s16, "presentation_assets/mockup_mobile_lockscreen.png", Inches(0.75), Inches(1.80), Inches(2.55), Inches(5.05), border_color=C_ORANGE_ACCENT)
    add_fitted_picture(s16, "presentation_assets/mockup_mobile_live_app.png", Inches(3.48), Inches(1.80), Inches(2.55), Inches(5.05), border_color=C_CYAN_ACCENT)
    add_card(
        s16, Inches(6.25), Inches(1.80), Inches(6.33), Inches(5.05),
        title="Saha Ekibi Yetenekleri",
        body_lines=[
            "• Kilit Ekranı Deep-Link: Bildirime tıklanınca doğrudan olay detay ekranı açılır.",
            "• Suçlu Portresi & Canlı Kare: Yakın kesit ile 2 dokunuşta müdahale kararı verilir.",
            "• Çevrimdışı Kuyruk (Hive): Kör noktada yapılan onaylar internet gelince gönderilir.",
            "• Nöbet ve Yetki Filtresi: Yalnızca sorumlu olunan kameralar nöbet saatinde bildirilir.",
            "• Kurulumsuz /mobile Paneli: Aynı Wi-Fi’dan telefon tarayıcısı ile kamera bağlanır.",
        ],
        border_color=C_PURPLE_ACCENT,
        title_color=C_PURPLE_ACCENT,
        font_size=13.8,
        title_size=15.5,
        space_pt=8.5,
    )
    add_footer(s16, 16)

    # =========================================================================
    # SLIDE 17: EKİP İŞ PAKETLERİ, RİSK YÖNETİMİ VE KAZANIMLAR
    # =========================================================================
    s17 = prs.slides.add_slide(blank_layout)
    set_bg(s17, C_DARK_BG)
    add_header(
        s17, "BÖLÜM 6: EKİP YÖNETİMİ VE RİSK ANALİZİ",
        "Tamamlanan İş Paketleri ve Risk Yönetimi",
        "Ekip sorumluluk matrisi ve sahadaki teknik risklere karşı uygulanan B planları",
    )
    add_card(
        s17, Inches(0.75), Inches(1.82), Inches(5.75), Inches(5.00),
        title="Ekip İş Paketleri (Tamamlandı)",
        body_lines=[
            "• İP-1 & İP-2 | Ömer Tonus: Stage 1–5 AI, Göreceli-Y, ByteTrack, Kırpma & 30 FPS Akış.",
            "• İP-3 & İP-4 | Melih Başaran: FastAPI ORM, MediaMTX, TensorRT, Telegram/FCM & Docker.",
            "• İP-5 | Emirhan Koç: React SOC Konsolu, Active Learning & Başlatıcı.",
            "• İP-6 | Burak Akdemir: Flutter Mobil Uygulama, Hive Sync & /mobile Paneli.",
        ],
        border_color=C_CYAN_ACCENT,
        font_size=14.2,
        space_pt=10.5,
    )
    add_card(
        s17, Inches(6.80), Inches(1.82), Inches(5.78), Inches(5.00),
        title="Saha Riskleri ve Çözümleri",
        body_lines=[
            "• R1 — Gece / Düşük Işık: Stage 5 CLAHE IR adaptasyonu ile gece kameralarında kararlı tespit.",
            "• R2 — Ağ Kesintisi: Mobilde Hive çevrimdışı kuyruk; sunucuda bellek içi yedekleme.",
            "• R3 — Yüksek Donanım Yükü: 30 FPS ekran ayrıştırması, kare atlama ve TensorRT FP16.",
            "• R4 — Kalabalıkta Hatalı Etiket: 1-to-1 mesafe ataması + büyütülmüş kişi portresi.",
        ],
        border_color=C_ORANGE_ACCENT,
        title_color=C_ORANGE_ACCENT,
        font_size=14.2,
        space_pt=10.5,
    )
    add_footer(s17, 17)

    # =========================================================================
    # SLIDE 18: SWOT ANALİZİ (2x2 MATRİS)
    # =========================================================================
    s18 = prs.slides.add_slide(blank_layout)
    set_bg(s18, C_DARK_BG)
    add_header(
        s18, "BÖLÜM 6: STRATEJİK DEĞERLENDİRME",
        "GÖKBÖRÜ Projesi SWOT Analizi",
        "Projenin güçlü ve zayıf yönleri, saha fırsatları ve teknik/operasyonel tehditler",
    )
    add_card(
        s18, Inches(0.75), Inches(1.80), Inches(5.75), Inches(2.44),
        title="S — Güçlü Yönler (Strengths)",
        body_lines=[
            "• Yüksek Keskinlik: Göreceli-Y + 10 kare FSM ile %98.7 Precision, %1.07 FP.",
            "• Gece & Uzak Uyum: Stage 5 IR eğitimi ve uzak kişi ROI yakınlaştırma.",
            "• Uçtan Uca Yapı: Mevcut CCTV'ye ek sensörsüz Web, Mobil ve Telegram.",
        ],
        border_color=C_GREEN_ACCENT,
        title_color=C_GREEN_ACCENT,
        font_size=12.8,
        title_size=15.0,
        space_pt=5.0,
    )
    add_card(
        s18, Inches(6.80), Inches(1.80), Inches(5.78), Inches(2.44),
        title="W — Zayıf Yönler (Weaknesses)",
        body_lines=[
            "• GPU İhtiyacı: Çoklu yüksek FPS akış için NVIDIA GPU / TensorRT gerekir.",
            "• Kısa & Uzak Anlar: Çok kısa (<0.5 sn) veya kapalı açılarda tespit zorlaşır.",
            "• Model Güncelliği: Yeni e-sigara tipleri için düzenli veri eklemesi gerekir.",
        ],
        border_color=C_ORANGE_ACCENT,
        title_color=C_ORANGE_ACCENT,
        font_size=12.8,
        title_size=15.0,
        space_pt=5.0,
    )
    add_card(
        s18, Inches(0.75), Inches(4.42), Inches(5.75), Inches(2.44),
        title="O — Fırsatlar (Opportunities)",
        body_lines=[
            "• Geniş Pazar: Üniversite, hastane, AVM, fabrika ve yanıcı tesis İSG denetimi.",
            "• Active Learning: Operatör geri bildirimiyle modelin sahada sürekli gelişmesi.",
            "• Edge Dönüşümü: Jetson/TensorRT ile düşük maliyetli akıllı kamera ürünü.",
        ],
        border_color=C_CYAN_ACCENT,
        title_color=C_CYAN_ACCENT,
        font_size=12.8,
        title_size=15.0,
        space_pt=5.0,
    )
    add_card(
        s18, Inches(6.80), Inches(4.42), Inches(5.78), Inches(2.44),
        title="T — Tehditler (Threats)",
        body_lines=[
            "• KVKK & Gizlilik: Kamusal alanda kişi görüntüsü işleme yasal uyum gerektirir.",
            "• Zor Çevre Şartları: Yoğun sis, ters ışık ve düşük kaliteli eski CCTV kameralar.",
            "• Yeni Ürün Formları: Klasik sigaraya benzemeyen gizli/minimal e-sigaralar.",
        ],
        border_color=C_RED_ACCENT,
        title_color=C_RED_ACCENT,
        font_size=12.8,
        title_size=15.0,
        space_pt=5.0,
    )
    add_footer(s18, 18)

    def add_video_frame_placeholder(slide, left, top, width, height, border_color=C_CYAN_ACCENT):
        """Draw video border frame; actual playable H.264 video is injected natively via PowerPoint COM (embed_videos_powerpoint.ps1)."""
        frame = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(left.inches - 0.04),
            Inches(top.inches - 0.04),
            Inches(width.inches + 0.08),
            Inches(height.inches + 0.08),
        )
        frame.adjustments[0] = 0.02
        frame.fill.solid()
        frame.fill.fore_color.rgb = C_CARD_BG_ALT
        frame.line.color.rgb = border_color
        frame.line.width = Pt(1.6)
        return frame

    # =========================================================================
    # SLIDE 19: KVKK GİZLİLİK UYUMU VE GELECEK YOL HARİTASI (BURAK AKDEMİR)
    # =========================================================================
    s19 = prs.slides.add_slide(blank_layout)
    set_bg(s19, C_DARK_BG)
    add_header(
        s19, "BÖLÜM 6: GİZLİLİK VE GELECEK VİZYONU",
        "KVKK Gizlilik Uyumu ve Gelecek Yol Haritası",
        "Kamusal alanda etik veri işleme ilkeleri ve Stage 6+ ürünleştirme planı",
    )
    add_card(
        s19, Inches(0.75), Inches(1.82), Inches(5.75), Inches(5.00),
        title="Güvenlik, KVKK ve Etik Uyum",
        body_lines=[
            "• Yetkili Erişim (RBAC): Kanıt kareleri ve klipler yalnızca yetkili güvenlik ekibine açılır.",
            "• İlgisiz Kişi Gizliliği: Ürün sürümünde sahnedeki diğer yayaların yüzü otomatik bulanıklaştırılır.",
            "• Süreli Arşiv Politikası: İhlal kayıtları kurumsal KVKK süresine göre otomatik temizlenir.",
        ],
        border_color=C_CYAN_ACCENT,
        font_size=14.4,
        space_pt=12.0,
    )
    add_card(
        s19, Inches(6.80), Inches(1.82), Inches(5.78), Inches(5.00),
        title="Sonraki Sürüm Yol Haritası (Stage 6+)",
        body_lines=[
            "• Active Learning Otomasyonu: Operatör 'Hatalı Tespit' kareleriyle model periyodik yeniden eğitilir.",
            "• Yeni Ürün Kapsamı: Minimal pod ve yeni nesil e-sigaralar için ek veri seti genişletilir.",
            "• Edge Cihaz Dağıtımı: NVIDIA Jetson + TensorRT ile yerinde düşük güç tüketimli akıllı kamera.",
        ],
        border_color=C_GREEN_ACCENT,
        title_color=C_GREEN_ACCENT,
        font_size=14.4,
        space_pt=12.0,
    )
    add_footer(s19, 19)

    # =========================================================================
    # SLIDE 20: PROJE KAZANIMLARI, KAYNAKÇA VE KAPANIŞ (BURAK AKDEMİR)
    # =========================================================================
    s20 = prs.slides.add_slide(blank_layout)
    set_bg(s20, C_DARK_BG)
    add_header(
        s20, "BÖLÜM 6: SONUÇ VE KAYNAKÇA",
        "Proje Kazanımları, Temel Kaynakça ve Değerlendirme",
        "Elde edilen mühendislik çıktıları, akademik referanslar ve örnek video geçişi",
    )
    add_card(
        s20, Inches(0.75), Inches(1.82), Inches(5.75), Inches(3.22),
        title="Temel Proje Kazanımları",
        body_lines=[
            "• Yüksek Doğruluk: %98.7 alarm keskinliği ve %1.07 yanlış alarm oranı.",
            "• Gerçek Zamanlı Hız: 30–60 FPS canlı takip ve TensorRT FP16 ile 281.6 FPS.",
            "• Düşük Maliyet: Ek duman sensörü olmadan mevcut CCTV ve telefonlarla çalışır.",
        ],
        border_color=C_GREEN_ACCENT,
        title_color=C_GREEN_ACCENT,
        font_size=13.8,
        space_pt=9.0,
    )
    add_card(
        s20, Inches(6.80), Inches(1.82), Inches(5.78), Inches(3.22),
        title="Temel Akademik ve Teknik Kaynakça",
        body_lines=[
            "[1] Ultralytics YOLO11 — Gerçek Zamanlı Nesne Tespiti",
            "[2] Zhang et al. (2022) — ByteTrack Çoklu Nesne Takibi",
            "[3] Settles (2009) — Active Learning Yaklaşımı",
            "[4] 4207 & 5727 Sayılı Tütün Kontrol Mevzuatı",
            "[5] Roboflow, Mendeley, HuggingFace & COCO 2017",
        ],
        border_color=C_CYAN_ACCENT,
        font_size=13.5,
        space_pt=6.0,
    )

    thanks = s20.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.75), Inches(5.22), Inches(11.833), Inches(1.62))
    thanks.adjustments[0] = 0.08
    thanks.fill.solid()
    thanks.fill.fore_color.rgb = C_CARD_BG
    thanks.line.color.rgb = C_CYAN_ACCENT
    thanks.line.width = Pt(1.6)
    ttf = thanks.text_frame
    ttf.word_wrap = True
    ttf.margin_top = Inches(0.24)
    tp0 = ttf.paragraphs[0]
    tp0.text = "Dinlediğiniz İçin Teşekkür Ederiz  —  Sırada Gerçek Tespit Videoları"
    tp0.font.name = FONT_HEADING
    tp0.font.size = Pt(22)
    tp0.font.bold = True
    tp0.font.color.rgb = C_TEXT_WHITE
    tp0.alignment = PP_ALIGN.CENTER

    tp1 = ttf.add_paragraph()
    tp1.space_before = Pt(10)
    tp1.text = "GÖKBÖRÜ Takımı:  Ömer Tonus  •  Melih Başaran  •  Emirhan Koç  •  Burak Akdemir"
    tp1.font.name = FONT_BODY
    tp1.font.size = Pt(13.5)
    tp1.font.bold = True
    tp1.font.color.rgb = C_GREEN_ACCENT
    tp1.alignment = PP_ALIGN.CENTER

    add_footer(s20, 20)

    # =========================================================================
    # SLIDE 21: ÖRNEK TESPİT VİDEOSU 1 — CANLI KAPALI ALAN TESTİ (DROIDCAM)
    # =========================================================================
    s21 = prs.slides.add_slide(blank_layout)
    set_bg(s21, C_DARK_BG)
    add_header(
        s21, "EK BÖLÜM: ÖRNEK TESPİT VİDEOSU 1",
        "Kapalı Alan Canlı Telefon Kamerası Testi (~60 FPS)",
        "WhatsApp Video 2026-11-23 at 20.57.10.mp4 — Slayta girince otomatik oynar (PowerPoint sunum modunda)",
    )
    add_video_frame_placeholder(s21, Inches(0.75), Inches(1.88), Inches(8.45), Inches(4.75), border_color=C_CYAN_ACCENT)
    add_card(
        s21, Inches(9.45), Inches(1.84), Inches(3.13), Inches(4.83),
        title="Canlı Kapalı Alan Testi",
        body_lines=[
            "• Canlı Akış: Telefon kamerası (DroidCam) üzerinden ~60 FPS gerçek zamanlı tespit.",
            "• Çoklu Kişi Takibi: Aynı karedeki iki kişi ayrı ByteTrack ID'leriyle eşzamanlı izlenir.",
            "• Anlık Durum Geçişi: IDLE → TRACKING → COOLDOWN (10/10) süreci canlı görülür.",
        ],
        border_color=C_CYAN_ACCENT,
        font_size=13.5,
        title_size=15.5,
        space_pt=10.0,
    )
    add_footer(s21, 21)

    # =========================================================================
    # SLIDE 22: ÖRNEK TESPİT VİDEOSU 2 — AÇIK ALAN UZAK KAMPÜS TESTİ
    # =========================================================================
    s22 = prs.slides.add_slide(blank_layout)
    set_bg(s22, C_DARK_BG)
    add_header(
        s22, "EK BÖLÜM: ÖRNEK TESPİT VİDEOSU 2",
        "Açık Alan Uzak Tam Boy Tespit Testi",
        "out_17.24.22.mp4 — Slayta girince otomatik oynar (PowerPoint sunum modunda)",
    )
    add_video_frame_placeholder(s22, Inches(0.75), Inches(1.88), Inches(8.45), Inches(4.75), border_color=C_GREEN_ACCENT)
    add_card(
        s22, Inches(9.45), Inches(1.84), Inches(3.13), Inches(4.83),
        title="Açık Alan Kampüs Testi",
        body_lines=[
            "• Uzak Kişi Yakınlaştırma: Tam boy uzak çekimde Person-ROI zoom ile küçük sigara yakalanır.",
            "• Hızlı Onay: İlk 10 karede (0.3 sn) %58 güvenle kesin ihlal tetiklenir.",
            "• Kesintisiz Takip: Kişi yürürken aynı kimlik (ID:1) ve 60 sn spam koruması sürer.",
        ],
        border_color=C_GREEN_ACCENT,
        title_color=C_GREEN_ACCENT,
        font_size=13.5,
        title_size=15.5,
        space_pt=10.0,
    )
    add_footer(s22, 22)

    # =========================================================================
    # KAYDETME
    # =========================================================================
    primary_file = "GOKBORU_Tutun_Tespiti_Proje_Sunumu_Guncel.pptx"
    secondary_file = "GOKBORU_Tutun_Tespiti_Proje_Sunumu.pptx"

    saved_files = []
    for out_name in (primary_file, secondary_file):
        try:
            prs.save(out_name)
            saved_files.append(out_name)
            print(f"SUCCESS: Saved {out_name} ({len(prs.slides)} slides)")
        except PermissionError:
            print(f"WARNING: {out_name} is open in PowerPoint and could not be overwritten.")

    return saved_files[0] if saved_files else primary_file, len(prs.slides)


if __name__ == "__main__":
    fn, count = create_presentation()
    print(f"Presentation ready: {fn} ({count} slides)")
