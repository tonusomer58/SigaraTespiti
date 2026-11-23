import 'dart:async';
import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:hive_flutter/hive_flutter.dart';
import 'bloc/gokboru_bloc.dart';
import 'models/violation_event.dart';
import 'screens/violation_detail_screen.dart';
import 'services/gokboru_repository.dart';
import 'services/notification_service.dart';

final GlobalKey<NavigatorState> navigatorKey = GlobalKey<NavigatorState>();

void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await Hive.initFlutter();
  await Hive.openBox<String>('events_cache');
  await Hive.openBox<String>('sync_queue');
  await Hive.openBox<String>('settings');

  await NotificationService.instance.init(
    onDeepLinkTap: (ViolationEvent event) {
      navigatorKey.currentState?.push(
        MaterialPageRoute(
          builder: (_) => ViolationDetailScreen(event: event),
        ),
      );
    },
  );

  final repository = GokboruRepository();
  runApp(GokboruMobileApp(repository: repository));
}

class GokboruMobileApp extends StatelessWidget {
  final GokboruRepository repository;
  const GokboruMobileApp({super.key, required this.repository});

  @override
  Widget build(BuildContext context) {
    return BlocProvider(
      create: (_) => GokboruBloc(repository: repository)..add(LoadDashboardEvent()),
      child: MaterialApp(
        navigatorKey: navigatorKey,
        title: 'GÖKBÖRÜ Mobil',
        debugShowCheckedModeBanner: false,
        theme: ThemeData.dark().copyWith(
          scaffoldBackgroundColor: const Color(0xFF080D1A),
          colorScheme: const ColorScheme.dark(
            primary: Color(0xFF00E5FF),
            secondary: Color(0xFF38BDF8),
            error: Color(0xFFEF4444),
            surface: Color(0xFF10192E),
          ),
          appBarTheme: const AppBarTheme(
            backgroundColor: Color(0xFF0D1629),
            elevation: 0,
            titleTextStyle: TextStyle(
              color: Color(0xFFE2E8F0),
              fontSize: 17,
              fontWeight: FontWeight.w800,
            ),
          ),
          cardTheme: CardThemeData(
            color: const Color(0xFF16223D),
            shape: RoundedRectangleBorder(
              borderRadius: BorderRadius.circular(12),
              side: const BorderSide(color: Color(0xFF223861)),
            ),
          ),
        ),
        home: const MainNavigationScreen(),
      ),
    );
  }
}

class MainNavigationScreen extends StatefulWidget {
  const MainNavigationScreen({super.key});

  @override
  State<MainNavigationScreen> createState() => _MainNavigationScreenState();
}

