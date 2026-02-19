import type { PendingChange } from '../stores/offline';

export interface SyncResult {
  success: boolean;
  changeId: string;
  error?: string;
}

export interface SyncSummary {
  total: number;
  successful: number;
  failed: number;
  results: SyncResult[];
}

export interface QueueChangeOptions {
  /** Type of operation */
  type: 'create' | 'update' | 'delete';
  /** API endpoint to call */
  endpoint: string;
  /** HTTP method */
  method: 'POST' | 'PUT' | 'PATCH' | 'DELETE';
  /** Request payload */
  payload: Record<string, unknown>;
  /** Maximum retry attempts (default: 3) */
  maxRetries?: number;
}

/**
 * Base delay for exponential backoff in milliseconds
 */
const BASE_RETRY_DELAY = 1000;

/**
 * Maximum delay between retries (cap for exponential backoff)
 */
const MAX_RETRY_DELAY = 30000;

/**
 * Calculate exponential backoff delay with jitter
 * @param retryCount - Current retry attempt number
 * @returns Delay in milliseconds
 */
function calculateBackoffDelay(retryCount: number): number {
  // Exponential backoff: 1s, 2s, 4s, 8s, etc.
  const exponentialDelay = BASE_RETRY_DELAY * Math.pow(2, retryCount);
  // Add jitter (0-25% of delay) to prevent thundering herd
  const jitter = Math.random() * 0.25 * exponentialDelay;
  // Cap at maximum delay
  return Math.min(exponentialDelay + jitter, MAX_RETRY_DELAY);
}

/**
 * Composable for managing offline data synchronization
 * Provides queue management, retry logic with exponential backoff,
 * and automatic sync on network reconnection
 */
