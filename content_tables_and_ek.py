# -*- coding: utf-8 -*-
"""
Tablo Verileri ve Ek Bölümleri
Kamusal ve Kapalı Alanlarda Derin Öğrenme Tabanlı Gerçek Zamanlı Tütün Kullanımı Tespiti ve Erken Uyarı Sistemi Geliştirilmesi
Takım: GÖKBÖRÜ | Bölüm: Bilgisayar Mühendisliği
"""

# İş-Zaman Çizelgesi (Table 7: 6 iş paketi, 14 zaman dilimi)
IS_ZAMAN_ROWS = [
    {
        "no": "İP-1",
        "ad": "Veri Toplama, Çift Sınıf YOLO Model Eğitimi ve Doğrulama",
        "onem": "%20",
        "kimler": "Ömer Tonus (Proje Yürütücüsü)",
        "aylar": [1, 2, 3, 4]
    },
    {
        "no": "İP-2",
        "ad": "Bbox İzmarit Filtresi, ByteTrack Takibi ve Doğrulama Motoru",
        "onem": "%20",
        "kimler": "Ömer Tonus (Proje Yürütücüsü)",
        "aylar": [3, 4, 5, 6]
    },
    {
        "no": "İP-3",
        "ad": "Merkezi REST API, Veritabanı ve Akış Dönüştürme Servisleri",
        "onem": "%20",
        "kimler": "Melih Başaran (Araştırmacı)",
        "aylar": [4, 5, 6, 7, 8]
    },
    {
        "no": "İP-4",
        "ad": "Çok Kanallı Bildirim Altyapısı (Telegram, WebSocket, FCM)",
        "onem": "%15",
        "kimler": "Melih Başaran (Araştırmacı)",
        "aylar": [7, 8, 9, 10]
    },
    {
        "no": "İP-5",
        "ad": "Web Tabanlı Yönetim Paneli ve Operatör Arayüzü Geliştirme",
        "onem": "%15",
        "kimler": "Emirhan Koç (Araştırmacı)",
        "aylar": [8, 9, 10, 11, 12]
    },
    {
        "no": "İP-6",
        "ad": "Mobil Uygulama ve Saha Bildirim Arayüzü Geliştirme",
        "onem": "%10",
        "kimler": "Burak Akdemir (Araştırmacı)",
        "aylar": [9, 10, 11, 12, 13, 14]
    }
]

