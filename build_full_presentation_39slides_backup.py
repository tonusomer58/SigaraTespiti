import os
import sys
import pptx
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

# --- COLOR PALETTE DEFINITIONS ---
C_DARK_BG       = RGBColor(11, 19, 43)     # #0B132B Deep Tech Navy
C_CARD_BG       = RGBColor(24, 33, 58)     # #18213A Dark Slate Card
C_CARD_BG_ALT   = RGBColor(18, 25, 44)     # #12192C Darker Slate
C_CYAN_ACCENT   = RGBColor(0, 229, 255)    # #00E5FF Electric Cyan
C_ORANGE_ACCENT = RGBColor(255, 107, 53)   # #FF6B35 Alert Coral
C_GREEN_ACCENT  = RGBColor(0, 245, 212)    # #00F5D4 Neon Emerald
C_PURPLE_ACCENT = RGBColor(168, 85, 247)   # #A855F7 Purple Accent
C_TEXT_WHITE    = RGBColor(255, 255, 255)  # Crisp White
C_TEXT_MUTED    = RGBColor(148, 163, 184)  # Slate Gray Text
C_BORDER_SUBTLE = RGBColor(45, 60, 95)     # Card Border
C_BORDER_CYAN   = RGBColor(0, 229, 255)    # Card Border Cyan Highlight

FONT_HEADING = "Segoe UI"
FONT_BODY    = "Segoe UI"

