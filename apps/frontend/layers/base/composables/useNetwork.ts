import { Network } from '@capacitor/network';
import type { ConnectionStatus, ConnectionType } from '@capacitor/network';

export interface NetworkState {
  isOnline: boolean;
  connectionType: ConnectionType;
  isMonitoring: boolean;
}

export const useNetwork = () => {
  const { isNative } = usePlatform();

  // State management
  const state = useState<NetworkState>('networkState', () => ({
    isOnline: true,
    connectionType: 'unknown',
    isMonitoring: false,
  }));

  // Computed properties for convenience
  const isOnline = computed(() => state.value.isOnline);
  const isOffline = computed(() => !state.value.isOnline);
  const connectionType = computed(() => state.value.connectionType);
  const isMonitoring = computed(() => state.value.isMonitoring);

  // Connection type helpers
  const isWifi = computed(() => state.value.connectionType === 'wifi');
  const isCellular = computed(() => state.value.connectionType === 'cellular');

  /**
   * Check current network status
   * Uses Capacitor Network API on native platforms, falls back to navigator.onLine on web
   * @returns Current connection status
   */
  const checkStatus = async (): Promise<ConnectionStatus> => {
    if (isNative.value) {
      try {
        const status = await Network.getStatus();
        state.value.isOnline = status.connected;
        state.value.connectionType = status.connectionType;
        return status;
      } catch (error) {
        // Fallback to assuming online if API fails
        state.value.isOnline = true;
        state.value.connectionType = 'unknown';
        return { connected: true, connectionType: 'unknown' };
      }
    }

    // Web fallback using navigator.onLine
    const connected = typeof navigator !== 'undefined' ? navigator.onLine : true;
    state.value.isOnline = connected;
    state.value.connectionType = connected ? 'wifi' : 'none';
    return { connected, connectionType: connected ? 'wifi' : 'none' };
  };

  /**
   * Start monitoring network status changes
   * On native platforms, uses Capacitor Network API
   * On web, uses online/offline events
   */
  const startMonitoring = async (): Promise<void> => {
    if (state.value.isMonitoring) {
      return;
    }

    // Get initial status
    await checkStatus();

    if (isNative.value) {
      try {
        await Network.addListener('networkStatusChange', (status: ConnectionStatus) => {
          state.value.isOnline = status.connected;
          state.value.connectionType = status.connectionType;
        });
        state.value.isMonitoring = true;
      } catch (error) {
        // Silent fail - monitoring will just be disabled
        state.value.isMonitoring = false;
      }
    } else if (typeof window !== 'undefined') {
      // Web fallback
      window.addEventListener('online', handleOnline);
      window.addEventListener('offline', handleOffline);
      state.value.isMonitoring = true;
    }
  };

  /**
   * Stop monitoring network status changes
   */
  const stopMonitoring = async (): Promise<void> => {
    if (!state.value.isMonitoring) {
      return;
    }

    if (isNative.value) {
      try {
        await Network.removeAllListeners();
      } catch (error) {
        // Silent fail
      }
    } else if (typeof window !== 'undefined') {
      window.removeEventListener('online', handleOnline);
      window.removeEventListener('offline', handleOffline);
    }

    state.value.isMonitoring = false;
  };

  // Web event handlers
  const handleOnline = (): void => {
    state.value.isOnline = true;
    state.value.connectionType = 'wifi';
  };

  const handleOffline = (): void => {
    state.value.isOnline = false;
    state.value.connectionType = 'none';
  };

  /**
   * Get full network information snapshot
   * @returns Complete network state object
   */
  const getNetworkInfo = (): NetworkState => {
    return {
      isOnline: state.value.isOnline,
      connectionType: state.value.connectionType,
      isMonitoring: state.value.isMonitoring,
    };
  };

  return {
    // State
    state,

    // Computed properties
    isOnline,
    isOffline,
    connectionType,
    isMonitoring,
    isWifi,
    isCellular,

    // Methods
    checkStatus,
    startMonitoring,
    stopMonitoring,
    getNetworkInfo,
  };
};