class _MainNavigationScreenState extends State<MainNavigationScreen> {
  int _selectedIndex = 0;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      NotificationService.instance.consumePendingInitialEvent();
    });
  }

  @override
  Widget build(BuildContext context) {
    return BlocBuilder<GokboruBloc, GokboruState>(
      builder: (context, state) {
        final pages = [
          _LiveMonitorTab(state: state),
          _ViolationsTimelineTab(state: state),
          _DutyAndCameraTab(state: state),
        ];

        return Scaffold(
          appBar: AppBar(
            title: const Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text('GÖKBÖRÜ Mobil'),
                Text(
                  'Canlı Olay & İhlal Takip Sistemi',
                  style: TextStyle(fontSize: 11, color: Color(0xFF94A3B8)),
                ),
              ],
            ),
            actions: [
              if (state.pendingSyncCount > 0)
                IconButton(
                  tooltip: 'Bekleyen Senkronizasyon (${state.pendingSyncCount})',
                  onPressed: () => context.read<GokboruBloc>().add(SyncOfflineQueueEvent()),
                  icon: Badge(
                    label: Text('${state.pendingSyncCount}'),
                    child: const Icon(Icons.sync_problem, color: Color(0xFFFBBF24)),
                  ),
                ),
              Container(
                margin: const EdgeInsets.only(right: 14),
                padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 5),
                decoration: BoxDecoration(
                  color: state.isOnline
                      ? const Color(0xFF10B981).withValues(alpha: 0.2)
                      : const Color(0xFFF59E0B).withValues(alpha: 0.2),
                  borderRadius: BorderRadius.circular(999),
                  border: Border.all(
                    color: state.isOnline ? const Color(0xFF10B981) : const Color(0xFFF59E0B),
                  ),
                ),
                child: Text(
                  state.isOnline ? '● CANLI' : '● ÖNBELLEK',
                  style: TextStyle(
                    fontSize: 11,
                    fontWeight: FontWeight.bold,
                    color: state.isOnline ? const Color(0xFF34D399) : const Color(0xFFFBBF24),
                  ),
                ),
              ),
            ],
          ),
          body: pages[_selectedIndex],
          bottomNavigationBar: NavigationBar(
            backgroundColor: const Color(0xFF0B1324),
            indicatorColor: const Color(0xFF00E5FF).withValues(alpha: 0.2),
            selectedIndex: _selectedIndex,
            onDestinationSelected: (idx) => setState(() => _selectedIndex = idx),
            destinations: const [
              NavigationDestination(
                icon: Icon(Icons.live_tv_outlined),
                selectedIcon: Icon(Icons.live_tv, color: Color(0xFF00E5FF)),
                label: 'Canlı Yayın',
              ),
              NavigationDestination(
                icon: Icon(Icons.notifications_active_outlined),
                selectedIcon: Icon(Icons.notifications_active, color: Color(0xFF00E5FF)),
                label: 'İhlaller',
              ),
              NavigationDestination(
                icon: Icon(Icons.tune_outlined),
                selectedIcon: Icon(Icons.tune, color: Color(0xFF00E5FF)),
                label: 'Nöbet & Kamera',
              ),
            ],
          ),
        );
      },
    );
  }
}

class _LiveMonitorTab extends StatefulWidget {
  final GokboruState state;
  const _LiveMonitorTab({required this.state});

  @override
  State<_LiveMonitorTab> createState() => _LiveMonitorTabState();
}

class _LiveMonitorTabState extends State<_LiveMonitorTab> {
  Timer? _snapTimer;
  int _snapTick = 0;

  @override
  void initState() {
    super.initState();
    _snapTimer = Timer.periodic(const Duration(milliseconds: 600), (_) {
      if (mounted && widget.state.isOnline) {
        setState(() => _snapTick++);
      }
    });
  }

  @override
  void dispose() {
    _snapTimer?.cancel();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final state = widget.state;
    final authorized = state.authorizedEvents;
    final confirmedCount = authorized.where((e) => e.status == 'confirmed' || e.status == 'dispatched').length;
    final primaryCam = state.authorizedCameras.isNotEmpty ? state.authorizedCameras.first : 'CAM-01';
    final snapUrl = '${state.serverUrl}/api/snapshot.jpg?t=$_snapTick';

    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        Card(
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  mainAxisAlignment: MainAxisAlignment.spaceBetween,
                  children: [
                    Expanded(
                      child: Text(
                        state.streamSource.isNotEmpty
                            ? '$primaryCam • ${state.streamSource}'
                            : '$primaryCam • Ana Akış',
                        overflow: TextOverflow.ellipsis,
                        style: const TextStyle(fontWeight: FontWeight.bold),
                      ),
                    ),
                    const SizedBox(width: 8),
                    Text(
                      state.isOnline
                          ? '${state.liveFps.toStringAsFixed(1)} FPS • Canlı'
                          : 'Sunucu Bekleniyor',
                      style: const TextStyle(fontSize: 12, color: Color(0xFF00E5FF)),
                    ),
                  ],
                ),
                const SizedBox(height: 12),
                ClipRRect(
                  borderRadius: BorderRadius.circular(10),
                  child: Container(
                    height: 200,
                    width: double.infinity,
                    decoration: BoxDecoration(
                      color: const Color(0xFF080D1A),
                      borderRadius: BorderRadius.circular(10),
                      border: Border.all(color: const Color(0xFF223861)),
                    ),
                    child: state.isOnline
                        ? Image.network(
                            snapUrl,
                            fit: BoxFit.contain,
                            gaplessPlayback: true,
                            errorBuilder: (_, _, _) => _livePlaceholder(state),
                          )
                        : _livePlaceholder(state),
                  ),
                ),
              ],
            ),
          ),
        ),
        const SizedBox(height: 12),
        Row(
          children: [
            Expanded(
              child: _StatCard(title: 'Yetkili Olay', value: '${authorized.length}'),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: _StatCard(title: 'Onaylı İhlal', value: '$confirmedCount'),
            ),
          ],
        ),
        if (state.pendingSyncCount > 0) ...[
          const SizedBox(height: 12),
          Card(
            child: ListTile(
              leading: const Icon(Icons.cloud_upload_outlined, color: Color(0xFFFBBF24)),
              title: Text('${state.pendingSyncCount} işlem senkronizasyon bekliyor'),
              subtitle: const Text('İnternet geldiğinde otomatik gönderilir', style: TextStyle(fontSize: 12)),
              trailing: TextButton(
                onPressed: () => context.read<GokboruBloc>().add(SyncOfflineQueueEvent()),
                child: const Text('Dene'),
              ),
            ),
          ),
        ],
      ],
    );
  }

  Widget _livePlaceholder(GokboruState state) {
    return Column(
      mainAxisAlignment: MainAxisAlignment.center,
      children: [
        const Icon(Icons.videocam_rounded, size: 42, color: Color(0xFF00E5FF)),
        const SizedBox(height: 8),
        Text(
          state.isOnline
              ? (state.connectionMsg.isNotEmpty ? state.connectionMsg : 'Canlı Telemetri Bağlantısı Kuruldu')
              : 'gokboru_panel.py başlatıldığında yayın bağlanır',
          style: const TextStyle(fontSize: 13, color: Color(0xFF94A3B8)),
          textAlign: TextAlign.center,
        ),
      ],
    );
  }
}