export const useOfflineSync = () => {
  const toast = useCustomToast();
  const offlineStore = useOfflineStore();
  const network = useNetwork();

  // Track if auto-sync is enabled
  const autoSyncEnabled = useState<boolean>('offlineSyncAutoEnabled', () => true);

  // Track network status watcher
  const isWatching = useState<boolean>('offlineSyncWatching', () => false);

  /**
   * Queue a change for later synchronization
   * @param options - Change options including endpoint, method, and payload
   * @returns The ID of the queued change, or null if queue is full
   */
  const queueChange = (options: QueueChangeOptions): string | null => {
    const changeId = offlineStore.addPendingChange({
      type: options.type,
      endpoint: options.endpoint,
      method: options.method,
      payload: options.payload,
      maxRetries: options.maxRetries ?? 3,
    });

    if (!changeId) {
      toast.add({
        title: 'Queue Full',
        description: 'Unable to save change. Please sync pending changes first.',
        color: 'yellow',
      });
      return null;
    }

    return changeId;
  };

  /**
   * Execute a single pending change
   * @param change - The pending change to execute
   * @returns Result of the sync attempt
   */
  const executeSingleChange = async (change: PendingChange): Promise<SyncResult> => {
    try {
      const authStore = useAuthStore();

      const headers: Record<string, string> = {
        'Content-Type': 'application/json',
      };

      if (authStore.access) {
        headers['Authorization'] = `Bearer ${authStore.access}`;
      }

      const response = await fetch(change.endpoint, {
        method: change.method,
        headers,
        body: change.method !== 'DELETE' ? JSON.stringify(change.payload) : undefined,
      });

      if (response.ok) {
        // Remove successful change from queue
        offlineStore.removePendingChange(change.id);
        return { success: true, changeId: change.id };
      }

      // Handle conflict (409) - remove from queue as per spec "last-write-wins"
      if (response.status === 409) {
        offlineStore.removePendingChange(change.id);
        return {
          success: false,
          changeId: change.id,
          error: 'Conflict detected - change discarded (server data is newer)',
        };
      }

      // Other errors - increment retry count
      offlineStore.incrementRetryCount(change.id);
      return {
        success: false,
        changeId: change.id,
        error: `Request failed with status ${response.status}`,
      };
    } catch (error) {
      // Network or other error - increment retry count
      offlineStore.incrementRetryCount(change.id);
      return {
        success: false,
        changeId: change.id,
        error: error instanceof Error ? error.message : 'Unknown error occurred',
      };
    }
  };

  /**
   * Sync all pending changes with retry logic and exponential backoff
   * Changes are processed in chronological order (oldest first)
   * @returns Summary of sync results
   */
  const syncPendingChanges = async (): Promise<SyncSummary> => {
    // Check if we can sync
    if (!offlineStore.canSync) {
      return {
        total: 0,
        successful: 0,
        failed: 0,
        results: [],
      };
    }

    // Check if there are changes to sync
    if (!offlineStore.hasPendingChanges) {
      return {
        total: 0,
        successful: 0,
        failed: 0,
        results: [],
      };
    }

    offlineStore.setSyncInProgress(true);
    offlineStore.setLastSyncError(null);

    const results: SyncResult[] = [];
    let successful = 0;
    let failed = 0;

    // Get changes sorted by timestamp (oldest first)
    const changesToSync = offlineStore.sortedPendingChanges;
    const total = changesToSync.length;

    for (const change of changesToSync) {
      // Check if we're still online before each request
      if (!network.isOnline.value) {
        offlineStore.setLastSyncError('Network disconnected during sync');
        break;
      }

      // Skip changes that have exceeded max retries
      if (change.retryCount >= change.maxRetries) {
        continue;
      }

      // Apply exponential backoff if this is a retry
      if (change.retryCount > 0) {
        const delay = calculateBackoffDelay(change.retryCount);
        await new Promise((resolve) => setTimeout(resolve, delay));
      }

      const result = await executeSingleChange(change);
      results.push(result);

      if (result.success) {
        successful++;
      } else {
        failed++;
      }
    }

    // Clean up failed changes that exceeded retries
    const removedCount = offlineStore.removeFailedChanges();
    if (removedCount > 0) {
      toast.add({
        title: 'Sync Warning',
        description: `${removedCount} change(s) could not be synced after multiple attempts.`,
        color: 'yellow',
      });
    }

    // Update sync timestamp
    offlineStore.updateLastSyncTimestamp();
    offlineStore.setSyncInProgress(false);

    // Show summary toast if there were changes
    if (total > 0) {
      if (failed === 0) {
        toast.add({
          title: 'Sync Complete',
          description: `Successfully synced ${successful} change(s).`,
          color: 'green',
        });
      } else {
        toast.add({
          title: 'Sync Partially Complete',
          description: `Synced ${successful} of ${total} change(s). ${failed} failed.`,
          color: 'yellow',
        });
      }
    }

    return {
      total,
      successful,
      failed,
      results,
    };
  };

  /**
   * Force retry a specific failed change
   * @param changeId - ID of the change to retry
   * @returns Result of the retry attempt
   */
  const retryChange = async (changeId: string): Promise<SyncResult | null> => {
    const change = offlineStore.getPendingChangeById(changeId);

    if (!change) {
      return null;
    }

    if (!network.isOnline.value) {
      return {
        success: false,
        changeId,
        error: 'Cannot retry while offline',
      };
    }

    return await executeSingleChange(change);
  };

  /**
   * Cancel a pending change (remove from queue)
   * @param changeId - ID of the change to cancel
   * @returns Whether the change was found and removed
   */
  const cancelChange = (changeId: string): boolean => {
    return offlineStore.removePendingChange(changeId);
  };

  /**
   * Clear all pending changes (use with caution)
   */
  const clearAllChanges = (): void => {
    offlineStore.clearPendingChanges();
    toast.add({
      title: 'Queue Cleared',
      description: 'All pending changes have been removed.',
      color: 'blue',
    });
  };

  /**
   * Handle network reconnection - auto-sync if enabled
   */
  const handleReconnection = async (): Promise<void> => {
    if (autoSyncEnabled.value && offlineStore.hasPendingChanges) {
      // Small delay to ensure connection is stable
      await new Promise((resolve) => setTimeout(resolve, 1000));

      // Verify still online before syncing
      if (network.isOnline.value) {
        await syncPendingChanges();
      }
    }
  };

  /**
   * Start watching for network changes to enable auto-sync
   * Should be called when the app initializes
   */
  const startWatching = (): void => {
    if (isWatching.value) {
      return;
    }

    // Watch for network status changes
    watch(
      () => network.isOnline.value,
      async (isOnline, wasOnline) => {
        // Update offline store's online status
        offlineStore.setOnlineStatus(isOnline);

        // Trigger sync on reconnection (was offline, now online)
        if (isOnline && wasOnline === false) {
          await handleReconnection();
        }
      },
      { immediate: true }
    );

    isWatching.value = true;
  };

  /**
   * Enable or disable auto-sync on reconnection
   * @param enabled - Whether to enable auto-sync
   */
  const setAutoSync = (enabled: boolean): void => {
    autoSyncEnabled.value = enabled;
  };

  /**
   * Get the current sync status
   */
  const getSyncStatus = () => {
    return {
      isOnline: network.isOnline.value,
      hasPendingChanges: offlineStore.hasPendingChanges,
      pendingCount: offlineStore.pendingChangeCount,
      syncInProgress: offlineStore.syncInProgress,
      lastSyncTimestamp: offlineStore.lastSyncTimestamp,
      lastSyncError: offlineStore.lastSyncError,
      autoSyncEnabled: autoSyncEnabled.value,
      isQueueFull: offlineStore.isQueueFull,
    };
  };

  return {
    // Queue management
    queueChange,
    cancelChange,
    clearAllChanges,
    retryChange,

    // Sync operations
    syncPendingChanges,

    // Auto-sync control
    startWatching,
    setAutoSync,
    autoSyncEnabled: computed(() => autoSyncEnabled.value),

    // Status
    getSyncStatus,

    // Direct store access for advanced usage
    pendingChanges: computed(() => offlineStore.sortedPendingChanges),
    hasPendingChanges: computed(() => offlineStore.hasPendingChanges),
    pendingCount: computed(() => offlineStore.pendingChangeCount),
    syncInProgress: computed(() => offlineStore.syncInProgress),
    lastSyncTimestamp: computed(() => offlineStore.lastSyncTimestamp),
    lastSyncError: computed(() => offlineStore.lastSyncError),
    isQueueFull: computed(() => offlineStore.isQueueFull),
    canSync: computed(() => offlineStore.canSync),
  };
};
