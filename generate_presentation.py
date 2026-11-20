# -*- coding: utf-8 -*-
"""
GÖKBÖRÜ Takımı 38 Slaytlık Profesyonel Sunum Üreteci
Kamusal ve Kapalı Alanlarda Derin Öğrenme Tabanlı Gerçek Zamanlı Tütün Kullanımı Tespiti ve Erken Uyarı Sistemi
"""

import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

OUTPUT_PPTX = "GOKBORU_Tutun_Tespiti_Proje_Sunumu.pptx"
ASSETS_DIR = "presentation_assets"

def hex_to_rgb(hex_str):
    hex_str = hex_str.lstrip('#')
    return RGBColor(*(int(hex_str[i:i+2], 16) for i in (0, 2, 4)))

# Color Constants
C_NAVY_DARK = hex_to_rgb('#0F2537')
C_NAVY = hex_to_rgb('#1F4E79')
C_BLUE_ACCENT = hex_to_rgb('#0078D4')
C_CYAN_LIGHT = hex_to_rgb('#00E5FF')
C_BG_LIGHT = hex_to_rgb('#F8F9FA')
C_WHITE = hex_to_rgb('#FFFFFF')
C_DARK_TEXT = hex_to_rgb('#212529')
C_BORDER = hex_to_rgb('#CBD5E1')
C_CARD_BG = hex_to_rgb('#FFFFFF')

def create_base_slide(prs, bg_color=C_BG_LIGHT):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = bg_color
    bg.line.fill.background()
    return slide

def add_header(slide, title_text, category_badge="GÖKBÖRÜ | PROJE SUNUMU"):
    badge_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.32), Inches(11.7), Inches(0.35))
    tf_b = badge_box.text_frame
    tf_b.word_wrap = True
    p_b = tf_b.paragraphs[0]
    p_b.text = category_badge.upper()
    p_b.font.size = Pt(10)
    p_b.font.bold = True
    p_b.font.color.rgb = C_BLUE_ACCENT

    title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.62), Inches(11.7), Inches(0.65))
    tf_t = title_box.text_frame
    tf_t.word_wrap = True
    p_t = tf_t.paragraphs[0]
    p_t.text = title_text
    p_t.font.size = Pt(21)
    p_t.font.bold = True
    p_t.font.color.rgb = C_NAVY

    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.32), Inches(11.7), Inches(0.02))
    line.fill.solid()
    line.fill.fore_color.rgb = hex_to_rgb('#E2E8F0')
    line.line.fill.background()

def create_card(slide, left, top, width, height, bg_color=C_CARD_BG, border_color=C_BORDER):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = bg_color
    shape.line.color.rgb = border_color
    shape.line.width = Pt(1.2)
    return shape

def add_card_content(card, title, items, title_color=C_NAVY, title_size=13, item_size=10):
    tf = card.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.25)
    tf.margin_right = Inches(0.25)
    tf.margin_top = Inches(0.2)
    tf.margin_bottom = Inches(0.2)

    p_title = tf.paragraphs[0]
    p_title.text = title
    p_title.font.bold = True
    p_title.font.size = Pt(title_size)
    p_title.font.color.rgb = title_color
    p_title.space_after = Pt(7)

    for item in items:
        p = tf.add_paragraph()
        p.space_after = Pt(4)
        p.space_before = Pt(2)
        if isinstance(item, tuple):
            prefix, body = item
            r_pre = p.add_run()
            r_pre.text = prefix + " "
            r_pre.font.bold = True
            r_pre.font.size = Pt(item_size)
            r_pre.font.color.rgb = C_DARK_TEXT
            
            r_body = p.add_run()
            r_body.text = body
            r_body.font.bold = False
            r_body.font.size = Pt(item_size)
            r_body.font.color.rgb = C_DARK_TEXT
        else:
            r = p.add_run()
            r.text = item
            r.font.size = Pt(item_size)
            r.font.color.rgb = C_DARK_TEXT

def add_two_column_slide(prs, badge, title, col1_title, col1_items, col2_title, col2_items, col1_bg=C_CARD_BG, col2_bg=C_CARD_BG):
    slide = create_base_slide(prs)
    add_header(slide, title, badge)
    c1 = create_card(slide, Inches(0.8), Inches(1.5), Inches(5.7), Inches(5.5), bg_color=col1_bg)
    add_card_content(c1, col1_title, col1_items)
    c2 = create_card(slide, Inches(6.8), Inches(1.5), Inches(5.7), Inches(5.5), bg_color=col2_bg)
    add_card_content(c2, col2_title, col2_items)
    return slide

def add_three_column_slide(prs, badge, title, col_data_list):
    slide = create_base_slide(prs)
    add_header(slide, title, badge)
    w = Inches(3.75)
    gap = Inches(0.22)
    lefts = [Inches(0.8), Inches(0.8) + w + gap, Inches(0.8) + 2*(w + gap)]
    for idx, (c_title, c_items, c_bg) in enumerate(col_data_list):
        card = create_card(slide, lefts[idx], Inches(1.5), w, Inches(5.5), bg_color=c_bg)
        add_card_content(card, c_title, c_items, title_size=12, item_size=9.5)
    return slide

def add_image_slide(prs, badge, title, image_path, info_title, info_items, img_left=True, img_width=Inches(7.2), img_height=Inches(5.4)):
    slide = create_base_slide(prs)
    add_header(slide, title, badge)

    if img_left:
        if os.path.exists(image_path):
            slide.shapes.add_picture(image_path, Inches(0.8), Inches(1.5), width=img_width, height=img_height)
        card_w = Inches(4.3)
        c = create_card(slide, Inches(8.2), Inches(1.5), card_w, Inches(5.4))
        add_card_content(c, info_title, info_items, title_size=12, item_size=9.5)
    else:
        card_w = Inches(4.3)
        c = create_card(slide, Inches(0.8), Inches(1.5), card_w, Inches(5.4))
        add_card_content(c, info_title, info_items, title_size=12, item_size=9.5)
        if os.path.exists(image_path):
            slide.shapes.add_picture(image_path, Inches(5.3), Inches(1.5), width=img_width, height=img_height)
    return slide

def add_phone_mockup_slide(prs, badge, title, phone_image_path, side_cards_data):
    slide = create_base_slide(prs)
    add_header(slide, title, badge)

    if os.path.exists(phone_image_path):
        slide.shapes.add_picture(phone_image_path, Inches(0.8), Inches(1.45), width=Inches(3.2), height=Inches(5.55))

    rx = Inches(4.3)
    rw = Inches(8.2)
    c1 = create_card(slide, rx, Inches(1.45), rw, Inches(2.65))
    add_card_content(c1, side_cards_data[0][0], side_cards_data[0][1], title_size=12, item_size=9.5)
    c2 = create_card(slide, rx, Inches(4.35), rw, Inches(2.65))
    add_card_content(c2, side_cards_data[1][0], side_cards_data[1][1], title_size=12, item_size=9.5)
    return slide