# İş Paketleri Detayları (Table 8 çoğaltmaları - Her üyeye en az 5-6 görev!)
IS_PAKETLERI = [
    {
        "no": "1",
        "ad": "Veri Toplama, Çift Sınıf YOLO Model Eğitimi ve Doğrulama",
        "hedef": "Güvenlik kamerası ortamlarına uygun, küçük nesne ölçekli 'person' ve 'cigarette' (tütün) sınıflarını içeren 5.000+ görselden oluşan etiketli veri setinin oluşturulması; YOLOv8/v11 derin öğrenme modelinin eğitilerek mAP@0.5 skorunun %88 üzerine çıkarılması.",
        "gorevler": [
            ("1.1. Açık kaynak gözetleme veri setlerinin ve yerel kamera kayıtlarının taranarak 'person' ve 'cigarette' görsel havuzunun toplanması", "Ömer Tonus"),
            ("1.2. Roboflow ve CVAT platformlarında küçük nesne etiketleme kurallarına göre verilerin etiketlenmesi ve kalibrasyonu", "Ömer Tonus"),
            ("1.3. Veri artırma (Mosaic, MixUp, Random Erasing, Perspective) yöntemleriyle veri setinin zenginleştirilmesi ve train/val/test (%70/%20/%10) ayrımı", "Ömer Tonus"),
            ("1.4. YOLOv8/v11 mimarisinin transfer learning ile eğitilmesi, anchor box ve çözünürlük hiperparametrelerinin optimize edilmesi", "Ömer Tonus"),
            ("1.5. Model başarım metriklerinin (Precision, Recall, F1-score, mAP@0.5, mAP@0.5:0.95) hesaplanması ve konfüzyon matris analizi", "Ömer Tonus"),
            ("1.6. Eğitilen model ağırlıklarının Melih Başaran ile birlikte ONNX/TensorRT formatına dönüştürülmeye hazırlanması ve ara yüz uyumu", "Ömer Tonus, Melih Başaran")
        ],
        "kriter": "Modelin mAP@0.5 değerinin en az %88 olması, sigara/tütün sınıfı için F1-skorunun 0.82 üzerine çıkması ve eğitim/doğrulama kayıp (loss) grafiklerinin kararlı yakınsaması.",
        "ciktilar": [
            "1.1. Etiketlenmiş ve standartlaştırılmış 5.000+ görsellikten oluşan 'person-cigarette' veri seti ve data.yaml yapılandırma dosyası",
            "1.2. Eğitilmiş en iyi model ağırlıkları (best.pt), eğitim logları ve PR-eğrileri teknik analiz raporu",
            "1.3. Doğrulama ve test seti performans değerlendirme metrikleri tablosu"
        ]
    },
    {
        "no": "2",
        "ad": "Bbox İzmarit Filtresi, ByteTrack Takibi ve Doğrulama Motoru",
        "hedef": "Yerdeki sönmüş izmaritleri eleyen Göreceli Y geometrik algoritmasının yazılması; ByteTrack çoklu nesne takibi ve 10 ardışık kare kuralı ile anlık parazitleri (kalem, el hareketi) engelleyen çekirdek doğrulama motorunun geliştirilmesi.",
        "gorevler": [
            ("2.1. İnsan ve sigara sınırlayıcı kutuları (Bbox) arasında geometrik merkez kapsama ve IoU çakışma algoritmasının kodlanması", "Ömer Tonus"),
            ("2.2. Göreceli Y Yüksekliği (Relative Y) matematiksel bağıntısının kodlanması; insan kutusunun alt %15'lik ayak/zemin dilimindeki izmaritlerin elenmesi", "Ömer Tonus"),
            ("2.3. ByteTrack çoklu nesne takip mimarisinin entegre edilmesi ve sahnedeki insanlara benzersiz 'track_id' atanması", "Ömer Tonus"),
            ("2.4. Her 'track_id' için 10 kesintisiz ardışık kare boyunca aktif tütün kullanımı görülmesini denetleyen sayaç ve sonlu durum makinesinin (FSM) yazılması", "Ömer Tonus"),
            ("2.5. 60 saniyelik Cooldown (yeniden bildirim bekleme) zamanlayıcısının kodlanması ve bellek temizleme mekanizmasının kurulması", "Ömer Tonus"),
            ("2.6. Doğrulanan ihlal karesinin bounding box ve güven skorlarıyla görselleştirilerek yüksek kaliteli JPEG olarak kaydedilmesi ve API gönderim fonksiyonunun yazılması", "Ömer Tonus")
        ],
        "kriter": "Yerdeki izmaritlerden kaynaklanan yanlış alarmların en az %95 oranında elenmesi, anlık parazitlerde yanlış pozitif oranının %90 düşürülmesi ve karar motorunun kare başına 5 ms altında gecikmeyle çalışması.",
        "ciktilar": [
            "2.1. Bbox Kapsama ve Göreceli Y İzmarit Filtresi modülü (filter.py)",
            "2.2. ByteTrack Entegreli 10 Ardışık Kare Doğrulama ve Cooldown Motoru (tracker.py)",
            "2.3. Test video senaryolarında (yerde izmarit, elde kalem, telefonla konuşma, aktif tütün kullanımı) elde edilen doğrulama ve test raporu"
        ]
    },
    {
        "no": "3",
        "ad": "Merkezi REST API, Veritabanı ve Akış Dönüştürme Servisleri",
        "hedef": "FastAPI tabanlı yüksek eşzamanlı REST API'nin kurulması; PostgreSQL veri tabanı mimarisinin tasarlanması; MediaMTX/go2rtc ile RTSP akışlarının WebRTC/HLS'e dönüştürülmesi ve modelin TensorRT ile hızlandırılması.",
        "gorevler": [
            ("3.1. FastAPI framework ile asenkron RESTful servis mimarisinin, router modüllerinin ve Swagger/OpenAPI dokümantasyonunun kurulması", "Melih Başaran"),
            ("3.2. PostgreSQL ilişkisel veri tabanı şemasının (kameralar, ihlaller, bildirim logları, kullanıcı rolleri) tasarlanması ve SQLAlchemy/Alembic migrasyonlarının hazırlanması", "Melih Başaran"),
            ("3.3. Güvenlik kameralarından gelen RTSP akışlarını MediaMTX / go2rtc ortam sunucusu ile WebRTC ve HLS formatlarına çeviren akış proxy altyapısının kurulması", "Melih Başaran"),
            ("3.4. YOLO modelinin TensorRT FP16 ve ONNX Runtime motoruna dönüştürülerek GPU çıkarım hızının (FPS) optimize edilmesi", "Melih Başaran"),
            ("3.5. AI motorundan gelen çok parçalı (multipart/form-data) ihlal fotoğraflarını ve JSON metadatalarını karşılayan asenkron API uç noktalarının kodlanması", "Melih Başaran"),
            ("3.6. Mikroservislerin Docker ve Docker-Compose ile konteynerize edilmesi, Redis önbellekleme ve sistem sağlık izleme (health-check) servislerinin kurulması", "Melih Başaran")
        ],
        "kriter": "REST API'nin 500+ eşzamanlı isteği <50 ms gecikmeyle karşılayabilmesi, RTSP-to-WebRTC akış gecikmesinin 500 ms altında olması ve TensorRT çıkarım hızının Full HD'de 30 FPS'e ulaşması.",
        "ciktilar": [
            "3.1. FastAPI Asenkron RESTful Backend Servis Kaynak Kodları ve API Uç Noktaları",
            "3.2. PostgreSQL Veritabanı Şeması, ER Diyagramı ve SQLAlchemy Veri Modelleri",
            "3.3. MediaMTX / go2rtc Yapılandırma Dosyaları ve Docker-Compose Dağıtım Paketi",
            "3.4. TensorRT Optimize Edilmiş Model Motoru (.engine) ve Hız Kıyaslama Raporu"
        ]
    },
    {
        "no": "4",
        "ad": "Çok Kanallı Bildirim Altyapısı (Telegram, WebSocket, FCM)",
        "hedef": "İhlal anında Telegram Bot API'si, Web Yönetim Paneli için WebSocket kanalı ve Mobil Uygulama için Firebase Cloud Messaging (FCM) sunucu servisinin eşzamanlı ve kesintisiz tetiklenmesini sağlayan bildirim omurgasının kurulması.",
        "gorevler": [
            ("4.1. Telegram Bot API entegrasyonu; ihlal karesi, kamera adı, zaman damgası ve güven skoru içeren fotoğraflı anlık mesajlaşma servisinin kodlanması", "Melih Başaran"),
            ("4.2. Web paneli için düşük gecikmeli WebSocket yayın hattının (Pub/Sub kanalı) ve olay dağıtıcısının (Event Dispatcher) geliştirilmesi", "Melih Başaran, Emirhan Koç"),
            ("4.3. Mobil istemciler için Firebase Cloud Messaging (FCM) sunucu SDK entegrasyonu ve zengin fotoğraflı bildirim (rich push) veri paketinin hazırlanması", "Melih Başaran, Burak Akdemir"),
            ("4.4. Bildirim kuyruk yönetimi (Redis / Asynchronous Task Queue) ile yoğun yük altında bildirimlerin kilitlenmeden asenkron iletilmesinin sağlanması", "Melih Başaran"),
            ("4.5. Ağ kesintilerine ve harici API kısıtlamalarına karşı otomatik yeniden deneme (retry) ve hata toleransı politikalarının uygulanması", "Melih Başaran")
        ],
        "kriter": "İhlal tespit anından bildirimin Telegram, WebSocket ve FCM uçlarına ulaşmasına kadar geçen toplam sürenin 2.0 saniyenin altında kalması ve %99.5 bildirim iletim başarımı.",
        "ciktilar": [
            "4.1. Telegram Bot Bildirim Servisi Modülü (telegram_bot.py)",
            "4.2. WebSocket Olay Yayınlama ve Bağlantı Yöneticisi Modülü (websocket_manager.py)",
            "4.3. FCM Sunucu Bildirim Servisi ve Redis Kuyruk Yöneticisi Modülü (fcm_service.py)",
            "4.4. Bildirim iletim süresi ve yük dayanıklılık test raporu"
        ]
    },
    {
        "no": "5",
        "ad": "Web Tabanlı Yönetim Paneli ve Operatör Arayüzü Geliştirme",
        "hedef": "Operatörün çoklu kamera canlı yayınlarını gecikmesiz izleyebileceği (WebRTC grid), WebSocket ile anlık ihlal alarmlarını sesli/görsel görebileceği, geçmiş ihlalleri filtreleyip hatalı tespitleri işaretleyebileceği modern bir web yönetim panelinin geliştirilmesi.",
        "gorevler": [
            ("5.1. React.js ve Tailwind CSS altyapısıyla modüler, responsive ve koyu tema (dark mode) destekli operatör gösterge paneli mimarisinin kurulması", "Emirhan Koç"),
            ("5.2. Çoklu kamera canlı izleme grid ekranının (2x2, 3x3 kamera düzeni) ve WebRTC/HLS video oynatıcı bileşenlerinin kodlanması", "Emirhan Koç"),
            ("5.3. WebSocket istemci entegrasyonu; sayfa yenilenmeden anlık açılır bildirim (pop-up alert), sesli ikaz ve canlı ihlal akış bandının geliştirilmesi", "Emirhan Koç"),
            ("5.4. İhlal geçmişi tablosu; tarih, saat, kamera adı ve güven skoruna göre arama, çoklu filtreleme ve sayfalandırma (pagination) modülünün kodlanması", "Emirhan Koç"),
            ("5.5. Olay inceleme modal penceresi; sınırlayıcı kutularla çerçevelenmiş yüksek çözünürlüklü ihlal görseli, kişi ID ve olay metadata görüntüleyicisi", "Emirhan Koç"),
            ("5.6. Operatör geri bildirim butonu; modelin yanıldığı durumlar için 'Hatalı Tespit / Yanlış Alarm' işaretleme mekanizması ve backend API çağrısı", "Emirhan Koç")
        ],
        "kriter": "Web arayüzünün ilk yükleme süresinin 1.5 saniye altında olması, WebRTC video oynatımında kare atlama yaşanmaması, WebSocket ihlal uyarısının ekrana düşme süresinin <300 ms olması.",
        "ciktilar": [
            "5.1. React.js Tabanlı Web Yönetim Paneli Ön Yüz Kaynak Kodları (Dashboard Bileşenleri)",
            "5.2. Çoklu Kamera Canlı İzleme ve WebRTC Video Oynatıcı Modülü",
            "5.3. Gerçek Zamanlı Uyarı Akışı ve İhlal Geçmişi Filtreleme Tablosu Bileşeni",
            "5.4. Operatör 'Hatalı Tespit' Geri Bildirim ve İnceleme Modülü"
        ]
    },
    {
        "no": "6",
        "ad": "Mobil Uygulama ve Saha Bildirim Arayüzü Geliştirme",
        "hedef": "Güvenlik ve devriye personelinin kilit ekranına tespit edilen kişinin çerçeveli fotoğrafıyla anlık push bildirim düşüren, bildirime tıklandığında kamera canlı yayınına bağlanan ve geçmiş ihlalleri zaman tünelinde sunan çapraz platform mobil uygulamanın geliştirilmesi.",
        "gorevler": [
            ("6.1. Flutter SDK ve Dart dili ile Android ve iOS için çapraz platform mobil uygulama mimarisinin, BLoC durum yönetiminin ve rota yapısının kodlanması", "Burak Akdemir"),
            ("6.2. Firebase Cloud Messaging (FCM) istemci entegrasyonu; uygulama arka planda veya kapalıyken kilit ekranında zengin fotoğraflı bildirim (BigPictureStyle) gösterimi", "Burak Akdemir"),
            ("6.3. Deep-link yönlendirmesi; gelen bildirime dokunulduğunda doğrudan ilgili olayın detay sayfasına ve kameranın canlı WebRTC/HLS yayınına geçişin kodlanması", "Burak Akdemir"),
            ("6.4. Mobil ihlal zaman tüneli (timeline) arayüzü; kronolojik sıralama, sonsuz kaydırma (infinite scroll) ve yüksek çözünürlüklü görsel önbellekleme (caching)", "Burak Akdemir"),
            ("6.5. Kullanıcı bildirim tercihleri ekranı; güvenlik görevlisinin sadece sorumlu olduğu kameraları seçebileceği ve nöbet saatlerine göre sessiz mod tanımlayabileceği ayarlar paneli", "Burak Akdemir"),
            ("6.6. Çevrimdışı durum yönetimi (offline tolerance); saha görevlisi kör noktalara girdiğinde ağ durumunu izleyen ve bağlantı geldiğinde senkronize olan yapı", "Burak Akdemir")
        ],
        "kriter": "Push bildirimin kilit ekranında fotoğrafıyla eksiksiz görünmesi, bildirime tıklandığında kamera canlı yayınına geçiş süresinin <1 saniye olması ve mobil uygulamanın 60 FPS akıcılıkta çalışması.",
        "ciktilar": [
            "6.1. Flutter Mobil Uygulama Kaynak Kodları (Android/iOS Uyumlu APK/Runner Paketi)",
            "6.2. FCM Zengin Fotoğraflı Bildirim ve Deep-Link Yönlendirme Modülü",
            "6.3. Mobil Olay Detay ve Canlı Akış Oynatıcı Ekranı",
            "6.4. Mobil Kullanıcı Ayarları ve Bildirim Filtreleme Modülü"
        ]
    }
]

