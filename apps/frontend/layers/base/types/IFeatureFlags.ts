import type { ComputedRef } from 'vue';

/**
 * Interface for a single feature flag as returned from the API.
 * Represents a feature flag with its activation status.
 */
export interface IFeatureFlag {
  /** The unique name/identifier of the feature flag */
  name: string;
  /** Whether this feature flag is currently active */
  is_active: boolean;
}

/**
 * Interface for feature flags state management.
 * Manages the cached flags and loading/error states.
 */
export interface IFeatureFlagsState {
  /** Map of flag names to their active status */
  flags: Record<string, boolean>;
  /** Whether flags are currently being fetched */
  loading: boolean;
  /** Error from the last fetch attempt, if any */
  error: Error | null;
  /** Timestamp of the last successful fetch (for cache invalidation) */
  lastFetched: number | null;
}

/**
 * Interface for the useFeatureFlags composable return type.
 * Provides reactive state and methods for working with feature flags.
 */
export interface IFeatureFlagsComposable {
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
 * Alias for IFeatureFlagsComposable for naming consistency with main composable.
 * @see IFeatureFlagsComposable
 */
export type IUseFeatureFlagsReturn = IFeatureFlagsComposable;

/**
 * API response type for the feature flags list endpoint.
 * The API returns an array of IFeatureFlag objects directly.
 */
export type IFeatureFlagsResponse = IFeatureFlag[];

/**
 * Interface for checking a single feature flag by name.
 * Used when querying a specific flag endpoint.
 */
export interface IFeatureFlagCheckResponse {
  /** The name of the feature flag */
  name: string;
  /** Whether this feature flag is currently active */
  is_active: boolean;
}
