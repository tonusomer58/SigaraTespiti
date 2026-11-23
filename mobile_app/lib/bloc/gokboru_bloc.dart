import 'dart:async';
import 'dart:convert';
import 'package:connectivity_plus/connectivity_plus.dart';
import 'package:equatable/equatable.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:web_socket_channel/web_socket_channel.dart';
import '../models/violation_event.dart';
import '../services/gokboru_repository.dart';
import '../services/notification_service.dart';

abstract class GokboruEvent extends Equatable {
  const GokboruEvent();
  @override
  List<Object?> get props => [];
}

class LoadDashboardEvent extends GokboruEvent {}

class LoadMoreViolationsEvent extends GokboruEvent {}

class FilterCameraEvent extends GokboruEvent {
  final String cameraId;
  const FilterCameraEvent(this.cameraId);
  @override
  List<Object?> get props => [cameraId];
}

class ToggleAuthorizedCameraEvent extends GokboruEvent {
  final String cameraId;
  const ToggleAuthorizedCameraEvent(this.cameraId);
  @override
  List<Object?> get props => [cameraId];
}

class UpdateQuietHoursEvent extends GokboruEvent {
  final bool enabled;
  final String start;
  final String end;
  const UpdateQuietHoursEvent({required this.enabled, required this.start, required this.end});
  @override
  List<Object?> get props => [enabled, start, end];
}

class VerifyViolationEvent extends GokboruEvent {
  final String eventId;
  final String status;
  const VerifyViolationEvent(this.eventId, this.status);
  @override
  List<Object?> get props => [eventId, status];
}

class SyncOfflineQueueEvent extends GokboruEvent {}

class UpdateServerUrlEvent extends GokboruEvent {
  final String newUrl;
  const UpdateServerUrlEvent(this.newUrl);
  @override
  List<Object?> get props => [newUrl];
}

class TriggerTestNotificationEvent extends GokboruEvent {}

class _IncomingWsViolationEvent extends GokboruEvent {
  final ViolationEvent event;
  const _IncomingWsViolationEvent(this.event);
  @override
  List<Object?> get props => [event];
}

class _IncomingWsTelemetryEvent extends GokboruEvent {
  final double fps;
  final String source;
  final String connectionMsg;
  const _IncomingWsTelemetryEvent({
    required this.fps,
    required this.source,
    required this.connectionMsg,
  });
  @override
  List<Object?> get props => [fps, source, connectionMsg];
}

class _IncomingWsUpdateEvent extends GokboruEvent {
  final ViolationEvent event;
  const _IncomingWsUpdateEvent(this.event);
  @override
  List<Object?> get props => [event];
}

class _IncomingWsClipReadyEvent extends GokboruEvent {
  final String alertId;
  final String clipUrl;
  const _IncomingWsClipReadyEvent(this.alertId, this.clipUrl);
  @override
  List<Object?> get props => [alertId, clipUrl];
}

class GokboruState extends Equatable {
  final bool isLoading;
  final bool isLoadingMore;
  final bool hasMore;
  final int currentPage;
  final bool isOnline;
  final double liveFps;
  final String streamSource;
  final String connectionMsg;
  final String serverUrl;
  final String selectedCamera;
  final List<String> authorizedCameras;
  final List<ViolationEvent> allEvents;
  final bool quietHoursEnabled;
  final String quietStart;
  final String quietEnd;
  final int pendingSyncCount;

  const GokboruState({
    this.isLoading = true,
    this.isLoadingMore = false,
    this.hasMore = true,
    this.currentPage = 1,
    this.isOnline = false,
    this.liveFps = 0.0,
    this.streamSource = '',
    this.connectionMsg = '',
    this.serverUrl = 'http://10.0.2.2:8000',
    this.selectedCamera = 'TÜMÜ',
    this.authorizedCameras = const ['CAM-01', 'CAM-02', 'CAM-03'],
    this.allEvents = const [],
    this.quietHoursEnabled = false,
    this.quietStart = '22:00',
    this.quietEnd = '07:00',
    this.pendingSyncCount = 0,
  });

  List<ViolationEvent> get authorizedEvents {
    return allEvents.where((e) => authorizedCameras.contains(e.cameraId)).toList();
  }