class _StatCard extends StatelessWidget {
  final String title;
  final String value;
  const _StatCard({required this.title, required this.value});

  @override
  Widget build(BuildContext context) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(title, style: const TextStyle(color: Color(0xFF94A3B8), fontSize: 12)),
            const SizedBox(height: 6),
            Text(value, style: const TextStyle(fontSize: 22, fontWeight: FontWeight.w800, color: Color(0xFF00E5FF))),
          ],
        ),
      ),
    );
  }
}

class _ViolationsTimelineTab extends StatefulWidget {
  final GokboruState state;
  const _ViolationsTimelineTab({required this.state});

  @override
  State<_ViolationsTimelineTab> createState() => _ViolationsTimelineTabState();
}

class _ViolationsTimelineTabState extends State<_ViolationsTimelineTab> {
  final ScrollController _scrollController = ScrollController();

  @override
  void initState() {
    super.initState();
    _scrollController.addListener(_onScroll);
  }

  void _onScroll() {
    if (!_scrollController.hasClients) return;
    final maxScroll = _scrollController.position.maxScrollExtent;
    final currentScroll = _scrollController.position.pixels;
    if (currentScroll >= maxScroll - 120) {
      context.read<GokboruBloc>().add(LoadMoreViolationsEvent());
    }
  }

  @override
  void dispose() {
    _scrollController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final cameras = ['TÜMÜ', ...widget.state.authorizedCameras];
    final items = widget.state.filteredEvents;

    return Column(
      children: [
        SingleChildScrollView(
          scrollDirection: Axis.horizontal,
          padding: const EdgeInsets.fromLTRB(16, 12, 16, 4),
          child: Row(
            children: cameras.map((cam) {
              final selected = widget.state.selectedCamera == cam;
              return Padding(
                padding: const EdgeInsets.only(right: 8),
                child: ChoiceChip(
                  label: Text(cam),
                  selected: selected,
                  onSelected: (_) => context.read<GokboruBloc>().add(FilterCameraEvent(cam)),
                ),
              );
            }).toList(),
          ),
        ),
        Expanded(
          child: RefreshIndicator(
            onRefresh: () async => context.read<GokboruBloc>().add(LoadDashboardEvent()),
            child: ListView.builder(
              controller: _scrollController,
              padding: const EdgeInsets.all(16),
              itemCount: items.length + (widget.state.isLoadingMore ? 1 : 0),
              itemBuilder: (context, index) {
                if (index == items.length) {
                  return const Padding(
                    padding: EdgeInsets.symmetric(vertical: 16),
                    child: Center(child: CircularProgressIndicator()),
                  );
                }
                return _ViolationCard(event: items[index]);
              },
            ),
          ),
        ),
      ],
    );
  }
}

