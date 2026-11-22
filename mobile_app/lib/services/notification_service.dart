import 'dart:convert';
import 'dart:typed_data';
import 'dart:ui' as ui;
import 'package:dio/dio.dart';
import 'package:firebase_core/firebase_core.dart';
import 'package:firebase_messaging/firebase_messaging.dart';
import 'package:flutter/material.dart';
import 'package:flutter_local_notifications/flutter_local_notifications.dart';
import '../models/violation_event.dart';
import 'gokboru_repository.dart';

@pragma('vm:entry-point')
Future<void> firebaseMessagingBackgroundHandler(RemoteMessage message) async {
  try {
    await Firebase.initializeApp();
  } catch (_) {}
  if (message.data.isNotEmpty) {
    final event = ViolationEvent.fromJson(message.data);
    await NotificationService.instance.showViolationNotification(event);
  }
}

class NotificationService {
  NotificationService._();
  static final NotificationService instance = NotificationService._();

  final FlutterLocalNotificationsPlugin _localNotifications =
  FlutterLocalNotificationsPlugin();
  final Dio _dio = Dio(BaseOptions(connectTimeout: const Duration(seconds: 4)));

  void Function(ViolationEvent event)? _onDeepLinkTap;
  ViolationEvent? _pendingInitialEvent;

  Future<void> init({
    required void Function(ViolationEvent event) onDeepLinkTap,
  }) async {
    _onDeepLinkTap = onDeepLinkTap;

    const androidInit = AndroidInitializationSettings('@mipmap/ic_launcher');
    const darwinInit = DarwinInitializationSettings();
    const initSettings = InitializationSettings(
      android: androidInit,
      iOS: darwinInit,
    );

    await _localNotifications.initialize(
      settings: initSettings,
      onDidReceiveNotificationResponse: (NotificationResponse response) {
        _handlePayload(response.payload);
      },
    );

    // Android 13+ (API 33-37) kilit ekranı bildirim izni iste
    await _localNotifications
        .resolvePlatformSpecificImplementation<
        AndroidFlutterLocalNotificationsPlugin>()
        ?.requestNotificationsPermission();

    // Uygulama tamamen kapalıyken bildirime tıklanarak açıldıysa yakala (İP 6.3)
    final launchDetails =
    await _localNotifications.getNotificationAppLaunchDetails();
    if (launchDetails?.didNotificationLaunchApp == true &&
        launchDetails?.notificationResponse?.payload != null) {
      _pendingInitialEvent =
          _decodePayload(launchDetails!.notificationResponse!.payload!);
    }

    // Firebase yapılandırma dosyası (google-services.json) eklendiğinde FCM'i otomatik aktif et
    try {
      await Firebase.initializeApp();
      FirebaseMessaging.onBackgroundMessage(firebaseMessagingBackgroundHandler);
      await FirebaseMessaging.instance.requestPermission(
        alert: true,
        badge: true,
        sound: true,
      );

      FirebaseMessaging.onMessage.listen((RemoteMessage message) {
        if (message.data.isNotEmpty) {
          showViolationNotification(ViolationEvent.fromJson(message.data));
        }
      });

      FirebaseMessaging.onMessageOpenedApp.listen((RemoteMessage message) {
        if (message.data.isNotEmpty) {
          _onDeepLinkTap?.call(ViolationEvent.fromJson(message.data));
        }
      });

      final initialMsg = await FirebaseMessaging.instance.getInitialMessage();
      if (initialMsg != null && initialMsg.data.isNotEmpty) {
        _pendingInitialEvent = ViolationEvent.fromJson(initialMsg.data);
      }
    } catch (_) {
      // google-services.json henüz eklenmediyse uygulama çökmeden yerel/WebSocket bildirimleriyle çalışır
    }
  }

  void consumePendingInitialEvent() {
    if (_pendingInitialEvent != null) {
      final ev = _pendingInitialEvent!;
      _pendingInitialEvent = null;
      _onDeepLinkTap?.call(ev);
    }
  }

  void _handlePayload(String? payload) {
    if (payload == null || payload.isEmpty) return;
    final event = _decodePayload(payload);
    if (event != null) {
      _onDeepLinkTap?.call(event);
    }
  }

  ViolationEvent? _decodePayload(String payload) {
    try {
      final map = Map<String, dynamic>.from(jsonDecode(payload));
      return ViolationEvent.fromJson(map);
    } catch (_) {
      return null;
    }
  }