  List<ViolationEvent> get filteredEvents {
    final baseList = authorizedEvents;
    if (selectedCamera == 'TÜMÜ') return baseList;
    return baseList.where((e) => e.cameraId == selectedCamera).toList();
  }

  GokboruState copyWith({
    bool? isLoading,
    bool? isLoadingMore,
    bool? hasMore,
    int? currentPage,
    bool? isOnline,
    double? liveFps,
    String? streamSource,
    String? connectionMsg,
    String? serverUrl,
    String? selectedCamera,
    List<String>? authorizedCameras,
    List<ViolationEvent>? allEvents,
    bool? quietHoursEnabled,
    String? quietStart,
    String? quietEnd,
    int? pendingSyncCount,
  }) {
    return GokboruState(
      isLoading: isLoading ?? this.isLoading,
      isLoadingMore: isLoadingMore ?? this.isLoadingMore,
      hasMore: hasMore ?? this.hasMore,
      currentPage: currentPage ?? this.currentPage,
      isOnline: isOnline ?? this.isOnline,
      liveFps: liveFps ?? this.liveFps,
      streamSource: streamSource ?? this.streamSource,
      connectionMsg: connectionMsg ?? this.connectionMsg,
      serverUrl: serverUrl ?? this.serverUrl,
      selectedCamera: selectedCamera ?? this.selectedCamera,
      authorizedCameras: authorizedCameras ?? this.authorizedCameras,
      allEvents: allEvents ?? this.allEvents,
      quietHoursEnabled: quietHoursEnabled ?? this.quietHoursEnabled,
      quietStart: quietStart ?? this.quietStart,
      quietEnd: quietEnd ?? this.quietEnd,
      pendingSyncCount: pendingSyncCount ?? this.pendingSyncCount,
    );
  }

  @override
  List<Object?> get props => [
    isLoading,
    isLoadingMore,
    hasMore,
    currentPage,
    isOnline,
    liveFps,
    streamSource,
    connectionMsg,
    serverUrl,
    selectedCamera,
    authorizedCameras,
    allEvents,
    quietHoursEnabled,
    quietStart,
    quietEnd,
    pendingSyncCount,
  ];
}

class GokboruBloc extends Bloc<GokboruEvent, GokboruState> {
  final GokboruRepository repository;
  WebSocketChannel? _wsChannel;
  StreamSubscription? _wsSub;
  StreamSubscription<List<ConnectivityResult>>? _connectivitySub;

  GokboruBloc({required this.repository})
      : super(GokboruState(
    serverUrl: repository.getServerUrl(),
    authorizedCameras: repository.getAuthorizedCameras(),
    quietHoursEnabled: repository.getQuietHoursSettings()['enabled'] == true,
    quietStart: repository.getQuietHoursSettings()['start'].toString(),
    quietEnd: repository.getQuietHoursSettings()['end'].toString(),
    pendingSyncCount: repository.getPendingSyncCount(),
  )) {
    on<LoadDashboardEvent>(_onLoadDashboard);
    on<LoadMoreViolationsEvent>(_onLoadMore);
    on<FilterCameraEvent>((event, emit) => emit(state.copyWith(selectedCamera: event.cameraId)));
    on<ToggleAuthorizedCameraEvent>(_onToggleAuthorizedCamera);
    on<UpdateQuietHoursEvent>(_onUpdateQuietHours);
    on<VerifyViolationEvent>(_onVerifyViolation);
    on<SyncOfflineQueueEvent>(_onSyncOfflineQueue);
    on<UpdateServerUrlEvent>(_onUpdateServerUrl);
    on<TriggerTestNotificationEvent>(_onTriggerTestNotification);
    on<_IncomingWsViolationEvent>(_onIncomingWsEvent);
    on<_IncomingWsTelemetryEvent>(_onIncomingTelemetryEvent);
    on<_IncomingWsUpdateEvent>(_onIncomingUpdateEvent);
    on<_IncomingWsClipReadyEvent>(_onIncomingClipReadyEvent);

    // İP 6.6: Kör noktalarda internet gidip geldiğinde otomatik senkronizasyon
    _connectivitySub = Connectivity().onConnectivityChanged.listen((results) {
      final hasNetwork = results.any((r) => r != ConnectivityResult.none);
      if (hasNetwork) {
        add(SyncOfflineQueueEvent());
        add(LoadDashboardEvent());
      }
    });
  }

