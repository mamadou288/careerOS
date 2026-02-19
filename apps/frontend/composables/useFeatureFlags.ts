/**
 * Feature Flags Composable
 *
 * This composable provides a centralized way to manage feature flags
 * fetched from the backend API. It implements caching to avoid
 * redundant API calls and provides helper methods for flag checks.
 *
 * @example
 * ```ts
 * const { fetchFlags, isEnabled, loading, error } = useFeatureFlags();
 *
 * onMounted(() => {
 *   fetchFlags();
 * });
 *
 * // Check if a feature is enabled
 * if (isEnabled('new_dashboard')) {
 *   // Show new dashboard
 * }
 * ```
 */

import type { ComputedRef } from 'vue';

/**
 * Feature flag as returned from the API.
 * Represents a single feature flag with its activation status.
 */
export interface IFeatureFlag {
  /** The unique name/identifier of the feature flag */
  name: string;
  /** Whether this feature flag is currently active */
  is_active: boolean;
}

/**
 * Internal state for the feature flags composable.
 * Manages the cached flags and loading/error states.
 */
export interface IFeatureFlagsState {
  /** Map of flag names to their active status */
  flags: Record<string, boolean>;
  /** Whether flags are currently being fetched */
  loading: boolean;
  /** Error from the last fetch attempt, if any */
  error: Error | null;
  /** Timestamp of the last successful fetch */
  lastFetchedAt: number | null;
}

/**
 * Return type of the useFeatureFlags composable.
 * Provides reactive state and methods for working with feature flags.
 */
export interface IUseFeatureFlagsReturn {
  /** Reactive computed ref of all flag states */
  flags: ComputedRef<Record<string, boolean>>;
  /** Reactive computed ref of loading state */
  loading: ComputedRef<boolean>;
  /** Reactive computed ref of error state */
  error: ComputedRef<Error | null>;
  /** Fetch flags from API (with optional force refresh) */
  fetchFlags: (forceRefresh?: boolean) => Promise<void>;
  /** Check if a single flag is enabled */
  isEnabled: (flagName: string) => boolean;
  /** Check if ALL specified flags are enabled */
  areAllEnabled: (flagNames: string[]) => boolean;
  /** Check if ANY of the specified flags are enabled */
  isAnyEnabled: (flagNames: string[]) => boolean;
  /** Clear all cached flags and reset state */
  clearFlags: () => void;
}

/**
 * API response type for the feature flags list endpoint.
 * The API returns an array of IFeatureFlag objects.
 */
export type IFeatureFlagsResponse = IFeatureFlag[];

/**
 * Type for checking a single feature flag.
 * Alias for IFeatureFlag for semantic clarity.
 */
export type IFeatureFlagCheck = IFeatureFlag;

/**
 * Cache duration in milliseconds (5 minutes)
 */
const CACHE_DURATION_MS = 5 * 60 * 1000;

/**
 * Composable for managing feature flags from the backend API.
 *
 * Features:
 * - Fetches flags from `/api/feature-flags/` endpoint
 * - Implements 5-minute caching to avoid redundant API calls
 * - Provides helper methods: isEnabled, areAllEnabled, isAnyEnabled
 * - Handles loading and error states
 * - Uses useState for SSR-safe shared state
 *
 * @returns Feature flags state and helper methods
 */
export const useFeatureFlags = (): IUseFeatureFlagsReturn => {
  // Use useState for SSR-safe shared state across components
  const state = useState<IFeatureFlagsState>("featureFlags", () => ({
    flags: {},
    loading: false,
    error: null,
    lastFetchedAt: null,
  }));

  // Access the auth store for authentication token
  const authStore = useAuthStore();

  /**
   * Check if the cache is still valid
   * @returns true if cache is valid and should be used
   */
  const isCacheValid = (): boolean => {
    if (!state.value.lastFetchedAt) {
      return false;
    }
    const now = Date.now();
    return now - state.value.lastFetchedAt < CACHE_DURATION_MS;
  };

  /**
   * Fetch feature flags from the API.
   * Uses caching to avoid redundant calls within 5 minutes.
   *
   * @param forceRefresh - If true, bypasses cache and fetches fresh data
   * @returns Promise that resolves when flags are fetched
   */
  const fetchFlags = async (forceRefresh: boolean = false): Promise<void> => {
    // Return cached data if valid and not forcing refresh
    if (!forceRefresh && isCacheValid()) {
      return;
    }

    // Skip if not authenticated
    if (!authStore.access) {
      state.value.flags = {};
      state.value.error = null;
      return;
    }

    state.value.loading = true;
    state.value.error = null;

    try {
      const response = await $fetch<IFeatureFlag[]>("/api/feature-flags/", {
        method: "GET",
        headers: {
          Authorization: `Bearer ${authStore.access}`,
        },
      });

      // Convert array of flags to a record for easy lookup
      const flagsRecord: Record<string, boolean> = {};
      if (Array.isArray(response)) {
        for (const flag of response) {
          flagsRecord[flag.name] = flag.is_active;
        }
      }

      state.value.flags = flagsRecord;
      state.value.lastFetchedAt = Date.now();
    } catch (err) {
      state.value.error = err instanceof Error ? err : new Error("Failed to fetch feature flags");
      // Keep existing flags on error to provide graceful degradation
    } finally {
      state.value.loading = false;
    }
  };

  /**
   * Check if a specific feature flag is enabled.
   * Returns false for non-existent flags (graceful degradation).
   *
   * @param flagName - The name of the flag to check
   * @returns true if the flag exists and is active, false otherwise
   */
  const isEnabled = (flagName: string): boolean => {
    return state.value.flags[flagName] ?? false;
  };

  /**
   * Check if ALL specified feature flags are enabled.
   *
   * @param flagNames - Array of flag names to check
   * @returns true if all flags are enabled, false otherwise
   */
  const areAllEnabled = (flagNames: string[]): boolean => {
    if (flagNames.length === 0) {
      return true;
    }
    return flagNames.every((name) => isEnabled(name));
  };

  /**
   * Check if ANY of the specified feature flags is enabled.
   *
   * @param flagNames - Array of flag names to check
   * @returns true if at least one flag is enabled, false otherwise
   */
  const isAnyEnabled = (flagNames: string[]): boolean => {
    if (flagNames.length === 0) {
      return false;
    }
    return flagNames.some((name) => isEnabled(name));
  };

  /**
   * Clear all cached flags and reset state.
   * Use this when the user logs out or switches organizations.
   */
  const clearFlags = (): void => {
    state.value.flags = {};
    state.value.loading = false;
    state.value.error = null;
    state.value.lastFetchedAt = null;
  };

  // Computed refs for reactive access to state
  const flags = computed(() => state.value.flags);
  const loading = computed(() => state.value.loading);
  const error = computed(() => state.value.error);

  return {
    // State (computed refs)
    flags,
    loading,
    error,

    // Methods
    fetchFlags,
    isEnabled,
    areAllEnabled,
    isAnyEnabled,
    clearFlags,
  };
};
