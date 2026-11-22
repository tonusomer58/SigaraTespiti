import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import '../bloc/gokboru_bloc.dart';
import '../models/violation_event.dart';

class ViolationDetailScreen extends StatelessWidget {
  final ViolationEvent event;
  const ViolationDetailScreen({super.key, required this.event});

  @override
  Widget build(BuildContext context) {
    return BlocBuilder<GokboruBloc, GokboruState>(
      builder: (context, state) {
        final currentEvent = state.allEvents.firstWhere(
              (e) => e.id == event.id,
          orElse: () => event,
        );
        final pct = (currentEvent.confidence * 100).toStringAsFixed(0);

        return Scaffold(
          appBar: AppBar(
            title: Text('${currentEvent.cameraId} • Olay Detayı'),
          ),
          body: ListView(
            padding: const EdgeInsets.all(16),
            children: [
              // İlgili Kameranın Canlı Yayın Alanı (İP 6.1 & 6.3 Deep-Link Hedefi)
              Card(
                child: Padding(
                  padding: const EdgeInsets.all(14),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(
                        mainAxisAlignment: MainAxisAlignment.spaceBetween,
                        children: [
                          Text(
                            'Canlı Yayın • ${currentEvent.cameraId}',
                            style: const TextStyle(fontWeight: FontWeight.bold),
                          ),
                          Container(
                            padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
                            decoration: BoxDecoration(
                              color: state.isOnline
                                  ? const Color(0xFF10B981).withValues(alpha: 0.2)
                                  : const Color(0xFFF59E0B).withValues(alpha: 0.2),
                              borderRadius: BorderRadius.circular(6),
                            ),
                            child: Text(
                              state.isOnline ? 'CANLI AKIŞ' : 'ÇEVRİMDIŞI',
                              style: TextStyle(
                                fontSize: 11,
                                fontWeight: FontWeight.bold,
                                color: state.isOnline
                                    ? const Color(0xFF34D399)
                                    : const Color(0xFFFBBF24),
                              ),
                            ),
                          ),
                        ],
                      ),
                      const SizedBox(height: 10),
                      Container(
                        height: 180,
                        width: double.infinity,
                        decoration: BoxDecoration(
                          color: const Color(0xFF080D1A),
                          borderRadius: BorderRadius.circular(10),
                          border: Border.all(color: const Color(0xFF223861)),
                        ),
                        child: Column(
                          mainAxisAlignment: MainAxisAlignment.center,
                          children: [
                            const Icon(Icons.videocam, size: 40, color: Color(0xFF00E5FF)),
                            const SizedBox(height: 8),
                            Text(
                              currentEvent.cameraName,
                              style: const TextStyle(fontWeight: FontWeight.w600),
                            ),
                            const SizedBox(height: 4),
                            Text(
                              state.isOnline
                                  ? '${state.serverUrl}/stream/${currentEvent.cameraId}'
                                  : 'Sunucu bağlandığında canlı kamera akışı açılır',
                              style: const TextStyle(fontSize: 11, color: Color(0xFF94A3B8)),
                            ),
                          ],
                        ),
                      ),
                    ],
                  ),
                ),
              ),
              const SizedBox(height: 12),

              // Tespit Anı Kanıt Fotoğrafı (BigPictureStyle Önizlemesi)
              Card(
                child: Padding(
                  padding: const EdgeInsets.all(14),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(
                        mainAxisAlignment: MainAxisAlignment.spaceBetween,
                        children: [
                          const Text('Tespit Anı Kaydı', style: TextStyle(fontWeight: FontWeight.bold)),
                          Text(
                            '%$pct Güven Skoru',
                            style: const TextStyle(
                              color: Color(0xFFF87171),
                              fontWeight: FontWeight.bold,
                              fontSize: 12,
                            ),
                          ),
                        ],
                      ),
                      const SizedBox(height: 10),
                      ClipRRect(
                        borderRadius: BorderRadius.circular(10),
                        child: currentEvent.imageUrl != null && currentEvent.imageUrl!.isNotEmpty
                            ? Image.network(
                          currentEvent.imageUrl!,
                          height: 180,
                          width: double.infinity,
                          fit: BoxFit.cover,
                          errorBuilder: (_, __, ___) => _snapshotPlaceholder(currentEvent),
                        )
                            : _snapshotPlaceholder(currentEvent),
                      ),
                      const SizedBox(height: 12),
                      Text('Olay No: #${currentEvent.id}', style: const TextStyle(color: Color(0xFF94A3B8), fontSize: 12)),
                      const SizedBox(height: 4),
                      Text('Konum: ${currentEvent.cameraName}', style: const TextStyle(fontSize: 13)),
                      const SizedBox(height: 4),
                      Text('Tarih / Saat: ${currentEvent.timestamp}', style: const TextStyle(fontSize: 13)),
                      const SizedBox(height: 16),
                      Row(
                        children: [
                          Expanded(
                            child: OutlinedButton(
                              onPressed: () => context
                                  .read<GokboruBloc>()
                                  .add(VerifyViolationEvent(currentEvent.id, 'false_alarm')),
                              child: Text(
                                currentEvent.status == 'false_alarm' ? '✓ Yanlış Alarm' : 'Yanlış Alarm',
                              ),
                            ),
                          ),
                          const SizedBox(width: 10),
                          Expanded(
                            child: FilledButton(
                              onPressed: () => context
                                  .read<GokboruBloc>()
                                  .add(VerifyViolationEvent(currentEvent.id, 'confirmed')),
                              child: Text(
                                currentEvent.status == 'confirmed' ? '✓ Onaylandı' : 'İhlali Doğrula',
                              ),
                            ),
                          ),
                        ],
                      ),
                    ],
                  ),
                ),
              ),
            ],
          ),
        );
      },
    );
  }

  Widget _snapshotPlaceholder(ViolationEvent ev) {
    return Container(
      height: 150,
      width: double.infinity,
      color: const Color(0xFF080D1A),
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          const Icon(Icons.photo_camera_back_outlined, size: 36, color: Color(0xFF64748B)),
          const SizedBox(height: 6),
          Text(
            '${ev.cameraId} Anlık İhlal Karesi',
            style: const TextStyle(color: Color(0xFF94A3B8), fontSize: 12),
          ),
        ],
      ),
    );
  }
}