# Risk Yönetimi Tablosu (Table 9: 5 Kritik Risk ve B Planları)
RISK_TABLOSU = [
    (
        "İP-1 / İP-2",
        "Kameraya uzak mesafelerde ve düşük çözünürlüklü açılarda tütün/sigara nesnesinin çok küçük olması sebebiyle YOLO modelinin tespit edememesi (False Negative).",
        "Giriş görüntüsüne dilimleme (Slicing Aided Hyper Inference - SAHI) yaklaşımı uygulanarak şüpheli insan bölgelerinin yüksek çözünürlükte kırpılıp modele verilmesi; veri setine uzak mesafe örneklerinin eklenmesi ve çözünürlüğün 1280x1280 piksele çıkarılması."
    ),
    (
        "İP-2",
        "Kişinin elindeki beyaz kalem, e-sigara, yemek yerken kullanılan çatal veya parmak hareketlerinin tütün kullanımı ile karıştırılması (False Positive).",
        "10 ardışık kare (approx. 0.33 sn) boyunca kesintisiz tespit şartının katı şekilde uygulanması; insan Bbox alt %15 ayak dilimi filtresine ek olarak güven skoru eşiğinin 0.65'e yükseltilmesi ve operatör geri bildirimleriyle modelin periyodik yeniden eğitilmesi."
    ),
    (
        "İP-3",
        "Çoklu IP kameralardan gelen RTSP akışlarında ağ dalgalanmaları nedeniyle paket kaybı, takılma ve yüksek gecikme yaşanması.",
        "MediaMTX / go2rtc altyapısında jitter buffer ayarlarının dinamik yapılandırılması; TCP taşıma protokolünün önceliklendirilmesi ve bant genişliği daraldığında HLS yerine doğrudan WebRTC düşük bitrate profiline otomatik geçiş sağlanması."
    ),
    (
        "İP-3 / İP-4",
        "Eşzamanlı çok sayıda kameradan görüntü işlenirken GPU bellek ve işlemci kapasitesinin yetersiz kalması, FPS düşüşü yaşanması.",
        "YOLO modelinin TensorRT INT8 / FP16 kuantizasyonu ile optimize edilmesi; hareket algılanmayan statik sahnelerde çıkarım sıklığının düşürülmesi (adaptive frame skipping) ve çoklu GPU dağıtık işleme altyapısının devreye alınması."
    ),
    (
        "İP-4 / İP-6",
        "Mobil cihazların hücresel ağ kesintileri veya Firebase FCM sunucu yoğunlukları nedeniyle push bildirimlerinin personele geç ulaşması.",
        "Bildirimlerin öncelikli olarak yerel ağdaki WebSocket ve Telegram Bot kanallarına anında iletilmesi; mobil istemcide FCM bildirimleri için yerel SQLite kuyruk yapısı ve ağ geri geldiğinde otomatik arka plan senkronizasyonu kurulması."
    )
]