class _ViolationCard extends StatelessWidget {
  final ViolationEvent event;
  const _ViolationCard({required this.event});

  @override
  Widget build(BuildContext context) {
    final pct = (event.confidence * 100).toStringAsFixed(0);
    return Card(
      margin: const EdgeInsets.only(bottom: 12),
      child: InkWell(
        borderRadius: BorderRadius.circular(12),
        onTap: () {
          Navigator.of(context).push(
            MaterialPageRoute(builder: (_) => ViolationDetailScreen(event: event)),
          );
        },
        child: Padding(
          padding: const EdgeInsets.all(14),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  Expanded(
                    child: Text(
                      '${event.cameraId} • ${event.cameraName}',
                      style: const TextStyle(fontWeight: FontWeight.bold),
                    ),
                  ),
                  Container(
                    padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
                    decoration: BoxDecoration(
                      color: const Color(0xFFEF4444).withValues(alpha: 0.2),
                      borderRadius: BorderRadius.circular(6),
                    ),
                    child: Text('%$pct Güven', style: const TextStyle(color: Color(0xFFF87171), fontSize: 11)),
                  ),
                ],
              ),
              const SizedBox(height: 6),
              Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  Text('Zaman: ${event.timestamp}', style: const TextStyle(color: Color(0xFF94A3B8), fontSize: 12)),
                  const Text('Detay & Yayın →', style: TextStyle(color: Color(0xFF00E5FF), fontSize: 12)),
                ],
              ),
              const SizedBox(height: 10),
              Row(
                children: [
                  Expanded(
                    child: OutlinedButton(
                      onPressed: () => context.read<GokboruBloc>().add(VerifyViolationEvent(event.id, 'false_alarm')),
                      child: Text(event.status == 'false_alarm' ? '✓ Yanlış Alarm' : 'Yanlış Alarm'),
                    ),
                  ),
                  const SizedBox(width: 10),
                  Expanded(
                    child: FilledButton(
                      onPressed: () => context.read<GokboruBloc>().add(VerifyViolationEvent(event.id, 'confirmed')),
                      child: Text(
                        event.status == 'dispatched'
                            ? '✓ Devriyede'
                            : (event.status == 'confirmed' ? '✓ Onaylandı' : 'İhlali Doğrula'),
                      ),
                    ),
                  ),
                ],
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _DutyAndCameraTab extends StatefulWidget {
  final GokboruState state;
  const _DutyAndCameraTab({required this.state});

  @override
  State<_DutyAndCameraTab> createState() => _DutyAndCameraTabState();
}

class _DutyAndCameraTabState extends State<_DutyAndCameraTab> {
  late final TextEditingController _urlController;

  @override
  void initState() {
    super.initState();
    _urlController = TextEditingController(text: widget.state.serverUrl);
  }

  @override
  void dispose() {
    _urlController.dispose();
    super.dispose();
  }

  Future<void> _pickTime({required bool isStart}) async {
    final raw = isStart ? widget.state.quietStart : widget.state.quietEnd;
    final parts = raw.split(':');
    final initial = TimeOfDay(
      hour: int.tryParse(parts[0]) ?? 22,
      minute: int.tryParse(parts[1]) ?? 0,
    );
    final picked = await showTimePicker(context: context, initialTime: initial);
    if (picked == null || !mounted) return;
    final formatted = '${picked.hour.toString().padLeft(2, '0')}:${picked.minute.toString().padLeft(2, '0')}';

    context.read<GokboruBloc>().add(UpdateQuietHoursEvent(
      enabled: widget.state.quietHoursEnabled,
      start: isStart ? formatted : widget.state.quietStart,
      end: isStart ? widget.state.quietEnd : formatted,
    ));
  }

  @override
  Widget build(BuildContext context) {
    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        // İP 6.2 & 6.3 Test Aracı
        Card(
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text('Kilit Ekranı Bildirim & Deep-Link Testi', style: TextStyle(fontWeight: FontWeight.bold)),
                const SizedBox(height: 4),
                const Text(
                  'BigPictureStyle fotoğraflı bildirimi tetikler; üst bildirim çubuğundan dokununca doğrudan detay ve canlı yayına gider.',
                  style: TextStyle(fontSize: 12, color: Color(0xFF94A3B8)),
                ),
                const SizedBox(height: 10),
                SizedBox(
                  width: double.infinity,
                  child: FilledButton.icon(
                    onPressed: () {
                      context.read<GokboruBloc>().add(TriggerTestNotificationEvent());
                    },
                    icon: const Icon(Icons.notifications_active),
                    label: const Text('Fotoğraflı İhlal Bildirimi Gönder'),
                  ),
                ),
              ],
            ),
          ),
        ),
        const SizedBox(height: 12),