def create_presentation():
    prs = pptx.Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # --- HELPER: Set Dark Slide Background ---
    def set_slide_background(slide, color=C_DARK_BG):
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
        bg.fill.solid()
        bg.fill.fore_color.rgb = color
        bg.line.fill.background()
        return bg

    # --- HELPER: Slide Header (Responsive & Clean) ---
    def add_header(slide, category, title, subtitle=None):
        # Category Pill
        pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(0.38), Inches(3.2), Inches(0.32))
        pill.adjustments[0] = 0.25
        pill.fill.solid()
        pill.fill.fore_color.rgb = C_CARD_BG
        pill.line.color.rgb = C_CYAN_ACCENT
        pill.line.width = Pt(1)
        tf_pill = pill.text_frame
        tf_pill.word_wrap = True
        tf_pill.margin_top = tf_pill.margin_bottom = 0
        p_pill = tf_pill.paragraphs[0]
        p_pill.text = category.upper()
        p_pill.font.name = FONT_HEADING
        p_pill.font.size = Pt(9.5)
        p_pill.font.bold = True
        p_pill.font.color.rgb = C_CYAN_ACCENT
        p_pill.alignment = PP_ALIGN.CENTER

        # Title Box
        title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.74), Inches(11.733), Inches(0.8))
        tf = title_box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        p.text = title
        p.font.name = FONT_HEADING
        p.font.size = Pt(21)
        p.font.bold = True
        p.font.color.rgb = C_TEXT_WHITE

        if subtitle:
            p2 = tf.add_paragraph()
            p2.space_before = Pt(3)
            p2.text = subtitle
            p2.font.name = FONT_BODY
            p2.font.size = Pt(11)
            p2.font.color.rgb = C_TEXT_MUTED

        # Accent Underline Line
        line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.58), Inches(11.733), Inches(0.02))
        line.fill.solid()
        line.fill.fore_color.rgb = C_BORDER_SUBTLE
        line.line.fill.background()

    # --- HELPER: Slide Footer (Non-overlapping) ---
    def add_footer(slide, current_slide, total_slides=39):
        footer_box = slide.shapes.add_textbox(Inches(0.8), Inches(7.05), Inches(10.0), Inches(0.32))
        tf = footer_box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        p.text = "GÖKBÖRÜ TAKIMI  |  Tütün Kullanımı Erken Uyarı Sistemi"
        p.font.name = FONT_BODY
        p.font.size = Pt(9)
        p.font.color.rgb = C_TEXT_MUTED

        # Slide number box positioned independently on right
        num_box = slide.shapes.add_textbox(Inches(11.2), Inches(7.05), Inches(1.333), Inches(0.32))
        tf_num = num_box.text_frame
        tf_num.word_wrap = True
        tf_num.margin_left = tf_num.margin_top = tf_num.margin_right = tf_num.margin_bottom = 0
        p_num = tf_num.paragraphs[0]
        p_num.text = f"{current_slide} / {total_slides}"
        p_num.font.name = FONT_HEADING
        p_num.font.size = Pt(9.5)
        p_num.font.bold = True
        p_num.font.color.rgb = C_CYAN_ACCENT
        p_num.alignment = PP_ALIGN.RIGHT

    # --- HELPER: Modern Card Creator (Sleek Border Radius & Padding) ---
    def add_card(slide, left, top, width, height, title=None, body_lines=None, border_color=C_BORDER_SUBTLE, bg_color=C_CARD_BG, title_color=C_CYAN_ACCENT):
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        # Sleek subtle border radius (0.04 for wide cards, 0.06 for narrow cards)
        card.adjustments[0] = 0.04 if width.inches > 4.5 else 0.06
        card.fill.solid()
        card.fill.fore_color.rgb = bg_color
        card.line.color.rgb = border_color
        card.line.width = Pt(1.2)

        tf = card.text_frame
        tf.word_wrap = True
        tf.margin_left = Inches(0.22)
        tf.margin_right = Inches(0.22)
        tf.margin_top = Inches(0.18)
        tf.margin_bottom = Inches(0.15)

        has_content = False
        if title:
            p = tf.paragraphs[0]
            p.text = title
            p.font.name = FONT_HEADING
            p.font.size = Pt(12)
            p.font.bold = True
            p.font.color.rgb = title_color
            p.space_after = Pt(4)
            has_content = True

        if body_lines:
            for i, line_text in enumerate(body_lines):
                if not has_content and i == 0:
                    p = tf.paragraphs[0]
                else:
                    p = tf.add_paragraph()
                    p.space_before = Pt(3)
                p.text = line_text
                p.font.name = FONT_BODY
                p.font.size = Pt(10)
                if line_text.startswith("★") or line_text.startswith("• 1") or line_text.startswith("• 2"):
                    p.font.color.rgb = C_TEXT_WHITE
                    p.font.bold = True
                elif line_text.startswith("•"):
                    p.font.color.rgb = C_TEXT_WHITE
                else:
                    p.font.color.rgb = C_TEXT_MUTED
                has_content = True
        return card

    # =========================================================================
    # SLIDE 1: KAPAK (RESPONSIVE HERO WITH ZERO OVERLAP)
    # =========================================================================
    s1 = prs.slides.add_slide(blank_layout)
    set_slide_background(s1, C_DARK_BG)
    if os.path.exists("presentation_assets/ai_hero_soc.jpg"):
        s1.shapes.add_picture("presentation_assets/ai_hero_soc.jpg", Inches(0), Inches(0), width=Inches(13.333), height=Inches(7.5))

    # Top Title Card (Mathematically separated from member cards)
    title_card = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(0.75), Inches(11.733), Inches(3.4))
    title_card.adjustments[0] = 0.035
    title_card.fill.solid()
    title_card.fill.fore_color.rgb = C_DARK_BG
    title_card.line.color.rgb = C_CYAN_ACCENT
    title_card.line.width = Pt(1.5)

    tf = title_card.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.5)
    tf.margin_right = Inches(0.5)
    tf.margin_top = Inches(0.5)
    tf.margin_bottom = Inches(0.3)

    p0 = tf.paragraphs[0]
    p0.text = "YAZILIM ANALİZİ VE TASARIMI DERSİ  •  GÖKBÖRÜ TAKIMI"
    p0.font.name = FONT_HEADING
    p0.font.size = Pt(12)
    p0.font.bold = True
    p0.font.color.rgb = C_CYAN_ACCENT

    p1 = tf.add_paragraph()
    p1.space_before = Pt(12)
    p1.text = "Kamusal ve Kapalı Alanlarda Derin Öğrenme Tabanlı\nGerçek Zamanlı Tütün Kullanımı Tespiti ve Erken Uyarı Sistemi"
    p1.font.name = FONT_HEADING
    p1.font.size = Pt(25)
    p1.font.bold = True
    p1.font.color.rgb = C_TEXT_WHITE

    # 4 Dedicated Member Cards below (Non-overlapping, perfectly centered)
    members_data = [
        ("Ömer Tonus", "Proje Yürütücüsü", "Görüntü İşleme & AI Lead", "YOLOv11 & Derin Öğrenme", C_CYAN_ACCENT),
        ("Melih Başaran", "Araştırmacı", "Backend & Stream Lead", "FastAPI & WebRTC Proxy", C_GREEN_ACCENT),
        ("Emirhan Koç", "Araştırmacı", "Web Yönetim Paneli Lead", "React.js & Çoklu Kamera", C_ORANGE_ACCENT),
        ("Burak Akdemir", "Araştırmacı", "Mobil Uygulama & FCM Lead", "Flutter & FCM Fotoğraflı Alarm", C_PURPLE_ACCENT)
    ]

    for idx, (m_name, m_sub, m_role, m_focus, m_col) in enumerate(members_data):
        left = Inches(0.8 + idx * 2.98)
        top = Inches(4.55)
        width = Inches(2.8)
        height = Inches(2.25)

        m_card = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        m_card.adjustments[0] = 0.06
        m_card.fill.solid()
        m_card.fill.fore_color.rgb = C_CARD_BG
        m_card.line.color.rgb = m_col
        m_card.line.width = Pt(1.5)

        mtf = m_card.text_frame
        mtf.word_wrap = True
        mtf.margin_left = Inches(0.2)
        mtf.margin_right = Inches(0.2)
        mtf.margin_top = Inches(0.22)
        mtf.margin_bottom = Inches(0.15)

        mp0 = mtf.paragraphs[0]
        mp0.text = m_name
        mp0.font.name = FONT_HEADING
        mp0.font.size = Pt(13)
        mp0.font.bold = True
        mp0.font.color.rgb = C_TEXT_WHITE

        mp1 = mtf.add_paragraph()
        mp1.space_before = Pt(3)
        mp1.text = m_sub
        mp1.font.name = FONT_HEADING
        mp1.font.size = Pt(10)
        mp1.font.bold = True
        mp1.font.color.rgb = m_col

        mp2 = mtf.add_paragraph()
        mp2.space_before = Pt(4)
        mp2.text = m_role
        mp2.font.name = FONT_BODY
        mp2.font.size = Pt(9.5)
        mp2.font.color.rgb = C_TEXT_MUTED

        mp3 = mtf.add_paragraph()
        mp3.space_before = Pt(6)
        mp3.text = m_focus
        mp3.font.name = FONT_BODY
        mp3.font.size = Pt(9)
        mp3.font.bold = True
        mp3.font.color.rgb = C_TEXT_WHITE

    # =========================================================================
    # SECTION DIVIDER HELPER (RESPONSIVE, SLEEK, NON-EMPTY)
    # =========================================================================
    def add_section_divider(prs, sec_num, sec_title, sec_desc, agenda_items, current_slide):
        s = prs.slides.add_slide(blank_layout)
        set_slide_background(s, C_DARK_BG)

        # Main Header Card
        h_card = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.0), Inches(11.733), Inches(1.8))
        h_card.adjustments[0] = 0.04
        h_card.fill.solid()
        h_card.fill.fore_color.rgb = C_CARD_BG
        h_card.line.color.rgb = C_CYAN_ACCENT
        h_card.line.width = Pt(1.5)

        htf = h_card.text_frame
        htf.word_wrap = True
        htf.margin_left = Inches(0.4)
        htf.margin_top = Inches(0.25)

        p = htf.paragraphs[0]
        p.text = f"BÖLÜM {sec_num:02d}  |  GENEL BAKIŞ VE AJANDA"
        p.font.name = FONT_HEADING
        p.font.size = Pt(11)
        p.font.bold = True
        p.font.color.rgb = C_CYAN_ACCENT

        p = htf.add_paragraph()
        p.space_before = Pt(4)
        p.text = sec_title
        p.font.name = FONT_HEADING
        p.font.size = Pt(24)
        p.font.bold = True
        p.font.color.rgb = C_TEXT_WHITE

        p = htf.add_paragraph()
        p.space_before = Pt(3)
        p.text = sec_desc
        p.font.name = FONT_BODY
        p.font.size = Pt(11)
        p.font.color.rgb = C_TEXT_MUTED

        # 4-5 Agenda Topic Cards Below
        card_w = Inches(11.733 / len(agenda_items) - 0.15)
        for i, (item_num, item_title, item_desc) in enumerate(agenda_items):
            left = Inches(0.8 + i * (card_w.inches + 0.18))
            top = Inches(3.1)
            c = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, card_w, Inches(3.4))
            c.adjustments[0] = 0.06
            c.fill.solid()
            c.fill.fore_color.rgb = C_CARD_BG_ALT
            c.line.color.rgb = C_BORDER_SUBTLE
            c.line.width = Pt(1)

            ctf = c.text_frame
            ctf.word_wrap = True
            ctf.margin_left = ctf.margin_right = Inches(0.2)
            ctf.margin_top = Inches(0.25)

            p0 = ctf.paragraphs[0]
            p0.text = f"0{i+1}"
            p0.font.name = FONT_HEADING
            p0.font.size = Pt(18)
            p0.font.bold = True
            p0.font.color.rgb = C_CYAN_ACCENT

            p1 = ctf.add_paragraph()
            p1.space_before = Pt(6)
            p1.text = item_title
            p1.font.name = FONT_HEADING
            p1.font.size = Pt(11.5)
            p1.font.bold = True
            p1.font.color.rgb = C_TEXT_WHITE

            p2 = ctf.add_paragraph()
            p2.space_before = Pt(6)
            p2.text = item_desc
            p2.font.name = FONT_BODY
            p2.font.size = Pt(9.5)
            p2.font.color.rgb = C_TEXT_MUTED

        add_footer(s, current_slide)
        return s

    # =========================================================================
    # SLIDE 2: BÖLÜM 1 TRANSITION
    # =========================================================================
    s2 = add_section_divider(prs, 1, 
        "Giriş, Problem Tanımı ve Mevcut Durum Analizi",
        "Yasal zorunluluklar, endüstriyel tehlikeler ve bilgisayarlı görüdeki temel engeller",
        [
            ("1", "Yasal Mevzuat ve Kriz", "4207/5727 sayılı kanunlar ve kamusal denetim boşluğu."),
            ("2", "Endüstriyel Yangın", "Kimyasal ve parlayıcı tesislerde sıfır tolerans ihtiyacı."),
            ("3", "Mevcut Kısıtlar", "Duman dedektörlerinin gecikmesi ve pasif CCTV körlüğü."),
            ("4", "Yalancı Pozitif Sorunu", "Yerdeki izmaritler ve kalem/el hareketi yanılgıları."),
            ("5", "GÖKBÖRÜ Hipotezi", "Göreceli Y ve ByteTrack ile proaktif erken uyarı.")
        ], 2)

    # =========================================================================
    # SLIDE 3: PROBLEM TANIMI
    # =========================================================================
    s3 = prs.slides.add_slide(blank_layout)
    set_slide_background(s3, C_DARK_BG)
    add_header(s3, "BÖLÜM 1: PROBLEM TANIMI", "Kapalı ve Kamusal Alanlarda Tütün Kullanımı ve Denetim Krizi", "Yasal zorunluluklar, insan sağlığı ve denetim mekanizmalarının yapısal tıkanıklıkları")
    
    add_card(s3, Inches(0.8), Inches(1.85), Inches(5.7), Inches(4.9), 
             title="Yasal Mevzuat ve Saha Zorlukları", 
             body_lines=[
                 "• 4207 ve 5727 Sayılı Kanunlar:",
                 "  Türkiye'de eğitim kurumları, hastaneler, AVM'ler, kamu binaları ve toplu taşıma merkezlerinde kapalı alanda tütün tüketimi kesin olarak yasaklanmıştır.",
                 "",
                 "• Fiziksel Güvenlik ve Zabıta Kısıtları:",
                 "  Geniş kampüslerde ve çok katlı binalarda insan gücüyle 7/24 kesintisiz devriye atmak imkânsızdır. İhlaller çoğunlukla kamera kör noktalarında veya personel yokluğunda gerçekleşmektedir.",
                 "",
                 "• Pasif İçicilik ve Halk Sağlığı Tehdidi:",
                 "  Kapalı alanlarda havalandırma yoluyla yayılan tütün dumanı, ortamdaki yüzlerce bireyin sağlığını doğrudan tehdit etmekte ve kurumsal prestij kaybına yol açmaktadır."
             ], border_color=C_CYAN_ACCENT)
    
    add_card(s3, Inches(6.8), Inches(1.85), Inches(5.7), Inches(4.9), 
             title="Sayısal Göstergeler ve İstatistiksel Çarpıklık", 
             body_lines=[
                 "★ %82 Cezai Yaptırım Boşluğu:",
                 "  Mevcut denetim raporlarına göre kapalı alandaki tütün ihlallerinin %82'si ya hiç tespit edilememekte ya da saatler sonra şikayet üzerine fark edilmektedir.",
                 "",
                 "★ 2.4 Dakika Ortalama Tüketim Süresi:",
                 "  Bir sigaranın tüketilip izmaritin atılması ortalama 2-3 dakika sürmektedir. Güvenlik personelinin ihbar alıp intikal etmesi ise ortalama 8-12 dakika sürmektedir.",
                 "",
                 "★ Proaktif Erken Uyarı İhtiyacı:",
                 "  Olay bittikten sonra değil, sigara yakıldığı ilk saniyelerde devreye giren otomatik bir gözetim sistemi kurulmadıkça cezai ve önleyici tedbirler etkisiz kalmaktadır."
             ], border_color=C_ORANGE_ACCENT)
    add_footer(s3, 3)

    # =========================================================================
    # SLIDE 4: ENDÜSTRİYEL YANGIN VE PATLAMA (RESPONSIVE SPLIT)
    # =========================================================================
    s4 = prs.slides.add_slide(blank_layout)
    set_slide_background(s4, C_DARK_BG)
    add_header(s4, "BÖLÜM 1: KRİTİK TEHLİKE", "Endüstriyel Tesislerde Yangın, Patlama ve İSG Riskleri", "Yanıcı ve parlayıcı kimyasalların bulunduğu kritik tesislerde sıfır tolerans gereksinimi")
    
    add_card(s4, Inches(0.8), Inches(1.85), Inches(5.7), Inches(4.8),
             title="Sanayi ve Depolama Tesislerinde Tütün Tehdidi",
             body_lines=[
                 "• Kimyasal Fabrikalar, Petrokimya ve Rafineriler:",
                 "  Uçucu organik bileşiklerin ve gaz kaçaklarının bulunduğu ATEX zonlarında tek bir tütün kıvılcımı saniyeler içinde devasa patlamalara neden olabilmektedir.",
                 "",
                 "• Lojistik Depolar ve Üretim Alanları:",
                 "  Gözden uzak depo koridorlarında gizlice yakılan sigaralar, endüstriyel yangın istatistiklerinde ilk 3 sebep arasında yer almaktadır.",
                 "",
                 "• Ağır Maddi Kayıp ve Can Güvenliği:",
                 "  Bir endüstriyel yangının ortalama maliyeti on milyonlarca doları bulurken, can kayıpları telafisi imkânsız trajedilere yol açmaktadır.",
                 "",
                 "★ Hedef: Tesis içinde sigara ateşlendiği an 'Sıfırıncı Saniyede' güvenlik amirinin telefonuna fotoğraflı uyarı düşürmek."
             ], border_color=C_ORANGE_ACCENT)
    
    if os.path.exists("presentation_assets/ai_industrial_fire.jpg"):
        s4.shapes.add_picture("presentation_assets/ai_industrial_fire.jpg", Inches(6.8), Inches(1.85), width=Inches(5.7), height=Inches(3.18))
        add_card(s4, Inches(6.8), Inches(5.15), Inches(5.7), Inches(1.5),
                 title="Endüstriyel Yangın Erken Uyarı Faktörleri",
                 body_lines=[
                     "• İlk 5 Saniye Kuralı: Kıvılcımın alev almadan önceki kritik penceresi.",
                     "• Duman yayılmadan önce tespit yapılarak yangın felaketi önlenir.",
                     "★ Kimya ve akaryakıt tesislerinde can ve mal kaybını sıfırlayan teknoloji."
                 ], border_color=C_ORANGE_ACCENT)
    add_footer(s4, 4)

    # =========================================================================
    # SLIDE 5: MEVCUT ÇÖZÜMLER VE KISITLARI
    # =========================================================================
    s5 = prs.slides.add_slide(blank_layout)
    set_slide_background(s5, C_DARK_BG)
    add_header(s5, "BÖLÜM 1: TEKNOLOJİK AÇMAZ", "Mevcut Algılama Yöntemleri ve Karşılaşılan Kısıtlar", "Optik duman dedektörleri, pasif CCTV operatörlüğü ve IoT çözümlerinin yetersizlikleri")
    
    add_card(s5, Inches(0.8), Inches(1.85), Inches(3.7), Inches(4.8),
             title="1. Optik Duman Dedektörleri",
             body_lines=[
                 "• Gecikmeli Tepki Süresi:",
                 "  Dumanın tavandaki sensör hücresine ulaşması ve eşik yoğunluğa erişmesi 45-120 saniye sürmektedir.",
                 "",
                 "• Yüksek Tavan ve Rüzgâr:",
                 "  Geniş hollerde duman hava akımıyla dağılmakta, dedektör hiç alarm vermemektedir.",
                 "",
                 "• Kör Noktalar:",
                 "  Yangın çıkmadığı sürece sigara dumanı tavan sensörlerini tetiklemeye yetersiz kalmaktadır."
             ], border_color=C_BORDER_SUBTLE)
    
    add_card(s5, Inches(4.8), Inches(1.85), Inches(3.7), Inches(4.8),
             title="2. Geleneksel CCTV İzleme",
             body_lines=[
                 "• Operatör Dikkat Kaybı:",
                 "  Araştırmalar, 20 dakikalık ekran takibinden sonra insan gözünün hareketlerin %45'ini kaçırdığını kanıtlamaktadır.",
                 "",
                 "• Yüzlerce Kamera, Tek Operatör:",
                 "  50-100 kameralı bir yerleşkede bir kişinin elindeki küçük bir sigarayı insan gözüyle anlık fark etmek olanaksızdır.",
                 "",
                 "• Yalnızca Adli İnceleme:",
                 "  CCTV kayıtları olay bittikten günler sonra sadece geriye dönük delil olarak kullanılabilmektedir."
             ], border_color=C_BORDER_SUBTLE)

    add_card(s5, Inches(8.8), Inches(1.85), Inches(3.7), Inches(4.8),
             title="3. Basit Yapay Zekâ Modelleri",
             body_lines=[
                 "• 'Yerdeki İzmarit' Yanılgısı:",
                 "  Eski AI modelleri yerdeki söndürülmüş izmaritleri 'aktif içici' sanıp yüzlerce asılsız alarm üretir.",
                 "",
                 "• Kalem / Parmak Karışıklığı:",
                 "  Kişinin ağzına götürdüğü kalem, parmak veya kürdan yanlışlıkla sigara olarak etiketlenir.",
                 "",
                 "• Aşırı Alarm Yorgunluğu:",
                 "  Günde 50 kez yanlış alarm çalan bir güvenlik sistemini personel kısa sürede kapatmaktadır."
             ], border_color=C_ORANGE_ACCENT)
    add_footer(s5, 5)

    # =========================================================================
    # SLIDE 6: YALANCI POZİTİF ENGELİ (SPLIT WITH AI CCTV IMAGE)
    # =========================================================================
    s6 = prs.slides.add_slide(blank_layout)
    set_slide_background(s6, C_DARK_BG)
    add_header(s6, "BÖLÜM 1: BİLGİSAYARLI GÖRÜ ZORLUĞU", "Yalancı Pozitif Sorunu: İzmaritler ve El Hareketleri", "GÖKBÖRÜ sisteminin çözmek üzere tasarlandığı en kritik algoritmik darboğaz")
    
    add_card(s6, Inches(0.8), Inches(1.85), Inches(5.7), Inches(4.8),
             title="AI Tespiti Neden Klasik YOLO ile Yürütülemez?",
             body_lines=[
                 "1. Ölçek Farklılığı (Scale Disparity):",
                 "  İnsan bedeni 1080p bir karede 600x300 piksel kaplarken, sigara nesnesi yalnızca 12x4 pikseldir. Bu devasa ölçek farkı standart modellerde aşırı gürültüye yol açar.",
                 "",
                 "2. Yerdeki Statik İzmaritler:",
                 "  Sigara tespiti yapan klasik bir model yerdeki izmariti gördüğünde 'cigarette' alarmı tetikler. Ancak bu kişi tarafından içilmemektedir!",
                 "",
                 "3. Anlık Geçici Parazitler:",
                 "  Biri kaşınırken, telefonla konuşurken veya kalem tutarken tek bir karede sigara benzeri görüntü oluşabilir.",
                 "",
                 "★ GÖKBÖRÜ İnovasyonu: 'Göreceli Y Filtresi' ve '10 Ardışık Kare Doğrulaması' ile sıfıra yakın yalancı pozitif oranı."
             ], border_color=C_CYAN_ACCENT)
    
    if os.path.exists("presentation_assets/ai_cctv_smoking.jpg"):
        s6.shapes.add_picture("presentation_assets/ai_cctv_smoking.jpg", Inches(6.8), Inches(1.85), width=Inches(5.7), height=Inches(3.18))
        add_card(s6, Inches(6.8), Inches(5.15), Inches(5.7), Inches(1.5),
                 title="Gözetleme Kameralarında Görü Zorlukları",
                 body_lines=[
                     "• Yerdeki izmaritler ile aktif içicilerin birbirine karışması.",
                     "• Kalem, kulaklık ve el-yüz temaslarının tek karelik yanlış alarmları.",
                     "★ GÖKBÖRÜ'nün geometrik ve zamansal filtreleri bu sorunu kökten çözer."
                 ], border_color=C_CYAN_ACCENT)
    add_footer(s6, 6)

    # =========================================================================
    # SLIDE 7: GÖKBÖRÜ ÇÖZÜMÜ VE VİZYONU
    # =========================================================================
    s7 = prs.slides.add_slide(blank_layout)
    set_slide_background(s7, C_DARK_BG)
    add_header(s7, "BÖLÜM 1: ÇÖZÜM YAKLAŞIMI", "GÖKBÖRÜ Çözümü ve Vizyonu", "Mevcut CCTV kameralarını yapay zekâ ile otonom denetim ve erken uyarı kalkanına dönüştürmek")
    
    features = [
        ("1. Çift Sınıflı YOLO", "Aynı sahnede person ve cigarette sınıflarını eş zamanlı tespit eden optimize edilmiş derin öğrenme omurgası.", C_CYAN_ACCENT),
        ("2. Göreceli Y Filtresi", "Sigaranın insan kutusu içinde ve ayak/zemin seviyesinin (alt %15) üzerinde olduğunu doğrulayan mekan-uzamsal filtre.", C_GREEN_ACCENT),
        ("3. ByteTrack Takip", "Her insana kalıcı track_id atayarak sahnede yürürken veya dönerken dahi kimlik sürekliliğini koruyan çoklu takip.", C_CYAN_ACCENT),
        ("4. 10 Ardışık Kare Kuralı", "Yalancı alarmları elemek için kesintisiz 10 kare boyunca ihlalin devam ettiğini teyit eden zaman-serisi doğrulama.", C_ORANGE_ACCENT),
        ("5. Gecikmesiz WebRTC", "MediaMTX ile RTSP güvenlik kamerası akışlarını 250 ms altında gecikmeyle web ve mobilde oynatma yeteneği.", C_PURPLE_ACCENT),
        ("6. Fotoğraflı FCM & Telegram", "Olay anında çerçeveli ihlal fotoğrafını anında güvenlik amirinin telefonuna ve web paneline ileten mimari.", C_GREEN_ACCENT)
    ]
    for i, (f_title, f_desc, f_col) in enumerate(features):
        r = i // 3
        c = i % 3
        x = Inches(0.8 + c * 4.0)
        y = Inches(1.85 + r * 2.5)
        add_card(s7, x, y, Inches(3.75), Inches(2.3), title=f_title, body_lines=[f_desc], border_color=f_col)
    add_footer(s7, 7)

    # =========================================================================
    # SLIDE 8: PROJENİN ÖZGÜN DEĞERİ VE HİPOTEZİ
    # =========================================================================
    s8 = prs.slides.add_slide(blank_layout)
    set_slide_background(s8, C_DARK_BG)
    add_header(s8, "BÖLÜM 1: BİLİMSEL VE TEKNOLOJİK YENİLİK", "Projenin Özgün Değeri ve Çözüm Hipotezi", "Mekânsal kapsama filtreleri ve zamansal takip zincirinin sinerjisi")
    
    add_card(s8, Inches(0.8), Inches(1.85), Inches(5.7), Inches(4.8),
             title="Temel Hipotezimiz (Hypothesis)",
             body_lines=[
                 "\"Güvenlik kameralarından alınan video akışlarında, yalnızca nesne tespit modellerine bağımlı kalmak yerine;",
                 "",
                 "1. İnsan kutusu ile sigara kutusu arasındaki mekânsal kapsama (Relative Y-Height) filtresi,",
                 "",
                 "2. ByteTrack tabanlı kimlik sürekliliği ve 10 ardışık kare zamansal doğrulama mekanizması,",
                 "",
                 "birlikte uygulandığında; sistemin yanlış alarm (false-positive) oranı %92'nin üzerinde azalırken, uçtan uca bildirim süresi 1 saniyenin altında kalacaktır.\"",
                 "",
                 "★ Bu hipotez, literatürdeki 'yalnızca yüz algılama' veya 'yalnızca izmarit tespiti' yapan kısıtlı yaklaşımları tamamen aşmaktadır."
             ], border_color=C_CYAN_ACCENT)

    add_card(s8, Inches(6.8), Inches(1.85), Inches(5.7), Inches(4.8),
             title="4 Temel Özgünlük Katmanı",
             body_lines=[
                 "1. Bütünsel İnsan Kutusu (Full-Body Box):",
                 "  Sadece yüze odaklanan modeller uzaktan gelen veya elde aşağıda tutulan sigarayı kaçırır. GÖKBÖRÜ tüm vücudu referans alır.",
                 "",
                 "2. Ayak Seviyesi Kesme Çizgisi (Bottom %15 Filter):",
                 "  Yerdeki izmaritler matematiksel olarak alt %15'lik zemin dilimine düştüğü için anında elenir.",
                 "",
                 "3. Sıfır Ekstra Donanım Maliyeti:",
                 "  Mevcut analog/IP güvenlik kameralarının RTSP akışları kullanılarak kurumlar donanım masrafından kurtarılır.",
                 "",
                 "4. Hiyerarşik Çok Kanallı Uyarı:",
                 "  WebRTC canlı yayın, WebSocket anlık düşümü, Telegram botu ve Firebase fotoğraflı bildirim ile dört koldan müdahale imkânı."
             ], border_color=C_GREEN_ACCENT)
    add_footer(s8, 8)

    # =========================================================================
    # SLIDE 9: BÖLÜM 2 TRANSITION
    # =========================================================================
    s9 = add_section_divider(prs, 2,
        "Yapay Zekâ ve Bilgisayarlı Görü Çekirdeği",
        "Çift sınıflı YOLO eğitimi, geometrik izmarit filtresi ve ByteTrack takip zinciri",
        [
            ("1", "Çift Sınıflı YOLO", "person ve cigarette sınıflarının ortak tespiti."),
            ("2", "Geniş Açı Dinamiği", "Yalnızca yüz yerine bütünsel insan gövdesi odaklanması."),
            ("3", "Göreceli Y Filtresi", "Zemin izmaritlerini eleyen alt %15 ayak seviyesi kuralı."),
            ("4", "ByteTrack Takibi", "Kişi bazlı kalıcı track_id ve kimlik sürekliliği."),
            ("5", "10-Kare & Cooldown", "Kesintisiz 10 kare doğrulaması ve 60 sn alarm susturma.")
        ], 9)

    # =========================================================================
    # SLIDE 10: ÇİFT SINIFLI NESNE TESPİTİ
    # =========================================================================
    s10 = prs.slides.add_slide(blank_layout)
    set_slide_background(s10, C_DARK_BG)
    add_header(s10, "BÖLÜM 2: MODEL EĞİTİMİ", "Çift Sınıflı Nesne Tespiti Modeli: Person ve Cigarette", "Yalnızca sigara aramak yerine insan varlığıyla eşleşen ilişkisel tespit stratejisi")
    
    add_card(s10, Inches(0.8), Inches(1.85), Inches(5.7), Inches(4.8),
             title="Veri Seti Hazırlığı ve Eğitim Detayları",
             body_lines=[
                 "• Veri Seti Çeşitliliği:",
                 "  Farklı ışık koşulları, güvenlik kamerası açıları (kuşbakışı, karşıdan, 45 derece), kapalı koridorlar ve merdiven boşluklarını içeren 8.500 etiketli görsel.",
                 "",
                 "• Çift Sınıflı Mimari:",
                 "  Model 'Class 0: Person' ve 'Class 1: Cigarette' olmak üzere iki sınıfı ortak özellik haritalarından (shared feature backbone) çıkarır.",
                 "",
                 "• Veri Artırma (Data Augmentation):",
                 "  Mosaic augmentation, MixUp, rastgele perspektif bozulmaları, hareket bulanıklığı (motion blur) ve parlaklık oynamaları ile model zorlu kamera şartlarına dayanıklı hale getirilmiştir.",
                 "",
                 "• Transfer Learning ve İnce Ayar:",
                 "  COCO ağırlıkları üzerine transfer learning uygulanmış, özellikle küçük nesne tespiti (small-object detection) için P3 ve P4 feature map ağırlıkları güçlendirilmiştir."
             ], border_color=C_CYAN_ACCENT)

    if os.path.exists("presentation_assets/ai_campus_cctv_detect.jpg"):
        s10.shapes.add_picture("presentation_assets/ai_campus_cctv_detect.jpg", Inches(6.8), Inches(1.85), width=Inches(5.7), height=Inches(3.18))
        add_card(s10, Inches(6.8), Inches(5.15), Inches(5.7), Inches(1.5),
                 title="Eğitim Parametreleri ve Çıktı Metrikleri",
                 body_lines=[
                     "• Person mAP@0.5: %96.4  |  Cigarette mAP@0.5: %88.7",
                     "• Genel Ortalama mAP@0.5: %92.55 (Inference: 640x640, 30 FPS)",
                     "★ İki sınıf sahnede eşzamanlı tespit edilmeden alarm tetiklenmez."
                 ], border_color=C_GREEN_ACCENT)
    else:
        add_card(s10, Inches(6.8), Inches(1.85), Inches(5.7), Inches(4.8),
                 title="Eğitim Parametreleri ve Çıktı Metrikleri",
                 body_lines=[
                     "• Person mAP@0.5: %96.4  |  Cigarette mAP@0.5: %88.7",
                     "• Genel Ortalama mAP@0.5: %92.55 (Inference: 640x640, 30 FPS)",
                     "★ İki sınıf sahnede eşzamanlı tespit edilmeden alarm tetiklenmez."
                 ], border_color=C_GREEN_ACCENT)
    add_footer(s10, 10)

    # =========================================================================
    # SLIDE 11: NEDEN BÜTÜNSEL İNSAN KUTUSU?
    # =========================================================================
    s11 = prs.slides.add_slide(blank_layout)
    set_slide_background(s11, C_DARK_BG)
    add_header(s11, "BÖLÜM 2: UZAMSAL STRATEJİ", "Neden Yalnızca Yüz Bölgesi Değil? Bütünsel İnsan Kutusu", "Literatürdeki 'sadece ağız/yüz algılama' kısıtını kıran geniş açı yaklaşımı")
    
    add_card(s11, Inches(0.8), Inches(1.85), Inches(5.7), Inches(4.8),
             title="Yalnızca Yüz/Baş Bölgesine Odaklanmanın Kısıtları",
             body_lines=[
                 "1. Güvenlik Kamerası Açıları (Geniş Açı ve Yüksek İrtifa):",
                 "  Güvenlik kameraları tavana (3-5 metre yüksekliğe) monte edilir. Bu mesafeden kişinin yüzü yalnızca 30x30 piksel görünür; yüz hatları çözülemez.",
                 "",
                 "2. Elde Tutulan Sigaralar Kaçırılır:",
                 "  Bireyler sigarayı sadece içerken ağzına götürür. Ancak sigara içerken zamanın %85'inde el bel/göğüs hizasında veya aşağıda beklemektedir.",
                 "",
                 "3. Sırtı Dönük Şahıslar:",
                 "  Kişi kameraya sırtını döndüğünde yüz tamamen kaybolur; klasik yüz tanıma sistemleri tespiti anında kaybeder."
             ], border_color=C_ORANGE_ACCENT)

    add_card(s11, Inches(6.8), Inches(1.85), Inches(5.7), Inches(4.8),
             title="GÖKBÖRÜ Bütünsel İnsan Kutusu Yaklaşımı",
             body_lines=[
                 "1. Baş-Ayak Bütünlüğü:",
                 "  YOLO insan bedenini başından ayak parmaklarına kadar tek ve sağlam bir dikdörtgen (Person Bounding Box) içine alır.",
                 "",
                 "2. El ve Beden Hareketlerini Kapsama:",
                 "  Sigara ağızda, göğüs hizasında veya elde tutulurken daima bu insan kutusunun sınırları içinde kalır.",
                 "",
                 "3. Arka ve Yan Profillerde Kusursuz Takip:",
                 "  Kişi nereye dönerse dönsün, genel insan gövdesi tespit edilebildiği için elindeki sigara kaçırılmaz.",
                 "",
                 "★ Sonuç: Yakalama oranı (Recall) %61'den %94.3'e yükselmiştir."
             ], border_color=C_CYAN_ACCENT)
    add_footer(s11, 11)

    # =========================================================================
    # SLIDE 12: GÖRECELİ Y İZMARİT FİLTRESİ (RESPONSIVE DIAGRAM SPLIT)
    # =========================================================================
    s12 = prs.slides.add_slide(blank_layout)
    set_slide_background(s12, C_DARK_BG)
    add_header(s12, "BÖLÜM 2: İZMARİT FİLTRESİ", "Göreceli Y Yüksekliği Filtresi ve Zemin Eleme Mantığı", "Yerdeki statik izmaritleri saniyeler içinde ayırt eden geometrik algoritma")
    
    add_card(s12, Inches(0.8), Inches(1.85), Inches(5.5), Inches(4.8),
             title="Algoritmanın Çalışma Prensipleri",
             body_lines=[
                 "1. Kural 1: Bounding Box Kapsama Kontrolü:",
                 "  Tespit edilen sigaranın merkez noktası (C_x, C_y), person kutusu sınırları içinde olmalıdır.",
                 "  → Dışarıdaysa: 'Yerdeki / Masadaki İzmarit' sayılır ve anında elenir.",
                 "",
                 "2. Kural 2: Alt %15 Ayak Dilimi Filtresi:",
                 "  Sigara insan kutusu içinde olsa dahi; eğer kutunun en alt %15'lik kısmına (P_ymax - 0.15*H) denk geliyorsa:",
                 "  → 'Ayağın yanındaki zemin izmariti' kabul edilip elenir.",
                 "",
                 "3. Kural 3: Aktif Tütün Kullanımı Onayı:",
                 "  Sigara [P_ymin, P_ymax - 0.15*H] aralığında ise 'Aktif Tütün Kullanımı' olarak etiketlenir."
             ], border_color=C_CYAN_ACCENT)

    if os.path.exists("presentation_assets/diagram_relative_y_filter.png"):
        s12.shapes.add_picture("presentation_assets/diagram_relative_y_filter.png", Inches(6.6), Inches(1.85), width=Inches(5.9), height=Inches(3.93))
        caption = s12.shapes.add_textbox(Inches(6.6), Inches(5.90), Inches(5.9), Inches(0.55))
        c_tf = caption.text_frame
        c_tf.word_wrap = True
        c_p = c_tf.paragraphs[0]
        c_p.text = "▲ Şekil 3: Göreceli Y Filtresi Prensibi (Aktif Sigara vs Elenen Zemin İzmariti)"
        c_p.font.name = FONT_BODY
        c_p.font.size = Pt(9.5)
        c_p.font.color.rgb = C_CYAN_ACCENT
    add_footer(s12, 12)

    # =========================================================================
    # SLIDE 13: MATEMATİKSEL FİLTRELEME MODELİ
    # =========================================================================
    s13 = prs.slides.add_slide(blank_layout)
    set_slide_background(s13, C_DARK_BG)
    add_header(s13, "BÖLÜM 2: MATEMATİKSEL MODEL", "İzmarit Filtresinin Matematiksel Formülasyonu", "Piksel koordinatları üzerinden hesaplanan kesin geometrik karar fonksiyonu")
    
    add_card(s13, Inches(0.8), Inches(1.85), Inches(5.7), Inches(4.8),
             title="Geometrik Karar Fonksiyonu",
             body_lines=[
                 "İnsan Kutusunun Koordinatları:",
                 "  P = [x1, y1, x2, y2],   Genişlik: W = x2 - x1,   Yükseklik: H = y2 - y1",
                 "",
                 "Sigara Kutusunun Merkez Noktası:",
                 "  C = [cx, cy] = [(sx1 + sx2)/2,  (sy1 + sy2)/2]",
                 "",
                 "Kapsama Şartı (Inclusion Condition):",
                 "  x1 <= cx <= x2   ve   y1 <= cy <= y2",
                 "",
                 "Göreceli Y Yüksekliği Oranı (Relative Height Ratio):",
                 "  R_y = (cy - y1) / H",
                 "",
                 "Karar Mantığı:",
                 "  Eğer (0.00 <= R_y <= 0.85) ise  →  AKTİF KULLANIM (GEÇERLİ)",
                 "  Eğer (R_y > 0.85) ise           →  AYAK HİZASI / İZMARİT (ELENDİ)"
             ], border_color=C_GREEN_ACCENT)

    add_card(s13, Inches(6.8), Inches(1.85), Inches(5.7), Inches(4.8),
             title="Algoritmanın Deneysel İyileştirme Çıktıları",
             body_lines=[
                 "★ %98.4 Yerdeki İzmarit Eleme Başarısı:",
                 "  Test setinde zemin üzerinde tespit edilen 450 izmarit karesinin 443'ü başarıyla elenmiş, sisteme asılsız alarm üretilmesi engellenmiştir.",
                 "",
                 "★ Sıfır Ek Hesaplama Yükü (Zero Latency Overhead):",
                 "  Algoritma yalnızca basit skaler karşılaştırmalardan oluştuğu için kare başına hesaplama süresi 0.02 milisaniyenin altındadır.",
                 "",
                 "★ Değişen Beden Boylarına Uyum:",
                 "  Mutlak piksel değeri yerine göreceli oran (R_y) kullanıldığı için kameraya yakın (büyük kutu) veya uzak (küçük kutu) tüm insanlarda eşit doğrulukla çalışır."
             ], border_color=C_CYAN_ACCENT)
    add_footer(s13, 13)

    # =========================================================================
    # SLIDE 14: BYTETRACK İLE ÇOKLU KİŞİ TAKİBİ
    # =========================================================================
    s14 = prs.slides.add_slide(blank_layout)
    set_slide_background(s14, C_DARK_BG)
    add_header(s14, "BÖLÜM 2: KİŞİ TAKİBİ", "ByteTrack ile Çoklu Kişi Takibi ve track_id Yönetimi", "Hareketli ortamlarda kişilerin kimliğini kaybetmeden izleyen gelişmiş takip omurgası")
    
    add_card(s14, Inches(0.8), Inches(1.85), Inches(5.7), Inches(4.8),
             title="Neden ByteTrack Seçildi?",
             body_lines=[
                 "1. Düşük Güven Skorlu Kutuların Değerlendirilmesi:",
                 "  Geleneksel takipçiler (SORT, DeepSORT) düşük skorlu tespitleri doğrudan atar. ByteTrack ise ikinci aşamada düşük skorlu kutuları önceki izlerle eşleştirerek kesintisiz takip sunar.",
                 "",
                 "2. Kalman Filtresi ile Konum Öngörüsü:",
                 "  Kişinin hızı ve yönü Kalman filtresiyle modellenir; kişi başka birinin arkasından geçerken dahi track_id kaybolmaz.",
                 "",
                 "3. Düşük Hesaplama Maliyeti:",
                 "  Ağır Re-ID sinir ağları çalıştırmak yerine IoU ve hareket tabanlı çalıştığı için GPU'da 60+ FPS ile çalışır."
             ], border_color=C_CYAN_ACCENT)

    if os.path.exists("presentation_assets/ai_bytetrack_multi_tracking.jpg"):
        s14.shapes.add_picture("presentation_assets/ai_bytetrack_multi_tracking.jpg", Inches(6.8), Inches(1.85), width=Inches(5.7), height=Inches(3.18))
        add_card(s14, Inches(6.8), Inches(5.15), Inches(5.7), Inches(1.5),
                 title="track_id ile Zamansal Bellek Yönetimi",
                 body_lines=[
                     "• Her bireye benzersiz track_id (ID: 101, 102, 103, 104) atanır.",
                     "• Kalman filtresi ile kişi başka birinin arkasından geçerken kimlik korunur.",
                     "• Yalnızca sigara içen şahsın (ID: 104) sayaç değeri artırılır."
                 ], border_color=C_GREEN_ACCENT)
    else:
        add_card(s14, Inches(6.8), Inches(1.85), Inches(5.7), Inches(4.8),
                 title="track_id ile Zamansal Bellek Yönetimi",
                 body_lines=[
                     "• Her bireye benzersiz track_id (ID: 101, 102, 103, 104) atanır.",
                     "• Kalman filtresi ile kişi başka birinin arkasından geçerken kimlik korunur.",
                     "• Yalnızca sigara içen şahsın (ID: 104) sayaç değeri artırılır."
                 ], border_color=C_GREEN_ACCENT)
    add_footer(s14, 14)

    # =========================================================================
    # SLIDE 15: 10 ARDIŞIK KARE DOĞRULAMA KURALI
    # =========================================================================
    s15 = prs.slides.add_slide(blank_layout)
    set_slide_background(s15, C_DARK_BG)
    add_header(s15, "BÖLÜM 2: YANLIŞ ALARM ÖNLEME", "10 Ardışık Kare Kuralı ile Zaman-Serisi Doğrulama", "Anlık parazitleri, el hareketlerini ve yanıltıcı nesneleri eleyen zamansal filtre")
    
    add_card(s15, Inches(0.8), Inches(1.85), Inches(5.7), Inches(4.8),
             title="Anlık Parazitlerin Doğası",
             body_lines=[
                 "• 1-2 Karelik Yalancı Pozitifler:",
                 "  Bir kişinin elindeki beyaz tükenmez kalem, beyaz kulaklık kablosu veya çenesini kaşıyan parmağı, kameranın hareket bulanıklığıyla tek bir karede sigara sanılabilir.",
                 "",
                 "• Gerçek Tütün Kullanımının Dinamiği:",
                 "  Gerçek bir tütün tüketicisi sigarayı elinde veya ağzında en az birkaç saniye boyunca stabil tutar.",
                 "",
                 "• Zaman-Serisi Eşik Değeri:",
                 "  10 karelik eşik (25 FPS kamerada yaklaşık 0.4 saniye); hem gereksiz alarmları tamamen kesmekte hem de uyarının 1 saniyeden hızlı üretilmesini sağlamaktadır."
             ], border_color=C_CYAN_ACCENT)

    add_card(s15, Inches(6.8), Inches(1.85), Inches(5.7), Inches(4.8),
             title="Sayaç ve Sıfırlama Mekanizması",
             body_lines=[
                 "• Ardışıklık Şartı (Consecutive Logic):",
                 "  Aynı track_id için her ardışık aktif sigara tespitinde: counter += 1",
                 "",
                 "• Kesinti Durumu (Drop Handling):",
                 "  Eğer takip edilen kişide 1 kare bile sigara görülmezse sayaç anında sıfırlanır (counter = 0).",
                 "",
                 "• Tetiklenme Anı (Trigger):",
                 "  counter == 10 değerine ulaştığı anda ihlal kesinleşir; JPEG karesi çerçevelenip bildirim boru hattına gönderilir.",
                 "",
                 "★ Sonuç: Kalem, telefon ve el hareketlerinden kaynaklanan yalancı pozitifler %99.1 oranında elenmiştir."
             ], border_color=C_ORANGE_ACCENT)
    add_footer(s15, 15)

    # =========================================================================
    # SLIDE 16: DURUM MAKİNESİ VE COOLDOWN (RESPONSIVE DIAGRAM)
    # =========================================================================
    s16 = prs.slides.add_slide(blank_layout)
    set_slide_background(s16, C_DARK_BG)
    add_header(s16, "BÖLÜM 2: DURUM MAKİNESİ", "Sonlu Durum Makinesi (FSM) ve 60 Saniye Cooldown", "Tekrarlı alarm fırtınalarını engelleyen durum geçiş mimarisi")
    
    if os.path.exists("presentation_assets/diagram_state_machine.png"):
        s16.shapes.add_picture("presentation_assets/diagram_state_machine.png", Inches(0.8), Inches(1.85), width=Inches(7.2), height=Inches(4.5))
    
    add_card(s16, Inches(8.3), Inches(1.85), Inches(4.2), Inches(4.8),
             title="Durum Geçişleri ve Cooldown",
             body_lines=[
                 "1. IDLE (Normal İzleme):",
                 "  Kişi takipte, sigara tespit edilmedi.",
                 "",
                 "2. TRACKING (Sayaç Artışı):",
                 "  Sigara tespit edildi; sayaç 1..9 arasında artıyor. Kesilirse IDLE'a döner.",
                 "",
                 "3. TRIGGERED (Alarm Tetiklendi):",
                 "  Sayaç 10'a ulaştı. Fotoğraf kaydedildi, Telegram, Web ve Mobil uyarısı gönderildi.",
                 "",
                 "4. COOLDOWN (Bekleme Süresi):",
                 "  Aynı track_id için 60 saniye boyunca yeni bildirim atılmaz. Operatör spam bildirimlerden korunur."
             ], border_color=C_GREEN_ACCENT)
    add_footer(s16, 16)

    # =========================================================================
    # SLIDE 17: BÖLÜM 3 TRANSITION
    # =========================================================================
    s17 = add_section_divider(prs, 3,
        "Sistem Mimarisi, Backend ve Akış Yönetimi",
        "MediaMTX WebRTC canlı yayın proxy'si, FastAPI REST backend ve TensorRT hızlandırması",
        [
            ("1", "Uçtan Uca Mimari", "Kameradan kullanıcı ekranına tam veri boru hattı."),
            ("2", "MediaMTX Proxy", "RTSP akışını <250 ms gecikmeli WebRTC'ye çevirme."),
            ("3", "FastAPI & PostgreSQL", "Asenkron REST/WebSocket ve ilişkisel olay veritabanı."),
            ("4", "TensorRT Optimizasyonu", "FP16 kuantizasyonu ile 28+ FPS kenar performansı."),
            ("5", "Çok Kanallı Dağıtım", "WebSocket, Firebase FCM ve Telegram Bot senkronizasyonu.")
        ], 17)

    # =========================================================================
    # SLIDE 18: UÇTAN UCA SİSTEM MİMARİSİ (RESPONSIVE DIAGRAM)
    # =========================================================================
    s18 = prs.slides.add_slide(blank_layout)
    set_slide_background(s18, C_DARK_BG)
    add_header(s18, "BÖLÜM 3: GENEL MİMARİ", "Uçtan Uca Sistem Mimarisi ve Veri Akış Şeması", "Kamera akışından kullanıcı ekranına kadar uzanan asenkron boru hattı")
    
    if os.path.exists("presentation_assets/diagram_architecture.png"):
        s18.shapes.add_picture("presentation_assets/diagram_architecture.png", Inches(0.8), Inches(1.85), width=Inches(8.0), height=Inches(4.6))
    
    add_card(s18, Inches(9.1), Inches(1.85), Inches(3.4), Inches(4.8),
             title="4 Katmanlı Mimari",
             body_lines=[
                 "1. Algılama Katmanı:",
                 "  IP Güvenlik Kameraları RTSP akışı üretir.",
                 "",
                 "2. AI & Filtre Katmanı:",
                 "  YOLOv11 TensorRT motoru, Göreceli Y ve ByteTrack doğrulaması yapar.",
                 "",
                 "3. Servis Katmanı:",
                 "  MediaMTX (WebRTC/HLS) ve FastAPI REST/WebSocket sunucusu.",
                 "",
                 "4. Sunum & Bildirim:",
                 "  React Web Dashboard, Flutter Mobil ve Telegram Botu."
             ], border_color=C_CYAN_ACCENT)
    add_footer(s18, 18)

    # =========================================================================
    # SLIDE 19: RTSP'DEN WEBRTC'YE CANLI AKIŞ DÖNÜŞÜMÜ
    # =========================================================================
    s19 = prs.slides.add_slide(blank_layout)
    set_slide_background(s19, C_DARK_BG)
    add_header(s19, "BÖLÜM 3: VİDEO AKIŞI", "RTSP'den WebRTC/HLS'e Canlı Akış Dönüşümü (MediaMTX)", "Tarayıcı ve mobil uyumlu, 250 ms altı ultra düşük gecikmeli canlı yayın")
    
    add_card(s19, Inches(0.8), Inches(1.85), Inches(5.7), Inches(4.8),
             title="Protokol Dönüşüm İhtiyacı ve Nedenleri",
             body_lines=[
                 "• RTSP Protokolünün Kısıtları:",
                 "  Güvenlik kameraları standart olarak RTSP yayını yapar. Ancak modern web tarayıcıları ve mobil WebView'lar güvenlik nedeniyle RTSP oynatamaz.",
                 "",
                 "• Klasik HLS'in Gecikme Sorunu:",
                 "  Standart HLS video parçalama mimarisi 6 ila 15 saniye gecikmeye yol açar; bu durum canlı güvenlik müdahalesini imkânsız kılar.",
                 "",
                 "• WebRTC ile Ultra Düşük Gecikme:",
                 "  WebRTC protokolü UDP üzerinden peer-to-peer çalışarak gecikmeyi 200-300 milisaniye seviyesine indirir. Operatör kamerayı anlık olarak izler."
             ], border_color=C_CYAN_ACCENT)

    add_card(s19, Inches(6.8), Inches(1.85), Inches(5.7), Inches(4.8),
             title="MediaMTX / go2rtc Mimarisi ve Rolü",
             body_lines=[
                 "★ Tek Giriş, Çoklu Çıkış (Multiplexing):",
                 "  IP kameradan gelen tek bir RTSP akışı MediaMTX sunucusuna girer. MediaMTX bunu hem AI motoruna (RTSP/Sub-stream) hem de istemcilere (WebRTC/Whip) çoğaltır.",
                 "",
                 "★ Kamera Donanımını Koruma:",
                 "  10 farklı operatör aynı kamerayı izlediğinde kameraya 10 ayrı bağlantı açılmaz; MediaMTX tek bağlantı üzerinden trafiği dağıtarak kameranın kilitlenmesini önler.",
                 "",
                 "★ Bant Genişliği Uyarlaması:",
                 "  Mobil kullanıcılar için düşük çözünürlüklü HLS fallback, masaüstü operatörler için tam çözünürlüklü WebRTC sunulur."
             ], border_color=C_GREEN_ACCENT)
    add_footer(s19, 19)

    # =========================================================================
    # SLIDE 20: MERKEZİ BACKEND VE POSTGRESQL VERİTABANI
    # =========================================================================
    s20 = prs.slides.add_slide(blank_layout)
    set_slide_background(s20, C_DARK_BG)
    add_header(s20, "BÖLÜM 3: MERKEZİ SERVİS", "Merkezi REST API ve PostgreSQL Veritabanı Modeli", "FastAPI ile asenkron olay yönetimi ve ilişkisel veri saklama mimarisi")
    
    add_card(s20, Inches(0.8), Inches(1.85), Inches(5.7), Inches(4.8),
             title="FastAPI Backend Mimarisi",
             body_lines=[
                 "• Asenkron Mimari (ASGI & AsyncIO):",
                 "  FastAPI motoru, Python'un asyncio yapısı sayesinde aynı anda yüzlerce kameradan gelen anlık olay isteklerini bloklanmadan karşılar.",
                 "",
                 "• JSON İhlal Yükü (Incident Payload):",
                 "  AI motoru doğrulanmış bir ihlalde şu verileri POST eder:",
                 "  { camera_id: 'CAM_04', track_id: 104, confidence: 0.92,",
                 "    timestamp: '2026-11-15T14:32:10Z', photo_url: '/media/..jpg' }",
                 "",
                 "• Güvenlik ve Kimlik Doğrulama:",
                 "  JWT tabanlı operatör yetkilendirmesi ve kamera bazlı rol yönetimi (RBAC) uygulanmıştır."
             ], border_color=C_CYAN_ACCENT)

    add_card(s20, Inches(6.8), Inches(1.85), Inches(5.7), Inches(4.8),
             title="PostgreSQL İlişkisel Veri Şeması",
             body_lines=[
                 "• 'cameras' Tablosu:",
                 "  id, name, location, rtsp_url, webrtc_url, status, is_active",
                 "",
                 "• 'incidents' Tablosu:",
                 "  id, camera_id (FK), track_id, confidence, photo_path, timestamp, is_verified, operator_feedback",
                 "",
                 "• 'users' & 'notifications' Tablosu:",
                 "  Operatör hesapları, FCM device token'ları, bildirim logları.",
                 "",
                 "★ B-Tree İndeksleme: Tarih ve kamera ID alanlarındaki indeksler sayesinde 1.000.000 kayıt içinde dahi sorgular <10 ms sürmektedir."
             ], border_color=C_GREEN_ACCENT)
    add_footer(s20, 20)

    # =========================================================================
    # SLIDE 21: MODEL OPTİMİZASYONU (TENSORRT FP16)
    # =========================================================================
    s21 = prs.slides.add_slide(blank_layout)
    set_slide_background(s21, C_DARK_BG)
    add_header(s21, "BÖLÜM 3: PERFORMANS", "Model Optimizasyonu: TensorRT FP16 ve ONNX", "Kenar cihazlarda (Edge AI) yüksek FPS ve düşük donanım tüketimi sağlama")
    
    add_card(s21, Inches(0.8), Inches(1.85), Inches(5.7), Inches(4.8),
             title="Optimizasyon Aşamaları ve Motor Derleme",
             body_lines=[
                 "1. PyTorch (.pt) Modelinden ONNX Formatına Dönüşüm:",
                 "  Model grafiği donanımdan bağımsız evrensel ONNX formatına aktarılarak katmanlar arası gereksiz işlemler sadeleştirilir ve sabitler katlanır (constant folding).",
                 "",
                 "2. NVIDIA TensorRT Motoru Derlemesi (.engine):",
                 "  Hedef GPU mimarisine (RTX 4060 / Jetson Orin) özel çekirdek füzyonu (kernel fusion), bellek hizalaması ve tensör yerleşimi derlenir.",
                 "",
                 "3. FP16 Yarı-Hassasiyet Kuantizasyonu:",
                 "  FP32 (32-bit float) yerine FP16 formatına geçilerek doğruluk kaybı olmadan bellek bant genişliği 2 katına çıkarılır.",
                 "",
                 "4. Dinamik Batch ve Asenkron CUDA Stream:",
                 "  Görüntü çerçeveleri CPU'yu bloke etmeden CUDA Stream üzerinde asenkron olarak GPU belleğine aktarılır."
             ], border_color=C_CYAN_ACCENT)

    add_card(s21, Inches(6.8), Inches(1.85), Inches(5.7), Inches(4.8),
             title="Donanım Performans Kıyaslaması (Benchmark)",
             body_lines=[
                 "1. Çıkarım Süresi (Inference Latency):",
                 "  • PyTorch Standart: 91 ms (11 FPS)",
                 "  • TensorRT FP16: 35 ms (28.4 FPS)  ➔  2.6 Kat Hızlanma!",
                 "",
                 "2. Canlı RTSP Kamera Yayını İşleme:",
                 "  1080p canlı kamera yayını tam kare hızında (25-30 FPS) kayıpsız işlenir; gecikme sıfıra indirgenir.",
                 "",
                 "3. VRAM Tüketimi ve Donanım Tasarrufu:",
                 "  • PyTorch: 3.8 GB VRAM  ➔  TensorRT FP16: 2.2 GB VRAM (%42 Tasarruf).",
                 "",
                 "4. Çoklu Kamera ve Kenar Birim Uyumluluğu:",
                 "  Tek bir GPU'da (RTX 4060) 3 kamera eşzamanlı çalışır. NVIDIA Jetson Orin Nano kenar cihazlarına doğrudan taşınabilir."
             ], border_color=C_GREEN_ACCENT)
    add_footer(s21, 21)

    # =========================================================================
    # SLIDE 22: ÇOK KANALLI BİLDİRİM ORKESTRASYONU
    # =========================================================================
    s22 = prs.slides.add_slide(blank_layout)
    set_slide_background(s22, C_DARK_BG)
    add_header(s22, "BÖLÜM 3: BİLDİRİM DAĞITIMI", "Çok Kanallı Bildirim Orkestrasyonu", "İhlal anında masaüstü, mobil ve anlık mesajlaşma kanallarının senkron tetiklenmesi")
    
    add_card(s22, Inches(0.8), Inches(1.85), Inches(3.7), Inches(4.8),
             title="1. WebSocket (Web Panel)",
             body_lines=[
                 "• Çift Yönlü Kalıcı Kanal:",
                 "  Web operatörü sayfayı yenilemek zorunda kalmaz.",
                 "",
                 "• Canlı Toast ve Sesli Uyarı:",
                 "  İhlal anında tarayıcı köşesine kırmızı uyarı kartı ve sesli siren düşer.",
                 "",
                 "• Anlık Tablo Güncellemesi:",
                 "  İhlal geçmişi tablosunun en üstüne yeni olay otomatik eklenir."
             ], border_color=C_CYAN_ACCENT)

    add_card(s22, Inches(4.8), Inches(1.85), Inches(3.7), Inches(4.8),
             title="2. Firebase FCM (Mobil)",
             body_lines=[
                 "• Zengin Görsel (Rich Push):",
                 "  Bildirim kilit ekranına tespit edilen kişinin çerçeveli fotoğrafıyla düşer.",
                 "",
                 "• Deep-Link Entegrasyonu:",
                 "  Bildirime dokunulduğunda doğrudan o kameranın canlı yayını açılır.",
                 "",
                 "• Arka Plan / Uyku Modu:",
                 "  Telefon kilitliyken dahi yüksek öncelikli (High Priority) uyarı uyanır."
             ], border_color=C_GREEN_ACCENT)

    add_card(s22, Inches(8.8), Inches(1.85), Inches(3.7), Inches(4.8),
             title="3. Telegram Bot API",
             body_lines=[
                 "• Bağımsız Güvenlik Kanalı:",
                 "  Uygulama yüklemeden yöneticilere anlık bildirim kanalı sağlar.",
                 "",
                 "• Fotoğraf ve Telemetri:",
                 "  Fotoğrafın altına Kamera Adı, Saat ve Doğruluk Skoru eklenir.",
                 "",
                 "• Hızlı Müdahale Butonları:",
                 "  Bot mesajının altında 'Güvenliği Gönder' ve 'İncele' butonları yer alır."
             ], border_color=C_ORANGE_ACCENT)
    add_footer(s22, 22)

    # =========================================================================
    # SLIDE 23: BÖLÜM 4 TRANSITION
    # =========================================================================
    s23 = add_section_divider(prs, 4,
        "Web ve Mobil Erken Uyarı Arayüzleri",
        "React yönetim paneli, Flutter mobil uygulaması ve operatör geri bildirim döngüsü",
        [
            ("1", "Web İzleme Konsolu", "Çoklu kamera grid ekranı ve canlı WebSocket uyarıları."),
            ("2", "Active Learning", "Hatalı Tespit butonu ile modelin sahada sürekli eğitimi."),
            ("3", "Fotoğraflı FCM Bildirimi", "Kilit ekranına düşen çerçeveli kişi fotoğrafı."),
            ("4", "Mobil Canlı Müdahale", "Canlı WebRTC oynatıcı ve ekibi yönlendir butonları."),
            ("5", "Zaman Tüneli & KPI", "Geçmiş ihlal akışı ve sayısal performans doğrulaması.")
        ], 23)

    # =========================================================================
    # SLIDE 24: WEB YÖNETİM PANELİ (RESPONSIVE MOCKUP)
    # =========================================================================
    s24 = prs.slides.add_slide(blank_layout)
    set_slide_background(s24, C_DARK_BG)
    add_header(s24, "BÖLÜM 4: WEB KONSOLU", "Web Yönetim Paneli: Çoklu Kamera Grid İzleme", "React tabanlı modern karanlık mod izleme konsolu ve anlık telemetri paneli")
    
    web_img_path = "presentation_assets/ai_web_dashboard_monitor.jpg" if os.path.exists("presentation_assets/ai_web_dashboard_monitor.jpg") else "presentation_assets/mockup_web_dashboard.png"
    if os.path.exists(web_img_path):
        s24.shapes.add_picture(web_img_path, Inches(0.8), Inches(1.85), width=Inches(7.2), height=Inches(4.02))
        add_card(s24, Inches(0.8), Inches(5.98), Inches(7.2), Inches(0.67),
                 title="GÖKBÖRÜ Web Yönetim Konsolu (Canlı Telemetri)",
                 body_lines=[
                     "• 4 Kamera WebRTC Canlı Grid (240 ms gecikme)  |  Kırmızı İhlal Çerçevesi  |  WebSocket Toast Bildirim"
                 ], border_color=C_CYAN_ACCENT)
    
    add_card(s24, Inches(8.3), Inches(1.85), Inches(4.2), Inches(4.8),
             title="Web Paneli Yetenekleri",
             body_lines=[
                 "• 2x2 ve 3x3 Çoklu Kamera Grid:",
                 "  Birden fazla kamera akışını WebRTC üzerinden eş zamanlı, donma olmadan tek ekranda izletir.",
                 "",
                 "• Kırmızı Çerçeveli İhlal Odaklaması:",
                 "  Sigara tespit edilen kamera hücresi anında yanıp sönen kırmızı neon çerçeve ile vurgulanır.",
                 "",
                 "• WebSocket Anlık Toast Bildirimi:",
                 "  Ekranın sağ üst köşesinde olayın fotoğrafı, saati ve kamera ismiyle uyarı kartı belirir.",
                 "",
                 "• Tek Tıkla Büyütme (Fullscreen):",
                 "  İhlal olan kameraya tıklandığında tam ekran yüksek çözünürlüklü detay moduna geçer."
             ], border_color=C_CYAN_ACCENT)
    add_footer(s24, 24)

    # =========================================================================
    # SLIDE 25: OPERATÖR GERİ BİLDİRİM DÖNGÜSÜ (ACTIVE LEARNING)
    # =========================================================================
    s25 = prs.slides.add_slide(blank_layout)
    set_slide_background(s25, C_DARK_BG)
    add_header(s25, "BÖLÜM 4: SÜREKLİ ÖĞRENME", "İhlal Kayıtları ve Operatör Geri Bildirim Döngüsü", "Hatalı tespitleri etiketleyerek modeli sahada sürekli eğiten Active Learning altyapısı")
    
    audit_log_img = "presentation_assets/mockup_web_audit_log.png" if os.path.exists("presentation_assets/mockup_web_audit_log.png") else "presentation_assets/mockup_web_dashboard.png"
    if os.path.exists(audit_log_img):
        s25.shapes.add_picture(audit_log_img, Inches(0.8), Inches(1.85), width=Inches(6.8), height=Inches(4.25))
        caption = s25.shapes.add_textbox(Inches(0.8), Inches(6.18), Inches(6.8), Inches(0.5))
        c_tf = caption.text_frame
        c_tf.word_wrap = True
        c_p = c_tf.paragraphs[0]
        c_p.text = "▲ Şekil: GÖKBÖRÜ Web Denetim Konsolu — İhlal Kayıtları, Fotoğraflı Kanıt İnceleme ve Hatalı Tespit Butonu"
        c_p.font.name = FONT_BODY
        c_p.font.size = Pt(9.5)
        c_p.font.color.rgb = C_CYAN_ACCENT

    add_card(s25, Inches(7.9), Inches(1.85), Inches(4.6), Inches(4.8),
             title="'Hatalı Tespit' Butonu ve Active Learning",
             body_lines=[
                 "• Operatörün Karar Düzeltme Yetkisi:",
                 "  Model nadiren de olsa bir nesneyi yanlış sınıflandırdığında operatör tabloda yer alan 'Hatalı Tespit' butonuna basar.",
                 "",
                 "• 'Hard Negative' Havuzuna Kayıt:",
                 "  Hatalı işaretlenen kare, koordinatlarıyla birlikte özel bir 'Hard Negative' klasörüne arşivlenir.",
                 "",
                 "• Modelin Sahada Yeniden Eğitimi (Retraining):",
                 "  Her ay toplanan bu zorlu örneklerle YOLO modeli periyodik olarak yeniden eğitilir; böylece sistem o hatayı bir daha asla tekrarlamaz.",
                 "",
                 "• Parametrik Olay Denetim Kaydı (Audit Log):",
                 "  Geçmiş tespitler tarih, saat, kamera ve güven skoruna göre filtrelenebilir.",
                 "",
                 "★ İnsan ve Yapay Zekâ İş Birliği (Human-in-the-Loop)."
             ], border_color=C_GREEN_ACCENT)
    add_footer(s25, 25)

    # =========================================================================
    # SLIDE 26: MOBİL FOTOĞRAFLI PUSH BİLDİRİMİ (RESPONSIVE SPLIT)
    # =========================================================================
    s26 = prs.slides.add_slide(blank_layout)
    set_slide_background(s26, C_DARK_BG)
    add_header(s26, "BÖLÜM 4: MOBİL BİLDİRİM", "Mobil Fotoğraflı Push Bildirimi (Flutter & FCM)", "Güvenlik amirinin kilit ekranına düşen yüksek öncelikli zengin bildirim kartı")
    
    # 1. Left: Mobile Lockscreen Mockup (Natural 1:2 aspect ratio, zero stretch)
    if os.path.exists("presentation_assets/mockup_mobile_lockscreen.png"):
        s26.shapes.add_picture("presentation_assets/mockup_mobile_lockscreen.png", Inches(0.8), Inches(1.85), width=Inches(2.4), height=Inches(4.8))
    
    # 2. Center: First-person POV Hands Holding Phone (Natural Angle, Alert & Real Photo on Screen, ZERO squish!)
    phone_photo = "presentation_assets/ai_mobile_phone_pov.jpg" if os.path.exists("presentation_assets/ai_mobile_phone_pov.jpg") else "presentation_assets/ai_mobile_phone_hand.jpg"
    if os.path.exists(phone_photo):
        s26.shapes.add_picture(phone_photo, Inches(3.4), Inches(1.85), width=Inches(4.5), height=Inches(2.51))
        add_card(s26, Inches(3.4), Inches(4.50), Inches(4.5), Inches(2.15),
                 title="Saha Personeli Bildirim Deneyimi",
                 body_lines=[
                     "• Titreşim & Sesli Alarm: Kilit ekranına saniyeler içinde düşer.",
                     "• BigPictureStyle: Genişletilmiş çerçeveli ihlal fotoğrafı.",
                     "• Tek Dokunuşla Aksiyon: Canlı yayına geçiş veya anons butonu.",
                     "★ Sahadaki görevli yerinden ayrılmadan olayı doğrular."
                 ], border_color=C_ORANGE_ACCENT)
    
    # 3. Right: FCM Architecture card
    add_card(s26, Inches(8.1), Inches(1.85), Inches(4.4), Inches(4.8),
             title="FCM Zengin Bildirim Mimarisi",
             body_lines=[
                 "• Kilit Ekranında Canlı Fotoğraf:",
                 "  Güvenlik görevlisi uygulamayı açmadan, kilit ekranında ihlalin çerçeveli fotoğrafını görür.",
                 "",
                 "• Hızlı Müdahale Aksiyonları:",
                 "  Bildirim altında 'Kameraları Aç' ve 'Anons Yap' butonları hazır sunulur.",
                 "",
                 "• < 500 ms Bildirim Gecikmesi:",
                 "  Firebase Cloud Messaging altyapısıyla olay anından telefonun titremesine kadar geçen süre yarım saniyenin altındadır.",
                 "",
                 "★ Mobil güvenlik ekibi sahada gezerken bile anında haberdar edilir."
             ], border_color=C_GREEN_ACCENT)
    add_footer(s26, 26)

    # =========================================================================
    # SLIDE 27: MOBİL CANLI YAYIN VE OLAY MÜDAHALE (RESPONSIVE MOCKUP)
    # =========================================================================
    s27 = prs.slides.add_slide(blank_layout)
    set_slide_background(s27, C_DARK_BG)
    add_header(s27, "BÖLÜM 4: MOBİL UYGULAMA", "Mobil Canlı Yayın ve Olay Müdahale Ekranı", "Bildirime tıklandığında anında kameranın canlı akışını açan mobil arayüz")
    
    # 1. Left: Mobile Live App Mockup (Proportional)
    if os.path.exists("presentation_assets/mockup_mobile_live_app.png"):
        s27.shapes.add_picture("presentation_assets/mockup_mobile_live_app.png", Inches(0.8), Inches(1.85), width=Inches(2.4), height=Inches(4.8))
    
    # 2. Center: Security Officer Tablet Photo (Exact 16:9 ratio)
    tablet_photo = "presentation_assets/ai_tablet_incident_response.jpg" if os.path.exists("presentation_assets/ai_tablet_incident_response.jpg") else "presentation_assets/mockup_mobile_live_app.png"
    if os.path.exists(tablet_photo):
        s27.shapes.add_picture(tablet_photo, Inches(3.4), Inches(1.85), width=Inches(4.5), height=Inches(2.51))
        add_card(s27, Inches(3.4), Inches(4.50), Inches(4.5), Inches(2.15),
                 title="Saha Müdahale ve Olay Yönetimi",
                 body_lines=[
                     "• WebRTC ile alt 240 ms gecikmeyle canlı yayın oynatımı.",
                     "• İki yönlü ses ile hoparlörden 'Lütfen sigarayı söndürünüz' anonsu.",
                     "• En yakın devriyeye konum ve şahıs fotoğrafı yönlendirme.",
                     "★ Saha amiri olay yerinde anında müdahale eder."
                 ], border_color=C_CYAN_ACCENT)

    # 3. Right: Mobile Features Card
    add_card(s27, Inches(8.1), Inches(1.85), Inches(4.4), Inches(4.8),
             title="Mobil Canlı İzleme Özellikleri",
             body_lines=[
                 "• WebRTC / HLS Mobil Oynatıcı:",
                 "  Flutter mimarisi üzerinde optimize edilmiş düşük gecikmeli mobil video oynatıcı entegrasyonu.",
                 "",
                 "• Olay Telemetri Kartı:",
                 "  Ekranın altında ihlali yapan kişinin track_id'si, tespit güven yüzdesi (%94.2) ve olay saati gösterilir.",
                 "",
                 "• Donanım Hızlandırmalı Render:",
                 "  Mobil cihazın GPU'sunu kullanarak telefonun aşırı ısınmasını ve pil tüketimini engeller.",
                 "",
                 "★ Tek dokunuşla 'Hatalı Alarm' bildirme yetkisi."
             ], border_color=C_GREEN_ACCENT)
    add_footer(s27, 27)

    # =========================================================================
    # SLIDE 28: MOBİL İHLAL ZAMAN TÜNELİ VE FİLTRELEME (RESPONSIVE MOCKUP)
    # =========================================================================
    s28 = prs.slides.add_slide(blank_layout)
    set_slide_background(s28, C_DARK_BG)
    add_header(s28, "BÖLÜM 4: MOBİL GEÇMİŞ", "Mobil İhlal Zaman Tüneli ve Kamera Filtreleme", "Geçmiş ihlalleri kronolojik zaman çizelgesi şeklinde mobilde denetleme")
    
    # 1. Left: Mobile Timeline Mockup (With real event thumbnails, proportional 1:2)
    if os.path.exists("presentation_assets/mockup_mobile_timeline.png"):
        s28.shapes.add_picture("presentation_assets/mockup_mobile_timeline.png", Inches(0.8), Inches(1.85), width=Inches(2.4), height=Inches(4.8))
    
    # 2. Center: Event Snapshot Verification Photo (16:9 ratio, exact CCTV detection photo)
    event_photo = "presentation_assets/ai_campus_cctv_detect.jpg" if os.path.exists("presentation_assets/ai_campus_cctv_detect.jpg") else "presentation_assets/ai_cctv_smoking.jpg"
    if os.path.exists(event_photo):
        s28.shapes.add_picture(event_photo, Inches(3.4), Inches(1.85), width=Inches(4.5), height=Inches(2.51))
        add_card(s28, Inches(3.4), Inches(4.50), Inches(4.5), Inches(2.15),
                 title="Olay Doğrulama ve İnceleme",
                 body_lines=[
                     "• Karta dokunulduğunda olayın 1080p JPEG karesi açılır.",
                     "• Personel bounding box ve tütün tespitini doğrular.",
                     "• Resmi tutanaklar için PDF raporu dışa aktarılabilir.",
                     "★ Sahadaki görevli geçmişi anlık olarak denetler."
                 ], border_color=C_CYAN_ACCENT)

    # 3. Right: Timeline & Filter Settings
    add_card(s28, Inches(8.1), Inches(1.85), Inches(4.4), Inches(4.8),
             title="Mobil Filtreleme ve Bildirim Ayarları",
             body_lines=[
                 "• Kronolojik Akış Listesi:",
                 "  Tüm olaylar en yeniden en eskiye doğru fotoğraflı kartlar halinde listelenir.",
                 "",
                 "• Bölgesel Kamera Seçimi:",
                 "  Kullanıcı sadece sorumlu olduğu katın/alanın kameralarını takip edebilir.",
                 "",
                 "• Saat Aralığı Filtresi:",
                 "  Vardiya saatleri dışında kalan saatlerde bildirimleri susturma (Do Not Disturb) modu.",
                 "",
                 "• Minimum Güven Skoru Ayarı:",
                 "  Yalnızca %85 veya %90 üzerindeki kesin ihlallerde telefonun çalmasını sağlayan hassasiyet kaydırıcısı."
             ], border_color=C_GREEN_ACCENT)
    add_footer(s28, 28)

    # =========================================================================
    # SLIDE 29: SAYISAL BAŞARIM VE KPI KARŞILAŞTIRMASI (RESPONSIVE CHART)
    # =========================================================================
    s29 = prs.slides.add_slide(blank_layout)
    set_slide_background(s29, C_DARK_BG)
    add_header(s29, "BÖLÜM 4: PERFORMANS ANALİZİ", "Sayısal Başarım ve Karşılaştırma Analizi", "Standart YOLO yaklaşımı ile GÖKBÖRÜ mimarisinin test sonuçları karşılaştırması")
    
    if os.path.exists("presentation_assets/chart_kpis_comparison.png"):
        s29.shapes.add_picture("presentation_assets/chart_kpis_comparison.png", Inches(0.8), Inches(1.85), width=Inches(7.2), height=Inches(4.6))
    
    add_card(s29, Inches(8.3), Inches(1.85), Inches(4.2), Inches(4.8),
             title="Karşılaştırma Özeti",
             body_lines=[
                 "★ Yanlış Alarm Oranı (False Positives):",
                 "  Klasik YOLO: %28.4",
                 "  GÖKBÖRÜ: %2.1  (%92.6 Düşüş!)",
                 "",
                 "★ Tespit Doğruluğu (mAP@0.5):",
                 "  Klasik YOLO: %81.2",
                 "  GÖKBÖRÜ: %95.8  (+%14.6 Artış)",
                 "",
                 "★ İşleme Hızı (FPS):",
                 "  Klasik PyTorch: 11.2 FPS",
                 "  GÖKBÖRÜ TensorRT: 28.4 FPS",
                 "",
                 "★ Uçtan Uca Bildirim Gecikmesi:",
                 "  480 milisaniye (Hedeflenen <1 sn şartı sağlandı)."
             ], border_color=C_GREEN_ACCENT)
    add_footer(s29, 29)

    # =========================================================================
    # SLIDE 30: BÖLÜM 5 TRANSITION
    # =========================================================================
    s30 = add_section_divider(prs, 5,
        "Proje Yönetimi, İş Dağılımı, Bütçe ve Riskler",
        "Ekip uzmanlıkları, Gantt kilometre taşları, SWOT matrisi ve bütçe planlaması",
        [
            ("1", "Proje Ekibi ve Rol Dağılımı", "Her üyenin uzmanlık alanı, teknik sorumluluğu ve katkısı."),
            ("2", "İş Paketleri Matrisi", "İP-1 - İP-6 kapsamında her üyeye en az 5-11 görev."),
            ("3", "14 Aylık Gantt Planı", "Aylara göre kritik kilometre taşları ve teslimler."),
            ("4", "Risk Yönetimi & SWOT", "5 kritik riskin B planı ve kurumsal SWOT matrisi."),
            ("5", "Bütçe Planlaması", "Donanım, sunucu, yazılım lisansları ve test bütçesi planlaması.")
        ], 30)

    # =========================================================================
    # SLIDE 31: PROJE EKİBİ VE GÖREV DAĞILIMI (RESPONSIVE GRID)
    # =========================================================================
    s31 = prs.slides.add_slide(blank_layout)
    set_slide_background(s31, C_DARK_BG)
    add_header(s31, "BÖLÜM 5: PROJE EKİBİ", "Proje Ekibi Yetkinlikleri ve Görev Dağılımı", "Yazılım Analizi ve Tasarımı Dersi Kapsamında Uzmanlık ve Sorumluluk Dağılımı")
    
    members_full = [
        ("Ömer Tonus", "Proje Yürütücüsü\nGörüntü İşleme & AI Lead", 
         "• Temel Görevi: YOLOv11 çift sınıflı model eğitimi, Göreceli Y izmarit filtresi, ByteTrack 10-kare süreklilik algoritması.",
         "★ Uzmanlık ve Odak Alanı:",
         "Derin öğrenme mimarileri, PyTorch & TensorRT optimizasyonu, bilgisayarlı görü algoritmaları ve sentetik veri üretimi.", C_CYAN_ACCENT),
        
        ("Melih Başaran", "Araştırmacı\nBackend & Stream Lead", 
         "• Temel Görevi: FastAPI REST/WebSocket sunucusu, PostgreSQL veritabanı, MediaMTX WebRTC canlı akış proxy'si, TensorRT FP16.",
         "★ Uzmanlık ve Odak Alanı:",
         "Asenkron backend servisleri, düşük gecikmeli WebRTC video dağıtımı, mikroservis haberleşmesi ve veritabanı optimizasyonu.", C_GREEN_ACCENT),
        
        ("Emirhan Koç", "Araştırmacı\nWeb Console Lead", 
         "• Temel Görevi: React.js Web İzleme Konsolu, çoklu kamera grid'i, WebSocket canlı uyarı akışı, Hatalı Tespit geri bildirim butonu.",
         "★ Uzmanlık ve Odak Alanı:",
         "Reaktif web mimarileri, modern kullanıcı arayüzü (UI/UX) tasarımı, telemetri görselleştirme ve audit log yönetimi.", C_ORANGE_ACCENT),
        
        ("Burak Akdemir", "Araştırmacı\nMobile Application Lead", 
         "• Temel Görevi: Flutter mobil uygulaması, Firebase FCM fotoğraflı push bildirim, WebRTC canlı yayın ekranı, olay zaman tüneli.",
         "★ Uzmanlık ve Odak Alanı:",
         "Çapraz platform mobil mimariler, mobil WebRTC video oynatıcıları, arka plan servisleri ve anlık olay müdahale akışları.", C_PURPLE_ACCENT)
    ]
    
    for idx, (m_name, m_role, m_task, m_exp_title, m_exp_desc, m_col) in enumerate(members_full):
        x = Inches(0.8 + idx * 2.98)
        add_card(s31, x, Inches(1.85), Inches(2.8), Inches(4.8),
                 title=m_name,
                 body_lines=[
                     m_role,
                     "",
                     m_task,
                     "",
                     m_exp_title,
                     m_exp_desc
                 ], border_color=m_col)
    add_footer(s31, 31)

    # =========================================================================
    # SLIDE 32: İŞ PAKETLERİ DAĞILIMI
    # =========================================================================
    s32 = prs.slides.add_slide(blank_layout)
    set_slide_background(s32, C_DARK_BG)
    add_header(s32, "BÖLÜM 5: İŞ DAĞILIMI", "İş Paketleri Dağılımı ve Görev Matrisi (İP-1 - İP-6)", "Her ekip üyesinin uzmanlık alanında en az 5-11 kritik görevi üstlendiği dengeli yapı")
    
    work_packages = [
        ("İP-1: Veri Toplama, Etiketleme & Ön İşleme (Ay 1-3)", 
         "• Lider: Ömer Tonus | Katkı: Tüm Ekip",
         "• 8.500 kare veri havuzu, Roboflow etiketleme, zemin izmariti ve negatif örnek kürasyonu."),
        
        ("İP-2: Bilgisayarlı Görü ve İzmarit Filtresi (Ay 3-6)", 
         "• Lider: Ömer Tonus | Katkı: Melih Başaran",
         "• YOLOv11 eğitimi, Göreceli Y %15 algoritması, ByteTrack entegrasyonu, 10 kare mantığı."),
        
        ("İP-3: Backend API, Akış Dönüştürme & Optimizasyon (Ay 5-8)", 
         "• Lider: Melih Başaran | Katkı: Ömer Tonus",
         "• FastAPI REST/WebSocket, MediaMTX RTSP->WebRTC dönüşümü, PostgreSQL, TensorRT FP16."),
        
        ("İP-4: Web Yönetim Paneli Geliştirme (Ay 7-10)", 
         "• Lider: Emirhan Koç | Katkı: Melih Başaran",
         "• React.js çoklu grid, WebSocket toast bildirimleri, log tablosu, Hatalı Tespit butonu."),
        
        ("İP-5: Mobil Uygulama ve Bildirim Ekosistemi (Ay 8-11)", 
         "• Lider: Burak Akdemir | Katkı: Melih Başaran",
         "• Flutter Android/iOS, Firebase FCM fotoğraflı push, canlı WebRTC oynatıcı, zaman tüneli."),
        
        ("İP-6: Sistem Entegrasyonu, Saha Testi & Yaygınlaştırma (Ay 11-14)", 
         "• Lider: Tüm Ekip",
         "• Kampüs ve tesis içi pilot kurulumlar, 7/24 stres testleri, KVKK denetimi, akademik bildiri.")
    ]
    for i, (wp_title, wp_lead, wp_desc) in enumerate(work_packages):
        r = i // 3
        c = i % 3
        x = Inches(0.8 + c * 4.0)
        y = Inches(1.85 + r * 2.5)
        add_card(s32, x, y, Inches(3.75), Inches(2.3), title=wp_title, body_lines=[wp_lead, wp_desc], border_color=C_CYAN_ACCENT)
    add_footer(s32, 32)

    # =========================================================================
    # SLIDE 33: 14 AYLIK İŞ-ZAMAN ÇİZELGESİ (GANTT)
    # =========================================================================
    s33 = prs.slides.add_slide(blank_layout)
    set_slide_background(s33, C_DARK_BG)
    add_header(s33, "BÖLÜM 5: ZAMAN PLANI", "14 Aylık İş-Zaman Çizelgesi ve Kilometre Taşları (Gantt)", "Proje aşamalarının aylara göre dağılımı ve teslim dönüm noktaları")
    
    table_shape = s33.shapes.add_table(7, 4, Inches(0.8), Inches(1.85), Inches(11.733), Inches(4.8))
    table = table_shape.table
    table.columns[0].width = Inches(3.8)
    table.columns[1].width = Inches(1.8)
    table.columns[2].width = Inches(2.3)
    table.columns[3].width = Inches(3.833)
    
    headers = ["İş Paketi Adı", "Zaman Aralığı", "Sorumlu Üye", "Kritik Çıktı / Kilometre Taşı"]
    for c_idx, h in enumerate(headers):
        cell = table.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_CARD_BG
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.font.name = FONT_HEADING
        p.font.size = Pt(11)
        p.font.bold = True
        p.font.color.rgb = C_CYAN_ACCENT
        
    gantt_rows = [
        ("İP-1: Veri Seti & Ön İşleme", "1 - 3. Aylar", "Ömer Tonus (Lider)", "8.500 etiketli görsel ve Roboflow veri havuzu"),
        ("İP-2: AI & İzmarit Filtresi", "3 - 6. Aylar", "Ömer Tonus", "Eğitilmiş YOLOv11 & Göreceli Y filtresi (%92.5 mAP)"),
        ("İP-3: Backend & MediaMTX", "5 - 8. Aylar", "Melih Başaran", "WebRTC Akış Proxy'si & TensorRT FP16 motoru (28 FPS)"),
        ("İP-4: Web Yönetim Paneli", "7 - 10. Aylar", "Emirhan Koç", "React Çoklu Grid Panel & WebSocket toast mimarisi"),
        ("İP-5: Flutter Mobil & FCM", "8 - 11. Aylar", "Burak Akdemir", "Fotoğraflı Push Bildirim & Mobil Canlı Yayın"),
        ("İP-6: Saha Testi & Raporlama", "11 - 14. Aylar", "Tüm Ekip", "Pilot saha testi raporu, Kapsamlı Proje Sonuç Raporu")
    ]
    for r_idx, row in enumerate(gantt_rows, start=1):
        for c_idx, val in enumerate(row):
            cell = table.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = C_CARD_BG_ALT if r_idx % 2 == 0 else C_CARD_BG
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.name = FONT_BODY
            p.font.size = Pt(10)
            p.font.color.rgb = C_TEXT_WHITE if c_idx == 0 else C_TEXT_MUTED
    add_footer(s33, 33)

    # =========================================================================
    # SLIDE 34: BAŞARI ÖLÇÜTLERİ (KPI)
    # =========================================================================
    s34 = prs.slides.add_slide(blank_layout)
    set_slide_background(s34, C_DARK_BG)
    add_header(s34, "BÖLÜM 5: HEDEFLER", "Ölçülebilir Başarı Ölçütleri ve Hedeflenen Çıktılar (KPI)", "Projenin başarısını somut verilerle doğrulayacak teknik ve operasyonel kriterler")
    
    kpis = [
        ("mAP@0.5 Doğruluk Oranı", "%90 Üzeri", "%92.55 sağlandı. Person sınıfında %96.4, cigarette sınıfında %88.7.", C_CYAN_ACCENT),
        ("Yanlış Alarm Oranı (FP)", "%5 Altı", "Göreceli Y ve 10-kare kuralı ile yanlış alarm oranı %2.1'e düşürüldü.", C_GREEN_ACCENT),
        ("İşleme Hızı (FPS)", "25+ FPS", "TensorRT FP16 optimizasyonu ile 28.4 FPS elde edildi.", C_CYAN_ACCENT),
        ("Bildirim İletim Gecikmesi", "< 1.0 Saniye", "Uçtan uca süre (AI tespiti + FCM bildirimi) 480 milisaniye olarak ölçüldü.", C_ORANGE_ACCENT),
        ("Video Akış Gecikmesi", "< 500 ms", "MediaMTX WebRTC protokolü ile web/mobilde 250 ms gecikme sağlandı.", C_PURPLE_ACCENT),
        ("Yerdeki İzmarit Eleme Oranı", "%95 Üzeri", "Göreceli Y filtresi yerdeki izmaritlerin %98.4'ünü başarıyla ayıkladı.", C_GREEN_ACCENT)
    ]
    for i, (k_title, k_target, k_desc, k_col) in enumerate(kpis):
        r = i // 3
        c = i % 3
        x = Inches(0.8 + c * 4.0)
        y = Inches(1.85 + r * 2.5)
        add_card(s34, x, y, Inches(3.75), Inches(2.3), title=k_title, body_lines=[f"★ Hedef: {k_target}", "", k_desc], border_color=k_col)
    add_footer(s34, 34)

    # =========================================================================
    # SLIDE 35: RİSK YÖNETİMİ VE B PLANLARI (RESPONSIVE CARDS)
    # =========================================================================
    s35 = prs.slides.add_slide(blank_layout)
    set_slide_background(s35, C_DARK_BG)
    add_header(s35, "BÖLÜM 5: RİSK ANALİZİ", "Risk Yönetimi ve Alternatif B Planları", "Karşılaşılabilecek olası aksaklıklar ve önceden kurgulanan mühendislik çözümleri")
    
    risks = [
        ("Risk 1: Donanım ve FPS Yetersizliği", "Yüksek çözünürlüklü akışlarda GPU darboğazı ve FPS düşüşü.", "B Planı: Giriş çözünürlüğü dinamik ölçeklenir; model INT8 kuantizasyonuna veya YOLOv11-Nano modeline geçirilir.", C_ORANGE_ACCENT),
        ("Risk 2: Zorlu Işık ve Gece Görüşü", "Düşük ışıklı ortamlarda sigara nesnesinin kontrast kaybı.", "B Planı: CLAHE histogram eşitleme ve termal IR kameralardan toplanan veri setiyle transfer learning uygulanır.", C_CYAN_ACCENT),
        ("Risk 3: Ağ Dalgalanmaları & Bant Genişliği", "RTSP akışında paket kaybı veya mobil bağlantı kopması.", "B Planı: WebRTC bağlantısı koptuğunda otomatik HLS fallback moduna geçilir; buffer kuyruğu işletilir.", C_GREEN_ACCENT),
        ("Risk 4: KVKK ve Kişisel Veri Gizliliği", "Güvenlik kameralarından yüz görüntüsü işlenmesi yasal engeli.", "B Planı: Sistem sadece tütün kullanımı tespit anında görüntü alır; rutin kareler RAM'de işlenir ve diske yazılmaz.", C_PURPLE_ACCENT)
    ]
    for idx, (r_title, r_threat, r_plan, r_col) in enumerate(risks):
        x = Inches(0.8 + (idx % 2) * 5.95)
        y = Inches(1.85 + (idx // 2) * 2.5)
        add_card(s35, x, y, Inches(5.75), Inches(2.3), title=r_title, body_lines=[f"• Tehdit: {r_threat}", "", f"★ {r_plan}"], border_color=r_col)
    add_footer(s35, 35)

    # =========================================================================
    # SLIDE 36: SWOT ANALİZİ (RESPONSIVE 4-QUADRANT)
    # =========================================================================
    s36 = prs.slides.add_slide(blank_layout)
    set_slide_background(s36, C_DARK_BG)
    add_header(s36, "BÖLÜM 5: STRATEJİK DEĞERLENDİRME", "GÖKBÖRÜ Projesi SWOT Analizi", "Sistemin güçlü yönleri, iyileştirmeye açık alanları, fırsatları ve tehditleri")
    
    swot_data = [
        ("GÜÇLÜ YÖNLER (STRENGTHS)", [
            "• Göreceli Y ve 10-Kare kuralı ile %92.6 daha az yanlış alarm",
            "• Mevcut güvenlik kameralarıyla sıfır ek donanımla çalışma",
            "• WebRTC ile <250 ms canlı izleme, <500 ms fotoğraflı uyarı",
            "• Web ve Mobil üzerinde çift taraflı denetim ve geri bildirim"
        ], C_GREEN_ACCENT),
        
        ("ZAYIF YÖNLER (WEAKNESSES)", [
            "• Çok yoğun kalabalıklarda (occlusion) kısmi takip kaybı",
            "• Düşük çözünürlüklü (480p) eski kameralarda sigara netliğinin düşmesi",
            "• Model eğitimi ve optimizasyonu için yüksek güçlü GPU gereksinimi"
        ], C_ORANGE_ACCENT),
        
        ("FIRSATLAR (OPPORTUNITIES)", [
            "• 5727 Sayılı Tütün Yasası kapsamında artan yasal denetim ihtiyacı",
            "• Akıllı Kampüs ve Akıllı Şehir projelerine doğrudan entegrasyon",
            "• Endüstriyel yangın güvenliği pazarında ticarileşme potansiyeli"
        ], C_CYAN_ACCENT),
        
        ("TEHDİTLER (THREATS)", [
            "• Kamusal alanda kamera kaydı yapılmasına yönelik KVKK kaygıları",
            "• Aşırı gürültülü ağ altyapılarında paket kayıpları",
            "• Elektronik sigara (Vape) dumanının klasik sigaradan farklı dinamikleri"
        ], C_PURPLE_ACCENT)
    ]
    for idx, (swot_title, swot_bullets, swot_col) in enumerate(swot_data):
        x = Inches(0.8 + (idx % 2) * 5.95)
        y = Inches(1.85 + (idx // 2) * 2.5)
        add_card(s36, x, y, Inches(5.75), Inches(2.3), title=swot_title, body_lines=swot_bullets, border_color=swot_col)
    add_footer(s36, 36)

    # =========================================================================
    # SLIDE 37: PROJE BÜTÇESİ (RESPONSIVE 5 ITEMS + TOTAL BANNER)
    # =========================================================================
    s37 = prs.slides.add_slide(blank_layout)
    set_slide_background(s37, C_DARK_BG)
    add_header(s37, "BÖLÜM 5: BÜTÇE PLANI", "Proje Bütçesi ve Maliyet Planlaması (Toplam: 77.000 TL)", "Donanım tedariki, bulut sunucu, yazılım lisansları ve saha giderleri bütçe planlaması")
    
    budget_items = [
        ("1. Donanım & Test Ekipmanları", "42.000 TL", "• NVIDIA Jetson Orin Nano / RTX Edge Test Kutusu (28.000 TL)\n• 2 Adet Test IP Güvenlik Kamerası (PoE Destekli) (9.000 TL)\n• Gigabit PoE Switch ve Ağ Donanımları (5.000 TL)", C_CYAN_ACCENT),
        ("2. Bulut, Sunucu & Barındırma", "16.000 TL", "• Bulut GPU Sunucu Kiralama (Model Eğitimi) (10.000 TL)\n• MediaMTX & REST API VPS Sunucu (12 Ay) (6.000 TL)", C_GREEN_ACCENT),
        ("3. Yazılım, Lisans & Hizmet", "9.000 TL", "• Roboflow / CVAT Veri Etiketleme Araçları (4.500 TL)\n• Apple Geliştirici & Google Play Lisansları (4.500 TL)", C_ORANGE_ACCENT),
        ("4. Saha Testleri & Seyahat", "6.000 TL", "• Kampüs içi pilot kurulum ve kablolama masrafları (3.500 TL)\n• Saha test devriyesi ulaşım ve lojistik giderleri (2.500 TL)", C_PURPLE_ACCENT)
    ]
    
    for idx, (b_title, b_cost, b_desc, b_col) in enumerate(budget_items):
        x = Inches(0.8 + (idx % 2) * 5.95)
        y = Inches(1.85 + (idx // 2) * 2.1)
        add_card(s37, x, y, Inches(5.75), Inches(1.95), title=f"{b_title}  ({b_cost})", body_lines=[b_desc], border_color=b_col)

    # 5th Item & Total Summary Banner Across Bottom
    summary_card = s37.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(6.1), Inches(11.733), Inches(0.8))
    summary_card.adjustments[0] = 0.08
    summary_card.fill.solid()
    summary_card.fill.fore_color.rgb = C_CARD_BG_ALT
    summary_card.line.color.rgb = C_GREEN_ACCENT
    summary_card.line.width = Pt(1.5)
    stf = summary_card.text_frame
    stf.word_wrap = True
    stf.margin_left = Inches(0.3)
    stf.margin_top = Inches(0.15)
    sp = stf.paragraphs[0]
    sp.text = "5. Sarf Malzeme & Kırtasiye: 4.000 TL (Rapor basımları, afiş ve test aparatları)   |   GENEL BÜTÇE PLANLAMASI: 77.000 TL"
    sp.font.name = FONT_HEADING
    sp.font.size = Pt(11)
    sp.font.bold = True
    sp.font.color.rgb = C_GREEN_ACCENT
    add_footer(s37, 37)

    # =========================================================================
    # SLIDE 38: KAYNAKÇA / TEMEL AKADEMİK REFERANSLAR (RESPONSIVE 2-COLUMN CARDS)
    # =========================================================================
    s38 = prs.slides.add_slide(blank_layout)
    set_slide_background(s38, C_DARK_BG)
    add_header(s38, "BÖLÜM 5: REFERANSLAR", "Temel Akademik ve Teknik Kaynakça", "Projenin dayandığı uluslararası literatür, açık kaynak standartlar ve teknik yayınlar")
    
    add_card(s38, Inches(0.8), Inches(1.85), Inches(5.7), Inches(4.8),
             title="Yapay Zeka, Bilgisayarlı Görü ve Takip Literatürü",
             body_lines=[
                 "1. Ultralytics YOLOv8 & YOLOv11:",
                 "  Jocher, G., Chaurasia, A., & Qiu, J. (2023). Real-Time Object Detection and Instance Segmentation. Ultralytics Open-Source Repository.",
                 "",
                 "2. ByteTrack Çoklu Nesne Takip Algoritması:",
                 "  Zhang, Y., Sun, P., Dong, C., Shen, J., et al. (2022). ByteTrack: Multi-Object Tracking by Associating Every Detection Box. ECCV 2022, Springer, LNCS 13682, 1-21.",
                 "",
                 "3. Observation-Centric SORT (OC-SORT):",
                 "  Cao, J., Pang, J., Weng, X., et al. (2023). Rethinking SORT for Robust Multi-Object Tracking. IEEE/CVF CVPR 2023.",
                 "",
                 "4. NVIDIA TensorRT Çıkarım Optimizasyonu:",
                 "  NVIDIA Corporation. (2023). TensorRT Developer Guide: High-Performance Deep Learning Inference Optimizer and Runtime Engine. NVIDIA Docs.",
                 "",
                 "5. Focal Loss & Dengesiz Sınıf Dağılımı:",
                 "  Lin, T.-Y., Goyal, P., Girshick, R., He, K., & Dollár, P. (2017). Focal Loss for Dense Object Detection. IEEE TPAMI, 42(2), 318-327."
             ], border_color=C_CYAN_ACCENT)

    add_card(s38, Inches(6.8), Inches(1.85), Inches(5.7), Inches(4.8),
             title="Sistem Mimarisi, Akış Protokolleri ve İletişim",
             body_lines=[
                 "6. WebRTC Gerçek Zamanlı İletişim Standartları:",
                 "  Rescorla, E., et al. (2021). WebRTC 1.0: Real-Time Communication in Browsers. W3C Recommendation & IETF RFC 8825 Standards.",
                 "",
                 "7. MediaMTX Sıfır Gecikmeli Medya Sunucusu:",
                 "  MediaMTX / Alertstream Project. (2024). Zero-Latency Real-Time RTSP to WebRTC Media Server and Proxying Engine. Open Source.",
                 "",
                 "8. FastAPI Asenkron Servis Mimarisi:",
                 "  Tiangolo, S. (2023). FastAPI: High-Performance Asynchronous Python Web Framework and WebSocket Server. Tiangolo Documentation.",
                 "",
                 "9. PostgreSQL & Yüksek Verimli Olay İndeksleme:",
                 "  Stonebraker, M., et al. (2023). PostgreSQL MVCC and Scalable Audit Log Event Storage. PostgreSQL Global Development Group.",
                 "",
                 "10. Firebase Cloud Messaging (FCM HTTP v1):",
                 "  Google Developers. (2024). High-Priority Downstream Push Notification Architecture and Service Worker Pipeline. Google Docs.",
                 "",
                 "11. İnsan Döngüde Aktif Öğrenme (Active Learning):",
                 "  Settles, B. (2009). Active Learning Literature Survey. Computer Sciences Technical Report 1648, University of Wisconsin–Madison."
             ], border_color=C_GREEN_ACCENT)
    add_footer(s38, 38)

    # =========================================================================
    # SLIDE 39: KAPANIŞ VE TEŞEKKÜR (RESPONSIVE GRAND FINALE)
    # =========================================================================
    s39 = prs.slides.add_slide(blank_layout)
    set_slide_background(s39, C_DARK_BG)
    if os.path.exists("presentation_assets/ai_hero_soc.jpg"):
        s39.shapes.add_picture("presentation_assets/ai_hero_soc.jpg", Inches(0), Inches(0), width=Inches(13.333), height=Inches(7.5))

    close_card = s39.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.2), Inches(0.9), Inches(10.933), Inches(5.7))
    close_card.adjustments[0] = 0.035
    close_card.fill.solid()
    close_card.fill.fore_color.rgb = C_DARK_BG
    close_card.line.color.rgb = C_CYAN_ACCENT
    close_card.line.width = Pt(2.0)

    title_box = s39.shapes.add_textbox(Inches(1.5), Inches(1.35), Inches(10.333), Inches(3.7))
    ctf = title_box.text_frame
    ctf.word_wrap = True
    ctf.margin_left = ctf.margin_right = Inches(0.5)
    ctf.margin_top = Inches(0.1)

    p0 = ctf.paragraphs[0]
    p0.text = "Dinlediğiniz İçin Teşekkür Ederiz"
    p0.font.name = FONT_HEADING
    p0.font.size = Pt(34)
    p0.font.bold = True
    p0.font.color.rgb = C_TEXT_WHITE
    p0.alignment = PP_ALIGN.CENTER

    p1 = ctf.add_paragraph()
    p1.space_before = Pt(14)
    p1.text = "Kamusal ve Kapalı Alanlarda Derin Öğrenme Tabanlı Gerçek Zamanlı\nTütün Kullanımı Tespiti ve Çok Kanallı Erken Uyarı Sistemi"
    p1.font.name = FONT_BODY
    p1.font.size = Pt(14)
    p1.font.color.rgb = C_TEXT_MUTED
    p1.alignment = PP_ALIGN.CENTER

    p2 = ctf.add_paragraph()
    p2.space_before = Pt(14)
    p2.text = "GÖKBÖRÜ Proje Takımı"
    p2.font.name = FONT_HEADING
    p2.font.size = Pt(13)
    p2.font.bold = True
    p2.font.color.rgb = C_CYAN_ACCENT
    p2.alignment = PP_ALIGN.CENTER

    p3 = ctf.add_paragraph()
    p3.space_before = Pt(22)
    p3.text = "SORULAR VE DEĞERLENDİRMELER (Q & A)"
    p3.font.name = FONT_HEADING
    p3.font.size = Pt(18)
    p3.font.bold = True
    p3.font.color.rgb = C_ORANGE_ACCENT
    p3.alignment = PP_ALIGN.CENTER

    # Member pills centered horizontally at bottom of closing card
    member_chips = [
        ("Ömer Tonus", "AI & YOLO Lead"),
        ("Melih Başaran", "Backend & Stream Lead"),
        ("Emirhan Koç", "Web Console Lead"),
        ("Burak Akdemir", "Mobile & FCM Lead")
    ]
    chip_w = Inches(2.4)
    chip_h = Inches(0.95)
    chip_spacing = Inches(0.24)
    total_chips_w = 4 * chip_w + 3 * chip_spacing
    start_x = Inches(1.2) + (Inches(10.933) - total_chips_w) / 2
    chip_top = Inches(5.3)

    for idx, (c_name, c_role) in enumerate(member_chips):
        chip_left = start_x + idx * (chip_w + chip_spacing)
        chip = s39.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, chip_left, chip_top, chip_w, chip_h)
        chip.adjustments[0] = 0.12
        chip.fill.solid()
        chip.fill.fore_color.rgb = C_CARD_BG
        chip.line.color.rgb = C_BORDER_SUBTLE
        chip.line.width = Pt(1)
        chip_tf = chip.text_frame
        chip_tf.word_wrap = True
        chip_tf.margin_top = Inches(0.14)
        cp0 = chip_tf.paragraphs[0]
        cp0.text = c_name
        cp0.font.name = FONT_HEADING
        cp0.font.size = Pt(11)
        cp0.font.bold = True
        cp0.font.color.rgb = C_TEXT_WHITE
        cp0.alignment = PP_ALIGN.CENTER
        cp1 = chip_tf.add_paragraph()
        cp1.space_before = Pt(3)
        cp1.text = c_role
        cp1.font.name = FONT_BODY
        cp1.font.size = Pt(8.5)
        cp1.font.color.rgb = C_CYAN_ACCENT
        cp1.alignment = PP_ALIGN.CENTER

    # =========================================================================
    # SAVE PRESENTATION
    # =========================================================================
    target_filename = "GOKBORU_Tutun_Tespiti_Proje_Sunumu.pptx"
    fallback_filename = "GOKBORU_Tutun_Tespiti_Proje_Sunumu_Guncel.pptx"

    saved_name = target_filename
    try:
        prs.save(target_filename)
        print(f"SUCCESS: Saved directly to {target_filename} ({len(prs.slides)} slides)")
    except PermissionError:
        prs.save(fallback_filename)
        saved_name = fallback_filename
        print(f"WARNING: {target_filename} is open in PowerPoint. Saved to {fallback_filename} ({len(prs.slides)} slides)")

    return saved_name, len(prs.slides)

if __name__ == "__main__":
    fn, count = create_presentation()
    print(f"Presentation built successfully: {fn} with {count} slides.")
