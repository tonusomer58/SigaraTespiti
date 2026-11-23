import 'dart:convert';
import 'package:dio/dio.dart';
import 'package:hive_flutter/hive_flutter.dart';
import '../models/violation_event.dart';

class GokboruRepository {
  final Dio _dio = Dio(BaseOptions(
    connectTimeout: const Duration(seconds: 4),
    receiveTimeout: const Duration(seconds: 5),
  ));

  static const List<String> availableCameras = ['CAM-01', 'CAM-02', 'CAM-03'];

  Box<String> get _eventsBox => Hive.box<String>('events_cache');
  Box<String> get _syncBox => Hive.box<String>('sync_queue');
  Box<String> get _settingsBox => Hive.box<String>('settings');

  String getServerUrl() {
    return _settingsBox.get('server_url') ?? 'http://10.0.2.2:8000';
  }

  Future<void> saveServerUrl(String url) async {
    final cleanUrl = url.trim().replaceAll(RegExp(r'/$'), '');
    await _settingsBox.put('server_url', cleanUrl);
  }

  // İP 6.5: Yetkili Kameralar
  List<String> getAuthorizedCameras() {
    final raw = _settingsBox.get('authorized_cameras');
    if (raw == null) return List<String>.from(availableCameras);
    final List<dynamic> list = jsonDecode(raw);
    return list.map((e) => e.toString()).toList();
  }

  Future<void> saveAuthorizedCameras(List<String> cameras) async {
    await _settingsBox.put('authorized_cameras', jsonEncode(cameras));
  }

  // İP 6.5: Nöbet / Sessiz Mod Saatleri
  Map<String, dynamic> getQuietHoursSettings() {
    final raw = _settingsBox.get('quiet_hours');
    if (raw == null) {
      return {'enabled': false, 'start': '22:00', 'end': '07:00'};
    }
    return Map<String, dynamic>.from(jsonDecode(raw));
  }

  Future<void> saveQuietHoursSettings({
    required bool enabled,
    required String start,
    required String end,
  }) async {
    await _settingsBox.put(
      'quiet_hours',
      jsonEncode({'enabled': enabled, 'start': start, 'end': end}),
    );
  }

  // İP 6.6: Bekleyen Çevrimdışı İşlemler Kuyruğu
  int getPendingSyncCount() => _syncBox.length;

  Future<void> _enqueueSyncAction(String eventId, String status) async {
    await _syncBox.put(
      eventId,
      jsonEncode({
        'event_id': eventId,
        'status': status,
        'queued_at': DateTime.now().toIso8601String(),
      }),
    );
  }

  Future<int> flushSyncQueue() async {
    if (_syncBox.isEmpty) return 0;
    final baseUrl = getServerUrl();
    final keys = _syncBox.keys.toList();
    int syncedCount = 0;

    for (final key in keys) {
      final raw = _syncBox.get(key);
      if (raw == null) continue;
      final payload = Map<String, dynamic>.from(jsonDecode(raw));
      final backendStatus = ViolationEvent.toBackendStatus(payload['status']?.toString());
      try {
        await _dio.post(
          '$baseUrl/api/violations/${payload['event_id']}/flag',
          data: {'status': backendStatus},
        );
        await _syncBox.delete(key);
        syncedCount++;
      } catch (_) {
        // Sunucuya hâlâ ulaşılamıyorsa kuyrukta tutmaya devam et
        break;
      }
    }
    return syncedCount;
  }

  List<ViolationEvent> getCachedEvents() {
    final raw = _eventsBox.get('cached_list');
    if (raw == null) return _sampleOfflineEvents(page: 1);
    final List<dynamic> decoded = jsonDecode(raw);
    return decoded.map((e) => ViolationEvent.fromJson(Map<String, dynamic>.from(e))).toList();
  }

  Future<void> cacheEvents(List<ViolationEvent> events) async {
    final encoded = jsonEncode(events.map((e) => e.toJson()).toList());
    await _eventsBox.put('cached_list', encoded);
  }

  // İP 6.4: Sayfalamalı (Sonsuz Kaydırma) Veri Çekme + Otomatik Senkronizasyon
  Future<({List<ViolationEvent> events, bool isOnline, bool hasMore})> fetchViolations({
    int page = 1,
    int limit = 10,
  }) async {
    final baseUrl = getServerUrl();
    try {
      // Bağlantı varsa önce çevrimdışı kuyruktaki işlemleri gönder
      await flushSyncQueue();

      final response = await _dio.get(
        '$baseUrl/api/violations',
        queryParameters: {'page': page, 'limit': limit},
      );
      final data = response.data;
      final List<dynamic> rawList = data is List
          ? data
          : (data is Map ? (data['violations'] ?? data['events'] ?? data['items'] ?? []) : []);

      final events = rawList
          .map((e) => ViolationEvent.fromJson(Map<String, dynamic>.from(e), baseUrl: baseUrl))
          .toList();

      if (page == 1) {
        await cacheEvents(events);
      }
      return (events: events, isOnline: true, hasMore: events.length >= limit);
    } catch (_) {
      if (page == 1) {
        return (events: getCachedEvents(), isOnline: false, hasMore: true);
      }
      // Çevrimdışı modda sonsuz kaydırma testi için ek örnek kayıtlar
      if (page <= 3) {
        return (events: _sampleOfflineEvents(page: page), isOnline: false, hasMore: page < 3);
      }
      return (events: <ViolationEvent>[], isOnline: false, hasMore: false);
    }
  }

  Future<bool> updateEventStatus(String eventId, String newStatus) async {
    final normalized = ViolationEvent.normalizeStatus(newStatus);
    final backendStatus = ViolationEvent.toBackendStatus(normalized);
    final current = getCachedEvents();
    final updated = current.map((e) => e.id == eventId ? e.copyWith(status: normalized) : e).toList();
    await cacheEvents(updated);

    try {
      final baseUrl = getServerUrl();
      await _dio.post('$baseUrl/api/violations/$eventId/flag', data: {'status': backendStatus});
      await _syncBox.delete(eventId);
      return true;
    } catch (_) {
      await _enqueueSyncAction(eventId, normalized);
      return false;
    }
  }

  List<ViolationEvent> _sampleOfflineEvents({required int page}) {
    final base = (page - 1) * 4;
    return [
      ViolationEvent(
        id: '${101 + base}',
        cameraId: 'CAM-01',
        cameraName: 'Mühendislik Binası Girişi',
        timestamp: '22.11.2026 19:${(15 - page).toString().padLeft(2, '0')}',
        confidence: 0.94,
        status: 'new',
      ),
      ViolationEvent(
        id: '${102 + base}',
        cameraId: 'CAM-02',
        cameraName: 'Kantin Arka Bahçe',
        timestamp: '22.11.2026 18:${(42 - page).toString().padLeft(2, '0')}',
        confidence: 0.88,
        status: page == 1 ? 'confirmed' : 'new',
      ),
      ViolationEvent(
        id: '${103 + base}',
        cameraId: 'CAM-03',
        cameraName: 'Kütüphane Yan Çıkış',
        timestamp: '22.11.2026 17:${(30 - page).toString().padLeft(2, '0')}',
        confidence: 0.91,
        status: 'new',
      ),
    ];
  }
}