        // İP 6.5: Yetkili Kameralar
        Card(
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text('Yetkili Kameralar (İP 6.5)', style: TextStyle(fontWeight: FontWeight.bold)),
                const SizedBox(height: 4),
                const Text(
                  'Yalnızca seçili kameraların ihlal kayıtları ve bildirimleri gösterilir.',
                  style: TextStyle(fontSize: 12, color: Color(0xFF94A3B8)),
                ),
                const SizedBox(height: 8),
                ...GokboruRepository.availableCameras.map((cam) {
                  final isChecked = widget.state.authorizedCameras.contains(cam);
                  return CheckboxListTile(
                    contentPadding: EdgeInsets.zero,
                    title: Text(cam),
                    value: isChecked,
                    onChanged: (_) => context.read<GokboruBloc>().add(ToggleAuthorizedCameraEvent(cam)),
                  );
                }),
              ],
            ),
          ),
        ),
        const SizedBox(height: 12),

        // İP 6.5: Nöbet / Sessiz Mod Saatleri
        Card(
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                SwitchListTile(
                  contentPadding: EdgeInsets.zero,
                  title: const Text('Sessiz Mod / Nöbet Dışı Saatler', style: TextStyle(fontWeight: FontWeight.bold)),
                  subtitle: const Text('Belirlenen aralıkta kilit ekranı bildirimleri susturulur', style: TextStyle(fontSize: 12)),
                  value: widget.state.quietHoursEnabled,
                  onChanged: (val) => context.read<GokboruBloc>().add(
                    UpdateQuietHoursEvent(
                      enabled: val,
                      start: widget.state.quietStart,
                      end: widget.state.quietEnd,
                    ),
                  ),
                ),
                const SizedBox(height: 8),
                Row(
                  children: [
                    Expanded(
                      child: OutlinedButton.icon(
                        onPressed: () => _pickTime(isStart: true),
                        icon: const Icon(Icons.access_time, size: 18),
                        label: Text('Başlangıç: ${widget.state.quietStart}'),
                      ),
                    ),
                    const SizedBox(width: 10),
                    Expanded(
                      child: OutlinedButton.icon(
                        onPressed: () => _pickTime(isStart: false),
                        icon: const Icon(Icons.access_time, size: 18),
                        label: Text('Bitiş: ${widget.state.quietEnd}'),
                      ),
                    ),
                  ],
                ),
              ],
            ),
          ),
        ),
        const SizedBox(height: 12),

        // Backend Sunucu Adresi
        Card(
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text('Backend Sunucu Adresi (gokboru_panel.py)', style: TextStyle(fontWeight: FontWeight.bold)),
                const SizedBox(height: 8),
                TextField(
                  controller: _urlController,
                  decoration: const InputDecoration(
                    border: OutlineInputBorder(),
                    hintText: 'http://10.0.2.2:8000',
                  ),
                ),
                const SizedBox(height: 10),
                SizedBox(
                  width: double.infinity,
                  child: FilledButton(
                    onPressed: () {
                      context.read<GokboruBloc>().add(UpdateServerUrlEvent(_urlController.text));
                      ScaffoldMessenger.of(context).showSnackBar(
                        const SnackBar(content: Text('Sunucu adresi kaydedildi ve bağlantı yenilendi.')),
                      );
                    },
                    child: const Text('Kaydet ve Bağlan'),
                  ),
                ),
              ],
            ),
          ),
        ),
      ],
    );
  }
}