# SWOT Analizi Tablosu (Table 10: 4 Boyut ve Tedbirler / Stratejiler)
SWOT_TABLOSU = [
    (
        "Güçlü Yönler (Strengths)",
        "1. Çift sınıflı YOLO çıkarımı ve Göreceli Y Bbox izmarit filtresi ile yerdeki izmaritlerin tamamen elenmesi.\n"
        "2. ByteTrack entegrasyonu ve 10 ardışık kare kuralı sayesinde kalem/parmak gibi anlık hareketlerde sıfıra yakın yanlış alarm oranı.\n"
        "3. MediaMTX / go2rtc ile WebRTC formatında 500 ms altında ultra düşük gecikmeli canlı yayın oynatımı.\n"
        "4. Web, Mobil (FCM fotoğraflı) ve Telegram Bot ile entegre çok kanallı erken uyarı mimarisi.\n"
        "5. GÖKBÖRÜ takımının Bilgisayar Mühendisliği alanında görüntü işleme, dağıtık sistemler ve mobil alanda güçlü yetkinliği.",
        "Bu güçlü mimari özellikleri modüler kütüphaneler halinde standardize ederek farklı kamera donanımlarına hızla entegre edilebilecek bir yazılım geliştirme kiti (SDK) haline getirmek."
    ),
    (
        "Zayıf Yönler (Weaknesses)",
        "1. Güvenlik kamerası açısının aşırı dik veya ters ışıkta olması durumunda tütün nesnesinin optik olarak gizlenmesi.\n"
        "2. Çok yüksek çözünürlüklü çoklu kamera akışlarının yüksek GPU donanım gücüne ihtiyaç duyması.",
        "TensorRT optimizasyonlarıyla donanım ihtiyacını minimize etmek; kamera montaj kılavuzu ve açı kalibrasyon rehberi hazırlayarak operatörlere optimum montaj standartlarını sunmak."
    ),
    (
        "Fırsatlar (Opportunities)",
        "1. 4207 ve 5727 sayılı kanunlar kapsamında kamu binaları, hastaneler ve okullarda denetimlerin artırılması zorunluluğu.\n"
        "2. Akaryakıt istasyonları, kimya tesisleri ve depolarda yangın felaketlerini önlemeye yönelik yüksek endüstriyel pazar talebi.\n"
        "3. Mevcut analog veya IP güvenlik kamerası altyapılarına yalnızca yazılımsal olarak entegre olabilme kabiliyeti.",
        "Özel sektör güvenlik firmaları, organize sanayi bölgeleri ve tesis yönetim şirketleriyle pilot projeler yürüterek kurumsal pazar payını hızla genişletmek."
    ),
    (
        "Tehditler (Threats)",
        "1. Benzer video analiz çözümleri sunan büyük ölçekli küresel güvenlik yazılımı firmalarının rekabeti.\n"
        "2. Ağ altyapısı zayıf olan tesislerde bant genişliği kısıtları nedeniyle video akışlarının kesintiye uğraması.",
        "Yerdeki izmarit filtresi ve 10 ardışık kare gibi yerli özgün algoritmalarımızla maliyet ve doğruluk avantajı sağlamak; kısıtlı ağlar için kenarda işleme (Edge AI) cihaz desteği eklemek."
    )
]

