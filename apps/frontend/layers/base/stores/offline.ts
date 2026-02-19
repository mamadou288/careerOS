import { defineStore } from "pinia";

/**
 * Represents a pending change that needs to be synced when back online
 */
export interface PendingChange {
  /** Unique identifier for this change */
  id: string;
  /** Type of operation: create, update, delete */
  type: "create" | "update" | "delete";
  /** API endpoint to call when syncing */
  endpoint: string;
  /** HTTP method to use */
  method: "POST" | "PUT" | "PATCH" | "DELETE";
  /** Request payload */
  payload: Record<string, unknown>;
  /** Timestamp when the change was queued */
  timestamp: number;
  /** Number of retry attempts made */
  retryCount: number;
  /** Maximum retry attempts before giving up */
  maxRetries: number;
}

/**
 * Maximum number of pending changes to store to prevent memory issues
 * As per spec: "Limit pending changes to 100 items to prevent memory issues"
 */
const MAX_PENDING_CHANGES = 100;

/**
 * Generate a unique ID for pending changes
 */
function generateChangeId(): string {
  return `${Date.now()}-${Math.random().toString(36).substring(2, 9)}`;
}

/**
 * Offline state management store
 * Handles network state tracking, pending changes queue, and sync status
 * Uses persistence to maintain state across app restarts
 */
export const useOfflineStore = defineStore("offline", {
  state: () => {
    return {
      /** Current network connection status */
      isOnline: true,
      /** Queue of changes made while offline that need to be synced */
      pendingChanges: [] as PendingChange[],
      /** Timestamp of last successful sync operation */
      lastSyncTimestamp: null as number | null,
      /** Whether a sync operation is currently in progress */
      syncInProgress: false,
      /** Error from last sync attempt, if any */
      lastSyncError: null as string | null,
    };
  },
  getters: {
    /**
     * Whether there are any pending changes to sync
     */
    hasPendingChanges: (state): boolean => state.pendingChanges.length > 0,

    /**
     * Number of pending changes in the queue
     */
    pendingChangeCount: (state): number => state.pendingChanges.length,

    /**
     * Whether the queue is at maximum capacity
     */
    isQueueFull: (state): boolean =>
      state.pendingChanges.length >= MAX_PENDING_CHANGES,

    /**
     * Get pending changes sorted by timestamp (oldest first)
     */
    sortedPendingChanges: (state): PendingChange[] =>
      [...state.pendingChanges].sort((a, b) => a.timestamp - b.timestamp),

    /**
     * Whether sync can be attempted (online and not already syncing)
     */
    canSync: (state): boolean => state.isOnline && !state.syncInProgress,
  },
  actions: {
    /**
     * Update the online/offline status
     * @param online - Whether the device is online
     */
    setOnlineStatus(online: boolean) {
      this.isOnline = online;
    },

    /**
     * Add a new pending change to the queue
     * Enforces maximum queue size limit
     * @param change - Partial change data (id and timestamp are auto-generated)
     * @returns The ID of the added change, or null if queue is full
     */
    addPendingChange(
      change: Omit<PendingChange, "id" | "timestamp" | "retryCount">
    ): string | null {
      // Enforce queue size limit to prevent memory issues
      if (this.pendingChanges.length >= MAX_PENDING_CHANGES) {
        return null;
      }

      const newChange: PendingChange = {
        ...change,
        id: generateChangeId(),
        timestamp: Date.now(),
        retryCount: 0,
      };

      this.pendingChanges.push(newChange);
      return newChange.id;
    },

    /**
     * Remove a specific pending change by ID
     * @param changeId - ID of the change to remove
     * @returns Whether the change was found and removed
     */
    removePendingChange(changeId: string): boolean {
      const index = this.pendingChanges.findIndex((c) => c.id === changeId);
      if (index !== -1) {
        this.pendingChanges.splice(index, 1);
        return true;
      }
      return false;
    },

    /**
     * Increment the retry count for a specific change
     * @param changeId - ID of the change to update
     * @returns Whether the change was found and updated
     */
    incrementRetryCount(changeId: string): boolean {
      const change = this.pendingChanges.find((c) => c.id === changeId);
      if (change) {
        change.retryCount += 1;
        return true;
      }
      return false;
    },

    /**
     * Remove all changes that have exceeded their max retry count
     * @returns Number of changes removed
     */
    removeFailedChanges(): number {
      const initialCount = this.pendingChanges.length;
      this.pendingChanges = this.pendingChanges.filter(
        (c) => c.retryCount < c.maxRetries
      );
      return initialCount - this.pendingChanges.length;
    },

    /**
     * Clear all pending changes from the queue
     */
    clearPendingChanges() {
      this.pendingChanges = [];
    },

    /**
     * Update the last sync timestamp to current time
     */
    updateLastSyncTimestamp() {
      this.lastSyncTimestamp = Date.now();
      this.lastSyncError = null;
    },

    /**
     * Set the sync in progress flag
     * @param inProgress - Whether sync is in progress
     */
    setSyncInProgress(inProgress: boolean) {
      this.syncInProgress = inProgress;
    },

    /**
     * Set the last sync error message
     * @param error - Error message or null to clear
     */
    setLastSyncError(error: string | null) {
      this.lastSyncError = error;
    },

    /**
     * Get a pending change by ID
     * @param changeId - ID of the change to retrieve
     * @returns The change or undefined if not found
     */
    getPendingChangeById(changeId: string): PendingChange | undefined {
      return this.pendingChanges.find((c) => c.id === changeId);
    },

    /**
     * Get all pending changes for a specific endpoint
     * @param endpoint - API endpoint to filter by
     * @returns Array of matching changes
     */
    getPendingChangesForEndpoint(endpoint: string): PendingChange[] {
      return this.pendingChanges.filter((c) => c.endpoint === endpoint);
    },

    /**
     * Reset the store to initial state
     * Useful when user logs out or for testing
     */
    reset() {
      this.isOnline = true;
      this.pendingChanges = [];
      this.lastSyncTimestamp = null;
      this.syncInProgress = false;
      this.lastSyncError = null;
    },
  },
  persist: true,
});