  // İP 6.2 & 6.5: Yetkili kamera ve nöbet/sessiz saat kontrolü yaparak BigPictureStyle bildirim gösterir
  Future<void> showViolationNotification(
      ViolationEvent event, {
        bool bypassRulesForTest = false,
      }) async {
    if (!bypassRulesForTest) {
      final repo = GokboruRepository();
      final authorized = repo.getAuthorizedCameras();
      if (!authorized.contains(event.cameraId)) return;

      final quiet = repo.getQuietHoursSettings();
      if (quiet['enabled'] == true &&
          _isWithinQuietHours(
            quiet['start'].toString(),
            quiet['end'].toString(),
          )) {
        return;
      }
    }

    final Uint8List pictureBytes = await _resolveSnapshotBytes(event);
    final bigPicture = ByteArrayAndroidBitmap(pictureBytes);
    final pct = (event.confidence * 100).toStringAsFixed(0);

    final styleInfo = BigPictureStyleInformation(
      bigPicture,
      largeIcon: bigPicture,
      contentTitle: '🚨 Sigara İhlali • ${event.cameraId}',
      summaryText: '${event.cameraName} (%$pct Güven) - Detay için dokun',
    );

    final androidDetails = AndroidNotificationDetails(
      'gokboru_violation_alerts',
      'GÖKBÖRÜ İhlal Bildirimleri',
      channelDescription: 'Kilit ekranı fotoğraflı sigara ihlal uyarıları',
      importance: Importance.max,
      priority: Priority.high,
      visibility: NotificationVisibility.public,
      styleInformation: styleInfo,
    );

    await _localNotifications.show(
      id: event.id.hashCode,
      title: '🚨 Sigara İhlali Tespit Edildi (${event.cameraId})',
      body: '${event.cameraName} • %$pct Güven • Canlı yayın ve detay için dokun',
      notificationDetails: NotificationDetails(android: androidDetails),
      payload: jsonEncode(event.toJson()),
    );
  }

  bool _isWithinQuietHours(String startStr, String endStr) {
    final now = DateTime.now();
    final nowMin = now.hour * 60 + now.minute;

    final startParts = startStr.split(':');
    final endParts = endStr.split(':');
    final startMin =
        (int.tryParse(startParts[0]) ?? 22) * 60 + (int.tryParse(startParts[1]) ?? 0);
    final endMin =
        (int.tryParse(endParts[0]) ?? 7) * 60 + (int.tryParse(endParts[1]) ?? 0);

    if (startMin == endMin) return false;
    if (startMin < endMin) {
      return nowMin >= startMin && nowMin < endMin;
    } else {
      // Gece yarısını aşan nöbet/sessiz saat aralığı (örn: 22:00 - 07:00)
      return nowMin >= startMin || nowMin < endMin;
    }
  }

  Future<Uint8List> _resolveSnapshotBytes(ViolationEvent event) async {
    if (event.imageUrl != null && event.imageUrl!.startsWith('http')) {
      try {
        final res = await _dio.get<List<int>>(
          event.imageUrl!,
          options: Options(responseType: ResponseType.bytes),
        );
        if (res.data != null && res.data!.isNotEmpty) {
          return Uint8List.fromList(res.data!);
        }
      } catch (_) {}
    }
    return _buildFallbackSnapshotFrame(event);
  }

  // Sunucu fotoğrafı yoksa BigPictureStyle önizlemesi için kamera tespit karesi üretir
  Future<Uint8List> _buildFallbackSnapshotFrame(ViolationEvent event) async {
    const width = 640.0;
    const height = 340.0;
    final recorder = ui.PictureRecorder();
    final canvas = Canvas(recorder);

    // Koyu güvenlik kamerası arka planı
    canvas.drawRect(
      const Rect.fromLTWH(0, 0, width, height),
      Paint()..color = const Color(0xFF0B1324),
    );

    // Kamera çerçevesi ve kırmızı tespit kutusu (Bounding Box)
    canvas.drawRect(
      const Rect.fromLTWH(16, 16, width - 32, height - 32),
      Paint()
        ..color = const Color(0xFF00E5FF)
        ..style = PaintingStyle.stroke
        ..strokeWidth = 2,
    );
    canvas.drawRect(
      const Rect.fromLTWH(210, 95, 220, 150),
      Paint()
        ..color = const Color(0xFFEF4444)
        ..style = PaintingStyle.stroke
        ..strokeWidth = 4,
    );

    final pct = (event.confidence * 100).toStringAsFixed(0);
    final builder = ui.ParagraphBuilder(
      ui.ParagraphStyle(fontSize: 20, fontWeight: FontWeight.bold),
    )
      ..pushStyle(ui.TextStyle(color: const Color(0xFF00E5FF)))
      ..addText('GÖKBÖRÜ AI • ${event.cameraId} (${event.cameraName})\n')
      ..pushStyle(ui.TextStyle(color: const Color(0xFFF87171), fontSize: 18))
      ..addText('TESPİT: SİGARA İHLALİ (%$pct Güven)\n')
      ..pushStyle(ui.TextStyle(color: const Color(0xFF94A3B8), fontSize: 15))
      ..addText('Zaman: ${event.timestamp}');

    final paragraph = builder.build()
      ..layout(const ui.ParagraphConstraints(width: width - 64));
    canvas.drawParagraph(paragraph, const Offset(32, 32));

    final picture = recorder.endRecording();
    final image = await picture.toImage(width.toInt(), height.toInt());
    final byteData = await image.toByteData(format: ui.ImageByteFormat.png);
    return byteData!.buffer.asUint8List();
  }
}