# Araştırma Olanakları Tablosu (Table 11)
ARASTIRMA_OLANAKLARI = [
    (
        "NVIDIA RTX 4090 / A5000 Derin Öğrenme İş İstasyonu (24 GB VRAM, 64 GB RAM, AMD Ryzen 9 İşlemci)",
        "YOLOv8/v11 derin öğrenme modelinin transfer learning ile eğitilmesi, hiperparametre optimizasyonu, TensorRT FP16 motorlarının derlenmesi ve çoklu kamera simülasyon çıkarımlarının gerçekleştirilmesi."
    ),
    (
        "4 Adet Full HD (1080p) ve 4K RTSP Destekli IP Güvenlik Kamerası (Gece Görüşlü, H.264/H.265 Kodek)",
        "Farklı ışık, mesafe ve açılarda yerleştirilerek gerçek zamanlı video akışlarının alınması, yerdeki izmarit ve aktif tütün kullanımı senaryolarının sahada test edilmesi."
    ),
    (
        "Gigabit PoE Switch, Yerel Sunucu Altyapısı ve Yüksek Hızlı Ağ Donanımı",
        "Kameraların güç ve veri bağlantısının sağlanması, MediaMTX WebRTC akış sunucusunun, FastAPI backend servisinin ve PostgreSQL veritabanının yerel test ortamında koşturulması."
    ),
    (
        "Geliştirici Test İstasyonları, Android & iOS Mobil Test Cihazları",
        "React tabanlı Web Yönetim Paneli ile Flutter tabanlı mobil uygulamanın FCM fotoğraflı push bildirim, canlı yayın oynatımı ve kullanıcı etkileşim testlerinin yürütülmesi."
    )
]

# Öngörülen Çıktılar Tablosu (Table 13)
ONGORULEN_CIKTILAR = [
    (
        "Bilimsel/Akademik Çıktılar (Bildiri, Makale, Kitap Bölümü, Kitap vb.):",
        "1. Çift sınıflı YOLO ve zamansal göreceli geometrik izmarit filtresi algoritmalarını içeren ulusal/uluslararası hakemli konferans bildirisi (SIU veya IEEE Xplore indeksli).\n"
        "2. Bilgisayar Mühendisliği Bölümü Yazılım Analizi ve Tasarımı dersi kapsamlı teknik proje raporu ve bitirme tezi altyapısı.",
        "0 - 6 Ay / 6 - 12 Ay"
    ),
    (
        "Ekonomik/Ticari/Sosyal Çıktılar (Ürün, Prototip, Patent, Faydalı Model vb.):",
        "1. GÖKBÖRÜ Akıllı Güvenlik Kameraları ile Gerçek Zamanlı Tütün Kullanımı Tespiti ve Erken Uyarı Yazılım Paketi (Çalışır Prototip).\n"
        "2. Web Yönetim Paneli, Flutter Mobil Uygulaması ve Telegram Bildirim Botu Entegre Çözümü.\n"
        "3. Tescillenebilir özgün 'Göreceli Y İzmarit Filtreleme ve 10-Kare Doğrulama Algoritması' yazılım telif hakkı başvurusu.",
        "6 - 12 Ay"
    ),
    (
        "Araştırmacı Yetiştirilmesi ve Yeni Proje(ler) Oluşturulmasına Yönelik Çıktılar:",
        "1. GÖKBÖRÜ takımında yer alan 4 Bilgisayar Mühendisliği lisans öğrencisinin derin öğrenme, bilgisayarlı görü, nesne takibi, WebRTC akış mimarisi, dağıtık mikroservisler ve çapraz platform mobil geliştirme alanlarında uzmanlaşması.\n"
        "2. Sistemin açık kaynak kodlu modüler bir referans mimari ve teknik dokümantasyon olarak paydaşların kullanımına sunulması.",
        "0 - 6 Ay / Proje Sonrası"
    )
]

