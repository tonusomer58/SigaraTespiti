import 'package:equatable/equatable.dart';

class ViolationEvent extends Equatable {
  final String id;
  final String cameraId;
  final String cameraName;
  final String timestamp;
  final double confidence;
  final String? imageUrl;
  final String status; // 'new', 'confirmed', 'false_alarm'

  const ViolationEvent({
    required this.id,
    required this.cameraId,
    required this.cameraName,
    required this.timestamp,
    required this.confidence,
    this.imageUrl,
    this.status = 'new',
  });

  factory ViolationEvent.fromJson(Map<String, dynamic> json) {
    return ViolationEvent(
      id: (json['id'] ?? json['event_id'] ?? DateTime.now().millisecondsSinceEpoch).toString(),
      cameraId: (json['camera_id'] ?? json['cam_id'] ?? 'CAM-01').toString(),
      cameraName: (json['camera_name'] ?? json['location'] ?? 'Ana Giriş Kamerası').toString(),
      timestamp: (json['timestamp'] ?? json['created_at'] ?? '').toString(),
      confidence: double.tryParse((json['confidence'] ?? json['score'] ?? 0.85).toString()) ?? 0.85,
      imageUrl: json['image_url']?.toString() ?? json['snapshot']?.toString(),
      status: (json['status'] ?? 'new').toString(),
    );
  }

  Map<String, dynamic> toJson() => {
    'id': id,
    'camera_id': cameraId,
    'camera_name': cameraName,
    'timestamp': timestamp,
    'confidence': confidence,
    'image_url': imageUrl,
    'status': status,
  };

  ViolationEvent copyWith({String? status}) {
    return ViolationEvent(
      id: id,
      cameraId: cameraId,
      cameraName: cameraName,
      timestamp: timestamp,
      confidence: confidence,
      imageUrl: imageUrl,
      status: status ?? this.status,
    );
  }

  @override
  List<Object?> get props => [id, cameraId, cameraName, timestamp, confidence, imageUrl, status];
}