  Future<void> _onLoadDashboard(LoadDashboardEvent event, Emitter<GokboruState> emit) async {
    emit(state.copyWith(isLoading: true));
    final result = await repository.fetchViolations(page: 1);
    emit(state.copyWith(
      isLoading: false,
      currentPage: 1,
      hasMore: result.hasMore,
      isOnline: result.isOnline,
      allEvents: result.events,
      serverUrl: repository.getServerUrl(),
      pendingSyncCount: repository.getPendingSyncCount(),
    ));
    _connectWebSocket();
  }

  Future<void> _onLoadMore(LoadMoreViolationsEvent event, Emitter<GokboruState> emit) async {
    if (state.isLoadingMore || !state.hasMore) return;
    emit(state.copyWith(isLoadingMore: true));
    final nextPage = state.currentPage + 1;
    final result = await repository.fetchViolations(page: nextPage);

    final existingIds = state.allEvents.map((e) => e.id).toSet();
    final newUnique = result.events.where((e) => !existingIds.contains(e.id)).toList();
    final combined = [...state.allEvents, ...newUnique];
    await repository.cacheEvents(combined);

    emit(state.copyWith(
      isLoadingMore: false,
      currentPage: nextPage,
      hasMore: result.hasMore && newUnique.isNotEmpty,
      isOnline: result.isOnline,
      allEvents: combined,
      pendingSyncCount: repository.getPendingSyncCount(),
    ));
  }

  Future<void> _onToggleAuthorizedCamera(
      ToggleAuthorizedCameraEvent event,
      Emitter<GokboruState> emit,
      ) async {
    final current = List<String>.from(state.authorizedCameras);
    if (current.contains(event.cameraId)) {
      if (current.length == 1) return;
      current.remove(event.cameraId);
    } else {
      current.add(event.cameraId);
    }
    await repository.saveAuthorizedCameras(current);
    final nextSelected = (state.selectedCamera != 'TÜMÜ' && !current.contains(state.selectedCamera))
        ? 'TÜMÜ'
        : state.selectedCamera;
    emit(state.copyWith(authorizedCameras: current, selectedCamera: nextSelected));
  }

  Future<void> _onUpdateQuietHours(
      UpdateQuietHoursEvent event,
      Emitter<GokboruState> emit,
      ) async {
    await repository.saveQuietHoursSettings(
      enabled: event.enabled,
      start: event.start,
      end: event.end,
    );
    emit(state.copyWith(
      quietHoursEnabled: event.enabled,
      quietStart: event.start,
      quietEnd: event.end,
    ));
  }

  void _connectWebSocket() {
    _wsSub?.cancel();
    _wsChannel?.sink.close();
    try {
      final baseUrl = repository.getServerUrl();
      final wsUrl = baseUrl.replaceFirst('http', 'ws');
      _wsChannel = WebSocketChannel.connect(Uri.parse('$wsUrl/ws'));
      _wsSub = _wsChannel!.stream.listen(
            (raw) {
          final decoded = jsonDecode(raw.toString());
          if (decoded is! Map<String, dynamic>) return;
          final msgType = decoded['type']?.toString();
          if (msgType == 'telemetry') {
            add(_IncomingWsTelemetryEvent(
              fps: double.tryParse((decoded['fps'] ?? 0).toString()) ?? 0.0,
              source: (decoded['source'] ?? '').toString(),
              connectionMsg: (decoded['connection_msg'] ?? '').toString(),
            ));
          } else if (msgType == 'violation') {
            final evPayload = decoded['event'];
            if (evPayload is Map) {
              add(_IncomingWsViolationEvent(
                ViolationEvent.fromJson(Map<String, dynamic>.from(evPayload), baseUrl: baseUrl),
              ));
            }
          } else if (msgType == 'violation_updated') {
            final evPayload = decoded['event'];
            if (evPayload is Map) {
              add(_IncomingWsUpdateEvent(
                ViolationEvent.fromJson(Map<String, dynamic>.from(evPayload), baseUrl: baseUrl),
              ));
            }
          } else if (msgType == 'clip_ready') {
            final alertId = decoded['alert_id']?.toString();
            final resolvedClip = ViolationEvent.resolveMediaUrl(decoded['clip_url']?.toString(), baseUrl: baseUrl);
            if (alertId != null && resolvedClip != null) {
              add(_IncomingWsClipReadyEvent(alertId, resolvedClip));
            }
          } else if (msgType == null && (decoded.containsKey('id') || decoded.containsKey('event_id'))) {
            add(_IncomingWsViolationEvent(ViolationEvent.fromJson(decoded, baseUrl: baseUrl)));
          }
        },
        onError: (_) {},
        onDone: () {},
      );
    } catch (_) {}
  }

