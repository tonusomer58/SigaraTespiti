# -*- coding: utf-8 -*-
"""
Akademik ve Teknik İçerik Veritabanı
Kamusal ve Kapalı Alanlarda Derin Öğrenme Tabanlı Gerçek Zamanlı Tütün Kullanımı Tespiti ve Erken Uyarı Sistemi Geliştirilmesi
Takım: GÖKBÖRÜ
Bölüm: Bilgisayar Mühendisliği Bölümü
"""

PROJE_BASLIGI = "Kamusal ve Kapalı Alanlarda Derin Öğrenme Tabanlı Gerçek Zamanlı Tütün Kullanımı Tespiti ve Erken Uyarı Sistemi Geliştirilmesi"
PROJE_BASLIGI_EN = "Development of Deep Learning-Based Real-Time Tobacco Use Detection and Early Warning System in Public and Enclosed Areas"

TAKIM_ADI = "GÖKBÖRÜ"
KURUM = "Mühendislik Fakültesi, Bilgisayar Mühendisliği Bölümü"
UYELER = "GÖKBÖRÜ Takımı (Ömer Tonus, Melih Başaran, Emirhan Koç, Burak Akdemir)"

# 4 Ekip Üyesinin Bilgileri
MEMBERS = {
    "omer_tonus": {
        "file_name": "Yazilim_Analizi_Proje_Odevi_Omer_Tonus.docx",
        "yurutucu_text": "Ömer Tonus (GÖKBÖRÜ Takım Kaptanı / Proje Yürütücüsü / Görüntü İşleme ve Makine Öğrenmesi Uzmanı)",
        "kisisel_bilgi_ve_gorev": (
            "Adı Soyadı: Ömer Tonus\n"
            "Takım Adı: GÖKBÖRÜ (Takım Kaptanı)\n"
            "Bölüm/Program: Bilgisayar Mühendisliği Bölümü\n"
            "Projedeki Rolü: Proje Yürütücüsü & Görüntü İşleme ve Makine Öğrenmesi Uzmanı\n\n"
            "Projedeki Görev ve Sorumlulukları:\n"
            "1. Veri Seti Derleme ve Etiketleme: 'person' (insan) ve 'cigarette' (sigara/tütün) sınıflarını içeren yüksek çözünürlüklü güvenlik kamerası veri setinin Roboflow ve CVAT araçlarıyla toplanması, ayıklanması ve etiketlenmesi.\n"
            "2. Çift Sınıflı YOLO Model Eğitimi: Küçük nesne tespitine (small object detection) optimize edilmiş YOLOv8/v11 derin öğrenme modelinin transfer learning ile eğitilmesi, veri artırma (mosaic, mixup, perspective) ve hiperparametre optimizasyonu.\n"
            "3. Bounding Box ve Göreceli Y Yüksekliği İzmarit Filtresi: Tespit edilen sigaranın insan sınırlayıcı kutusu (bounding box) içinde olup olmadığını ve kutunun en alt %15'lik ayak/zemin diliminin üzerinde kalıp kalmadığını denetleyen matematiksel algoritmanın geliştirilmesi (yerdeki izmaritlerin elenmesi).\n"
            "4. ByteTrack Kişi Takibi ve 10 Ardışık Kare Doğrulaması: Kişilere kararlı 'track_id' atanması; kalem, yiyecek veya el hareketlerinden kaynaklanan anlık parazitleri elemek amacıyla aynı kişide kesintisiz 10 kare boyunca aktif tütün kullanımı görülmesini doğrulayan durum makinesinin kodlanması.\n"
            "5. Cooldown (Bekleme Süresi) ve Bellek Yönetimi: Bildirim üretilen bireyler için 60 saniyelik bekleme süresi işletilerek mükerrer alarmların engellenmesi.\n"
            "6. Çıktı Üretimi ve Entegrasyon: Doğrulanan ihlal karesinin bounding box ve güven skorlarıyla görselleştirilerek JPEG olarak kaydedilmesi, JSON metadata ile paketlenip Backend REST API'ye iletilmesi."
        ),
        "ek4_bireysel_projeler": (
            "Ömer Tonus — Bireysel Olarak Tamamlanan / Yürütülen Projeler (Bilgisayar Mühendisliği):\n"
            "1. Otonom İHA Güvenli İniş Alanı Tespiti (Derin Öğrenme & OpenCV): Uçuş esnasında yer yüzeyindeki engelleri (insan, araç, su birikintisi) tespit edip en uygun iniş koordinatını hesaplayan gerçek zamanlı kenar yapay zekâ yazılımı.\n"
            "2. Akıllı Trafik Yoğunluğu Analiz ve Sinyalizasyon Sistemi (YOLOv8 & ByteTrack): Çok şeritli kavşak kameralarından araç sınıflandırması ve şerit bazlı yoğunluk takibi yaparak trafik ışık sürelerini dinamik optimize eden sistem.\n"
            "3. Endüstriyel Üretim Hattı Hata Tespiti (Anomali Tespiti): Konveyör banttan geçen parçaların yüzey çatlak ve boyutsal hatalarını mikro ölçekte sınıflandıran yapay görü çözümü."
        ),
        "ek5_egitimler": (
            "GÖKBÖRÜ Takımı bünyesinde proje tasarımı ve mimari planlama sürecinde takip edilen teknik eğitim videolarından şu şekilde faydalanılmıştır:\n"
            "• Görüntü İşleme ve Nesne Tespiti: Ultralytics YOLO mimarisi açık kaynak teknik anlatım ve eğitim videoları incelenerek küçük nesne tespiti (small object detection), veri artırma (mosaic, mixup) yöntemleri ve model çıkarım parametreleri araştırılmıştır.\n"
            "• Çoklu Nesne Takibi: ByteTrack algoritmasına ilişkin teknik video serileri üzerinden Kalman filtresi durum uzayı ve Macar (Hungarian) eşleme algoritmasının çalışma prensipleri incelenmiş; 10 ardışık kare zamansal doğrulama mantığı kurgulanmıştır.\n"
            "• Model Optimizasyonu: Yapay zekâ modellerinin kenar cihazlarda gerçek zamanlı çalışabilmesi için ONNX ve TensorRT optimizasyon süreçlerine dair teknik eğitim içerikleri incelenmiştir."
        )
    },
    "melih_basaran": {
        "file_name": "Yazilim_Analizi_Proje_Odevi_Melih_Basaran.docx",
        "yurutucu_text": "Melih Başaran (GÖKBÖRÜ Takım Üyesi / Araştırmacı / Backend, API ve Sistem Optimizasyonu Uzmanı) — [Proje Yürütücüsü: Ömer Tonus]",
        "kisisel_bilgi_ve_gorev": (
            "Adı Soyadı: Melih Başaran\n"
            "Takım Adı: GÖKBÖRÜ\n"
            "Bölüm/Program: Bilgisayar Mühendisliği Bölümü\n"
            "Projedeki Rolü: Araştırmacı & Backend, API ve Sistem Optimizasyonu Uzmanı\n\n"
            "Projedeki Görev ve Sorumlulukları:\n"
            "1. Asenkron REST API ve Veritabanı Mimarisi: FastAPI tabanlı, yüksek eşzamanlı (high concurrency) asenkron RESTful servis mimarisinin kurulması; PostgreSQL ilişkisel veri tabanı şemasının (kamera, ihlal kayıtları, kullanıcılar, loglar) tasarlanması ve SQLAlchemy ORM entegrasyonu.\n"
            "2. Canlı Akış Dönüştürme (RTSP -> WebRTC/HLS): Güvenlik kameralarından gelen RTSP akışlarının MediaMTX / go2rtc ortam sunucusuyla WebRTC ve HLS formatlarına dönüştürülerek web ve mobilde gecikmesiz (<500 ms) oynatılmasının sağlanması.\n"
            "3. Model Çıkarım Optimizasyonu: YOLO derin öğrenme modelinin TensorRT FP16 / ONNX Runtime formatına dönüştürülmesi, GPU çıkarım hızının maksimize edilerek donanım tüketiminin minimize edilmesi.\n"
            "4. Çok Kanallı Bildirim Altyapısı: Doğrulanan ihlal anında Telegram Bot API'sini tetikleyerek çerçevelenmiş fotoğraf, kamera konumu ve saat bilgisiyle mesaj atılması; Web paneli için WebSocket pub/sub kanalı, mobil için Firebase Cloud Messaging (FCM) sunucu bildirim servisinin kodlanması.\n"
            "5. Dağıtık Sistem Mimarisi ve Kuyruk Yönetimi: Asenkron görev kuyrukları (Redis / Celery) ile yoğun kamera yükü altında bildirim tıkanmalarını engelleyen ölçeklenebilir altyapının kurulması.\n"
            "6. Docker Konteynerizasyonu ve Dağıtım: Tüm mikroservislerin (API, DB, MediaMTX, AI Engine) Docker ve Docker-Compose ile konteynerize edilmesi ve test ortamının yapılandırılması."
        ),
        "ek4_bireysel_projeler": (
            "Melih Başaran — Bireysel Olarak Tamamlanan / Yürütülen Projeler (Bilgisayar Mühendisliği):\n"
            "1. Yüksek Trafikli Mikroservis E-Ticaret API Gateway: FastAPI ve Go dilleriyle geliştirilmiş, Redis önbellekleme ve JWT yetkilendirme içeren dağıtık mikroservis mimarisi.\n"
            "2. Gerçek Zamanlı Çok Oyunculu Sohbet ve Bildirim Sunucusu: WebSocket, RabbitMQ ve PostgreSQL ile saniyede binlerce eşzamanlı bağlantıyı yöneten asenkron mesajlaşma omurgası.\n"
            "3. RTSP Tabanlı Canlı Video Akış ve Dağıtım Platformu: Nginx-RTMP ve MediaMTX kullanarak yerel kamera akışlarını HLS/DASH formatında web tarayıcılarına aktaran streaming altyapısı."
        ),
        "ek5_egitimler": (
            "GÖKBÖRÜ Takımı bünyesinde proje tasarımı ve mimari planlama sürecinde takip edilen teknik eğitim videolarından şu şekilde faydalanılmıştır:\n"
            "• Asenkron Backend Mimarisi: FastAPI framework'ünün asenkron mimarisi, dependency injection yapısı ve PostgreSQL ORM entegrasyonuna ilişkin geliştirici video serileri incelenerek RESTful API omurgası planlanmıştır.\n"
            "• Canlı Medya Akış Dönüşümü: MediaMTX ve go2rtc ortam sunucularının RTSP video akışlarını WebRTC formatına düşük gecikmeyle (<500 ms) dönüştürme yöntemleri teknik seminer ve dokümantasyon videolarından araştırılmıştır.\n"
            "• Dağıtık Görev ve Bildirim Yönetimi: Yüksek kamera yükü altında anlık bildirimlerin tıkanmasını önleyen asenkron kuyruk ve WebSocket mimarilerine dair teknik anlatımlardan faydalanılmıştır."
        )
    },
    "emirhan_koc": {
        "file_name": "Yazilim_Analizi_Proje_Odevi_Emirhan_Koc.docx",
        "yurutucu_text": "Emirhan Koç (GÖKBÖRÜ Takım Üyesi / Araştırmacı / Web Ön Yüz ve Yönetim Paneli Geliştiricisi) — [Proje Yürütücüsü: Ömer Tonus]",
        "kisisel_bilgi_ve_gorev": (
            "Adı Soyadı: Emirhan Koç\n"
            "Takım Adı: GÖKBÖRÜ\n"
            "Bölüm/Program: Bilgisayar Mühendisliği Bölümü\n"
            "Projedeki Rolü: Araştırmacı & Web Ön Yüz ve Yönetim Paneli Geliştiricisi\n\n"
            "Projedeki Görev ve Sorumlulukları:\n"
            "1. Web Yönetim Paneli Mimarisi ve Arayüz Tasarımı: React.js ve Tailwind CSS altyapısıyla modüler, duyarlı (responsive) ve kullanıcı dostu bir operatör yönetim paneli mimarisinin kodlanması.\n"
            "2. Çoklu Kamera Canlı İzleme Grid Ekranı: Birden fazla güvenlik kamerasının canlı video akışını tek bir ekranda (2x2, 3x3 grid) gecikmesiz oynatan WebRTC ve HLS destekli video player bileşeninin geliştirilmesi.\n"
            "3. Gerçek Zamanlı WebSocket Bildirim Akışı: Backend ile çift yönlü WebSocket bağlantısı kurarak yeni bir ihlal olduğunda sayfayı yenilemeye gerek kalmadan sesli ve görsel anlık uyarı kartlarının (pop-up alert) ekrana düşürülmesi.\n"
            "4. İhlal Geçmişi ve Gelişmiş Filtreleme Modülü: Veritabanında saklanan tüm tespitlerin tarih, saat, kamera adı ve güven skoruna göre filtrelenebildiği dinamik veri tablosunun kodlanması.\n"
            "5. Olay İnceleme ve Modal Görüntüleyici: Operatörün ihlal anının yüksek çözünürlüklü fotoğraflarını, sınırlayıcı kutu koordinatlarını ve kişi takip kimliğini inceleyebileceği detay modal penceresinin kodlanması.\n"
            "6. Operatör Geri Bildirim ve Hatalı Tespit İşaretleme: Modelin yanıldığı durumlarda operatörün 'Hatalı Tespit / Yanlış Alarm' işaretlemesi yapabileceği geri bildirim butonunun ve API iletişiminin kodlanması."
        ),
        "ek4_bireysel_projeler": (
            "Emirhan Koç — Bireysel Olarak Tamamlanan / Yürütülen Projeler (Bilgisayar Mühendisliği):\n"
            "1. Endüstriyel IoT Telemetri ve Sensör İzleme Paneli: Fabrika sensör verilerini WebSocket üzerinden anlık grafiklerle (Chart.js / Recharts) görselleştiren reaktif web yönetim paneli.\n"
            "2. Akıllı Kampüs Güvenlik ve Giriş-Çıkış Yönetim Arayüzü: Plaka tanıma ve turnike geçiş sistemlerini canlı kameralarla izleyen ve operatör onayına sunan web platformu.\n"
            "3. Çoklu Video Akış Oynatıcı ve Arşiv Arama Portalı: HLS/DASH video akışlarını grid düzeninde oynatan ve geçmiş kamera kayıtlarını zaman çizelgesiyle arayan web arayüzü."
        ),
        "ek5_egitimler": (
            "GÖKBÖRÜ Takımı bünyesinde proje tasarımı ve mimari planlama sürecinde takip edilen teknik eğitim videolarından şu şekilde faydalanılmıştır:\n"
            "• Reaktif Web Ön Yüz Tasarımı: React.js bileşen mimarisi, durum yönetimi ve Tailwind CSS ile karanlık mod operatör konsolu tasarımına dair açık kaynak eğitim videolarından yararlanılmıştır.\n"
            "• Canlı Video ve WebSocket Entegrasyonu: Tarayıcı üzerinde düşük gecikmeli WebRTC video oynatıcı bileşenleri ve WebSocket üzerinden anlık ihlal kartlarının sayfayı yenilemeden gösterilmesine yönelik pratikler video kaynaklarından incelenmiştir.\n"
            "• Operatör Geri Bildirim Döngüsü: Güvenlik izleme panellerinde kullanıcı deneyimi (UX) ve operatörün tek tıkla 'Hatalı Tespit' bildirebileceği modal arayüz kurgusu tasarlanmıştır."
        )
    },
    "burak_akdemir": {
        "file_name": "Yazilim_Analizi_Proje_Odevi_Burak_Akdemir.docx",
        "yurutucu_text": "Burak Akdemir (GÖKBÖRÜ Takım Üyesi / Araştırmacı / Mobil Uygulama ve Bildirim Geliştiricisi) — [Proje Yürütücüsü: Ömer Tonus]",
        "kisisel_bilgi_ve_gorev": (
            "Adı Soyadı: Burak Akdemir\n"
            "Takım Adı: GÖKBÖRÜ\n"
            "Bölüm/Program: Bilgisayar Mühendisliği Bölümü\n"
            "Projedeki Rolü: Araştırmacı & Mobil Uygulama ve Bildirim Geliştiricisi\n\n"
            "Projedeki Görev ve Sorumlulukları:\n"
            "1. Çapraz Platform Mobil Mimari: Flutter SDK ve Dart dili kullanılarak hem Android hem iOS ekosisteminde kararlı çalışan modern, performanslı bir mobil uygulamanın geliştirilmesi.\n"
            "2. Firebase Cloud Messaging (FCM) Fotoğraflı Push Bildirimler: İhlal algılandığı anda güvenlik personelinin telefon kilit ekranına tespit edilen kişinin çerçeveli fotoğrafı, kamera konumu ve saat bilgisini içeren zengin push bildirim düşürülmesi.\n"
            "3. Olay Detay ve Deep-Link Navigasyonu: Gelen bildirime tıklandığında uygulamanın doğrudan ilgili olayın detay sayfasına ve ilgili kameranın canlı WebRTC/HLS yayınına geçmesini sağlayan derin bağlantı (deep-link) mimarisinin kodlanması.\n"
            "4. Mobil İhlal Akışı ve Zaman Tüneli: Geçmiş tespitlerin mobil ortamda kronolojik zaman tüneli (timeline) şeklinde listelenmesi, sonsuz kaydırma (infinite scroll) ve yerel önbellek (caching) yapısı.\n"
            "5. Bildirim Ayarları ve Kamera Filtreleme: Güvenlik görevlisinin sadece kendi yetki/sorumluluk alanındaki kameraları seçebileceği ve nöbet saatlerine göre sessiz mod tanımlayabileceği kullanıcı filtreleme ekranı.\n"
            "6. Çevrimdışı Durum ve Ağ Toleransı: Saha personeli kör noktalara girdiğinde ağ durumunu izleyen, bağlantı koptuğunda kullanıcıyı uyaran ve yeniden bağlandığında senkronize olan çevrimdışı yönetim mantığı."
        ),
        "ek4_bireysel_projeler": (
            "Burak Akdemir — Bireysel Olarak Tamamlanan / Yürütülen Projeler (Bilgisayar Mühendisliği):\n"
            "1. Kampüs İçi Acil Durum ve Güvenlik Mobil Uygulaması (Flutter & FCM): Öğrencilerin panik butonuyla acil durum bildirdiği ve güvenlik birimlerine anlık fotoğraflı bildirim ileten mobil çözüm.\n"
            "2. Kurye ve Saha Personeli Canlı Konum ve Görev Takip Uygulaması: Arka planda GPS konum takibi yapan, soket bağlantısıyla merkezle haberleşen ve anlık push bildirim alan mobil uygulama.\n"
            "3. Mobil Canlı Kamera ve NVR İzleme Uygulaması (RTSP/WebRTC Player): RTSP/HLS kamera akışlarını mobilde donanım hızlandırma ile oynatan ve yerel depolamaya anlık ekran görüntüsü kaydeden araç."
        ),
        "ek5_egitimler": (
            "GÖKBÖRÜ Takımı bünyesinde proje tasarımı ve mimari planlama sürecinde takip edilen teknik eğitim videolarından şu şekilde faydalanılmıştır:\n"
            "• Çapraz Platform Mobil Mimari: Flutter SDK ve Dart dili ile modüler mobil uygulama geliştirme pratikleri geliştirici video eğitimleri üzerinden incelenmiştir.\n"
            "• Fotoğraflı Anlık Bildirim (FCM): Firebase Cloud Messaging servisinin kilit ekranına zengin fotoğraflı push bildirim (BigPictureStyle) düşürme ve deep-link ile ilgili kameranın canlı yayınına yönlendirme mantığı teknik video rehberlerinden araştırılmıştır.\n"
            "• Mobil Canlı Yayın Oynatıcısı: Mobil cihazlarda donanım hızlandırma destekli WebRTC/HLS video akış oynatıcı yapılandırmaları video anlatımları üzerinden incelenmiştir."
        )
    }
}
