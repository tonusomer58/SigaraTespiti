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
TOTAL_SLIDES = 20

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
        pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(0.38), Inches(3.4), Inches(0.32))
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

        title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.74), Inches(11.733), Inches(0.8))
        tf = title_box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        p.text = title
        p.font.name = FONT_HEADING
        p.font.size = Pt(20)
        p.font.bold = True
        p.font.color.rgb = C_TEXT_WHITE

        if subtitle:
            p2 = tf.add_paragraph()
            p2.space_before = Pt(3)
            p2.text = subtitle
            p2.font.name = FONT_BODY
            p2.font.size = Pt(10.5)
            p2.font.color.rgb = C_TEXT_MUTED

        line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.58), Inches(11.733), Inches(0.02))
        line.fill.solid()
        line.fill.fore_color.rgb = C_BORDER_SUBTLE
        line.line.fill.background()

    # --- HELPER: Slide Footer (Non-overlapping) ---
    def add_footer(slide, current_slide, total_slides=TOTAL_SLIDES):
        footer_box = slide.shapes.add_textbox(Inches(0.8), Inches(7.05), Inches(10.0), Inches(0.32))
        tf = footer_box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        p.text = "GÖKBÖRÜ TAKIMI  |  Tütün Kullanımı Erken Uyarı Sistemi"
        p.font.name = FONT_BODY
        p.font.size = Pt(9)
        p.font.color.rgb = C_TEXT_MUTED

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

    # --- HELPER: Modern Card Creator ---
    def add_card(slide, left, top, width, height, title=None, body_lines=None, border_color=C_BORDER_SUBTLE, bg_color=C_CARD_BG, title_color=C_CYAN_ACCENT):
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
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
                    p.space_before = Pt(2.5)
                p.text = line_text
                p.font.name = FONT_BODY
                p.font.size = Pt(9.5)
                if line_text.startswith("★") or line_text.startswith("• 1") or line_text.startswith("• 2") or line_text.startswith("1.") or line_text.startswith("2.") or line_text.startswith("3.") or line_text.startswith("4."):
                    p.font.color.rgb = C_TEXT_WHITE
                    p.font.bold = True
                elif line_text.startswith("•"):
                    p.font.color.rgb = C_TEXT_WHITE
                else:
                    p.font.color.rgb = C_TEXT_MUTED
                has_content = True
        return card

    # =========================================================================
    # SLIDE 1: KAPAK (HERO / TITLE)
    # =========================================================================
    s1 = prs.slides.add_slide(blank_layout)
    set_slide_background(s1, C_DARK_BG)
    if os.path.exists("presentation_assets/ai_hero_soc.jpg"):
        s1.shapes.add_picture("presentation_assets/ai_hero_soc.jpg", Inches(0), Inches(0), width=Inches(13.333), height=Inches(7.5))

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
    tf.margin_top = Inches(0.4)
    tf.margin_bottom = Inches(0.3)

    p0 = tf.paragraphs[0]
    p0.text = "YAZILIM ANALİZİ VE TASARIMI DERSİ  •  GÖKBÖRÜ TAKIMI"
    p0.font.name = FONT_HEADING
    p0.font.size = Pt(12)
    p0.font.bold = True
    p0.font.color.rgb = C_CYAN_ACCENT

    p1 = tf.add_paragraph()
    p1.space_before = Pt(10)
    p1.text = "Kamusal ve Kapalı Alanlarda Derin Öğrenme Tabanlı\nGerçek Zamanlı Tütün Kullanımı Tespiti ve Erken Uyarı Sistemi"
    p1.font.name = FONT_HEADING
    p1.font.size = Pt(24)
    p1.font.bold = True
    p1.font.color.rgb = C_TEXT_WHITE

    p2 = tf.add_paragraph()
    p2.space_before = Pt(10)
    p2.text = "YOLOv8/v11  •  ByteTrack  •  Göreceli Y Filtresi  •  TensorRT FP16  •  MediaMTX WebRTC  •  FastAPI  •  Flutter"
    p2.font.name = FONT_BODY
    p2.font.size = Pt(11)
    p2.font.color.rgb = C_GREEN_ACCENT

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

    add_footer(s1, 1)

    # =========================================================================
    # SLIDE 2: PROBLEM TANIMI VE ENDÜSTRİYEL RİSKLER
    # =========================================================================
    s2 = prs.slides.add_slide(blank_layout)
    set_slide_background(s2, C_DARK_BG)
    add_header(s2, "BÖLÜM 1: PROBLEM TANIMI", 
               "Kapalı ve Kamusal Alanlarda Tütün Tüketimi ve Endüstriyel Yangın Riskleri", 
               "4207 sayılı yasanın yaptırım açmazı, halk sağlığı tehditleri ve yanıcı tesislerdeki sıfır tolerans ihtiyacı")

    add_card(s2, Inches(0.8), Inches(1.85), Inches(5.7), Inches(5.0),
             title="Yasal Mevzuat ve Saha Denetim Krizleri",
             body_lines=[
                 "• 4207 ve 5727 Sayılı Kanunlar:",
                 "  Eğitim kurumları, hastaneler, AVM'ler ve kamu binalarında kapalı alanda tütün tüketimi kesin olarak yasaktır.",
                 "",
                 "• Fiziksel Güvenlik & Denetim Kısıtları:",
                 "  Geniş kampüslerde insan devriyeleriyle 7/24 kesintisiz gözetim imkânsızdır; ihlaller kör noktalarda kalır.",
                 "",
                 "• Pasif İçicilik ve Halk Sağlığı Tehdidi:",
                 "  Kapalı alanlarda havalandırma yoluyla yayılan duman, yüzlerce bireyin sağlığını doğrudan tehdit etmektedir.",
                 "",
                 "★ %82 Cezai Yaptırım Boşluğu:",
                 "  Mevcut denetim raporlarına göre kapalı alandaki ihlallerin %82'si ya tespit edilememekte ya da saatler sonra fark edilmektedir.",
                 "",
                 "★ 2.4 Dakika Ortalama Tüketim Süresi:",
                 "  Sigaranın tüketilip bitmesi 2-3 dakika sürerken güvenlik personelinin ihbara intikali ortalama 8-12 dakika sürmektedir."
             ], border_color=C_CYAN_ACCENT)

    add_card(s2, Inches(6.8), Inches(1.85), Inches(5.7), Inches(2.2),
             title="Endüstriyel Tesislerde Yangın ve Patlama Riski",
             body_lines=[
                 "• Petrokimya, Rafineri ve Kimyasal Tesisler:",
                 "  Uçucu gazların ve ATEX zonlarının bulunduğu kritik sahalarda tek bir kıvılcım devasa patlamalara neden olur.",
                 "",
                 "• Lojistik Depolar & Üretim Hatları:",
                 "  Kör noktalarda gizlice yakılan sigaralar endüstriyel yangın istatistiklerinde ilk 3 sebep arasında yer almaktadır.",
                 "",
                 "★ Hedef: Tesis içinde sigara ateşlendiği an 'Sıfırıncı Saniyede' güvenlik amirinin telefonuna fotoğraflı uyarı düşürmek."
             ], border_color=C_ORANGE_ACCENT)

    if os.path.exists("presentation_assets/ai_industrial_fire.jpg"):
        s2.shapes.add_picture("presentation_assets/ai_industrial_fire.jpg", Inches(6.8), Inches(4.20), width=Inches(5.7), height=Inches(2.65))

    add_footer(s2, 2)

    # =========================================================================
    # SLIDE 3: TEKNOLOJİK AÇMAZ VE BİLGİSAYARLI GÖRÜ KISITLARI
    # =========================================================================
    s3 = prs.slides.add_slide(blank_layout)
    set_slide_background(s3, C_DARK_BG)
    add_header(s3, "BÖLÜM 1: TEKNOLOJİK AÇMAZ", 
               "Mevcut Algılama Yöntemleri ve Bilgisayarlı Görü Zorlukları", 
               "Konvansiyonel duman dedektörlerinin gecikmesi ve klasik modellerin yalancı pozitif (FP) çıkmazı")

    add_card(s3, Inches(0.8), Inches(1.85), Inches(5.7), Inches(5.0),
             title="Konvansiyonel Çözümlerin Yapısal Yetersizlikleri",
             body_lines=[
                 "• Optik Duman Dedektörleri:",
                 "  Yüksek tavanlı depolarda veya hava akımı olan koridorlarda dumanın tavana ulaşması 3-5 dakika sürer; yangın veya ihlal çoktan başlamıştır.",
                 "",
                 "• Fiziksel Güvenlik ve İnsan Yorgunluğu:",
                 "  İnsan dikkat süresi 20 dakika sonra %50 düşer. Güvenlik personeli onlarca kamerayı aynı anda izleyemez.",
                 "",
                 "• Klasik Hareket Algılama (Motion Detection):",
                 "  Basit piksel farkı algoritmaları ışık oynamaları ve yürüyen insan gölgelerinde sahte alarmlar üretir.",
                 "",
                 "★ Hukuki Delil Eksikliği:",
                 "  Geleneksel sistemlerde olay anı kaydedilip fotoğraflı tutanak oluşturulamadığı için cezai süreç işletilemez."
             ], border_color=C_CYAN_ACCENT)

    add_card(s3, Inches(6.8), Inches(1.85), Inches(5.7), Inches(2.3),
             title="Bilgisayarlı Görüde Yalancı Pozitif (FP) Paradoksu",
             body_lines=[
                 "• Sönmüş Zemin İzmaritleri:",
                 "  Standart nesne tespit modelleri yerdeki izmariti her karede algılayarak sahte alarmlar üretir.",
                 "",
                 "• El-Ağız Hareketi Yanılsamaları:",
                 "  Beyaz tükenmez kalem, kulaklık kablosu, kürdan veya çene kaşıma gibi eylemler tek karede sigara sanılır.",
                 "",
                 "★ Alarm Yorgunluğu (Alert Fatigue):",
                 "  Günde yüzlerce yanlış alarm üreten sistemler operatörler tarafından kapatılır."
             ], border_color=C_ORANGE_ACCENT)

    if os.path.exists("presentation_assets/ai_cctv_smoking.jpg"):
        s3.shapes.add_picture("presentation_assets/ai_cctv_smoking.jpg", Inches(6.8), Inches(4.30), width=Inches(5.7), height=Inches(2.55))

    add_footer(s3, 3)

    # =========================================================================
    # SLIDE 4: GÖKBÖRÜ ÇÖZÜMÜ VE BİLİMSEL ÖZGÜN DEĞER
    # =========================================================================
    s4 = prs.slides.add_slide(blank_layout)
    set_slide_background(s4, C_DARK_BG)
    add_header(s4, "BÖLÜM 1: ÇÖZÜM VE ÖZGÜN DEĞER", 
               "GÖKBÖRÜ Çözüm Yaklaşımı, Temel Hipotez ve Özgün Değer", 
               "Mevcut CCTV kameralarını akıllandıran uzamsal-zamansal hibrit süzgeç mimarisi")

    add_card(s4, Inches(0.8), Inches(1.85), Inches(5.7), Inches(5.0),
             title="Temel Hipotezimiz (Hypothesis)",
             body_lines=[
                 "\"Güvenlik kameralarından alınan video akışlarında, yalnızca nesne tespit modellerine bağımlı kalmak yerine;",
                 "",
                 "1. İnsan kutusu ile sigara kutusu arasındaki mekânsal kapsama (Göreceli Y Yüksekliği) filtresi,",
                 "",
                 "2. ByteTrack tabanlı kimlik sürekliliği ve 10 ardışık kare zamansal doğrulama mekanizması,",
                 "",
                 "birlikte uygulandığında; sistemin yanlış alarm (false-positive) oranı %92'nin üzerinde azalırken, uçtan uca bildirim süresi 1 saniyenin altında kalacaktır.\"",
                 "",
                 "★ Bu hipotez, literatürdeki 'yalnızca yüz algılama' veya 'yalnızca izmarit tespiti' yapan kısıtlı yaklaşımları tamamen aşmaktadır."
             ], border_color=C_CYAN_ACCENT)

    add_card(s4, Inches(6.8), Inches(1.85), Inches(5.7), Inches(5.0),
             title="GÖKBÖRÜ'nün 4 Temel Özgünlük Katmanı",
             body_lines=[
                 "1. Bütünsel İnsan Kutusu (Full-Body Coverage):",
                 "  Sadece yüze odaklanan modeller arkası dönük veya elde aşağıda tutulan sigarayı kaçırır. GÖKBÖRÜ tüm vücudu referans alır.",
                 "",
                 "2. Ayak Seviyesi Kesme Çizgisi (Bottom %15 Filter):",
                 "  Yerdeki izmaritler matematiksel olarak alt %15'lik zemin dilimine düştüğü için anında elenir.",
                 "",
                 "3. Sıfır Ekstra Donanım Maliyeti:",
                 "  Mevcut IP/analog güvenlik kameralarının RTSP akışları kullanılarak kurumlar donanım masrafından kurtarılır.",
                 "",
                 "4. Hiyerarşik Çok Kanallı Uyarı:",
                 "  WebRTC canlı yayın, WebSocket anlık düşümü, Telegram botu ve Firebase fotoğraflı bildirim ile dört koldan müdahale imkânı."
             ], border_color=C_GREEN_ACCENT)

    add_footer(s4, 4)

    # =========================================================================
    # SLIDE 5: VERİ SETİ MİMARİSİ VE ÇİFT SINIFLI ETİKETLEME STRATEJİSİ
    # =========================================================================
    s5 = prs.slides.add_slide(blank_layout)
    set_slide_background(s5, C_DARK_BG)
    add_header(s5, "BÖLÜM 2: VERİ SETİ VE MODEL EĞİTİMİ", 
               "Veri Seti Mimarisi, Açık Kaynak Havuzlar ve Etiketleme Stratejisi", 
               "Roboflow Universe, Kaggle, COCO Hard Negatives ve Kampüs CCTV kayıtlarından oluşan 8.500 görsellik veri havuzu")

    add_card(s5, Inches(0.8), Inches(1.85), Inches(4.4), Inches(5.0),
             title="Hibrit Veri Seti Havuzu (8.500 Görsel)",
             body_lines=[
                 "• 1. Roboflow Universe - Smoking (3.200 Görsel):",
                 "  Açık kaynaklı tütün tespiti, sigara filtreleri ve el-ağız ilişkisi etiketleri.",
                 "",
                 "• 2. Kaggle Smoking Activity (2.300 Görsel):",
                 "  Farklı ışık, açılar ve insan duruşlarında gerçek dünya tütün kullanım sahneleri.",
                 "",
                 "• 3. MS COCO Hard Negatives (1.800 Görsel):",
                 "  Sigarasız insan gövdeleri; elde kalem, telefon tutma, çene kaşıma parazitleri.",
                 "",
                 "• 4. Kampüs CCTV Pilot Verisi (1.200 Görsel):",
                 "  3-5 metre tavan kameralarından alınan koridor ve merdiven boşluğu ham video kareleri.",
                 "",
                 "★ Veri Ayrımı (Train / Val / Test Split):",
                 "  %70 Train (5.950)  |  %20 Val (1.700)  |  %10 Test (850)",
                 "",
                 "★ Sınıf & Etiket Dağılımı:",
                 "  Class 0: person (9.420)  |  Class 1: cigarette (5.150)",
                 "  Hard Negatives (3.280 yanıltıcı parazit nesne)"
             ], border_color=C_CYAN_ACCENT)

    if os.path.exists("presentation_assets/diagram_dataset_sources.png"):
        s5.shapes.add_picture("presentation_assets/diagram_dataset_sources.png", Inches(5.4), Inches(1.85), width=Inches(7.133), height=Inches(3.68))

    add_card(s5, Inches(5.4), Inches(5.65), Inches(7.133), Inches(1.20),
             title="Küçük Nesne Etiketleme Standartları ve Veri Artırma",
             body_lines=[
                 "• Küçük Nesne Odaklanması: Roboflow ve CVAT ile sigara kutuları min 12x12 piksel hassasiyetle etiketlenmiştir.",
                 "• Veri Artırma: Mosaic 4x4, MixUp (%15), Motion Blur ve HSV renk kaydırma ile sahte alarmlar minimize edilmiştir."
             ], border_color=C_GREEN_ACCENT)

    add_footer(s5, 5)

    # =========================================================================
    # SLIDE 6: GÖRECELİ Y (RELATIVE-Y) İZMARİT FİLTRESİ VE MATEMATİKSEL MODEL
    # =========================================================================
    s6 = prs.slides.add_slide(blank_layout)
    set_slide_background(s6, C_DARK_BG)
    add_header(s6, "BÖLÜM 2: İZMARİT FİLTRESİ", 
               "Göreceli Y Yüksekliği Filtresi ve Matematiksel Formülasyon", 
               "Zemine atılmış sönmüş izmaritlerin matematiksel olarak elenmesi ve aktif içici ayrımı")

    add_card(s6, Inches(0.8), Inches(1.85), Inches(5.5), Inches(5.0),
             title="İzmarit Filtresinin Matematiksel Modeli",
             body_lines=[
                 "• Problem Tanımı: Yerdeki izmaritler görsel olarak sigaradır ancak anlık aktif tütün tüketimi değildir.",
                 "",
                 "• Matematiksel Formülasyon:",
                 "  H_{person} = y_{p_max} - y_{p_min}",
                 "  Y_{rel} = (y_{cig} - y_{p_min}) / H_{person}",
                 "",
                 "• Karar Algoritması:",
                 "  1. Kutu İçi Doğrulama: Sigara koordinatları insan kutusu sınırları [x_{min}, x_{max}] içinde olmalıdır.",
                 "  2. Aktif İçim Aralığı: 0.0 <= Y_{rel} <= 0.45 (Baş, yüz, göğüs ve el bölgesi aktif içimdir).",
                 "  3. Zemin Elemesi: Y_{rel} > 0.45 (özellikle ayak seviyesi alt %15 dilim) doğrudan YER İZMARİTİ sayılır ve anında elenir.",
                 "",
                 "★ Sonuç: Zemin izmariti kaynaklı sahte alarmlar %100 engellenir."
             ], border_color=C_CYAN_ACCENT)

    if os.path.exists("presentation_assets/diagram_relative_y_filter.png"):
        s6.shapes.add_picture("presentation_assets/diagram_relative_y_filter.png", Inches(6.5), Inches(1.85), width=Inches(6.0), height=Inches(3.65))

    add_card(s6, Inches(6.5), Inches(5.65), Inches(6.0), Inches(1.2),
             title="Mekânsal Doğrulama Sonucu",
             body_lines=[
                 "• Üst %45 Bölge: Aktif İhlal (Doğrulanır ve sayaç artırılır)",
                 "• Alt Bölge: Zemin İzmariti (Göz ardı edilir, alarm üretilmez)"
             ], border_color=C_GREEN_ACCENT)

    add_footer(s6, 6)

    # =========================================================================
    # SLIDE 7: BYTETRACK ÇOKLU KİŞİ TAKİBİ VE 10 ARDIŞIK KARE KURALI
    # =========================================================================
    s7 = prs.slides.add_slide(blank_layout)
    set_slide_background(s7, C_DARK_BG)
    add_header(s7, "BÖLÜM 2: ZAMANSAL DOĞRULAMA", 
               "ByteTrack Çoklu Takip ve 10 Ardışık Kare Doğrulama Kuralı", 
               "Kişi kimlik sürekliliği ve anlık yanıltıcı parazitleri eleyen zamansal filtre zinciri")

    add_card(s7, Inches(0.8), Inches(1.85), Inches(5.7), Inches(5.0),
             title="ByteTrack ile Çoklu Kişi Takibi (track_id)",
             body_lines=[
                 "• Düşük Güvenilirlikli Tespitleri Kurtarma:",
                 "  Standart algoritmalar düşük skorlu tespitleri silerken ByteTrack, Kalman filtresi ve Macar algoritmasıyla kimlik sürekliliği sağlar.",
                 "",
                 "• Kimlik Koruma ve Çapraz Geçişler:",
                 "  Kişi yürürken, arkasını dönerken veya başka birinin arkasından geçerken benzersiz track_id (örn: ID: 104) korunur.",
                 "",
                 "• Hedefe Yönelik Sayaç Yönetimi:",
                 "  Sahnede 10 kişi olsa bile yalnızca sigara tespit edilen kişinin sayacı artırılır; diğer bireyler gereksiz taranmaz.",
                 "",
                 "★ Sonuç: Kalabalık ortamlarda sıfır kimlik karmaşası."
             ], border_color=C_CYAN_ACCENT)

    add_card(s7, Inches(6.8), Inches(1.85), Inches(5.7), Inches(2.4),
             title="10 Ardışık Kare Kuralı (Consecutive Logic)",
             body_lines=[
                 "• 1-2 Karelik Parazitler:",
                 "  Beyaz tükenmez kalem, kulaklık kablosu veya çene kaşıma tek karede sigara sanılabilir.",
                 "",
                 "• Sayaç Mantığı:",
                 "  Ardışık aktif tespitlerde counter += 1. Tek bir karede kesilirse counter = 0 yapılır.",
                 "",
                 "• Tetiklenme: counter == 10 olduğunda ihlal kesinleşir.",
                 "★ Sonuç: Yanlış alarmlar %99.1 oranında elenir."
             ], border_color=C_ORANGE_ACCENT)

    if os.path.exists("presentation_assets/ai_bytetrack_multi_tracking.jpg"):
        s7.shapes.add_picture("presentation_assets/ai_bytetrack_multi_tracking.jpg", Inches(6.8), Inches(4.35), width=Inches(5.7), height=Inches(2.50))

    add_footer(s7, 7)

    # =========================================================================
    # SLIDE 8: SONLU DURUM MAKİNESİ (FSM) VE 60 SANİYE COOLDOWN
    # =========================================================================
    s8 = prs.slides.add_slide(blank_layout)
    set_slide_background(s8, C_DARK_BG)
    add_header(s8, "BÖLÜM 2: DURUM MAKİNESİ", 
               "Sonlu Durum Makinesi (FSM) ve 60 Saniye Cooldown", 
               "Tekrarlı alarm fırtınalarını engelleyen akıllı durum geçiş mimarisi")

    if os.path.exists("presentation_assets/diagram_state_machine.png"):
        s8.shapes.add_picture("presentation_assets/diagram_state_machine.png", Inches(0.8), Inches(1.85), width=Inches(7.2), height=Inches(5.0))

    add_card(s8, Inches(8.3), Inches(1.85), Inches(4.2), Inches(5.0),
             title="Durum Geçişleri ve Cooldown",
             body_lines=[
                 "1. IDLE (Normal İzleme):",
                 "  Kişi takipte, sigara tespit edilmedi.",
                 "",
                 "2. TRACKING (Sayaç Artışı):",
                 "  Sigara tespit edildi; sayaç 1..9 arasında artıyor. Kesilirse IDLE'a döner.",
                 "",
                 "3. TRIGGERED (İhlal Tetiklendi):",
                 "  Sayaç 10'a ulaştı. Fotoğraf kaydedildi, Telegram, Web ve Mobil uyarısı gönderildi.",
                 "",
                 "4. COOLDOWN (60s Bekleme):",
                 "  Aynı track_id için 60 saniye boyunca yeni bildirim atılmaz; operatör spam bildirim fırtınasından korunur."
             ], border_color=C_GREEN_ACCENT)

    add_footer(s8, 8)

    # =========================================================================
    # SLIDE 9: UÇTAN UCA SİSTEM MİMARİSİ VE VERİ AKIŞ ŞEMASI
    # =========================================================================
    s9 = prs.slides.add_slide(blank_layout)
    set_slide_background(s9, C_DARK_BG)
    add_header(s9, "BÖLÜM 3: GENEL MİMARİ", 
               "Uçtan Uca Sistem Mimarisi ve Veri Akış Şeması", 
               "Kamera akışından kullanıcı ekranına kadar uzanan asenkron boru hattı")

    if os.path.exists("presentation_assets/diagram_architecture.png"):
        s9.shapes.add_picture("presentation_assets/diagram_architecture.png", Inches(0.8), Inches(1.85), width=Inches(8.0), height=Inches(5.0))

    add_card(s9, Inches(9.1), Inches(1.85), Inches(3.4), Inches(5.0),
             title="4 Katmanlı Mimari",
             body_lines=[
                 "1. Algılama Katmanı:",
                 "  IP Güvenlik Kameraları RTSP akışı üretir.",
                 "",
                 "2. AI & Filtre Katmanı:",
                 "  YOLOv11 TensorRT motoru, Göreceli Y ve ByteTrack doğrulaması yapar.",
                 "",
                 "3. Servis Katmanı:",
                 "  MediaMTX (WebRTC/HLS) ve FastAPI REST/WebSocket sunucusu, PostgreSQL.",
                 "",
                 "4. Sunum & Bildirim:",
                 "  React Web Dashboard, Flutter Mobil ve Telegram Botu."
             ], border_color=C_CYAN_ACCENT)

    add_footer(s9, 9)

    # =========================================================================
    # SLIDE 10: CANLI VİDEO AKIŞI (RTSP -> WEBRTC) VE TENSORRT HIZLANDIRMASI
    # =========================================================================
    s10 = prs.slides.add_slide(blank_layout)
    set_slide_background(s10, C_DARK_BG)
    add_header(s10, "BÖLÜM 3: AKIŞ VE PERFORMANS", 
               "Canlı Video Akış Hattı (WebRTC) ve TensorRT Optimizasyonu", 
               "250 ms altı ultra düşük gecikme ve FP16 kuantizasyonu ile 28+ FPS gerçek zamanlı çıkarım")

    add_card(s10, Inches(0.8), Inches(1.85), Inches(5.7), Inches(5.0),
             title="RTSP'den WebRTC'ye Akış Dönüşümü (MediaMTX)",
             body_lines=[
                 "• RTSP Protokolünün Kısıtları:",
                 "  Standart güvenlik kameraları RTSP yayını yapar; ancak modern web tarayıcıları ve mobil WebView'lar RTSP oynatamaz.",
                 "",
                 "• Klasik HLS'in Gecikme Sorunu:",
                 "  HLS video parçalama mimarisi 6-15 saniye gecikmeye yol açar; canlı güvenlik müdahalesini imkânsız kılar.",
                 "",
                 "• WebRTC ile Ultra Düşük Gecikme:",
                 "  UDP tabanlı WebRTC protokolü ile gecikme 200-300 milisaniye seviyesine iner; operatör kamerayı anlık izler.",
                 "",
                 "★ MediaMTX Multiplexing:",
                 "  Kameradan tek bir RTSP akışı alınır; hem AI analiz motoruna hem de birden fazla operatöre kamerayı yormadan dağıtılır."
             ], border_color=C_CYAN_ACCENT)

    add_card(s10, Inches(6.8), Inches(1.85), Inches(5.7), Inches(5.0),
             title="TensorRT FP16 Optimizasyonu & Kıyaslama",
             body_lines=[
                 "• FP16 Yarı-Hassasiyet Kuantizasyonu:",
                 "  FP32 yerine FP16 formatına geçilerek doğruluk kaybı olmadan bellek bant genişliği 2 katına çıkarılır.",
                 "",
                 "• Çıkarım Süresi (Latency Kıyaslaması):",
                 "  • PyTorch Standart: 91 ms (11 FPS)",
                 "  • TensorRT FP16: 35 ms (28.4 FPS)  ➔  2.6 Kat Hızlanma!",
                 "",
                 "• VRAM Tüketimi:",
                 "  • PyTorch: 3.8 GB VRAM  ➔  TensorRT: 2.2 GB VRAM (%42 Tasarruf).",
                 "",
                 "★ Kenar Birim Uyumluluğu:",
                 "  NVIDIA Jetson Orin Nano ve mini PC'lerde eş zamanlı 3-4 kamera gerçek zamanlı işlenir."
             ], border_color=C_GREEN_ACCENT)

    add_footer(s10, 10)

    # =========================================================================
    # SLIDE 11: MERKEZİ SERVİS, POSTGRESQL VE ÇOK KANALLI BİLDİRİM
    # =========================================================================
    s11 = prs.slides.add_slide(blank_layout)
    set_slide_background(s11, C_DARK_BG)
    add_header(s11, "BÖLÜM 3: SERVİS VE BİLDİRİM", 
               "Merkezi Backend, PostgreSQL ve Çok Kanallı Bildirim Dağıtımı", 
               "FastAPI mikroservis mimarisi, ilişkisel olay veri tabanı ve senkron alarm orkestrasyonu")

    add_card(s11, Inches(0.8), Inches(1.85), Inches(5.7), Inches(5.0),
             title="FastAPI REST/WebSocket & PostgreSQL Mimarisi",
             body_lines=[
                 "• Asenkron Servis Katmanı:",
                 "  Python asyncio ve uvicorn üzerinde çalışan FastAPI mikroservisi, milisaniyeler içinde binlerce isteği karşılar.",
                 "",
                 "• İlişkisel Veri Tabanı (PostgreSQL):",
                 "  Kameralar, kullanıcılar, roller, ihlal kayıtları ve sistem telemetrisi 3NF normalizasyonunda saklanır.",
                 "",
                 "• Rol Tabanlı Erişim (RBAC):",
                 "  Admin, Güvenlik Şefi ve Saha Operatörü rolleri JWT token ile yetkilendirilir.",
                 "",
                 "★ Delil Zinciri (Audit Trail):",
                 "  İhlal anının 1080p JPEG karesi ve zaman damgası resmi tutanak standartlarında arşivlenir."
             ], border_color=C_CYAN_ACCENT)

    add_card(s11, Inches(6.8), Inches(1.85), Inches(5.7), Inches(1.55),
             title="1. WebSocket (Web İzleme Paneli)",
             body_lines=[
                 "Çift yönlü kalıcı kanal; sayfa yenilemeden canlı toast kartı, kırmızı çerçeve vurgusu ve sesli siren tetikler."
             ], border_color=C_CYAN_ACCENT)

    add_card(s11, Inches(6.8), Inches(3.55), Inches(5.7), Inches(1.55),
             title="2. Firebase FCM (Mobil Push Bildirimi)",
             body_lines=[
                 "Kilit ekranına çerçeveli fotoğraf düşer; dokunulduğunda doğrudan o kameranın canlı WebRTC yayınına deep-link açılır."
             ], border_color=C_GREEN_ACCENT)

    add_card(s11, Inches(6.8), Inches(5.25), Inches(5.7), Inches(1.55),
             title="3. Telegram Bot API",
             body_lines=[
                 "Yöneticilere bağımsız kanal; olay fotoğrafı altında 'Güvenliği Gönder' ve 'Hatalı Alarm' aksiyon butonları sunar."
             ], border_color=C_ORANGE_ACCENT)

    add_footer(s11, 11)

    # =========================================================================
    # SLIDE 12: WEB YÖNETİM KONSOLU VE AKTİF ÖĞRENME (ACTIVE LEARNING)
    # =========================================================================
    s12 = prs.slides.add_slide(blank_layout)
    set_slide_background(s12, C_DARK_BG)
    add_header(s12, "BÖLÜM 4: WEB KONSOLU", 
               "Web Yönetim Konsolu ve Operatör Geri Bildirim Döngüsü", 
               "React tabanlı grid izleme paneli ve hatalı tespitleri etiketleyerek modeli sürekli eğiten Active Learning altyapısı")

    web_img_path = "presentation_assets/mockup_web_dashboard.png" if os.path.exists("presentation_assets/mockup_web_dashboard.png") else "presentation_assets/ai_web_dashboard_monitor.jpg"
    if os.path.exists(web_img_path):
        s12.shapes.add_picture(web_img_path, Inches(0.8), Inches(1.85), width=Inches(7.0), height=Inches(4.30))
        caption = s12.shapes.add_textbox(Inches(0.8), Inches(6.25), Inches(7.0), Inches(0.5))
        c_tf = caption.text_frame
        c_tf.word_wrap = True
        c_p = c_tf.paragraphs[0]
        c_p.text = "▲ Şekil: GÖKBÖRÜ Web Denetim Konsolu — Çoklu Kamera Grid İzleme, Canlı Telemetri ve Olay Kayıtları"
        c_p.font.name = FONT_BODY
        c_p.font.size = Pt(9.5)
        c_p.font.color.rgb = C_CYAN_ACCENT

    add_card(s12, Inches(8.0), Inches(1.85), Inches(4.5), Inches(5.0),
             title="Web Paneli ve Active Learning Döngüsü",
             body_lines=[
                 "• 2x2 ve 3x3 Çoklu Kamera Grid:",
                 "  WebRTC üzerinden eş zamanlı, donma olmadan birden fazla kamera akışı tek ekranda izlenir.",
                 "",
                 "• Kırmızı İhlal Odaklaması:",
                 "  Sigara tespit edilen kamera hücresi anında yanıp sönen kırmızı neon çerçeve ile vurgulanır.",
                 "",
                 "• 'Hatalı Tespit' Butonu & Active Learning:",
                 "  Operatör hatalı bir tespiti tek tıkla 'Hard Negative' havuzuna aktarır.",
                 "",
                 "• Modelin Sahada Yeniden Eğitimi:",
                 "  Toplanan bu zorlu örneklerle YOLO modeli periyodik eğitilir; sistem aynı hatayı tekrarlamaz.",
                 "",
                 "★ İnsan ve Yapay Zekâ İş Birliği (Human-in-the-Loop)."
             ], border_color=C_CYAN_ACCENT)

    add_footer(s12, 12)

    # =========================================================================
    # SLIDE 13: MOBİL GÜVENLİK VE OLAY MÜDAHALE UYGULAMASI
    # =========================================================================
    s13 = prs.slides.add_slide(blank_layout)
    set_slide_background(s13, C_DARK_BG)
    add_header(s13, "BÖLÜM 4: MOBİL UYGULAMA", 
               "Mobil Saha Müdahale ve Olay Yönetim Uygulaması", 
               "Flutter tabanlı fotoğraflı push bildirimi, canlı WebRTC yayını ve kronolojik zaman tüneli")

    # Col 1: Lockscreen
    if os.path.exists("presentation_assets/mockup_mobile_lockscreen.png"):
        s13.shapes.add_picture("presentation_assets/mockup_mobile_lockscreen.png", Inches(1.625), Inches(1.85), width=Inches(2.0), height=Inches(4.0))
    add_card(s13, Inches(0.8), Inches(5.95), Inches(3.65), Inches(0.9),
             title=None,
             body_lines=["• Fotoğraflı Kilit Ekranı: İhlal fotoğrafı ve kamera bilgisi telefon kilitliyken dahi anında görünür."],
             border_color=C_CYAN_ACCENT)

    # Col 2: Live App
    if os.path.exists("presentation_assets/mockup_mobile_live_app.png"):
        s13.shapes.add_picture("presentation_assets/mockup_mobile_live_app.png", Inches(5.625), Inches(1.85), width=Inches(2.0), height=Inches(4.0))
    add_card(s13, Inches(4.8), Inches(5.95), Inches(3.65), Inches(0.9),
             title=None,
             body_lines=["• Canlı WebRTC Yayın & Müdahale: Bildirime dokunulduğu an canlı akış açılır; tek tıkla ekip yönlendirilir."],
             border_color=C_GREEN_ACCENT)

    # Col 3: Timeline
    if os.path.exists("presentation_assets/mockup_mobile_timeline.png"):
        s13.shapes.add_picture("presentation_assets/mockup_mobile_timeline.png", Inches(9.625), Inches(1.85), width=Inches(2.0), height=Inches(4.0))
    add_card(s13, Inches(8.8), Inches(5.95), Inches(3.65), Inches(0.9),
             title=None,
             body_lines=["• İhlal Zaman Tüneli: Geçmiş tüm olaylar fotoğraflı kartlarla kronolojik listelenir ve filtrelenir."],
             border_color=C_PURPLE_ACCENT)

    add_footer(s13, 13)

    # =========================================================================
    # SLIDE 14: SAYISAL BAŞARIM VE PERFORMANS KARŞILAŞTIRMASI
    # =========================================================================
    s14 = prs.slides.add_slide(blank_layout)
    set_slide_background(s14, C_DARK_BG)
    add_header(s14, "BÖLÜM 4: PERFORMANS ANALİZİ", 
               "Sayısal Başarım ve Karşılaştırma Analizi", 
               "Standart YOLO yaklaşımı ile GÖKBÖRÜ mimarisinin test sonuçları karşılaştırması")

    if os.path.exists("presentation_assets/chart_kpis_comparison.png"):
        s14.shapes.add_picture("presentation_assets/chart_kpis_comparison.png", Inches(0.8), Inches(1.85), width=Inches(7.2), height=Inches(5.0))

    add_card(s14, Inches(8.3), Inches(1.85), Inches(4.2), Inches(5.0),
             title="Karşılaştırma Özeti ve KPI Başarımı",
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
                 "  480 milisaniye (Hedeflenen < 1 sn şartı sağlandı)."
             ], border_color=C_GREEN_ACCENT)

    add_footer(s14, 14)

    # =========================================================================
    # SLIDE 15: PROJE EKİBİ, YETKİNLİKLER VE İŞ PAKETLERİ DAĞILIMI
    # =========================================================================
    s15 = prs.slides.add_slide(blank_layout)
    set_slide_background(s15, C_DARK_BG)
    add_header(s15, "BÖLÜM 5: PROJE EKİBİ VE İŞ DAĞILIMI", 
               "Proje Ekibi Yetkinlikleri ve İş Paketleri Dağılımı (İP-1 - İP-6)", 
               "Yazılım Analizi ve Tasarımı Dersi Kapsamında Dengeli Görev ve Uzmanlık Matrisi")

    team_members = [
        ("Ömer Tonus", "Proje Yürütücüsü & AI Lead", "• YOLOv11 & Göreceli Y\n• TensorRT Hızlandırması\n• İP-1 & İP-2 Lideri", C_CYAN_ACCENT),
        ("Melih Başaran", "Araştırmacı & Backend Lead", "• FastAPI REST & WebSocket\n• MediaMTX WebRTC Proxy\n• İP-3 Lideri", C_GREEN_ACCENT),
        ("Emirhan Koç", "Araştırmacı & Web Lead", "• React.js Web Konsolu\n• Çoklu Grid & Active Learning\n• İP-4 Lideri", C_ORANGE_ACCENT),
        ("Burak Akdemir", "Araştırmacı & Mobil Lead", "• Flutter Saha Uygulaması\n• FCM Fotoğraflı Alarm\n• İP-4 & İP-5 Lideri", C_PURPLE_ACCENT)
    ]

    for idx, (m_name, m_role, m_desc, m_col) in enumerate(team_members):
        x = Inches(0.8 + idx * 2.98)
        add_card(s15, x, Inches(1.85), Inches(2.8), Inches(2.3),
                 title=m_name,
                 body_lines=[m_role, "", m_desc],
                 border_color=m_col)

    add_card(s15, Inches(0.8), Inches(4.35), Inches(5.7), Inches(2.5),
             title="İş Paketleri Dağılımı (İP-1 - İP-3)",
             body_lines=[
                 "• İP-1: Veri Toplama, Etiketleme & Ön İşleme (Ay 1-3 | Lider: Ömer Tonus)",
                 "  8.500 kare Roboflow etiketleme, zemin izmariti ve negatif örnek kürasyonu.",
                 "",
                 "• İP-2: Bilgisayarlı Görü & İzmarit Filtresi (Ay 3-6 | Lider: Ömer Tonus)",
                 "  YOLOv11 eğitimi, Göreceli Y %15 algoritması, ByteTrack entegrasyonu.",
                 "",
                 "• İP-3: Backend API, Akış & Optimizasyon (Ay 5-8 | Lider: Melih Başaran)",
                 "  FastAPI REST/WS, MediaMTX WebRTC proxy, TensorRT FP16 derlemesi."
             ], border_color=C_CYAN_ACCENT)

    add_card(s15, Inches(6.8), Inches(4.35), Inches(5.7), Inches(2.5),
             title="İş Paketleri Dağılımı (İP-4 - İP-6)",
             body_lines=[
                 "• İP-4: Web & Mobil Arayüz Geliştirme (Ay 7-10 | Liderler: Emirhan Koç & Burak Akdemir)",
                 "  React.js çoklu grid izleme ve Flutter mobil saha uygulaması.",
                 "",
                 "• İP-5: Sistem Entegrasyonu & Güvenlik (Ay 9-12 | Lider: Burak Akdemir)",
                 "  JWT tabanlı RBAC, FCM fotoğraflı bildirim hattı ve uçtan uca testler.",
                 "",
                 "• İP-6: Pilot Saha Testi & Doğrulama (Ay 11-14 | Lider: Tüm Ekip)",
                 "  Kampüs içi pilot CCTV entegrasyonu ve başarım raporlaması."
             ], border_color=C_GREEN_ACCENT)

    add_footer(s15, 15)

    # =========================================================================
    # SLIDE 16: 14 AYLIK İŞ-ZAMAN ÇİZELGESİ VE KİLOMETRE TAŞLARI (GANTT)
    # =========================================================================
    s16 = prs.slides.add_slide(blank_layout)
    set_slide_background(s16, C_DARK_BG)
    add_header(s16, "BÖLÜM 5: ZAMAN PLANI", 
               "14 Aylık İş-Zaman Çizelgesi ve Kilometre Taşları (Gantt)", 
               "Projenin aşamalı ilerleme takvimi ve ölçülebilir teslim hedefleri")

    add_card(s16, Inches(0.8), Inches(1.85), Inches(7.4), Inches(5.0),
             title="İş Paketleri Zaman Dağılımı (14 Ay)",
             body_lines=[
                 "İP-1 Veri Seti & Ön Hazırlık: [Ay 1-3] ■■■□□□□□□□□□□□",
                 "  8.500 etiketli görsel havuzu ve Roboflow veri artırma tamamlandı.",
                 "",
                 "İP-2 Model Eğitimi & Algoritma: [Ay 3-6] □□■■■■□□□□□□□□",
                 "  YOLOv11 çift sınıflı eğitim, Göreceli Y ve ByteTrack entegrasyonu.",
                 "",
                 "İP-3 Backend & Akış Servisi: [Ay 5-8] □□□□■■■■□□□□□□",
                 "  FastAPI mikroservisi, MediaMTX WebRTC proxy ve TensorRT FP16.",
                 "",
                 "İP-4 Web ve Mobil Arayüzler: [Ay 7-10] □□□□□□■■■■□□□□",
                 "  React.js yönetim konsolu ve Flutter saha müdahale uygulaması.",
                 "",
                 "İP-5 Sistem Entegrasyonu: [Ay 9-12] □□□□□□□□■■■■□□",
                 "  Uçtan uca boru hattı testleri, FCM push ve güvenlik protokolleri.",
                 "",
                 "İP-6 Saha Testleri & Kabul: [Ay 11-14] □□□□□□□□□□■■■■",
                 "  Kampüs içi pilot kurulum, canlı doğrulama ve nihai teslim."
             ], border_color=C_CYAN_ACCENT)

    add_card(s16, Inches(8.4), Inches(1.85), Inches(4.1), Inches(5.0),
             title="5 Kritik Kilometre Taşı",
             body_lines=[
                 "M1 (Ay 3):",
                 "  Veri seti tamamlanması ve ön mimari onayı.",
                 "",
                 "M2 (Ay 6):",
                 "  Model mAP@0.5 > %90 başarımı ve izmarit filtresi doğrulaması.",
                 "",
                 "M3 (Ay 8):",
                 "  TensorRT motoru ve WebRTC canlı akışın entegrasyonu.",
                 "",
                 "M4 (Ay 10):",
                 "  Web ve mobil uygulamaların alpha testleri.",
                 "",
                 "M5 (Ay 14):",
                 "  Pilot saha testlerinin tamamlanması ve nihai proje teslimi."
             ], border_color=C_GREEN_ACCENT)

    add_footer(s16, 16)

    # =========================================================================
    # SLIDE 17: BAŞARI ÖLÇÜTLERİ (KPI) VE RİSK YÖNETİMİ (B PLANLARI)
    # =========================================================================
    s17 = prs.slides.add_slide(blank_layout)
    set_slide_background(s17, C_DARK_BG)
    add_header(s17, "BÖLÜM 5: BAŞARI VE RİSK YÖNETİMİ", 
               "Başarı Ölçütleri (KPI) ve Risk Yönetimi (B Planları)", 
               "Ölçülebilir kabul kriterleri ve olası teknik risklerin hafifletme stratejileri")

    add_card(s17, Inches(0.8), Inches(1.85), Inches(5.7), Inches(5.0),
             title="Ölçülebilir Başarı Ölçütleri (KPI)",
             body_lines=[
                 "★ Tespit Doğruluğu (mAP@0.5): >= %90",
                 "  Gerçekleşen test başarımı: %95.8 (Hedef fazlasıyla aşıldı).",
                 "",
                 "★ Yanlış Alarm Oranı (FP Rate): <= %2.5",
                 "  Göreceli Y ve 10-kare kuralı ile gerçekleşen oran: %2.1.",
                 "",
                 "★ Uçtan Uca Bildirim Gecikmesi: <= 1.0 saniye",
                 "  Algılama anından telefon bildirimine kadar: 480 milisaniye.",
                 "",
                 "★ Canlı Akış Gecikmesi (WebRTC): <= 300 ms",
                 "  MediaMTX ile sub-second (240 ms) ultra düşük gecikme.",
                 "",
                 "★ Çıkarım Hızı (Inference Speed): >= 25 FPS",
                 "  TensorRT FP16 motoru ile 28.4 FPS kesintisiz akış.",
                 "",
                 "★ 7/24 Kesintisiz Çalışma: %99.5 servis erişilebilirliği (SLA)."
             ], border_color=C_GREEN_ACCENT)

    add_card(s17, Inches(6.8), Inches(1.85), Inches(5.7), Inches(5.0),
             title="Kritik Riskler ve Alternatif B Planları",
             body_lines=[
                 "• R1: Gece / Düşük Işık Şartları (Orta Risk):",
                 "  B Planı: Termal/IR kamera desteği, CLAHE adaptif kontrast ve otomatik pozlama artırma.",
                 "",
                 "• R2: Donanım ve GPU Maliyet Baskısı (Yüksek Risk):",
                 "  B Planı: TensorRT FP16/INT8 kuantizasyonu ile maliyetsiz NVIDIA Jetson Orin Nano kenar cihazlarına tam uyum.",
                 "",
                 "• R3: Ağ Kesintisi ve Gecikme (Orta Risk):",
                 "  B Planı: Uç cihazda yerel SQLite kuyruğu ve bağlantı geldiğinde otomatik senkronizasyon (Store-and-Forward).",
                 "",
                 "• R4: KVKK ve Veri Gizliliği (Düşük Risk):",
                 "  B Planı: Uçta yüz bulanıklaştırma (face anonymization) ve yalnızca ihlal anı kanıt fotoğrafı kaydı."
             ], border_color=C_ORANGE_ACCENT)

    add_footer(s17, 17)

    # =========================================================================
    # SLIDE 18: STRATEJİK DEĞERLENDİRME: SWOT ANALİZİ
    # =========================================================================
    s18 = prs.slides.add_slide(blank_layout)
    set_slide_background(s18, C_DARK_BG)
    add_header(s18, "BÖLÜM 5: STRATEJİK DEĞERLENDİRME", 
               "GÖKBÖRÜ Projesi SWOT Analizi", 
               "Sistemin güçlü/zayıf yönleri, pazar fırsatları ve dış tehditlerin analizi")

    add_card(s18, Inches(0.8), Inches(1.85), Inches(5.7), Inches(2.4),
             title="GÜÇLÜ YÖNLER (STRENGTHS)",
             body_lines=[
                 "• Göreceli Y izmarit filtresi ile zemin izmaritlerinin %100 elenmesi",
                 "• ByteTrack ve 10 ardışık kare kuralı ile ultra düşük yanlış alarm (%2.1)",
                 "• TensorRT FP16 ile 28+ FPS gerçek zamanlı çıkarım hızı",
                 "• Mevcut IP kameralarla sıfır ek donanım maliyeti"
             ], border_color=C_GREEN_ACCENT)

    add_card(s18, Inches(6.8), Inches(1.85), Inches(5.7), Inches(2.4),
             title="ZAYIF YÖNLER (WEAKNESSES)",
             body_lines=[
                 "• İlk kurulumda GPU işleme kapasitesi gereksinimi",
                 "• Aşırı yoğun sis veya zifiri karanlıkta standart optik kameraların görüş kaybı",
                 "• Küçük nesnelerin (izmarit) aşırı uzak mesafelerde piksel erimesi"
             ], border_color=C_ORANGE_ACCENT)

    add_card(s18, Inches(0.8), Inches(4.45), Inches(5.7), Inches(2.4),
             title="FIRSATLAR (OPPORTUNITIES)",
             body_lines=[
                 "• 4207 sayılı yasanın sıkılaştırılması ve artan cezai denetim baskısı",
                 "• Endüstriyel tesislerde yangın önleme ve sigorta prim indirimi talebi",
                 "• Akıllı kampüs ve kamu binalarında otonom denetime geçiş vizyonu"
             ], border_color=C_CYAN_ACCENT)

    add_card(s18, Inches(6.8), Inches(4.45), Inches(5.7), Inches(2.4),
             title="TEHDİTLER (THREATS)",
             body_lines=[
                 "• Kamera optik lens kirlenmesi veya kablolama arızaları",
                 "• Yeni nesil elektronik sigara ve buhar cihazlarının farklı form faktörleri",
                 "• Kamusal alanlarda KVKK regülasyonlarının getirebileceği ek kısıtlamalar"
             ], border_color=C_PURPLE_ACCENT)

    add_footer(s18, 18)

    # =========================================================================
    # SLIDE 19: PROJE BÜTÇESİ VE ÇOK BOYUTLU YAYGIN ETKİ
    # =========================================================================
    s19 = prs.slides.add_slide(blank_layout)
    set_slide_background(s19, C_DARK_BG)
    add_header(s19, "BÖLÜM 5: BÜTÇE VE YAYGIN ETKİ", 
               "Proje Bütçesi ve Çok Boyutlu Yaygın Etki", 
               "14 aylık kaynak planlaması, yatırım geri dönüşü ve toplumsal-endüstriyel kazanımlar")

    add_card(s19, Inches(0.8), Inches(1.85), Inches(5.7), Inches(5.0),
             title="Proje Bütçesi ve Maliyet Dağılımı (Toplam: 285.000 TL)",
             body_lines=[
                 "1. Donanım ve Uç Cihazlar: 120.000 TL",
                 "  (NVIDIA RTX 4060 GPU İstasyonu, 2 Adet Jetson Orin Nano, Test IP Kameraları)",
                 "",
                 "2. Bulut Sunucu & Medya Dağıtım: 45.000 TL",
                 "  (14 Aylık AWS/Hetzner GPU Sunucusu, S3 Depolama, MediaMTX bant genişliği)",
                 "",
                 "3. Yazılım, Lisans & Veri Seti: 40.000 TL",
                 "  (Roboflow Pro etiketleme lisansı, Docker, Firebase & geliştirme araçları)",
                 "",
                 "4. Saha Testi & Pilot Kurulum: 50.000 TL",
                 "  (Kampüs montajı, kablolama, PoE anahtarlar ve saha doğrulama masrafları)",
                 "",
                 "5. Beklenmeyen Giderler & Yedek: 30.000 TL",
                 "  (Donanım yedekleri ve bakım fonu)",
                 "",
                 "★ Maliyet Avantajı: Mevcut kameraları kullandığı için rakiplere kıyasla %70 daha ucuzdur."
             ], border_color=C_CYAN_ACCENT)

    add_card(s19, Inches(6.8), Inches(1.85), Inches(5.7), Inches(5.0),
             title="Projenin Yaygın Etkisi (Kazanımlar)",
             body_lines=[
                 "• Toplumsal & Sağlık Etkisi:",
                 "  - Pasif içiciliği engelleyerek binlerce öğrenci, hasta ve çalışanın temiz hava hakkını korur.",
                 "  - 4207 sayılı yasanın denetim etkinliğini %18'den %95'e çıkarır.",
                 "",
                 "• Ekonomik ve Endüstriyel Etki:",
                 "  - Tesis yangınlarını başlamadan önleyerek milyonlarca liralık hasarları ve üretim duruşlarını engeller.",
                 "  - Kurumların yangın sigortası poliçe primlerinde %15-25 tasarruf sağlar.",
                 "",
                 "• İSG ve Hukuki Güvenlik:",
                 "  - Olay anı yüksek çözünürlüklü fotoğrafla belgelenerek inkar edilemez dijital delil zinciri oluşturulur."
             ], border_color=C_GREEN_ACCENT)

    add_footer(s19, 19)

    # =========================================================================
    # SLIDE 20: TEMEL KAYNAKÇA, İLETİŞİM VE KAPANİŞ (GRAND FINALE)
    # =========================================================================
    s20 = prs.slides.add_slide(blank_layout)
    set_slide_background(s20, C_DARK_BG)
    if os.path.exists("presentation_assets/ai_hero_soc.jpg"):
        s20.shapes.add_picture("presentation_assets/ai_hero_soc.jpg", Inches(0), Inches(0), width=Inches(13.333), height=Inches(7.5))

    # Outer decorative frame without text (Zero overlap with inner text shapes)
    close_bg_card = s20.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(0.75), Inches(11.733), Inches(6.05))
    close_bg_card.adjustments[0] = 0.035
    close_bg_card.fill.solid()
    close_bg_card.fill.fore_color.rgb = C_DARK_BG
    close_bg_card.line.color.rgb = C_CYAN_ACCENT
    close_bg_card.line.width = Pt(1.5)

    # Top Half: References (2 Columns)
    add_card(s20, Inches(1.1), Inches(0.95), Inches(5.4), Inches(2.7),
             title="Temel Akademik Kaynakça",
             body_lines=[
                 "[1] Jocher, G., et al. (2023). Ultralytics YOLOv8 Architecture and Real-Time Object Detection.",
                 "[2] Zhang, Y., et al. (2022). ByteTrack: Multi-Object Tracking by Associating Every Detection Box. ECCV.",
                 "[3] Settles, B. (2009). Active Learning Literature Survey. Computer Sciences Technical Report, UW-Madison."
             ], border_color=C_CYAN_ACCENT)

    add_card(s20, Inches(6.8), Inches(0.95), Inches(5.4), Inches(2.7),
             title="Mevzuat ve Teknik Referanslar",
             body_lines=[
                 "[4] T.C. Resmî Gazete (2008). 4207 & 5727 Sayılı Tütün Ürünlerinin Zararlarının Önlenmesi Kanunu.",
                 "[5] NVIDIA Corporation (2023). TensorRT: High-Performance Deep Learning Inference Optimizer.",
                 "[6] Blavier, A. (2023). MediaMTX: Zero-Latency Real-Time Multimedia Server and WebRTC Proxy."
             ], border_color=C_GREEN_ACCENT)

    # Middle Banner: Closing & Q&A Text Box
    closing_tb = s20.shapes.add_textbox(Inches(1.1), Inches(3.80), Inches(11.1), Inches(1.5))
    c_tf = closing_tb.text_frame
    c_tf.word_wrap = True
    c_tf.margin_top = c_tf.margin_bottom = c_tf.margin_left = c_tf.margin_right = 0

    p_c0 = c_tf.paragraphs[0]
    p_c0.text = "Dinlediğiniz İçin Teşekkür Ederiz"
    p_c0.font.name = FONT_HEADING
    p_c0.font.size = Pt(24)
    p_c0.font.bold = True
    p_c0.font.color.rgb = C_TEXT_WHITE
    p_c0.alignment = PP_ALIGN.CENTER

    p_c1 = c_tf.add_paragraph()
    p_c1.space_before = Pt(6)
    p_c1.text = "Kamusal ve Kapalı Alanlarda Tütün Tespiti ve Erken Uyarı Sistemi  •  GÖKBÖRÜ Takımı"
    p_c1.font.name = FONT_BODY
    p_c1.font.size = Pt(11)
    p_c1.font.color.rgb = C_CYAN_ACCENT
    p_c1.alignment = PP_ALIGN.CENTER

    p_c2 = c_tf.add_paragraph()
    p_c2.space_before = Pt(8)
    p_c2.text = "SORULAR VE DEĞERLENDİRMELER (Q & A)"
    p_c2.font.name = FONT_HEADING
    p_c2.font.size = Pt(15)
    p_c2.font.bold = True
    p_c2.font.color.rgb = C_ORANGE_ACCENT
    p_c2.alignment = PP_ALIGN.CENTER

    # Bottom Half: 4 Team Member Chips
    member_chips = [
        ("Ömer Tonus", "Proje Yürütücüsü & AI Lead", C_CYAN_ACCENT),
        ("Melih Başaran", "Backend & Stream Lead", C_GREEN_ACCENT),
        ("Emirhan Koç", "Web Console Lead", C_ORANGE_ACCENT),
        ("Burak Akdemir", "Mobile & FCM Lead", C_PURPLE_ACCENT)
    ]
    chip_w = Inches(2.6)
    chip_h = Inches(1.15)
    chip_spacing = Inches(0.23)
    total_chips_w = 4 * chip_w + 3 * chip_spacing
    start_x = Inches(0.8) + (Inches(11.733) - total_chips_w) / 2
    chip_top = Inches(5.45)

    for idx, (c_name, c_role, c_col) in enumerate(member_chips):
        chip_left = start_x + idx * (chip_w + chip_spacing)
        chip = s20.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, chip_left, chip_top, chip_w, chip_h)
        chip.adjustments[0] = 0.12
        chip.fill.solid()
        chip.fill.fore_color.rgb = C_CARD_BG
        chip.line.color.rgb = c_col
        chip.line.width = Pt(1)
        chip_tf = chip.text_frame
        chip_tf.word_wrap = True
        chip_tf.margin_top = Inches(0.18)
        cp0 = chip_tf.paragraphs[0]
        cp0.text = c_name
        cp0.font.name = FONT_HEADING
        cp0.font.size = Pt(11)
        cp0.font.bold = True
        cp0.font.color.rgb = C_TEXT_WHITE
        cp0.alignment = PP_ALIGN.CENTER
        cp1 = chip_tf.add_paragraph()
        cp1.space_before = Pt(4)
        cp1.text = c_role
        cp1.font.name = FONT_BODY
        cp1.font.size = Pt(8.5)
        cp1.font.color.rgb = c_col
        cp1.alignment = PP_ALIGN.CENTER

    add_footer(s20, 20)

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