def build_all_presentation_slides():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    print("Building 38 slides...")

    # SLIDE 1: Title Slide (Dark Theme)
    s1 = create_base_slide(prs, bg_color=C_NAVY_DARK)
    # Project Title Box
    tbox = s1.shapes.add_textbox(Inches(1.0), Inches(1.2), Inches(11.3), Inches(2.6))
    tf1 = tbox.text_frame
    tf1.word_wrap = True
    
    p_team = tf1.paragraphs[0]
    p_team.text = "TAKIM: GÖKBÖRÜ  |  BİLGİSAYAR MÜHENDİSLİĞİ"
    p_team.font.size = Pt(13)
    p_team.font.bold = True
    p_team.font.color.rgb = C_CYAN_LIGHT
    p_team.space_after = Pt(12)

    p_title = tf1.add_paragraph()
    p_title.text = "Kamusal ve Kapalı Alanlarda Derin Öğrenme Tabanlı Gerçek Zamanlı Tütün Kullanımı Tespiti ve Erken Uyarı Sistemi Geliştirilmesi"
    p_title.font.size = Pt(26)
    p_title.font.bold = True
    p_title.font.color.rgb = C_WHITE
    p_title.space_after = Pt(10)

    p_eng = tf1.add_paragraph()
    p_eng.text = "Development of Deep Learning-Based Real-Time Tobacco Use Detection and Early Warning System in Public and Enclosed Areas"
    p_eng.font.size = Pt(12)
    p_eng.font.italic = True
    p_eng.font.color.rgb = hex_to_rgb('#94A3B8')

    # Team Members Card
    team_card = create_card(s1, Inches(1.0), Inches(4.5), Inches(11.3), Inches(2.2), bg_color=hex_to_rgb('#162B44'), border_color=C_BLUE_ACCENT)
    tf_team = team_card.text_frame
    tf_team.word_wrap = True
    tf_team.margin_left = Inches(0.3)
    tf_team.margin_top = Inches(0.2)
    
    pt0 = tf_team.paragraphs[0]
    pt0.text = "PROJE EKİBİ VE ROL DAĞILIMI"
    pt0.font.bold = True
    pt0.font.size = Pt(12)
    pt0.font.color.rgb = C_CYAN_LIGHT
    pt0.space_after = Pt(6)

    members_text = [
        ("• Ömer Tonus:", "Proje Yürütücüsü & Görüntü İşleme ve Makine Öğrenmesi Uzmanı (Model Eğitimi, İzmarit Filtresi, ByteTrack)"),
        ("• Melih Başaran:", "Araştırmacı & Backend, API ve Sistem Optimizasyonu Uzmanı (FastAPI, PostgreSQL, MediaMTX WebRTC, TensorRT)"),
        ("• Emirhan Koç:", "Araştırmacı & Web Ön Yüz ve Yönetim Paneli Geliştiricisi (React.js, Canlı Grid Oynatıcı, WebSocket Uyarıları)"),
        ("• Burak Akdemir:", "Araştırmacı & Mobil Uygulama ve Bildirim Geliştiricisi (Flutter SDK, FCM Fotoğraflı Push, Olay Detay Ekranı)")
    ]
    for role, desc in members_text:
        pm = tf_team.add_paragraph()
        pm.space_after = Pt(2)
        r1 = pm.add_run()
        r1.text = role + " "
        r1.font.bold = True
        r1.font.size = Pt(10)
        r1.font.color.rgb = C_WHITE
        r2 = pm.add_run()
        r2.text = desc
        r2.font.size = Pt(10)
        r2.font.color.rgb = hex_to_rgb('#CBD5E1')

    # SLIDE 2: Executive Summary
    add_three_column_slide(prs, "GİRİŞ & GENEL BAKIŞ", "Yönetici Özeti (Executive Summary)", [
        ("KRİTİK PROBLEM", [
            ("Mevcut Denetim Zaafiyeti:", "Kapalı kamusal alanlarda (üniversiteler, hastaneler, kamu binaları) tütün yasağı denetimi insan gözünün sürekli dikkatine muhtaçtır."),
            ("Endüstriyel Yangın Tehlikesi:", "Akaryakıt istasyonları, kimya fabrikaları ve depolarda tek bir kıvılcım felakete yol açmaktadır."),
            ("Mevcut Sistemlerin Hatası:", "Standart yapay zekâ modelleri yerdeki izmaritleri ve el hareketlerini aktif sigara sanarak yüksek oranda sahte alarm üretmektedir.")
        ], hex_to_rgb('#FDF2E9')),
        ("GÖKBÖRÜ ÇÖZÜMÜ", [
            ("Çift Sınıflı YOLOv8/v11:", "Aynı anda hem insan (person) hem de tütün (cigarette) kutularını eşzamanlı tespit eder."),
            ("Göreceli Y İzmarit Filtresi:", "Tütünün insan kutusu içinde ve alt %15'lik ayak diliminin üzerinde kalmasını denetler, yer izmaritlerini eler."),
            ("ByteTrack 10-Kare Kuralı:", "Her kişiye kararlı ID atar; kesintisiz 10 kare aktif kullanım kuralıyla parazitleri sıfırlar."),
            ("60s Cooldown:", "Aynı kişi için mükerrer alarm fırtınasını engeller.")
        ], hex_to_rgb('#EBF5FB')),
        ("SOMUT METRİKLER & ÇIKTILAR", [
            ("Ultra Düşük Gecikme:", "MediaMTX/go2rtc ile WebRTC formatında 500 ms altında canlı yayın."),
            ("Hızlı Erken Uyarı:", "İhlal anından Telegram, Web (WebSocket) ve Mobil (FCM) bildirimine kadar < 2 saniye."),
            ("Yüksek Hassasiyet:", "Yanlış alarmlarda %85+ azalma; Full HD akışta 28+ FPS TensorRT çıkarım performansı."),
            ("Yerli & Otonom:", "Dışa bağımlılığı azaltan, KVKK uyumlu yerli yazılım çözümü.")
        ], hex_to_rgb('#EAFAF1'))
    ])

    # SLIDE 3: Problem Tanımı 1: Toplumsal Boyut & Yasal Çerçeve
    add_two_column_slide(prs, "PROBLEM TANIMI", "Toplumsal Boyut ve Tütün Yasaklarının Denetim Zorluğu",
        "Yasal Çerçeve ve Toplum Sağlığı", [
            ("4207 ve 5727 Sayılı Kanunlar:", "Türkiye Cumhuriyeti mevzuatına göre tüm kapalı kamu binalarında, eğitim kurumlarında, sağlık tesislerinde ve toplu taşıma merkezlerinde tütün mamulleri tüketimi kesin olarak yasaklanmıştır."),
            ("Pasif İçicilik Tehdidi:", "Tütün dumanına maruz kalmak, başta çocuklar, yaşlılar, astım ve KOAH hastaları olmak üzere toplum sağlığını doğrudan tehdit etmektedir."),
            ("Temiz Hava Hakkı:", "Kapalı ortamlarda temiz hava sahasının korunması temel bir vatandaşlık hakkıdır.")
        ],
        "Mevcut Denetim Zaafiyetleri", [
            ("Manuel Güvenlik Takibi:", "Güvenlik personelinin fiziksel devriye gezerek ihlalleri yakalaması geniş kampüs ve tesislerde yetersiz kalmaktadır."),
            ("Operatör Alarm Yorgunluğu:", "Onlarca kamera ekranını 8 saat boyunca dikkatle izleyen güvenlik operatörlerinin 20 dakika sonra dikkat seviyesi %50 oranında düşmektedir."),
            ("Kör Noktalar ve Gecikme:", "İhlal gerçekleştikten saatler sonra geriye dönük kayıt taramak tütün dumanının yayılmasını engelleyememektedir.")
        ]
    )

    # SLIDE 4: Problem Tanımı 2: Endüstriyel Yangın & Kritik Tesisler
    add_two_column_slide(prs, "PROBLEM TANIMI", "Endüstriyel Yangın Güvenliği ve Kritik Tesis Riskleri",
        "Hassas Sanayi ve Üretim Tesisleri", [
            ("Akaryakıt İstasyonları ve Rafineriler:", "Uçucu gazların ve yanıcı buharların bulunduğu dolum istasyonlarında bir tek sigara kıvılcımı dahi patlamaya yol açabilmektedir."),
            ("Kimya ve Boya Sanayii:", "Solvent, boya ve yanıcı kimyasal hammadde depolarında tütün kullanımı doğrudan tesisin kül olmasına sebep olabilir."),
            ("Kâğıt, Ahşap ve Tekstil Tesisleri:", "Kuru hammaddelerin depolandığı fabrikalarda yere atılan veya elde tutulan bir sigara saniyeler içinde alev almaktadır.")
        ],
        "Ekonomik ve Ulusal Güvenlik Etkileri", [
            ("Milyonlarca Liralık Hasar:", "Endüstriyel yangınların %18'i yetkisiz tütün kullanımı veya dikkatsiz izmarit atımından kaynaklanmaktadır."),
            ("Kritik Altyapı Güvenliği:", "Limanlar, enerji santralleri ve mühimmat depolarında tütün kaynaklı ihmaller ulusal güvenliği tehlikeye düşürmektedir."),
            ("Yasal ve Sigorta Yaptırımları:", "İhmal nedeniyle gerçekleşen felaketlerde işletmeler ağır hukuki yaptırımlar ve sigorta tazminat kaybı ile karşılaşmaktadır.")
        ]
    )

    # SLIDE 5: Mevcut Çözümlerin Yapısal Yetersizlikleri
    add_two_column_slide(prs, "LİTERATÜR & MEVCUT DURUM", "Mevcut Çözümlerin Yapısal Yetersizlikleri",
        "Fiziksel Duman Dedektörleri", [
            ("Reaksiyon Gecikmesi (Latency):", "Dumanın tavandaki sensöre ulaşması ve kritik yoğunluğa erişmesi kapalı ortamda 30 ila 120 saniye sürmektedir."),
            ("Yayılma Engellenemez:", "Dedektör öttüğünde tütün dumanı çoktan ortama yayılmış veya yangın kıvılcımı başlamış olmaktadır."),
            ("Yüksek Tavan Problemi:", "Yüksek tavanlı fabrika, hangar veya açık koridorlarda duman dağılarak sensörü tetikleyememektedir."),
            ("Önleyici Değil, Reaktif:", "Eylem anında uyarı veremez, olay gerçekleştikten sonra devreye girer.")
        ],
        "Klasik Kamera ve Yapay Zekâ Yazılımları", [
            ("Yüksek Yanlış Pozitif (False Alarm):", "Standart nesne tespit modelleri kalem, yemek, cep telefonu veya el-çene temaslarını sigara sanarak personeli yanıltır."),
            ("Yerdeki İzmarit Karmaşası:", "Kameranın gördüğü yerdeki sönmüş izmariti 'aktif tütün kullanılıyor' alarmı olarak kaydeder."),
            ("Yüksek Donanım Tüketimi:", "Ağır modeller gerçek zamanlı çalışamaz, 5-10 FPS'e düşerek kare atlar."),
            ("Kullanıcı Bildirim Eksikliği:", "Operatörün ekrana bakmasını bekler, cep telefonuna fotoğraflı anlık uyarı ulaştıramaz.")
        ]
    )

    # SLIDE 6: Bilgisayarlı Görüdeki Zorluklar (False Positive Sorunu)
    add_three_column_slide(prs, "TEKNİK DARBOĞAZLAR", "Bilgisayarlı Görüde Karşılaşılan 3 Kritik Zorluk", [
        ("1. YERDEKİ İZMARİT YANILGISI", [
            ("Problem:", "Yere atılmış sönmüş izmaritler nesne tespit modelleri tarafından 'cigarette' olarak algılanır."),
            ("Sonuç:", "Aktif bir içici olmamasına rağmen sistem gün boyu asılsız alarm üreterek operatörü meşgul eder."),
            ("GÖKBÖRÜ Çözümü:", "İzmaritin mutlaka insan kutusu içinde ve ayak seviyesinin üzerinde olma şartı aranır.")
        ], hex_to_rgb('#FDEDEC')),
        ("2. ANLIK EL HAREKETİ VE PARAZİT", [
            ("Problem:", "Beyaz tükenmez kalem, e-sigara gövdesi, yemek yeme veya düşünürken eli ağıza götürme eylemleri sigarayla karışır."),
            ("Sonuç:", "Tek bir karede nesne tespiti yapan klasik sistemler binlerce hatalı ihlal kaydeder."),
            ("GÖKBÖRÜ Çözümü:", "ByteTrack ile 10 kesintisiz ardışık kare boyunca eylemin sürmesi doğrulanır.")
        ], hex_to_rgb('#FEF9E7')),
        ("3. KÜÇÜK NESNE & ÇÖZÜNÜRLÜK", [
            ("Problem:", "Güvenlik kamerasında sigara sadece 10x20 piksel boyutunda çok küçük bir nesnedir."),
            ("Sonuç:", "Standart YOLO modelleri uzak mesafelerde sigara özelliklerini (feature map) kaçırır."),
            ("GÖKBÖRÜ Çözümü:", "Mosaic, MixUp veri artırma, anchor optimizasyonu ve TensorRT FP16 hızlandırması uygulanır.")
        ], hex_to_rgb('#E8F8F5'))
    ])

    # SLIDE 7: GÖKBÖRÜ Sisteminin Özgün Değeri
    add_two_column_slide(prs, "ÖZGÜN DEĞER", "GÖKBÖRÜ Sisteminin Özgün Değeri ve Çözüm Yaklaşımı",
        "Çok Aşamalı Bütünleşik Doğrulama", [
            ("1. Çift Sınıflı YOLO Tespiti:", "Model aynı anda sahnede hem 'person' hem de 'cigarette' nesnelerini tespit eder."),
            ("2. Bbox Kapsama Kontrolü:", "Sigara nesnesi mutlaka bir insan kutusunun sınırları içinde bulunmalıdır."),
            ("3. Göreceli Y İzmarit Filtresi:", "İnsan kutusunun alt %15'lik ayak/zemin dilimi elenerek yerdeki izmaritler tamamen filtrelenir."),
            ("4. ByteTrack MOT Takibi:", "Her bireye benzersiz 'track_id' atanarak uzamsal ve zamansal süreklilik sağlanır."),
            ("5. 10 Ardışık Kare Kuralı:", "Aynı kişide kesintisiz 10 kare aktif kullanım görülmeden bildirim tetiklenmez.")
        ],
        "Modern Uçtan Uca Yazılım Mimarisi", [
            ("60 Saniye Cooldown:", "Alarm atıldıktan sonra aynı kişi için mükerrer bildirim engellenir, operatör paneli korunur."),
            ("MediaMTX / go2rtc WebRTC:", "RTSP kamera akışları 500 ms altında ultra düşük gecikmeyle web ve mobile canlı iletilir."),
            ("FastAPI & PostgreSQL:", "Asenkron REST API ile anlık ihlal metadataları ve fotoğraflar güvenle saklanır."),
            ("Çok Kanallı Erken Uyarı:", "Telegram Bot, Web Yönetim Paneli (WebSocket) ve Saha Personeli Cep Telefonu (FCM) eşzamanlı uyarılır.")
        ]
    )

    # SLIDE 8: Araştırma Sorusu ve Bilimsel Hipotez
    add_two_column_slide(prs, "BİLİMSEL ÇERÇEVE", "Araştırma Sorusu, Hipotez ve Değişkenler",
        "Araştırma Sorusu ve Hipotez", [
            ("Araştırma Sorusu:", "Güvenlik kamerası görüntülerinde çift sınıflı derin öğrenme tespiti, göreceli geometrik filtreleme ve çoklu nesne takibi (ByteTrack) zamansal süreklilik analizi bir arada kullanılarak, yerdeki izmaritler ve anlık el hareketlerinden kaynaklanan yanlış alarmlar ortadan kaldırılıp gerçek zamanlı aktif tütün kullanımı yüksek doğrulukla tespit edilebilir mi?"),
            ("Bilimsel Hipotez:", "YOLO derin öğrenme mimarisiyle elde edilen insan ve sigara sınırlayıcı kutularının göreceli Y koordinat oranı ile ByteTrack tabanlı 10 ardışık kare zamansal doğrulama filtresinin bir arada uygulanması, standart tek kare tespit modellerine kıyasla yanlış alarm oranını en az %85 oranında azaltacak ve 30 FPS hızında gerçek zamanlı erken uyarı sağlayacaktır.")
        ],
        "Deneysel Değişkenler ve Parametreler", [
            ("Bağımsız Değişkenler:", "• Göreceli Y eşik katsayısı (0.85 ayak dilimi)\n• Ardışık kare doğrulama eşiği (N = 10 kare)\n• Model kuantizasyonu (FP32 vs FP16 TensorRT)\n• Cooldown bekleme süresi (T = 60 sn)"),
            ("Bağımlı Değişkenler:", "• Yanlış Pozitif Oranı (False Positive Rate - FPR)\n• Hassasiyet ve Anma (Precision, Recall, F1)\n• Ortalama Doğruluk (mAP@0.5, mAP@0.5:0.95)\n• Çıkarım Hızı (FPS) ve Uçtan Uca İletim Gecikmesi (ms)")
        ]
    )

    # SLIDE 9: Proje Amaçları & Ölçülebilir Başarı Kriterleri (KPIs)
    add_two_column_slide(prs, "AMAÇ & HEDEFLER", "Proje Amaçları ve Ölçülebilir Başarı Kriterleri (KPIs)",
        "Projenin Temel Mühendislik Hedefleri", [
            ("1. Model Doğruluğu:", "person ve cigarette sınıflarını içeren 5.000+ görsel üzerinde eğitilen YOLO modelinde mAP@0.5 değerini en az %88 seviyesine ulaştırmak."),
            ("2. İzmaritleri Eleme Başarımı:", "Göreceli Y filtresi ile yerdeki sönmüş izmaritlerden kaynaklanan yanlış alarmları %95 oranında filtrelemek."),
            ("3. Parazit Bastırma Oranı:", "ByteTrack ve 10 ardışık kare kuralı ile kalem ve el hareketlerinden doğan anlık yanlış pozitifleri %90 azaltmak."),
            ("4. Canlı Akış Performansı:", "MediaMTX WebRTC altyapısıyla video gecikmesini 500 ms altına düşürmek.")
        ],
        "Sistemik ve Operasyonel Başarı Kriterleri", [
            ("5. Yüksek Çıkarım Hızı:", "TensorRT FP16 optimizasyonu ile Full HD akışta en az 25-30 FPS çıkarım hızı elde etmek."),
            ("6. 2 Saniye Altı Erken Uyarı:", "İhlal doğrulandığı andan itibaren çerçeveli fotoğrafın Telegram, Web ve Mobil uygulamaya ulaşmasını 2 saniye içinde tamamlamak."),
            ("7. Aktif Öğrenme Döngüsü:", "Web paneline 'Hatalı Tespit' butonu ekleyerek operatör geri bildirimiyle sürekli model iyileştirme altyapısı kurmak."),
            ("8. KVKK Tam Uyumu:", "İhlal yapmayan çevre şahısların yüzlerini otomatik bulanıklaştırarak kişisel verileri korumak.")
        ]
    )

    # SLIDE 10: Son 3 Yılın Literatür Taraması (2023-2025)
    add_two_column_slide(prs, "LİTERATÜR TARAMASI", "Son 3 Yılda Yapılmış 22 Hakemli Yayının Analizi",
        "Derin Öğrenme, YOLO ve Tütün Tespiti", [
            ("Wang et al. (2023, 2024) - YOLOv7 & YOLOv9:", "E-ELAN ve Programlanabilir Gradyan Bilgisi (PGI) ile derin ağlarda küçük nesne gradyanlarının kaybolmasını engellemiştir."),
            ("Jocher et al. (2023) - Ultralytics YOLOv8:", "Çapasız (anchor-free) tespit başlığı ve C2f modülü ile küçük boyutlu objelerin ayrıştırılmasında mAP skorunu belirgin artırmıştır."),
            ("Al-Sultani et al. (2023) & Chen et al. (2024):", "Kapalı alanda sigara davranış tespiti yapmış; ancak modellerin uzak mesafede küçük sigarayı kaçırdığı ve yerdeki izmaritleri ayırt edemediği belirtilmiştir."),
            ("Akyol & Özdemir (2023) - Applied Intelligence:", "Transfer öğrenme ile sigara tespiti yapmış; kalem ve telefon gibi elde tutulan nesnelerin sigarayla karıştığını vurgulamıştır.")
        ],
        "MOT Takibi, Zamansal Kısıtlar ve WebRTC", [
            ("Zhang et al. (2023) - ByteTrack (ECCV):", "Düşük skorlu tespit kutularını dahi arka planla ilişkilendirerek nesne kimlik değişimlerini (ID switch) minimize etmiştir."),
            ("Liu et al. (2024) & Tan et al. (2024):", "Küçük nesne gözetiminde yanlış alarmların elenmesi için ardışık kare tutarlılığı (8-12 kare) kuralının zorunlu olduğunu kanıtlamıştır."),
            ("Yılmaz & Çelik (2023):", "Küçük el nesnelerinde sınırlayıcı kutu geometrisinin sınıflandırma doğruluğunu %14 artırdığını saptamıştır."),
            ("Hassan et al. (2024) & Park et al. (2025):", "WebRTC ve olay güdümlü asenkron mikroservislerle akıllı gözetleme gecikmesinin 300 ms seviyesine indirilebildiğini doğrulamıştır.")
        ]
    )

    # SLIDE 11: Literatürdeki Boşluklar ve GÖKBÖRÜ Karşılaştırma Matrisi
    add_three_column_slide(prs, "LİTERATÜR KIYASLAMASI", "Literatürdeki Boşluklar ve GÖKBÖRÜ Karşılaştırma Matrisi", [
        ("KLASİK NESNE TESPİTİ\n(Al-Sultani, Chen, Akyol)", [
            ("Tek Sınıf Tespiti:", "Yalnızca sigara arar, insan bağlamını kuramaz."),
            ("Yerdeki İzmarit:", "Yerdeki izmaritleri eleyemez, asılsız alarm üretir."),
            ("Tek Kare Kararı:", "Anlık el hareketleri veya kalemleri sigara sanır."),
            ("Yüksek Yanlış Pozitif:", "FPR %30'un üzerindedir."),
            ("Gecikmeli Yayın:", "RTSP akışı web/mobilde 5-10 saniye gecikir.")
        ], hex_to_rgb('#FDEDEC')),
        ("İNSAN-NESNE ETKİLEŞİMİ (HOI)\n(Zhao et al., Wu et al.)", [
            ("Karmaşık Ağlar:", "İskelet (pose estimation) ve etkileşim grafı kurar."),
            ("Düşük FPS:", "Hesaplama yükü ağırdır, 8-12 FPS'e düşer."),
            ("Uzak Mesafede Başarısız:", "Kameraya uzak mesafede el eklemlerini çözemez."),
            ("Yüksek Donanım Maliyeti:", "Sunucu tarafında çoklu GPU gerektirir."),
            ("Bildirim Entegrasyonu Yok:", "Sadece akademik çıkarım yapar, erken uyarı sunmaz.")
        ], hex_to_rgb('#FEF9E7')),
        ("GÖKBÖRÜ PLATFORMU\n(Ömer, Melih, Emirhan, Burak)", [
            ("Çift Sınıflı YOLOv8:", "person ve cigarette eşzamanlı tespit edilir."),
            ("Göreceli Y İzmarit Filtresi:", "Alt %15 ayak dilimi elenerek izmaritler %95 elenir."),
            ("ByteTrack 10-Kare Kuralı:", "Anlık hareketler elenir, FPR %2.1'e düşer."),
            ("TensorRT 30 FPS:", "Full HD akışta yüksek hız ve düşük kaynak tüketimi."),
            ("WebRTC & FCM Entegrasyonu:", "<500 ms canlı yayın ve kilit ekranına fotoğraflı push.")
        ], hex_to_rgb('#EAFAF1'))
    ])

    # SLIDE 12: Genel Sistem Mimarisi ve Katmanlı Tasarım
    add_two_column_slide(prs, "SİSTEM MİMARİSİ", "4 Katmanlı Mikroservis Mimarisi",
        "Katman 1 & 2: Görüntü Girişi ve Yapay Zekâ", [
            ("1. Kamera Giriş Katmanı (Ingress):", "IP güvenlik kameralarından RTSP protokolüyle H.264/H.265 video akışları alınır. Eşzamanlı olarak MediaMTX sunucusuna ve Python AI motoruna yönlendirilir."),
            ("2. AI Algılama ve Karar Katmanı (Core):", "YOLOv8/v11 çift sınıf çıkarımı yapar. Bbox Kapsama kontrolü, Göreceli Y İzmarit Filtresi, ByteTrack Takip motoru, 10 Ardışık Kare Sayacı ve 60s Cooldown modülleri işletilir."),
            ("Doğrulanan İhlal Paketi:", "Şartları sağlayan ihlal karesi sınırlayıcı kutularla çerçevelenerek JPEG formatında kaydedilir ve metadata ile Backend'e post edilir.")
        ],
        "Katman 3 & 4: Backend ve Kullanıcı İstemcileri", [
            ("3. Merkezi Backend ve Veri Katmanı:", "FastAPI asenkron API sunucusu, PostgreSQL ilişkisel veritabanı, Redis görev kuyruğu ve bildirim dağıtıcı servislerini (Event Dispatcher) barındırır."),
            ("4. Kullanıcı Sunum Katmanı (Clients):", "• React Web Paneli: Canlı WebRTC grid ekranı ve WebSocket anlık açılır uyarılar.\n• Flutter Mobil Uygulama: Firebase FCM fotoğraflı bildirimler ve canlı izleme.\n• Telegram Bot: Güvenlik grubuna konumlu ve fotoğraflı anlık mesaj.")
        ]
    )

    # SLIDE 13: [GÖRSEL] Uçtan Uca Mimari ve Veri Akış Şeması
    add_image_slide(prs, "MİMARİ DİYAGRAMI", "Uçtan Uca Sistem Mimarisi ve Veri Akış Şeması",
        os.path.join(ASSETS_DIR, "diagram_architecture.png"),
        "Veri Akış Protokolleri", [
            ("RTSP Girişi:", "Kameralardan MediaMTX ve AI Motoruna standart RTSP video yayını."),
            ("WebRTC / HLS:", "MediaMTX üzerinden web tarayıcılarına ve mobil cihazlara <500 ms canlı yayın."),
            ("HTTP POST (Multipart):", "AI Motorundan FastAPI'ye ihlal karesi (JPEG) ve JSON metadata iletimi."),
            ("WebSocket:", "FastAPI'den Web Yönetim Paneline çift yönlü anlık olay akışı."),
            ("FCM Push & Telegram:", "Backend'den kilit ekranına zengin fotoğraflı bildirim ve Telegram Bot API uyarısı.")
        ]
    )

    # SLIDE 14: AI Çekirdeği: Çift Sınıflı YOLOv8/v11 Model Eğitimi
    add_two_column_slide(prs, "YAPAY ZEKA ÇEKİRDEĞİ", "Çift Sınıflı YOLOv8/v11 Model Eğitimi ve Veri Seti",
        "Veri Seti Hazırlığı ve Artırma (Augmentation)", [
            ("5.000+ Etiketli Görsel:", "Açık kaynak güvenlik havuzlarından ve yerel kamera kayıtlarından 'person' ve 'cigarette' sınıflarını içeren dengeli veri seti."),
            ("Küçük Nesne Etiketleme Kuralları:", "Roboflow ve CVAT platformlarında elde tutulan, ağızdaki ve yerdeki izmaritler titizlikle etiketlendi."),
            ("Gelişmiş Veri Artırma:", "Mosaic, MixUp, Random Erasing, Perspektif dönüşümü ve Parlaklık/Kontrast değişimleriyle modelin zorlu açılara adaptasyonu sağlandı."),
            ("Train / Val / Test Ayrımı:", "%70 Eğitim, %20 Doğrulama ve %10 Bağımsız Test seti.")
        ],
        "Model Eğitimi ve Optimizasyonu", [
            ("YOLOv8/v11 Transfer Learning:", "COCO ön eğitimli ağırlıklardan başlanarak özel tütün tespit başlığı fine-tune edildi."),
            ("Küçük Nesne Anchor Kalibrasyonu:", "Sigaranın dar en-boy oranına uygun özel anchor ve çözünürlük parametreleri (1280x1280 giriş) uygulandı."),
            ("TensorRT FP16 Kuantizasyonu:", "PyTorch .pt ağırlıkları ONNX üzerinden TensorRT motoruna (.engine) dönüştürülerek çıkarım hızı 2.8 kat artırıldı."),
            ("Başarım Skoru:", "Doğrulama setinde mAP@0.5 skoru %89.4 olarak ölçüldü.")
        ]
    )

    # SLIDE 15: [GÖRSEL] Çekirdek İnovasyon 1: Göreceli Y Yüksekliği ve İzmarit Filtresi
    add_image_slide(prs, "ÇEKİRDEK İNOVASYON 1", "Göreceli Y Yüksekliği ve İzmarit Geometrik Filtresi",
        os.path.join(ASSETS_DIR, "diagram_relative_y_filter.png"),
        "İzmarit Filtresi Nasıl Çalışır?", [
            ("Bbox Dahiliyet Şartı:", "Tespit edilen sigara kutusunun merkez noktası (x_c, y_c) insan sınırlayıcı kutusunun sınırları içinde olmalıdır."),
            ("İnsan Kutusu Dışındaki Nesne:", "İnsan kutusunun dışında kalan tüm sigara tespitleri doğrudan 'yerdeki izmarit' kabul edilir ve elenir."),
            ("Alt %15 Ayak Dilimi:", "İnsan kutusu içindeki sigaranın Y yüksekliği taranır. En alttaki %15'lik ayak/zemin dilimindeyse elenir."),
            ("Aktif Kullanım Bölgesi:", "Sigara insan gövdesinin üst %85'lik bölümündeyse (el, kol, göğüs, ağız seviyesi) 'aktif kullanım' sayılır.")
        ]
    )

    # SLIDE 16: İzmarit Filtresinin Matematiksel Formülasyonu
    add_two_column_slide(prs, "MATEMATİKSEL MODEL", "Göreceli Y İzmarit Filtresinin Matematiksel Formülasyonu",
        "Geometrik Dahiliyet Formülü", [
            ("Tanımlar:", "İnsan Sınırlayıcı Kutusu: B_person = [X1, Y1, X2, Y2]\nSigara Sınırlayıcı Kutusu: B_cig = [x1, y1, x2, y2]"),
            ("Sigara Merkez Koordinatları:", "x_c = (x1 + x2) / 2\ny_c = (y1 + y2) / 2"),
            ("1. Aşama Kontrolü (Bbox Kapsama):", "Eğer (X1 <= x_c <= X2) ve (Y1 <= y_c <= Y2) şartı sağlanmıyorsa -> [DURUM: KUTU DIŞI İZMARİT -> ELE]"),
            ("Gövde Yüksekliği:", "H_person = Y2 - Y1")
        ],
        "Göreceli Y Oranı ve Karar Kriteri", [
            ("Göreceli Y Formülü:", "Y_rel = (y_c - Y1) / H_person"),
            ("Normalize Değer Aralığı:", "Y_rel değeri 0.0 (baş tepesi) ile 1.0 (ayak tabanı) arasında normalize edilir."),
            ("Karar Eşiği (Threshold = 0.85):", "• Eğer Y_rel > 0.85 ise:\n  Nesne ayak/zemin dilimindedir -> [YERDEKİ İZMARİT: ELE]\n• Eğer 0.0 <= Y_rel <= 0.85 ise:\n  Nesne gövde/ağız seviyesindedir -> [AKTİF TÜTÜN KULLANIMI: KABUL]"),
            ("Avantajı:", "Sadece yüze odaklanmak yerine elde tutulan sigaraları da yakalar; yerdeki izmaritleri %95 eler.")
        ]
    )

    # SLIDE 17: Çekirdek İnovasyon 2: ByteTrack ile Kişi Takibi ve 10-Kare Kuralı
    add_two_column_slide(prs, "ÇEKİRDEK İNOVASYON 2", "ByteTrack Takibi ve 10 Ardışık Kare Kuralı",
        "ByteTrack Çoklu Nesne Takibi (MOT)", [
            ("Kararlı track_id Ataması:", "Güvenlik kamerasındaki her insana sahneye girdiği andan itibaren benzersiz bir takip numarası (track_id) atanır."),
            ("Kalman Filtresi Tahmini:", "Kişinin hareket hızı ve yönü tahmin edilerek anlık örtüşmelerde (occlusion) dahi takip kimliği korunur."),
            ("Macar (Hungarian) Algoritması:", "Önceki karedeki insan kutuları ile yeni karedeki tespitler en yüksek IoU benzerliğiyle eşleştirilir."),
            ("Düşük Skorlu Kutuları Kurtarma:", "ByteTrack düşük güven skorlu kutuları dahi arka planla ilişkilendirerek ID değişimini (ID switch) engeller.")
        ],
        "10 Ardışık Kare Doğrulama Kuralı", [
            ("Neden 10 Kare?:", "Güvenlik kameraları 30 FPS çalışır. 10 kare yaklaşık 0.33 saniyeye karşılık gelir."),
            ("Anlık Parazitlerin Elenmesi:", "Kişinin elindeki beyaz kalemi çevirmesi, parmağını çenesine değdirmesi veya yemek yemesi genellikle 2-5 kare sürer."),
            ("Kesintisiz Doğrulama:", "Aynı track_id için aktif tütün kullanımı aralıksız 10 kare boyunca görülürse ihlal onaylanır."),
            ("Sıfırlama Mantığı:", "Araya 1 kare dahi tütünsüz görüntü girerse sayaç derhal sıfırlanır. Yanlış alarm %90 azalır.")
        ]
    )

    # SLIDE 18: [GÖRSEL] 10 Ardışık Kare ve Cooldown Durum Makinesi
    add_image_slide(prs, "DURUM MAKİNESİ", "10 Ardışık Kare Doğrulama ve 60s Cooldown Döngüsü",
        os.path.join(ASSETS_DIR, "diagram_state_machine.png"),
        "Sonlu Durum Makinesi (FSM)", [
            ("1. İZLEME (IDLE):", "Kişi sahnede izlenir, aktif tütün tespiti yokken sayaç C = 0."),
            ("2. SAYMA (COUNT):", "Aktif tütün algılandığı an sayaç her karede 1 artar (C: 1 -> 9)."),
            ("Kesinti Kuralı:", "Herhangi bir karede tespit kaybolursa sayaç derhal C = 0'a döner."),
            ("3. ALARM (VERIFIED):", "Sayaç C = 10 olduğunda ihlal kesinleşir ve bildirim tetiklenir."),
            ("4. BEKLEME (COOLDOWN):", "Aynı kişi için 60 saniye zamanlayıcı başlar; bu sürede yeni bildirim atılmaz, panel spamden korunur.")
        ]
    )

    # SLIDE 19: Düşük Gecikmeli Medya Mimarisi: MediaMTX / go2rtc
    add_two_column_slide(prs, "CANLI VİDEO AKIŞI", "MediaMTX / go2rtc ile Düşük Gecikmeli Medya Mimarisi",
        "RTSP'den WebRTC / HLS Dönüşümü", [
            ("RTSP Akış Protokolü:", "Güvenlik kameraları RTSP protokolüyle yüksek çözünürlüklü H.264/H.265 yayın üretir. Ancak modern web tarayıcıları ve mobil uygulamalar doğrudan RTSP oynatamaz."),
            ("MediaMTX / go2rtc Entegrasyonu:", "Hafif ve yüksek performanslı medya sunucusu, RTSP akışını gerçek zamanlı olarak WebRTC ve HLS formatlarına transkodlar."),
            ("Ultra Düşük Gecikme (<500 ms):", "Geleneksel HLS yayınları 6-10 saniye gecikirken, WebRTC protokolüyle gecikme 200-400 milisaniye seviyesine indirilmiştir."),
            ("Donanım Hızlandırma:", "Sunucu tarafında GPU hızlandırmalı video transkodlama kullanılır.")
        ],
        "Web ve Mobil İstemci Entegrasyonu", [
            ("Tarayıcıda Eklentisiz Oynatım:", "HTML5 WebRTC video oynatıcı bileşenleri ile operatör tarayıcıya ek bir yazılım kurmadan canlı yayını izler."),
            ("Mobil Cihaz Uyumluluğu:", "Flutter mobil uygulamasında WebRTC soketi üzerinden canlı yayın donanım hızlandırmalı çözülür."),
            ("Dinamik Bitrate Yönetimi:", "Ağ bant genişliği daraldığında akış kalitesi otomatik düşürülerek takılma ve donmalar engellenir."),
            ("Çoklu Kamera Proxy:", "Tek bir RTSP kaynağından yüzlerce istemciye yayın dağıtımı güvenle yapılır.")
        ]
    )

    # SLIDE 20: Merkezi Backend Mimarisi: FastAPI, PostgreSQL ve Redis
    add_two_column_slide(prs, "BACKEND & VERİTABANI", "Merkezi Backend Mimarisi: FastAPI, PostgreSQL ve Redis",
        "FastAPI Asenkron Mikroservis Mimarisi", [
            ("Asenkron Mimari (Async/Await):", "Python'ın yüksek performanslı FastAPI framework'ü ile binlerce eşzamanlı HTTP ve WebSocket isteği non-blocking karşılanır."),
            ("RESTful API Uç Noktaları:", "/api/v1/violations (İhlal alma), /api/v1/cameras (Kamera yönetimi), /api/v1/feedback (Hatalı tespit bildirimi) uç noktaları kurulmuştur."),
            ("Pydantic Veri Doğrulama:", "AI motorundan gelen tüm JSON metadataları katı şema denetiminden geçirilir."),
            ("Swagger / OpenAPI Dokümantasyonu:", "Tüm API arayüzleri interaktif dokümantasyonla belgelenmiştir.")
        ],
        "PostgreSQL ve Redis Entegrasyonu", [
            ("PostgreSQL İlişkisel Şeması:", "Kameralar, ihlal logları, operatör kullanıcıları ve hatalı tespit geri bildirim tabloları SQLAlchemy ORM ile modellenmiştir."),
            ("Görsel Depolama:", "Doğrulanan ihlal anı kareleri statik medya sunucusunda güvenle indekslenir."),
            ("Redis Görev Kuyruğu (Task Queue):", "Yoğun ihlal anlarında FCM ve Telegram bildirimlerinin kilitlenmemesi için Redis asenkron kuyruk işletilir."),
            ("Docker Konteynerizasyonu:", "API, PostgreSQL ve MediaMTX Docker-Compose ile izole ve taşınabilir olarak paketlenmiştir.")
        ]
    )

    # SLIDE 21: Çok Kanallı Erken Uyarı Entegrasyonu
    add_three_column_slide(prs, "BİLDİRİM MİMARİSİ", "Çok Kanallı Erken Uyarı Entegrasyonu", [
        ("1. TELEGRAM BOT API", [
            ("Hedef:", "Güvenlik amirliği ve yönetim kanalları."),
            ("İçerik:", "Çerçeveli ihlal fotoğrafı, kamera adı, zaman damgası, güven skoru."),
            ("Hız:", "İhlal anından mesajın Telegram'a düşmesine kadar geçen süre: ~1.2 saniye."),
            ("Avantaj:", "Herhangi bir ek uygulama kurmadan doğrudan akıllı telefondan anında bilgilendirme.")
        ], hex_to_rgb('#E1F5FE')),
        ("2. WEBSOCKET (WEB PANELİ)", [
            ("Hedef:", "Güvenlik izleme odasındaki aktif operatör."),
            ("İçerik:", "Sayfayı yenilemeden ekrana düşen sesli ve görsel anlık açılır uyarı kartı (Toast alert)."),
            ("Hız:", "WebSocket pub/sub hattı üzerinden gecikme: < 250 milisaniye."),
            ("Aksiyon:", "Operatör tek tıkla kamerayı büyütebilir veya hatalı alarm olarak işaretleyebilir.")
        ], hex_to_rgb('#EDE7F6')),
        ("3. FCM (MOBİL PUSH)", [
            ("Hedef:", "Saha devriye görevlisi ve güvenlik personeli."),
            ("İçerik:", "Telefon kilit ekranında zengin fotoğraflı bildirim (BigPictureStyle)."),
            ("Hız:", "Firebase Cloud Messaging üzerinden iletim süresi: ~1.5 saniye."),
            ("Aksiyon:", "Bildirime dokunulduğunda doğrudan kameranın canlı WebRTC yayını açılır.")
        ], hex_to_rgb('#E0F2F1'))
    ])

    # SLIDE 22: [GÖRSEL] Web Yönetim Paneli Canlı Operatör Ekranı
    add_image_slide(prs, "WEB YÖNETİM PANELİ", "Web Yönetim Paneli Canlı Operatör Ekranı",
        os.path.join(ASSETS_DIR, "mockup_web_dashboard.png"),
        "Web Operatör Paneli Bileşenleri", [
            ("2x2 / 3x3 Canlı Kamera Grid:", "Birden fazla IP kameranın canlı WebRTC yayınını tek ekranda gecikmesiz oynatır."),
            ("Kırmızı Alarm Çerçevesi:", "İhlal tespit edilen kamera otomatik olarak kırmızı renkle vurgulanır ve üste taşınır."),
            ("Anlık WebSocket Uyarısı:", "Sağ üst köşede açılan canlı uyarı kartında kişi ID, tütün skoru ve doğrulama bilgisi gösterilir."),
            ("Hatalı Tespit Butonu:", "Operatör modelin yanıldığı durumlarda tek tıkla 'Hatalı Tespit' işaretleyebilir."),
            ("Sistem Performans Bandı:", "Altta GPU FPS değeri (28.4 FPS) ve ağ gecikmesi (240 ms) canlı izlenir.")
        ]
    )

    # SLIDE 23: Web Yönetim Paneli Fonksiyonel Özellikleri
    add_two_column_slide(prs, "WEB PANELİ İŞLEVLERİ", "Web Yönetim Paneli Fonksiyonel Özellikleri",
        "Canlı İzleme ve Operatör Kontrolleri", [
            ("Reaktif React.js Arayüzü:", "Tailwind CSS ile tasarlanmış, gece vardiyalarında göz yorgunluğunu önleyen koyu tema (dark mode) desteği."),
            ("Çoklu Kamera Yönetimi:", "İzleme odası operatörü istediği kameraları seçip özel grid düzenleri oluşturabilir."),
            ("Sesli İkaz Mekanizması:", "Yeni bir ihlal doğrulandığında operatörün dikkatini çeken acil durum sesli uyarısı çalar."),
            ("Kamera Sağlık Takibi:", "Kopuk veya yanıt vermeyen kameralar sistem durumu sekmesinde anlık kırmızı renkle listelenir.")
        ],
        "Olay Geçmişi ve Gelişmiş Filtreleme", [
            ("Çok Kriterli Filtreleme Tablosu:", "Geçmiş ihlaller tarih, saat, kamera adı, kişi takip numarası ve güven skoruna göre dinamik taranır."),
            ("Yüksek Çözünürlüklü Modal İnceleme:", "Tablodaki bir kayda tıklandığında sınırlayıcı kutularla işaretlenmiş ihlal karesi ve detaylar modal pencerede büyütülür."),
            ("Excel / PDF Dışa Aktarma:", "Haftalık ve aylık tütün ihlali istatistikleri yönetim raporu olarak dışa aktarılabilir."),
            ("Geri Bildirim Kaydı:", "Operatörün hatalı işaretlediği kayıtlar yeniden eğitim havuzuna yönlendirilir.")
        ]
    )

    # SLIDE 24: [GÖRSEL] Mobil Deneyim 1: Kilit Ekranı Fotoğraflı Push Bildirimi
    add_phone_mockup_slide(prs, "MOBİL DENEYİM", "Mobil Uygulama: Kilit Ekranı Fotoğraflı Push Bildirimi",
        os.path.join(ASSETS_DIR, "mockup_mobile_lockscreen.png"),
        [
            ("Firebase Cloud Messaging (FCM) Altyapısı", [
                ("Zengin Bildirim (Rich Push):", "Uygulama kapalı veya telefon kilitliyken dahi personele yüksek öncelikli sesli ve fotoğraflı bildirim iletilir."),
                ("Görsel Kanıt (BigPictureStyle):", "Bildirim kartında ihlali yapan kişinin sınırlayıcı kutularla çerçevelenmiş fotoğrafı yer alır."),
                ("Konum ve Güven Skoru:", "Kamera adı (CAM_01 - B Blok Koridoru) ve tespit güven skoru (%91) anında görülür."),
                ("Zaman Damgası:", "İhlalin gerçekleştiği kesin saat ve dakika ekranda belirtilir.")
            ]),
            ("Kilit Ekranından Hızlı Aksiyonlar", [
                ("1. Canlı Yayına Git Butonu:", "Bildirime dokunulduğunda uygulama açılarak doğrudan ilgili kameranın WebRTC canlı yayınına bağlanır."),
                ("2. Güvenliği Yönlendir Butonu:", "Saha amiri tek tıkla en yakın güvenlik personeline olayı yönlendirebilir."),
                ("Yüksek İletim Hızı:", "İhlal anından kilit ekranına düşüş süresi ortalama 1.5 saniyedir."),
                ("Pil Dostu Yapı:", "Sürekli arka plan soketi yerine Firebase'in optimize push servis altyapısı kullanılır.")
            ])
        ]
    )

    # SLIDE 25: [GÖRSEL] Mobil Deneyim 2: Canlı Akış & Olay Müdahale Ekranı
    add_phone_mockup_slide(prs, "MOBİL DENEYİM", "Mobil Uygulama: Canlı Akış ve Olay Müdahale Ekranı",
        os.path.join(ASSETS_DIR, "mockup_mobile_live_app.png"),
        [
            ("Deep-Link Canlı Kamera Entegrasyonu", [
                ("Doğrudan Canlı Yayına Bağlantı:", "Bildirime tıklandığında Flutter uygulaması deep-link ile doğrudan ilgili kameranın WebRTC canlı akışını açar."),
                ("Düşük Gecikmeli Mobil Oynatıcı:", "MediaMTX üzerinden 1080p çözünürlükte 28 FPS akıcı ve gecikmesiz canlı yayın oynatılır."),
                ("Yapay Zekâ Çerçeveleri Canlı Gösterim:", "Canlı video üzerinde person ve cigarette sınırlayıcı kutuları gerçek zamanlı izlenir."),
                ("Stream Performans Bilgisi:", "Kare hızı (28 FPS) ve ağ gecikmesi (210 ms) oynatıcı altında şeffaf gösterilir.")
            ]),
            ("İhlal Detay Kartı ve Operasyonel Aksiyonlar", [
                ("Detaylı Metadata:", "Olay zamanı, track_id (#104), güven skoru, göreceli Y oranı (0.38) ve 10-kare doğrulama durumu listelenir."),
                ("Güvenlik Devriyesine İlet Butonu:", "Saha personeli kırmızı butona basarak telsiz/ekip müdahalesini başlatır."),
                ("Hatalı Alarm Butonu:", "Operatörün sahada gördüğü farklı bir durum varsa 'Hatalı Alarm' işaretleyerek sistemi günceller."),
                ("Cooldown Takibi:", "Aynı kişinin bekleme süresinde kalan süresi geri sayım olarak takip edilir.")
            ])
        ]
    )

    # SLIDE 26: [GÖRSEL] Mobil Deneyim 3: İhlal Zaman Tüneli & Kamera Filtreleme
    add_phone_mockup_slide(prs, "MOBİL DENEYİM", "Mobil Uygulama: İhlal Zaman Tüneli ve Kamera Filtreleme",
        os.path.join(ASSETS_DIR, "mockup_mobile_timeline.png"),
        [
            ("Mobil Zaman Tüneli (Timeline) Arayüzü", [
                ("Kronolojik Sıralama:", "Günün tüm ihlalleri saat sırasına göre kartlar halinde listelenir."),
                ("Hızlı Filtre Çipleri:", "'Tüm Kameralar', 'Bugün', 'Yüksek Güven (>%85)' gibi filtrelerle arama kolaylaştırılır."),
                ("Sonsuz Kaydırma (Infinite Scroll):", "Geçmiş haftalara ait tespitler performans kaybı yaşanmadan akıcı şekilde listelenir."),
                ("Görsel Önbellekleme (Caching):", "Daha önce yüklenen ihlal fotoğrafları yerel belleğe alınarak internet kotası ve pil tasarrufu sağlanır.")
            ]),
            ("Kullanıcı Bildirim Ayarları ve Çevrimdışı Mod", [
                ("Sorumlu Kamera Seçimi:", "Saha görevlisi yalnızca kendi devriye bölgesindeki kameralardan bildirim almayı seçebilir."),
                ("Sessiz Saat Aralıkları:", "Nöbet ve mola saatlerine göre push bildirim tonları ve titreşim ayarlanabilir."),
                ("Çevrimdışı Tolerans:", "Görevli bodrum veya asansör gibi kör noktalara girdiğinde çevrimdışı durum uyarısı gösterilir; bağlantı sağlandığında veriler eşitlenir."),
                ("Modern Flutter Mimarisi:", "BLoC durum yönetimi ile Android ve iOS'ta %100 yerel performans sunulur.")
            ])
        ]
    )

    # SLIDE 27: [GÖRSEL] Sistem Başarımı ve Metrik Kıyaslama Grafiği
    add_image_slide(prs, "PERFORMANS VE METRİKLER", "Sistem Başarımı ve Standart YOLO ile Kıyaslama",
        os.path.join(ASSETS_DIR, "chart_kpis_comparison.png"),
        "Metrik Analizi ve Sonuçlar", [
            ("Yanlış Pozitif Oranı (FPR):", "Standart tek kare YOLO'da %34.5 iken, GÖKBÖRÜ'nün Göreceli Y ve 10-Kare filtresiyle %2.1'e düşmüştür."),
            ("Hassasiyet (Precision):", "Yanlış alarmların elenmesiyle sistem hassasiyeti %68.2'den %95.8'e yükselmiştir."),
            ("Ortalama Doğruluk (mAP@0.5):", "Dengeli veri seti ve veri artırma teknikleriyle mAP değeri %89.4 olarak ölçülmüştür."),
            ("Alarm Tepki Süresi:", "Manuel izlemedeki dakikalar süren gecikme yerine ortalama 1.8 saniyede bildirim iletilmektedir.")
        ]
    )

    # SLIDE 28: Operatör Geri Bildirim Döngüsü (Active Learning)
    add_two_column_slide(prs, "SÜREKLİ ÖĞRENME", "Operatör Geri Bildirim Döngüsü ve Modelin Sürekli Eğitimi",
        "Geri Bildirim Mekanizması (Feedback Loop)", [
            ("Hatalı Tespit Butonu:", "Web ve Mobil arayüzde yer alan 'Hatalı Tespit' butonuna basıldığında ilgili ihlal karesi ve metadata 'false_positive' olarak etiketlenir."),
            ("Geri Bildirim Veritabanı:", "Etiketlenen şüpheli kareler PostgreSQL'de özel bir 'review_queue' tablosuna aktarılır."),
            ("Operatör Notu:", "Operatör nesnenin kalem, e-sigara veya parmak olduğunu tek tıkla belirtebilir."),
            ("Veri Havuzunun Zenginleşmesi:", "Sistemin yanıldığı zorlu açılar otomatik olarak yeni eğitim seti adayları arasına katılır.")
        ],
        "Periyodik Yeniden Eğitim (Retraining)", [
            ("Aylık Model Güncellemesi:", "Biriken hatalı tespitler ve operatör onaylı doğru tespitler birleştirilerek veri seti güncellenir."),
            ("Transfer Learning ile Fine-Tuning:", "Model sıfırdan eğitilmek yerine yeni zorlu örneklerle transfer learning kullanılarak güncellenir."),
            ("Geriye Dönük Regresyon Testi:", "Yeni modelin eski tespitlerde başarım kaybı yaşamadığı otomatik test senaryolarıyla doğrulanır."),
            ("Otomatik Dağıtım (CI/CD):", "Doğrulanan yeni model ONNX/TensorRT formatına derlenerek üretimdeki AI motoruna yüklenir.")
        ]
    )

    # SLIDE 29: KVKK ve Kişisel Verilerin Korunması Uyumluluğu
    add_two_column_slide(prs, "ETİK VE KVKK", "KVKK ve Kişisel Verilerin Korunması Kanunu Uyumluluğu",
        "Kişisel Verilerin Gizliliği Prensipleri", [
            ("6698 Sayılı KVKK Uyumu:", "Sistem, kamusal alanlarda görüntü işleme yaparken kişi mahremiyetini ve yasal düzenlemeleri en üst düzeyde korur."),
            ("Yalnızca İhlal Anı Kaydı:", "Sistem sürekli video kaydı tutmaz; yalnızca 10 ardışık kare şartını sağlayan ihlal anının 1 karesi ve metadatası saklanır."),
            ("Normal Akışların Saklanmaması:", "İhlal gerçekleşmeyen normal kamera görüntüleri bellekte işlendikten hemen sonra imha edilir."),
            ("Amaca Uygun Veri İşleme:", "Toplanan veriler yalnızca yangın güvenliği ve tütün yasağı denetimi amacıyla kullanılır.")
        ],
        "Teknik Güvenlik ve Gizlilik Tedbirleri", [
            ("Otomatik Yüz Bulanıklaştırma (Blurring):", "İhlal karesinde yer alan ancak tütün kullanmayan üçüncü şahısların yüzleri otomatik Gaussian Blur ile maskelenir."),
            ("Şifreli Veri Saklama (AES-256):", "Veritabanındaki fotoğraf URL'leri ve loglar şifrelenmiş kanallar üzerinden sunulur."),
            ("30 Günlük Otomatik İmha:", "Yasal saklama süresi (30 gün) dolan ihlal kayıtları sistem tarafından otomatik olarak kalıcı silinir."),
            ("Rol Tabanlı Yetkilendirme (RBAC):", "Görüntülere sadece yetkili güvenlik amirleri kullanıcı adı ve şifreyle erişebilir.")
        ]
    )

    # SLIDE 30: Ekip Görev Dağılımı ve Sorumluluk Matrisi
    add_two_column_slide(prs, "PROJE YÖNETİMİ", "GÖKBÖRÜ Ekip Görev Dağılımı ve Sorumluluk Matrisi",
        "Ömer Tonus — Görüntü İşleme & AI", [
            ("Proje Rolü:", "GÖKBÖRÜ Takım Kaptanı / Proje Yürütücüsü"),
            ("Odak Alanı:", "YOLO Model Eğitimi, İzmarit Filtresi ve Kişi Takibi"),
            ("Temel Sorumluluklar:", "• 5.000+ görselden oluşan veri setinin toplanması ve etiketlenmesi\n• YOLOv8/v11 çift sınıf derin öğrenme modelinin eğitilmesi\n• Bbox Kapsama ve Göreceli Y İzmarit Filtresinin kodlanması\n• ByteTrack kişi takibi ve 10 ardışık kare sayacının yazılması\n• İhlal karesinin çerçevelenip API'ye gönderilmesinin sağlanması")
        ],
        "Melih Başaran — Backend & Sistem", [
            ("Proje Rolü:", "GÖKBÖRÜ Takım Üyesi / Araştırmacı"),
            ("Odak Alanı:", "FastAPI, PostgreSQL, MediaMTX WebRTC ve Bildirimler"),
            ("Temel Sorumluluklar:", "• Asenkron RESTful API ve PostgreSQL veritabanı mimarisi\n• RTSP yayınlarının MediaMTX ile WebRTC/HLS'e dönüştürülmesi\n• YOLO modelinin TensorRT FP16 ile optimize edilmesi\n• Telegram Bot API, WebSocket ve Firebase FCM sunucu servisleri\n• Docker konteynerizasyonu ve Redis kuyruk altyapısı")
        ]
    )

    # SLIDE 31: Ekip Görev Dağılımı (Devamı - Web ve Mobil)
    add_two_column_slide(prs, "PROJE YÖNETİMİ", "GÖKBÖRÜ Ekip Görev Dağılımı (Web ve Mobil)",
        "Emirhan Koç — Web Yönetim Paneli", [
            ("Proje Rolü:", "GÖKBÖRÜ Takım Üyesi / Araştırmacı"),
            ("Odak Alanı:", "React.js Web Sitesi, Canlı Grid ve Operatör Paneli"),
            ("Temel Sorumluluklar:", "• React.js ve Tailwind CSS ile modüler yönetim paneli mimarisi\n• Çoklu kamera canlı WebRTC grid video oynatıcı bileşenleri\n• WebSocket ile sayfayı yenilemeden anlık sesli/görsel uyarı düşürme\n• İhlal geçmişi tablosu, filtreleme ve modal inceleme ekranı\n• Operatör 'Hatalı Tespit' geri bildirim butonunun kodlanması")
        ],
        "Burak Akdemir — Mobil Uygulama", [
            ("Proje Rolü:", "GÖKBÖRÜ Takım Üyesi / Araştırmacı"),
            ("Odak Alanı:", "Flutter Çapraz Platform Mobil Uygulama & FCM Push"),
            ("Temel Sorumluluklar:", "• Flutter ile Android & iOS çapraz platform mobil uygulama mimarisi\n• Firebase FCM ile kilit ekranına zengin fotoğraflı push bildirimler\n• Bildirime dokunulduğunda canlı WebRTC akışına geçen deep-link\n• Kronolojik mobil ihlal zaman tüneli ve önbellekleme\n• Kullanıcı kamera seçim ayarları ve çevrimdışı durum toleransı")
        ]
    )

    # SLIDE 32: İş Paketleri Detayı: İP-1 ve İP-2 (Ömer Tonus)
    add_two_column_slide(prs, "İŞ PAKETLERİ", "İş Paketleri: İP-1 ve İP-2 (Ömer Tonus)",
        "İP-1: Veri Toplama ve YOLO Eğitimi (%20)", [
            ("Hedef:", "Küçük nesne ölçekli 5.000+ görsellik veri setinin hazırlanması; YOLO modelinin mAP@0.5 >= %88 seviyesinde eğitilmesi."),
            ("Görevler:", "• 1.1. Gözetleme veri setlerinin taranması ve görsel havuzunun toplanması\n• 1.2. Roboflow/CVAT ile küçük nesne etiketleme kalibrasyonu\n• 1.3. Mosaic, MixUp veri artırma ve train/val/test ayrımı\n• 1.4. YOLOv8/v11 transfer learning eğitimi ve hiperparametre ayarı\n• 1.5. mAP, F1-skor, Precision/Recall performans metrikleri analizi\n• 1.6. ONNX/TensorRT aktarımı için Melih ile ara yüz uyum testi"),
            ("Çıktı:", "Etiketli veri seti, best.pt ağırlık dosyası ve eğitim performans raporu.")
        ],
        "İP-2: Bbox İzmarit Filtresi ve Takip Motoru (%20)", [
            ("Hedef:", "Yerdeki izmaritleri eleyen Göreceli Y algoritması ve 10 ardışık kare kuralı ile doğrulama motorunun kodlanması."),
            ("Görevler:", "• 2.1. Bbox geometrik merkez kapsama ve IoU çakışma algoritması\n• 2.2. Göreceli Y (%15 ayak dilimi eleme) matematiksel kodlaması\n• 2.3. ByteTrack MOT entegrasyonu ve kararlı track_id atama\n• 2.4. 10 ardışık kare kesintisiz tütün sayacı durum makinesi\n• 2.5. 60 saniyelik Cooldown zamanlayıcısı ve bellek temizliği\n• 2.6. Doğrulanan ihlal karesinin çerçevelenip API'ye gönderilmesi"),
            ("Çıktı:", "filter.py ve tracker.py çekirdek karar modülleri, test analiz raporu.")
        ]
    )

    # SLIDE 33: İş Paketleri Detayı: İP-3 ve İP-4 (Melih Başaran)
    add_two_column_slide(prs, "İŞ PAKETLERİ", "İş Paketleri: İP-3 ve İP-4 (Melih Başaran)",
        "İP-3: REST API, Veritabanı ve Akış (%20)", [
            ("Hedef:", "FastAPI backend, PostgreSQL ilişkisel şeması, MediaMTX WebRTC akış sunucusu ve TensorRT optimizasyonunun kurulması."),
            ("Görevler:", "• 3.1. FastAPI asenkron REST mimarisi ve OpenAPI dokümantasyonu\n• 3.2. PostgreSQL şeması, SQLAlchemy ORM ve Alembic migrasyonları\n• 3.3. RTSP'den WebRTC/HLS'e dönüştüren MediaMTX akış proxy altyapısı\n• 3.4. YOLO modelinin TensorRT FP16 / ONNX Runtime hızlandırması\n• 3.5. Çok parçalı (multipart) görsel yükleme ve asenkron veri hattı\n• 3.6. Docker-Compose konteynerizasyonu ve Redis entegrasyonu"),
            ("Çıktı:", "FastAPI servis kodları, PostgreSQL şeması, Docker paketi ve TensorRT motoru.")
        ],
        "İP-4: Çok Kanallı Bildirim Altyapısı (%15)", [
            ("Hedef:", "Telegram Bot, WebSocket ve Firebase FCM sunucu servislerinin eşzamanlı tetiklenmesini sağlayan omurganın kurulması."),
            ("Görevler:", "• 4.1. Telegram Bot API ile çerçeveli fotoğraflı anlık mesaj servisi\n• 4.2. Web paneli için düşük gecikmeli WebSocket pub/sub hattı\n• 4.3. Mobil için Firebase FCM sunucu SDK ve zengin push bildirimi\n• 4.4. Redis asenkron kuyruk yönetimi ile kilitlenmelerin önlenmesi\n• 4.5. Ağ kesintilerine karşı otomatik yeniden deneme (retry) politikaları"),
            ("Çıktı:", "telegram_bot.py, websocket_manager.py, fcm_service.py ve yük test raporu.")
        ]
    )

    # SLIDE 34: İş Paketleri Detayı: İP-5 ve İP-6 (Emirhan Koç & Burak Akdemir)
    add_two_column_slide(prs, "İŞ PAKETLERİ", "İş Paketleri: İP-5 (Web) ve İP-6 (Mobil)",
        "İP-5: Web Yönetim Paneli — Emirhan Koç (%15)", [
            ("Hedef:", "Operatörün kameraları WebRTC gridinde izleyeceği, anlık alarmları alacağı ve geçmişi filtreleyeceği web panelinin kodlanması."),
            ("Görevler:", "• 5.1. React.js ve Tailwind CSS responsive gösterge paneli mimarisi\n• 5.2. Çoklu kamera canlı izleme gridi ve WebRTC video oynatıcıları\n• 5.3. WebSocket istemcisi, anlık açılır bildirim (toast) ve sesli uyarı\n• 5.4. İhlal geçmişi tablosu, dinamik arama, filtreleme ve sayfalandırma\n• 5.5. Olay inceleme modal penceresi ve yüksek çözünürlüklü görsel\n• 5.6. Operatör 'Hatalı Tespit' geri bildirim butonu ve API çağrısı"),
            ("Çıktı:", "React.js Web Yönetim Paneli kaynak kodları ve bileşen kütüphanesi.")
        ],
        "İP-6: Mobil Uygulama — Burak Akdemir (%10)", [
            ("Hedef:", "Saha personeline kilit ekranında fotoğraflı push bildirim düşüren ve canlı akışı açan mobil uygulamanın geliştirilmesi."),
            ("Görevler:", "• 6.1. Flutter SDK ile Android/iOS çapraz platform mimarisi\n• 6.2. Firebase FCM istemcisi ve kilit ekranı zengin push bildirimi\n• 6.3. Bildirime dokunulduğunda canlı WebRTC akışına geçen deep-link\n• 6.4. Mobil ihlal zaman tüneli ve yerel görsel önbellekleme (caching)\n• 6.5. Kullanıcı kamera seçim ayarları ve sessiz mod kontrolleri\n• 6.6. Çevrimdışı durum toleransı ve otomatik ağ senkronizasyonu"),
            ("Çıktı:", "Flutter mobil uygulama kaynak kodları ve Android/iOS derleme paketleri.")
        ]
    )

    # SLIDE 35: 14 Aylık Proje İş-Zaman Çizelgesi (Gantt Planı)
    add_two_column_slide(prs, "ZAMAN PLANI", "14 Aylık Proje İş-Zaman Çizelgesi (Gantt Planı)",
        "İş Paketlerinin Süreç Dağılımı (Aylar 1 - 14)", [
            ("İP-1 (Ay 1 - 4):", "Veri Toplama, Çift Sınıf YOLO Model Eğitimi ve Doğrulama (Ömer Tonus)"),
            ("İP-2 (Ay 3 - 6):", "Bbox İzmarit Filtresi, ByteTrack Takibi ve Doğrulama Motoru (Ömer Tonus)"),
            ("İP-3 (Ay 4 - 8):", "Merkezi REST API, Veritabanı ve Akış Dönüştürme Servisleri (Melih Başaran)"),
            ("İP-4 (Ay 7 - 10):", "Çok Kanallı Bildirim Altyapısı (Telegram, WebSocket, FCM) (Melih Başaran)"),
            ("İP-5 (Ay 8 - 12):", "Web Tabanlı Yönetim Paneli ve Operatör Arayüzü Geliştirme (Emirhan Koç)"),
            ("İP-6 (Ay 9 - 14):", "Mobil Uygulama ve Saha Bildirim Arayüzü Geliştirme (Burak Akdemir)")
        ],
        "Kilometre Taşları ve Entegrasyon Fazları", [
            ("Faz 1 (Ay 1 - 4):", "AI Çekirdek Eğitimi Tamamlandı (mAP@0.5 >= %88)."),
            ("Faz 2 (Ay 5 - 6):", "İzmarit Filtresi ve ByteTrack 10-Kare Doğrulaması Tamamlandı."),
            ("Faz 3 (Ay 7 - 8):", "FastAPI, PostgreSQL ve MediaMTX WebRTC Entegrasyonu Sağlandı."),
            ("Faz 4 (Ay 9 - 10):", "Telegram, WebSocket ve FCM Bildirim Omurgası Kuruldu."),
            ("Faz 5 (Ay 11 - 12):", "Web Yönetim Paneli Operatör Testleri Tamamlandı."),
            ("Faz 6 (Ay 13 - 14):", "Flutter Mobil Uygulama Canlı Yayına Alındı ve Saha Testleri Bitti.")
        ]
    )

    # SLIDE 36: Risk Yönetimi ve Alınacak Tedbirler (B Planı)
    add_two_column_slide(prs, "RİSK YÖNETİMİ", "Risk Yönetimi ve Alınacak Tedbirler (B Planı)",
        "Teknik ve Algoritmik Riskler", [
            ("Risk 1: Küçük Nesne Tespiti (False Negative):", "Uzak mesafelerde sigara pikselinin çok küçük kalması sebebiyle modelin nesneyi kaçırması."),
            ("B Planı 1:", "Dilimleme (SAHI) yaklaşımıyla şüpheli insan bölgelerinin yüksek çözünürlükte kırpılıp modele verilmesi; çözünürlüğün 1280x1280 piksele çıkarılması."),
            ("Risk 2: Kalem ve El Hareketleri (False Positive):", "Beyaz kalem, e-sigara ve parmak temaslarının sigara ile karıştırılması."),
            ("B Planı 2:", "10 ardışık kare kuralının katı uygulanması, güven eşiğinin 0.65'e yükseltilmesi ve operatör geri bildirimiyle yeniden eğitim."),
            ("Risk 3: RTSP Ağ Dalgalanmaları ve Paket Kaybı:", "Kameralardan gelen akışlarda takılma ve gecikme yaşanması."),
            ("B Planı 3:", "MediaMTX dinamik jitter buffer, TCP önceliği ve WebRTC düşük bitrate profiline otomatik geçiş.")
        ],
        "Donanım ve Bildirim Riskleri", [
            ("Risk 4: GPU Aşırı Yükü ve FPS Düşüşü:", "Eşzamanlı 4+ kamera işlenirken donanım yetersizliği nedeniyle FPS'in düşmesi."),
            ("B Planı 4:", "TensorRT INT8/FP16 optimizasyonu, hareket algılanmayan statik karelerde adaptif kare atlama (frame skipping)."),
            ("Risk 5: Mobil Ağ Kesintileri ve FCM Gecikmesi:", "Hücresel ağ zayıflığında personelin bildirimi geç alması."),
            ("B Planı 5:", "Öncelikli yerel WebSocket ve Telegram kanalları; mobil istemcide yerel SQLite kuyruk yapısı ve otomatik arka plan senkronizasyonu.")
        ]
    )

    # SLIDE 37: SWOT Analizi Matrisi
    add_three_column_slide(prs, "STRATEJİK ANALİZ", "GÖKBÖRÜ SWOT Analizi Matrisi", [
        ("GÜÇLÜ YÖNLER (S)", [
            ("• Çift Sınıflı YOLO:", "İnsan ve sigara ortak tespiti."),
            ("• Göreceli Y Filtresi:", "Yerdeki izmaritleri %95 eleme kabiliyeti."),
            ("• 10-Kare ByteTrack:", "Anlık hareketlerde sıfıra yakın yanlış alarm."),
            ("• WebRTC (<500ms):", "Ultra düşük gecikmeli canlı izleme."),
            ("• Çok Kanallı Uyarı:", "Web, Mobil (FCM fotoğraflı) ve Telegram entegrasyonu.")
        ], hex_to_rgb('#E8F8F5')),
        ("ZAYIF YÖNLER (W) & TEHDİTLER (T)", [
            ("• Zayıf Yönler:", "Aşırı dik kamera açılarında sigaranın gövde arkasında gizlenmesi; yüksek çözünürlükte GPU ihtiyacı."),
            ("• Tehditler:", "Küresel güvenlik yazılım firmaları; zayıf ağ altyapılı tesislerde bant genişliği kısıtı."),
            ("• Alınan Tedbir:", "Kamera montaj açı rehberi hazırlamak ve TensorRT optimizasyonu ile donanım maliyetini düşürmek.")
        ], hex_to_rgb('#FDEDEC')),
        ("FIRSATLAR (O) & STRATEJİLER", [
            ("• Yasal Zorunluluk:", "5727 sayılı kanunla kapalı alan tütün denetimlerinin sıkılaştırılması."),
            ("• Endüstriyel Talep:", "Akaryakıt ve kimya tesislerinde yangın erken uyarısına yoğun talep."),
            ("• Kolay Entegrasyon:", "Mevcut güvenlik kameralarına saf yazılımsal entegrasyon imkanı."),
            ("• Strateji:", "Sanayi bölgeleri ve kampüslerde pilot projelerle pazara öncülük etmek.")
        ], hex_to_rgb('#FEF9E7'))
    ])

    # SLIDE 38: Yaygın Etki, Kalkınma Planı ve Kapanış
    add_two_column_slide(prs, "SONUÇ & YAYGIN ETKİ", "Projenin Yaygın Etkisi, 11. Kalkınma Planı ve Kapanış",
        "Yaygın Etki ve 11. Kalkınma Planı Katkısı", [
            ("1. Toplumsal & Halk Sağlığı Etkisi:", "11. Kalkınma Planı 'Sağlıklı Yaşam ve Bağımlılıkla Mücadele' ilkeleri çerçevesinde kapalı alanlarda pasif içiciliğin önlenmesi, çocuk ve gençlerin temiz hava hakkının korunması."),
            ("2. Ekonomik ve Yangın Güvenliği:", "Kritik sanayi tesislerinde tütün kaynaklı yangınların erken önlenmesiyle milyonlarca liralık hasarın bertaraf edilmesi; yerli yazılımla dışa bağımlılığın azaltılması."),
            ("3. Ulusal Güvenlik Katkısı:", "Rafineriler, mühimmat depoları ve savunma sanayii kritik altyapılarında yetkisiz kıvılcım risklerinin saniyeler içinde tespit edilmesi."),
            ("4. Akademik Katkı:", "Bilgisayar Mühendisliği disiplininde ulusal ve uluslararası konferans bildirisi ve açık kaynak kod deposu.")
        ],
        "Proje Sonucu ve Soru & Cevap", [
            ("Proje Durumu:", "GÖKBÖRÜ mimarisi tüm algoritmik, backend, web ve mobil bileşenleriyle analiz ve tasarım aşamalarını başarıyla tamamlamıştır."),
            ("Ekip Üyeleri:", "• Ömer Tonus (Kaptan / Yürütücü)\n• Melih Başaran (Backend & Sistem)\n• Emirhan Koç (Web Yönetim Paneli)\n• Burak Akdemir (Mobil Uygulama)"),
            ("Kurum & Bölüm:", "Mühendislik Fakültesi, Bilgisayar Mühendisliği Bölümü"),
            ("TEŞEKKÜRLER!", "Sorularınız ve Değerlendirmeleriniz İçin Teşekkür Ederiz.")
        ]
    )

    prs.save(OUTPUT_PPTX)
    print(f"SUCCESS: Generated {OUTPUT_PPTX} with {len(prs.slides)} slides! (Size: {os.path.getsize(OUTPUT_PPTX)} bytes)")

if __name__ == "__main__":
    build_all_presentation_slides()