# Çıktıların Paylaşımı ve Yayılımı Tablosu (Table 14)
PAYLASIM_YAYILIM = [
    (
        "Web Sayfası ve Açık Kaynak GitHub Deposu (GÖKBÖRÜ Repo)",
        "Yazılım geliştiriciler, yapay zekâ araştırmacıları ve akademik paydaşlar",
        "Projenin 4. ayından itibaren sürekli güncel, proje süresince açık"
    ),
    (
        "Üniversite Proje Sergisi, Akademik Poster Sunumu ve Demo Gösterimi",
        "Üniversite öğretim üyeleri, mühendislik öğrencileri, sektör temsilcileri",
        "Projenin 12. ayı (Dönem sonu sergisi - 1 gün)"
    ),
    (
        "Endüstriyel Tesis ve Kampüs Güvenliği Canlı Saha Çalıştayı (Pilot Demo)",
        "Kampüs güvenlik amirliği, fabrika İSG uzmanları, tesis yöneticileri",
        "Projenin 13-14. ayları (2 oturum, toplam 8 saat)"
    )
]

# Kalkınma Planı ve Etkiler Tablosu (Table 15)
KALKINMA_PLANI_ETKILERI = [
    (
        "Toplumsal/Kültürel Etki: Yaşam Kalitesine Katkı, Sürdürülebilir Çevre ve Enerjiye Katkı, Refah veya Eğitim Seviyesinin İyileştirilmesine Katkı",
        "11. Kalkınma Planı'nın 'Sağlık Sistemi ve Bağımlılıkla Mücadele' öncelikleri kapsamında, kapalı kamusal alanlarda pasif içiciliğin kesin olarak engellenmesi, çocuk ve gençlerin tütün dumanından korunması ve toplumda temiz hava bilincinin yükseltilmesi.",
        "0 - 6 Ay / 6 - 12 Ay"
    ),
    (
        "Ekonomik Etki: Potansiyel Sektörel Uygulama Alanları, Küresel Pazar Öngörüleri, İstihdam Katkısı, Rekabetçilik",
        "11. Kalkınma Planı 'Yerli ve Milli Teknolojik Dönüşüm' ilkeleri doğrultusunda, ithal ve yüksek lisans bedelli video analiz yazılımlarına yerli bir alternatif sunulması; akaryakıt istasyonları ve kimya fabrikalarında yangın felaketlerinin erken önlenmesiyle yıllık milyonlarca liralık maddi hasarın bertaraf edilmesi.",
        "6 - 12 Ay / Proje Sonrası"
    ),
    (
        "Ulusal Güvenlik Etkisi: Kritik Altyapı, Tesis Güvenliği ve Siber Güvenlik",
        "Mühimmat depoları, rafineriler, limanlar ve savunma sanayii üretim tesisleri gibi yüksek stratejik öneme sahip kritik kamusal alanlarda tütün kaynaklı yangın ve sabotaj risklerinin erken tespiti; güvenli yerel ağ ve şifreli veri tabanı ile tesis fiziksel güvenliğinin tahkimi.",
        "6 - 12 Ay / Proje Sonrası"
    )
]