  void _onIncomingTelemetryEvent(_IncomingWsTelemetryEvent event, Emitter<GokboruState> emit) {
    emit(state.copyWith(
      isOnline: true,
      liveFps: event.fps,
      streamSource: event.source,
      connectionMsg: event.connectionMsg,
    ));
  }

  Future<void> _onIncomingUpdateEvent(_IncomingWsUpdateEvent event, Emitter<GokboruState> emit) async {
    final updated = state.allEvents
        .map((e) => e.id == event.event.id ? event.event : e)
        .toList();
    await repository.cacheEvents(updated);
    emit(state.copyWith(isOnline: true, allEvents: updated));
  }

  Future<void> _onIncomingClipReadyEvent(_IncomingWsClipReadyEvent event, Emitter<GokboruState> emit) async {
    final updated = state.allEvents
        .map((e) => e.id == event.alertId ? e.copyWith(clipUrl: event.clipUrl) : e)
        .toList();
    await repository.cacheEvents(updated);
    emit(state.copyWith(isOnline: true, allEvents: updated));
  }

  Future<void> _onIncomingWsEvent(_IncomingWsViolationEvent event, Emitter<GokboruState> emit) async {
    await repository.flushSyncQueue();
    final alreadyExists = state.allEvents.any((e) => e.id == event.event.id);
    final updated = alreadyExists
        ? state.allEvents.map((e) => e.id == event.event.id ? event.event : e).toList()
        : [event.event, ...state.allEvents];
    await repository.cacheEvents(updated);
    if (!alreadyExists) {
      await NotificationService.instance.showViolationNotification(event.event);
    }
    emit(state.copyWith(
      isOnline: true,
      allEvents: updated,
      pendingSyncCount: repository.getPendingSyncCount(),
    ));
  }

  Future<void> _onTriggerTestNotification(
      TriggerTestNotificationEvent event,
      Emitter<GokboruState> emit,
      ) async {
    final now = DateTime.now();
    final timeStr =
        '${now.day.toString().padLeft(2, '0')}.${now.month.toString().padLeft(2, '0')}.${now.year} ${now.hour.toString().padLeft(2, '0')}:${now.minute.toString().padLeft(2, '0')}';

    final testEvent = ViolationEvent(
      id: '${now.millisecondsSinceEpoch % 100000}',
      cameraId: state.authorizedCameras.first,
      cameraName: 'Mühendislik Binası Girişi (Canlı Test)',
      timestamp: timeStr,
      confidence: 0.96,
      status: 'new',
    );

    final updated = [testEvent, ...state.allEvents];
    await repository.cacheEvents(updated);
    emit(state.copyWith(allEvents: updated));

    await NotificationService.instance.showViolationNotification(
      testEvent,
      bypassRulesForTest: true,
    );
  }

  Future<void> _onVerifyViolation(VerifyViolationEvent event, Emitter<GokboruState> emit) async {
    final syncedImmediately = await repository.updateEventStatus(event.eventId, event.status);
    final updated = state.allEvents
        .map((e) => e.id == event.eventId ? e.copyWith(status: event.status) : e)
        .toList();
    emit(state.copyWith(
      isOnline: syncedImmediately ? true : state.isOnline,
      allEvents: updated,
      pendingSyncCount: repository.getPendingSyncCount(),
    ));
  }

  Future<void> _onSyncOfflineQueue(SyncOfflineQueueEvent event, Emitter<GokboruState> emit) async {
    await repository.flushSyncQueue();
    emit(state.copyWith(pendingSyncCount: repository.getPendingSyncCount()));
  }

  Future<void> _onUpdateServerUrl(UpdateServerUrlEvent event, Emitter<GokboruState> emit) async {
    await repository.saveServerUrl(event.newUrl);
    add(LoadDashboardEvent());
  }

  @override
  Future<void> close() {
    _connectivitySub?.cancel();
    _wsSub?.cancel();
    _wsChannel?.sink.close();
    return super.close();
  }
}