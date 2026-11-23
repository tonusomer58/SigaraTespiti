import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:mobile_app/bloc/gokboru_bloc.dart';
import 'package:mobile_app/models/violation_event.dart';

void main() {
  group('ViolationEvent backend parity tests', () {
    test('parses gokboru_panel.py payload and resolves relative URLs', () {
      final ev = ViolationEvent.fromJson(
        {
          'id': 'alert_20261123_091500_id4',
          'timestamp': '2026-11-23 09:15:00',
          'track_id': 4,
          'conf': 0.875,
          'y_rel': 0.42,
          'crowd_person_count': 6,
          'source': 'test_videos/walk_street_day_15s.mp4',
          'snapshot_url': '/media/alerts/violation_20261123_091500_id4.jpg',
          'person_crop_url': '/media/alerts/violation_20261123_091500_id4_person.jpg',
          'clip_url': '/media/clips/clip_20261123_091500_id4.mp4',
          'status': 'CONFIRMED',
        },
        baseUrl: 'http://192.168.1.45:8000',
      );

      expect(ev.id, 'alert_20261123_091500_id4');
      expect(ev.cameraId, 'CAM-03');
      expect(ev.confidence, 0.875);
      expect(ev.yRel, 0.42);
      expect(ev.trackId, 4);
      expect(ev.crowdPersonCount, 6);
      expect(ev.status, 'confirmed');
      expect(ev.imageUrl, 'http://192.168.1.45:8000/media/alerts/violation_20261123_091500_id4.jpg');
      expect(ev.personCropUrl, 'http://192.168.1.45:8000/media/alerts/violation_20261123_091500_id4_person.jpg');
      expect(ev.clipUrl, 'http://192.168.1.45:8000/media/clips/clip_20261123_091500_id4.mp4');
    });

    test('maps status values bidirectionally between mobile and backend', () {
      expect(ViolationEvent.normalizeStatus('FALSE_POSITIVE'), 'false_alarm');
      expect(ViolationEvent.normalizeStatus('DISPATCHED'), 'dispatched');
      expect(ViolationEvent.toBackendStatus('false_alarm'), 'FALSE_POSITIVE');
      expect(ViolationEvent.toBackendStatus('dispatched'), 'DISPATCHED');
      expect(ViolationEvent.toBackendStatus('confirmed'), 'CONFIRMED');
    });

    test('GokboruState filters events by authorized cameras', () {
      const ev1 = ViolationEvent(
        id: '1',
        cameraId: 'CAM-01',
        cameraName: 'Cam 1',
        timestamp: '10:00',
        confidence: 0.9,
      );
      const ev2 = ViolationEvent(
        id: '2',
        cameraId: 'CAM-02',
        cameraName: 'Cam 2',
        timestamp: '10:01',
        confidence: 0.8,
      );
      const st = GokboruState(
        authorizedCameras: ['CAM-01'],
        allEvents: [ev1, ev2],
      );

      expect(st.authorizedEvents, [ev1]);
      expect(st.filteredEvents, [ev1]);
    });
  });

  testWidgets('displays Turkish violation summary widget correctly', (WidgetTester tester) async {
    const ev = ViolationEvent(
      id: 'alert_ui_1',
      cameraId: 'CAM-01',
      cameraName: 'Ana Giriş',
      timestamp: '2026-11-23 09:20:00',
      confidence: 0.91,
      status: 'confirmed',
    );

    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: ListTile(
            title: Text('${ev.cameraId} • ${ev.cameraName}'),
            subtitle: Text('%${(ev.confidence * 100).toStringAsFixed(0)} Güven'),
          ),
        ),
      ),
    );

    expect(find.text('CAM-01 • Ana Giriş'), findsOneWidget);
    expect(find.text('%91 Güven'), findsOneWidget);
  });
}
