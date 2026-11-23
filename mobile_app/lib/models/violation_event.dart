import 'package:equatable/equatable.dart';

class ViolationEvent extends Equatable {
  final String id;
  final String cameraId;
  final String cameraName;
  final String timestamp;
  final double confidence;
  final double yRel;
  final int trackId;
  final int crowdPersonCount;
  final String? imageUrl;
  final String? personCropUrl;
  final String? clipUrl;
  final String status; // 'new', 'confirmed', 'dispatched', 'false_alarm'

  const ViolationEvent({
    required this.id,
    required this.cameraId,
    required this.cameraName,
    required this.timestamp,
    required this.confidence,
    this.yRel = 0.0,
    this.trackId = 0,
    this.crowdPersonCount = 1,
    this.imageUrl,
    this.personCropUrl,
    this.clipUrl,
    this.status = 'new',
  });

  static String normalizeStatus(String? raw) {
    final lower = (raw ?? 'new').trim().toLowerCase();
    switch (lower) {
      case 'confirmed':
        return 'confirmed';
      case 'dispatched':
        return 'dispatched';
      case 'false_positive':
      case 'false_alarm':
        return 'false_alarm';
      default:
        return lower.isEmpty ? 'new' : lower;
    }
  }

  static String toBackendStatus(String? raw) {
    switch (normalizeStatus(raw)) {
      case 'dispatched':
        return 'DISPATCHED';
      case 'false_alarm':
        return 'FALSE_POSITIVE';
      default:
        return 'CONFIRMED';
    }
  }

  static String? resolveMediaUrl(String? rawUrl, {String? baseUrl}) {
    if (rawUrl == null) return null;
    final trimmed = rawUrl.trim();
    if (trimmed.isEmpty) return null;
    if (trimmed.startsWith('http://') || trimmed.startsWith('https://')) {
      return trimmed;
    }
    if (baseUrl != null && baseUrl.isNotEmpty && trimmed.startsWith('/')) {
      final cleanBase = baseUrl.replaceAll(RegExp(r'/$'), '');
      return '$cleanBase$trimmed';
    }
    return trimmed;
  }

  static String _normalizeCameraId(dynamic rawCamId, dynamic rawSource) {
    if (rawCamId != null) {
      final s = rawCamId.toString().trim();
      final numId = int.tryParse(s);
      if (numId != null && numId >= 1 && numId <= 3) {
        return 'CAM-0$numId';
      }
      if (s.startsWith('CAM-')) return s;
    }
    final src = (rawSource ?? '').toString().toLowerCase();
    if (src.contains('cam2') || src.contains('corridor')) return 'CAM-02';
    if (src.contains('cam3') || src.contains('phone') || src.contains('street')) return 'CAM-03';
    return 'CAM-01';
  }

  factory ViolationEvent.fromJson(Map<String, dynamic> json, {String? baseUrl}) {
    final sourceOrName = json['camera_name'] ?? json['source'] ?? json['location'] ?? 'Ana Giriş Kamerası';
    final rawSnap = (json['image_url'] ?? json['snapshot_url'] ?? json['snapshot'])?.toString();
    final rawCrop = json['person_crop_url']?.toString();
    final rawClip = json['clip_url']?.toString();

    return ViolationEvent(
      id: (json['id'] ?? json['event_id'] ?? DateTime.now().millisecondsSinceEpoch).toString(),
      cameraId: _normalizeCameraId(json['camera_id'] ?? json['cam_id'], sourceOrName),
      cameraName: sourceOrName.toString(),
      timestamp: (json['timestamp'] ?? json['created_at'] ?? '').toString(),
      confidence: double.tryParse((json['conf'] ?? json['confidence'] ?? json['score'] ?? 0.85).toString()) ?? 0.85,
      yRel: double.tryParse((json['y_rel'] ?? 0.0).toString()) ?? 0.0,
      trackId: int.tryParse((json['track_id'] ?? 0).toString()) ?? 0,
      crowdPersonCount: int.tryParse((json['crowd_person_count'] ?? 1).toString()) ?? 1,
      imageUrl: resolveMediaUrl(rawSnap, baseUrl: baseUrl),
      personCropUrl: resolveMediaUrl(rawCrop, baseUrl: baseUrl),
      clipUrl: resolveMediaUrl(rawClip, baseUrl: baseUrl),
      status: normalizeStatus(json['status']?.toString()),
    );
  }

  Map<String, dynamic> toJson() => {
    'id': id,
    'camera_id': cameraId,
    'camera_name': cameraName,
    'timestamp': timestamp,
    'confidence': confidence,
    'y_rel': yRel,
    'track_id': trackId,
    'crowd_person_count': crowdPersonCount,
    'image_url': imageUrl,
    'person_crop_url': personCropUrl,
    'clip_url': clipUrl,
    'status': status,
  };

  ViolationEvent copyWith({String? status, String? clipUrl}) {
    return ViolationEvent(
      id: id,
      cameraId: cameraId,
      cameraName: cameraName,
      timestamp: timestamp,
      confidence: confidence,
      yRel: yRel,
      trackId: trackId,
      crowdPersonCount: crowdPersonCount,
      imageUrl: imageUrl,
      personCropUrl: personCropUrl,
      clipUrl: clipUrl ?? this.clipUrl,
      status: status != null ? normalizeStatus(status) : this.status,
    );
  }

  @override
  List<Object?> get props => [
    id,
    cameraId,
    cameraName,
    timestamp,
    confidence,
    yRel,
    trackId,
    crowdPersonCount,
    imageUrl,
    personCropUrl,
    clipUrl,
    status,
  ];
}