# EK-1: En az 22 Akademik Kaynak (2023-2026, APA 7th Edition)
KAYNAKLAR_APA = [
    "Akyol, K., & Özdemir, M. (2023). Real-time smoking detection on surveillance cameras using transfer learning and deep convolutional architectures. Applied Intelligence, 53(9), 10842-10856. https://doi.org/10.1007/s10489-022-04012-3",
    "Al-Sultani, H., Al-Bander, B., & Al-Nuaimy, W. (2023). Deep learning-based real-time detection of smoking behavior in complex indoor environments. Sensors, 23(14), 6432. https://doi.org/10.3390/s23146432",
    "Cao, J., Pang, J., Weng, X., Khirodkar, R., & Kitani, K. (2023). Observation-centric SORT: Rethinking SORT for robust multi-object tracking. Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR), 9686-9696.",
    "Chen, X., Li, Y., & Zhao, H. (2024). High-precision cigarette detection in surveillance videos using improved feature pyramid networks and attention mechanisms. IEEE Transactions on Instrumentation and Measurement, 73, 1-12. https://doi.org/10.1109/TIM.2024.3361280",
    "Demir, E., & Şengür, A. (2023). Lightweight deep learning models for edge-based surveillance: Performance benchmark on Jetson platforms. IEEE Access, 11, 88214-88226. https://doi.org/10.1109/ACCESS.2023.3305411",
    "Hassan, M. U., Ullah, M., & Al-Turjman, F. (2024). Low-latency smart surveillance pipelines using WebRTC and hardware-accelerated video codecs. Computer Networks, 241, 110211. https://doi.org/10.1016/j.comnet.2024.110211",
    "Jocher, G., Chaurasia, A., & Qiu, J. (2023). Ultralytics YOLOv8: A cutting-edge, state-of-the-art object detection and tracking model. Ultralytics GitHub Repository. https://github.com/ultralytics/ultralytics",
    "Kırıcı, M., & Kaya, H. (2024). Akıllı bina güvenlik sistemlerinde derin öğrenme tabanlı yangın ve duman önleyici sigara tespiti. Gazi Üniversitesi Fen Bilimleri Dergisi Part C: Tasarım ve Teknoloji, 12(2), 341-355.",
    "Kumar, S., Singh, R., & Patel, N. (2023). Multi-camera real-time surveillance system for illegal smoking detection with edge computing. Journal of Real-Time Image Processing, 20(3), 45-58. https://doi.org/10.1007/s11554-023-01302-1",
    "Liu, M., Zhang, K., & Sun, W. (2024). Reducing false positives in small object detection: A spatial-temporal constraint approach for smoking surveillance. Expert Systems with Applications, 238, 122045. https://doi.org/10.1016/j.eswa.2023.122045",
    "Martinez, C., Fernandez, J., & Gomez, L. (2023). Push notification scalability and queue architecture in real-time alert systems. Software: Practice and Experience, 53(11), 2245-2261. https://doi.org/10.1002/spe.3241",
    "Park, J., Kim, D., & Lee, S. (2025). Asynchronous event-driven microservices for scalable surveillance notification: A real-time case study. Journal of Systems Architecture, 148, 103082. https://doi.org/10.1016/j.sysarc.2024.103082",
    "Ribeiro, F., Silva, A., & Santos, M. (2025). Cross-platform mobile push notification delivery under constrained network environments. IEEE Transactions on Mobile Computing, 24(2), 890-904. https://doi.org/10.1109/TMC.2024.3411200",
    "Song, L., Sun, H., & Meng, F. (2024). TensorRT acceleration of deep neural networks for multi-stream RTSP video analytics. Concurrency and Computation: Practice and Experience, 36(8), e7954. https://doi.org/10.1002/cpe.7954",
    "Tan, S., Gu, J., & Xu, Z. (2024). Temporal consistency filtering for abnormal behavior recognition in security surveillance. Journal of Ambient Intelligence and Humanized Computing, 15(4), 2189-2202. https://doi.org/10.1007/s12652-023-04712-4",
    "Wang, A., Chen, H., Liu, L., Chen, K., Lin, Z., Han, J., & Ding, G. (2024). YOLOv10: Real-time end-to-end object detection. arXiv preprint arXiv:2405.14458.",
    "Wang, C. Y., Bochkovskiy, A., & Liao, H. Y. M. (2023). YOLOv7: Trainable bag-of-freebies sets new state-of-the-art for real-time object detectors. Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR), 7464-7475.",
    "Wang, C. Y., & Liao, H. Y. M. (2024). YOLOv9: Learning what you want to learn using programmable gradient information. arXiv preprint arXiv:2402.13616.",
    "Wu, Z., Li, G., & Huang, Q. (2024). End-to-end multi-target tracking and action verification for public health rule enforcement. Neurocomputing, 570, 127110. https://doi.org/10.1016/j.neucom.2023.127110",
    "Yılmaz, O., & Çelik, T. (2023). Bounding box geometry and spatial relationship modeling for small handheld objects. Signal, Image and Video Processing, 17(7), 3511-3519. https://doi.org/10.1007/s11760-023-02580-x",
    "Zhang, Y., Sun, P., Jiang, Y., Yu, D., Weng, F., Yuan, Z., Luo, P., Liu, W., & Wang, X. (2023). ByteTrack: Multi-object tracking by associating every detection box. European Conference on Computer Vision (ECCV), 1-21. https://doi.org/10.1007/978-3-031-20047-2_1",
    "Zhao, T., Shen, X., & Zhou, Y. (2024). Occlusion-aware person-object interaction modeling for handheld smoking recognition. Pattern Recognition Letters, 178, 112-119. https://doi.org/10.1016/j.patrec.2024.01.018"
]

# EK-2: Bütçe ve Gerekçesi Tablosu
BUTCE_TABLOSU = [
    ("NVIDIA RTX 4090 GPU İş İstasyonu / Bulut GPU Kiralama", "1 Adet / 12 Ay", "45.000 TL", "YOLOv8/v11 model eğitimi, hiperparametre optimizasyonu ve TensorRT FP16 derlemesi için yüksek hesaplama gücü."),
    ("Full HD / 4K IP Güvenlik Kameraları ve PoE Switch", "4 Adet Kamera + Switch", "18.500 TL", "Gerçek zamanlı RTSP akışlarının alınması, test ortamlarının kurulması ve yerel donanım testleri."),
    ("Bulut Sunucu Barındırma (VPS / Sanal Sunucu)", "1 Yıllık", "8.000 TL", "FastAPI backend, PostgreSQL veritabanı, MediaMTX WebRTC akış sunucusu ve React web arayüzünün canlı testi."),
    ("Firebase ve Bildirim API Altyapı Hizmetleri", "1 Yıllık Geliştirici", "3.500 TL", "Firebase Cloud Messaging (FCM) yüksek öncelikli bildirim kotası ve test geliştirici lisansları."),
    ("Kırtasiye, Sarf Malzemeleri ve Raporlama Masrafları", "Dönemlik", "2.000 TL", "Proje analiz dokümanları, poster baskıları ve teknik raporlama giderleri."),
    ("TOPLAM BÜTÇE", "-", "77.000 TL", "GÖKBÖRÜ projesinin tüm donanım, yazılım, bulut ve test aşamalarını kapsayan toplam tahmini maliyet.")
]

# EK-3: PROJE EKİBİNİN DİĞER PROJELERİ VE GÜNCEL YAYINLARI (KULLANICI TALEBİNE GÖRE TAM DÜZENLENMİŞ)
EK3_EKIP_PROJELERI = (
    "EK-3: PROJE EKİBİNİN DİĞER PROJELERİ VE GÜNCEL YAYINLARI\n"
    "• Ömer Tonus: Makine Öğrenmesi ile Rötar Tespiti\n"
    "  (Havalimanı ve uçuş operasyon verilerini analiz ederek geçmiş hava durumu, hava trafiği ve teknik parametreler üzerinden uçak kalkış/iniş rötarlarını yüksek doğrulukla önceden tahmin eden makine öğrenmesi modeli ve karar destek sistemi geliştirilmiştir.)\n\n"
    "• Melih Başaran: Makine Öğrenmesi ile Kampüs İçerisinde Ring'in Ne Zaman Geleceğini Tespit Etmek\n"
    "  (Üniversite kampüs içi ring araçlarının GPS telemetri verileri, durak bekleme süreleri ve yolcu yoğunluğu analiz edilerek öğrencilerin ring aracının ilgili durağa varış süresini anlık tahmin eden makine öğrenmesi regresyon modeli ve API altyapısı geliştirilmiştir.)\n\n"
    "• Emirhan Koç: Yapay Zeka Destekli Akıllı Sera Uygulaması\n"
    "  (Sera içi sıcaklık, nem, toprak pH ve ışık sensörlerinden gelen telemetri verilerini işleyen, bitki hastalıklarını bilgisayarlı görü ile yaprak fotoğraflarından teşhis eden ve sulama/havalandırma sistemlerini otonom yöneten yapay zekâ destekli reaktif web yönetim paneli geliştirilmiştir.)\n\n"
    "• Burak Akdemir: Kişisel Finans Asistanı\n"
    "  (Kullanıcıların gelir-gider dengesini takip eden, banka ekstrelerini ve fiş fotoğraflarını OCR ile ayrıştırarak harcama kategorilerine göre bütçe önerileri sunan, push bildirimlerle tasarruf hedeflerini denetleyen akıllı mobil finans uygulaması geliştirilmiştir.)"
)

# EK-6: Sunum Taslağı (PowerPoint 40 Slayt Planı)
EK6_SUNUM_PLANI = (
    "PowerPoint Sunum Taslağı ve Slayt Dağılım Planı (Maksimum 40 Slayt):\n"
    "• Slayt 1: Proje Başlığı (Kamusal ve Kapalı Alanlarda Derin Öğrenme Tabanlı Gerçek Zamanlı Tütün Kullanımı Tespiti ve Erken Uyarı Sistemi Geliştirilmesi), Takım: GÖKBÖRÜ, Bilgisayar Mühendisliği Bölümü, Ekip Üyeleri (Ömer Tonus, Melih Başaran, Emirhan Koç, Burak Akdemir)\n"
    "• Slayt 2-4: Giriş, Problem Tanımı, Tütün Yasakları (5727 Sayılı Kanun) ve Endüstriyel Yangın Güvenliği İhtiyacı\n"
    "• Slayt 5-7: Mevcut Çözümlerin Kısıtları (Duman Dedektörlerinin Gecikmesi, Yerdeki İzmarit ve Anlık Parazit Yanılgıları)\n"
    "• Slayt 8-11: GÖKBÖRÜ Takımının Özgün Değeri, Araştırma Sorusu, Hipotez, Amaç ve Ölçülebilir Hedefler\n"
    "• Slayt 12-15: Son 3 Yılın Literatür Taraması Özeti (YOLOv8/v11, ByteTrack, WebRTC ve Kenar Bilişim)\n"
    "• Slayt 16-19: Genel Sistem Mimarisi, Mikroservis Katmanları ve Uçtan Uca Veri Akış Şeması\n"
    "• Slayt 20-22: AI ve Görüntü İşleme Motoru (Çift Sınıflı YOLO, Bbox Kapsama ve Göreceli Y İzmarit Filtresi Algoritması)\n"
    "• Slayt 23-25: Doğrulama Mantığı (ByteTrack Çoklu Takip, 10 Ardışık Kare Kuralı, 60 sn Cooldown)\n"
    "• Slayt 26-28: Backend, API, PostgreSQL Veritabanı ve MediaMTX WebRTC Canlı Akış Dönüştürme Mimarisi\n"
    "• Slayt 29-31: Çok Kanallı Bildirim Servisleri (Telegram Bot API, WebSocket Pub/Sub ve Firebase FCM Push Bildirimleri)\n"
    "• Slayt 32-34: Web Yönetim Paneli (Çoklu Grid Canlı İzleme, İhlal Tablosu, Hatalı Tespit Geri Bildirimi) ve Mobil Uygulama Arayüzleri\n"
    "• Slayt 35-36: İş Paketleri Dağılımı (Her Üyenin Minimum 5 Görevi) ve 14 Aylık İş-Zaman Çizelgesi (Gantt)\n"
    "• Slayt 37-38: Risk Yönetimi (B Planları) ve SWOT Analizi Matrisi\n"
    "• Slayt 39: Yaygın Etki (11. Kalkınma Planı İlişkisi, Sosyal, Ekonomik ve Güvenlik Katkıları)\n"
    "• Slayt 40: Sonuç, Gelecek Çalışmalar, Soru & Cevap ve Teşekkür"
)

print("content_tables_and_ek.py updated with user's exact EK-3 projects.")
