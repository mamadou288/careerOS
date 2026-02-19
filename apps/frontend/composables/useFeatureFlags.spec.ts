/**
 * useFeatureFlags Composable Tests
 *
 * Tests for the feature flags composable including:
 * - Fetching flags from API
 * - isEnabled checks for single flags
 * - areAllEnabled and isAnyEnabled for multiple flags
 * - Caching behavior to avoid redundant API calls
 * - Error handling for API failures
 * - Edge cases: missing flags, unauthenticated users
 *
 * @see useFeatureFlags.ts
 */

import { describe, it, expect, beforeEach, vi, afterEach } from 'vitest'
import { resetAllMocks } from '~/test/setup'
import type { IFeatureFlag, IFeatureFlagsState } from './useFeatureFlags'

// ============================================================================
// Test Data Fixtures
// ============================================================================

/**
 * Sample feature flag data for testing
 */
const createMockFeatureFlag = (
  overrides: Partial<IFeatureFlag> = {}
): IFeatureFlag => ({
  name: 'test_feature',
  is_active: true,
  ...overrides,
})

/**
 * Sample feature flags array for testing
 */
const createMockFeatureFlags = (): IFeatureFlag[] => [
  createMockFeatureFlag({ name: 'feature_one', is_active: true }),
  createMockFeatureFlag({ name: 'feature_two', is_active: false }),
  createMockFeatureFlag({ name: 'feature_three', is_active: true }),
  createMockFeatureFlag({ name: 'beta_feature', is_active: true }),
  createMockFeatureFlag({ name: 'disabled_feature', is_active: false }),
]

// ============================================================================
// Mock Setup
// ============================================================================

/**
 * Mock auth store state
 */
const createMockAuthStore = (overrides: Partial<{ access: string | null }> = {}) => ({
  access: 'mock-access-token',
  refresh: 'mock-refresh-token',
  user: null,
  isAuthenticated: true,
  ...overrides,
})

let mockAuthStore: ReturnType<typeof createMockAuthStore>

// Mock useAuthStore
vi.stubGlobal('useAuthStore', () => mockAuthStore)

/**
 * Mock feature flags state for useState
 */
let mockState: IFeatureFlagsState

/**
 * Create fresh state for each test
 */
const createFreshState = (): IFeatureFlagsState => ({
  flags: {},
  loading: false,
  error: null,
  lastFetchedAt: null,
})

// Mock useState to provide reactive state simulation
vi.stubGlobal('useState', (key: string, init: () => IFeatureFlagsState) => {
  // Initialize state if not already set
  if (!mockState) {
    mockState = init()
  }
  return { value: mockState }
})

// Mock computed to return the computed getter result
vi.stubGlobal('computed', (getter: () => unknown) => ({
  value: getter(),
}))

// Mock $fetch for API calls
let mockFetch: ReturnType<typeof vi.fn>

// ============================================================================
// Test Suite
// ============================================================================

describe('useFeatureFlags Composable', () => {
  beforeEach(() => {
    // Reset all mocks between tests
    resetAllMocks()
    vi.clearAllMocks()

    // Create fresh state and stores
    mockState = createFreshState()
    mockAuthStore = createMockAuthStore()

    // Create fresh $fetch mock
    mockFetch = vi.fn()
    vi.stubGlobal('$fetch', mockFetch)
  })

  afterEach(() => {
    vi.restoreAllMocks()
  })

  // ==========================================================================
  // Composable Initialization Tests
  // ==========================================================================

  describe('composable initialization', () => {
    it('returns all expected properties and methods', async () => {
      const { useFeatureFlags } = await import('./useFeatureFlags')
      const featureFlags = useFeatureFlags()

      // State properties (computed refs)
      expect(featureFlags.flags).toBeDefined()
      expect(featureFlags.loading).toBeDefined()
      expect(featureFlags.error).toBeDefined()

      // Methods
      expect(typeof featureFlags.fetchFlags).toBe('function')
      expect(typeof featureFlags.isEnabled).toBe('function')
      expect(typeof featureFlags.areAllEnabled).toBe('function')
      expect(typeof featureFlags.isAnyEnabled).toBe('function')
      expect(typeof featureFlags.clearFlags).toBe('function')
    })

    it('initializes with empty flags state', async () => {
      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { flags, loading, error } = useFeatureFlags()

      expect(flags.value).toEqual({})
      expect(loading.value).toBe(false)
      expect(error.value).toBeNull()
    })
  })

  // ==========================================================================
  // fetchFlags Tests
  // ==========================================================================

  describe('fetchFlags', () => {
    it('fetches flags from the API with correct headers', async () => {
      const mockFlags = createMockFeatureFlags()
      mockFetch.mockResolvedValueOnce(mockFlags)

      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { fetchFlags } = useFeatureFlags()

      await fetchFlags()

      expect(mockFetch).toHaveBeenCalledWith('/api/feature-flags/', {
        method: 'GET',
        headers: {
          Authorization: 'Bearer mock-access-token',
        },
      })
    })

    it('converts API response array to flags record', async () => {
      const mockFlags = createMockFeatureFlags()
      mockFetch.mockResolvedValueOnce(mockFlags)

      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { fetchFlags } = useFeatureFlags()

      await fetchFlags()

      expect(mockState.flags).toEqual({
        feature_one: true,
        feature_two: false,
        feature_three: true,
        beta_feature: true,
        disabled_feature: false,
      })
    })

    it('sets loading state during fetch', async () => {
      let loadingDuringFetch = false
      mockFetch.mockImplementationOnce(async () => {
        loadingDuringFetch = mockState.loading
        return createMockFeatureFlags()
      })

      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { fetchFlags } = useFeatureFlags()

      await fetchFlags()

      expect(loadingDuringFetch).toBe(true)
      expect(mockState.loading).toBe(false)
    })

    it('clears error before fetching', async () => {
      mockState.error = new Error('Previous error')
      mockFetch.mockResolvedValueOnce(createMockFeatureFlags())

      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { fetchFlags } = useFeatureFlags()

      await fetchFlags()

      expect(mockState.error).toBeNull()
    })

    it('sets lastFetchedAt timestamp on successful fetch', async () => {
      mockFetch.mockResolvedValueOnce(createMockFeatureFlags())
      const beforeFetch = Date.now()

      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { fetchFlags } = useFeatureFlags()

      await fetchFlags()

      expect(mockState.lastFetchedAt).toBeGreaterThanOrEqual(beforeFetch)
      expect(mockState.lastFetchedAt).toBeLessThanOrEqual(Date.now())
    })

    it('handles empty flags array from API', async () => {
      mockFetch.mockResolvedValueOnce([])

      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { fetchFlags } = useFeatureFlags()

      await fetchFlags()

      expect(mockState.flags).toEqual({})
      expect(mockState.error).toBeNull()
    })

    it('handles non-array response gracefully', async () => {
      mockFetch.mockResolvedValueOnce({ unexpected: 'response' })

      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { fetchFlags } = useFeatureFlags()

      await fetchFlags()

      // Should not crash and should keep flags empty
      expect(mockState.flags).toEqual({})
    })
  })

  // ==========================================================================
  // fetchFlags Error Handling Tests
  // ==========================================================================

  describe('fetchFlags error handling', () => {
    it('sets error state on API failure', async () => {
      const apiError = new Error('Network error')
      mockFetch.mockRejectedValueOnce(apiError)

      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { fetchFlags } = useFeatureFlags()

      await fetchFlags()

      expect(mockState.error).toEqual(apiError)
      expect(mockState.loading).toBe(false)
    })

    it('wraps non-Error exceptions in Error object', async () => {
      mockFetch.mockRejectedValueOnce('String error')

      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { fetchFlags } = useFeatureFlags()

      await fetchFlags()

      expect(mockState.error).toBeInstanceOf(Error)
      expect(mockState.error?.message).toBe('Failed to fetch feature flags')
    })

    it('preserves existing flags on API error (graceful degradation)', async () => {
      // Set initial flags
      mockState.flags = { existing_flag: true }
      mockFetch.mockRejectedValueOnce(new Error('API error'))

      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { fetchFlags } = useFeatureFlags()

      await fetchFlags()

      // Existing flags should be preserved
      expect(mockState.flags).toEqual({ existing_flag: true })
    })

    it('sets loading to false after error', async () => {
      mockFetch.mockRejectedValueOnce(new Error('API error'))

      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { fetchFlags } = useFeatureFlags()

      await fetchFlags()

      expect(mockState.loading).toBe(false)
    })
  })

  // ==========================================================================
  // fetchFlags Caching Tests
  // ==========================================================================

  describe('fetchFlags caching', () => {
    it('uses cached data when cache is valid (within 5 minutes)', async () => {
      // Set valid cache
      mockState.flags = { cached_flag: true }
      mockState.lastFetchedAt = Date.now() - (4 * 60 * 1000) // 4 minutes ago

      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { fetchFlags } = useFeatureFlags()

      await fetchFlags()

      // Should not make API call
      expect(mockFetch).not.toHaveBeenCalled()
      expect(mockState.flags).toEqual({ cached_flag: true })
    })

    it('fetches fresh data when cache is expired (after 5 minutes)', async () => {
      // Set expired cache
      mockState.flags = { old_flag: true }
      mockState.lastFetchedAt = Date.now() - (6 * 60 * 1000) // 6 minutes ago

      mockFetch.mockResolvedValueOnce(createMockFeatureFlags())

      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { fetchFlags } = useFeatureFlags()

      await fetchFlags()

      // Should make API call
      expect(mockFetch).toHaveBeenCalled()
    })

    it('fetches fresh data when lastFetchedAt is null', async () => {
      mockState.lastFetchedAt = null
      mockFetch.mockResolvedValueOnce(createMockFeatureFlags())

      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { fetchFlags } = useFeatureFlags()

      await fetchFlags()

      expect(mockFetch).toHaveBeenCalled()
    })

    it('bypasses cache when forceRefresh is true', async () => {
      // Set valid cache
      mockState.flags = { cached_flag: true }
      mockState.lastFetchedAt = Date.now() // Just now

      mockFetch.mockResolvedValueOnce(createMockFeatureFlags())

      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { fetchFlags } = useFeatureFlags()

      await fetchFlags(true) // Force refresh

      // Should make API call despite valid cache
      expect(mockFetch).toHaveBeenCalled()
    })

    it('prevents multiple simultaneous fetch calls within cache window', async () => {
      mockState.lastFetchedAt = Date.now()
      mockState.flags = { existing: true }

      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { fetchFlags } = useFeatureFlags()

      // Call multiple times
      await Promise.all([fetchFlags(), fetchFlags(), fetchFlags()])

      // Should not make any calls due to caching
      expect(mockFetch).not.toHaveBeenCalled()
    })
  })

  // ==========================================================================
  // fetchFlags Unauthenticated User Tests
  // ==========================================================================

  describe('fetchFlags for unauthenticated users', () => {
    it('does not make API call when user is not authenticated', async () => {
      mockAuthStore = createMockAuthStore({ access: null })

      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { fetchFlags } = useFeatureFlags()

      await fetchFlags()

      expect(mockFetch).not.toHaveBeenCalled()
    })

    it('resets flags to empty object when user is not authenticated', async () => {
      mockState.flags = { old_flag: true }
      mockAuthStore = createMockAuthStore({ access: null })

      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { fetchFlags } = useFeatureFlags()

      await fetchFlags()

      expect(mockState.flags).toEqual({})
    })

    it('clears error when user is not authenticated', async () => {
      mockState.error = new Error('Previous error')
      mockAuthStore = createMockAuthStore({ access: null })

      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { fetchFlags } = useFeatureFlags()

      await fetchFlags()

      expect(mockState.error).toBeNull()
    })

    it('handles empty string access token as unauthenticated', async () => {
      mockAuthStore = createMockAuthStore({ access: '' })

      // Note: The composable checks for !authStore.access, empty string is falsy
      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { fetchFlags } = useFeatureFlags()

      await fetchFlags()

      expect(mockFetch).not.toHaveBeenCalled()
    })
  })

  // ==========================================================================
  // isEnabled Tests
  // ==========================================================================

  describe('isEnabled', () => {
    it('returns true for an active flag', async () => {
      mockState.flags = { active_feature: true }

      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { isEnabled } = useFeatureFlags()

      expect(isEnabled('active_feature')).toBe(true)
    })

    it('returns false for an inactive flag', async () => {
      mockState.flags = { inactive_feature: false }

      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { isEnabled } = useFeatureFlags()

      expect(isEnabled('inactive_feature')).toBe(false)
    })

    it('returns false for a non-existent flag (graceful degradation)', async () => {
      mockState.flags = { some_flag: true }

      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { isEnabled } = useFeatureFlags()

      expect(isEnabled('non_existent_flag')).toBe(false)
    })

    it('returns false when flags object is empty', async () => {
      mockState.flags = {}

      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { isEnabled } = useFeatureFlags()

      expect(isEnabled('any_flag')).toBe(false)
    })

    it('handles flag names with special characters', async () => {
      mockState.flags = {
        'feature-with-dashes': true,
        feature_with_underscores: true,
        'feature.with.dots': true,
      }

      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { isEnabled } = useFeatureFlags()

      expect(isEnabled('feature-with-dashes')).toBe(true)
      expect(isEnabled('feature_with_underscores')).toBe(true)
      expect(isEnabled('feature.with.dots')).toBe(true)
    })

    it('handles flag names case-sensitively', async () => {
      mockState.flags = { MyFeature: true }

      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { isEnabled } = useFeatureFlags()

      expect(isEnabled('MyFeature')).toBe(true)
      expect(isEnabled('myfeature')).toBe(false)
      expect(isEnabled('MYFEATURE')).toBe(false)
    })
  })

  // ==========================================================================
  // areAllEnabled Tests
  // ==========================================================================

  describe('areAllEnabled', () => {
    beforeEach(() => {
      mockState.flags = {
        feature_one: true,
        feature_two: true,
        feature_three: false,
        feature_four: true,
      }
    })

    it('returns true when all specified flags are enabled', async () => {
      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { areAllEnabled } = useFeatureFlags()

      expect(areAllEnabled(['feature_one', 'feature_two', 'feature_four'])).toBe(true)
    })

    it('returns false when any specified flag is disabled', async () => {
      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { areAllEnabled } = useFeatureFlags()

      expect(areAllEnabled(['feature_one', 'feature_three'])).toBe(false)
    })

    it('returns false when any specified flag does not exist', async () => {
      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { areAllEnabled } = useFeatureFlags()

      expect(areAllEnabled(['feature_one', 'non_existent'])).toBe(false)
    })

    it('returns true for empty array (vacuous truth)', async () => {
      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { areAllEnabled } = useFeatureFlags()

      expect(areAllEnabled([])).toBe(true)
    })

    it('returns true for single enabled flag', async () => {
      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { areAllEnabled } = useFeatureFlags()

      expect(areAllEnabled(['feature_one'])).toBe(true)
    })

    it('returns false for single disabled flag', async () => {
      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { areAllEnabled } = useFeatureFlags()

      expect(areAllEnabled(['feature_three'])).toBe(false)
    })
  })

  // ==========================================================================
  // isAnyEnabled Tests
  // ==========================================================================

  describe('isAnyEnabled', () => {
    beforeEach(() => {
      mockState.flags = {
        enabled_one: true,
        enabled_two: true,
        disabled_one: false,
        disabled_two: false,
      }
    })

    it('returns true when at least one flag is enabled', async () => {
      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { isAnyEnabled } = useFeatureFlags()

      expect(isAnyEnabled(['disabled_one', 'enabled_one', 'disabled_two'])).toBe(true)
    })

    it('returns false when all specified flags are disabled', async () => {
      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { isAnyEnabled } = useFeatureFlags()

      expect(isAnyEnabled(['disabled_one', 'disabled_two'])).toBe(false)
    })

    it('returns false when all specified flags do not exist', async () => {
      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { isAnyEnabled } = useFeatureFlags()

      expect(isAnyEnabled(['non_existent_one', 'non_existent_two'])).toBe(false)
    })

    it('returns false for empty array', async () => {
      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { isAnyEnabled } = useFeatureFlags()

      expect(isAnyEnabled([])).toBe(false)
    })

    it('returns true for single enabled flag', async () => {
      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { isAnyEnabled } = useFeatureFlags()

      expect(isAnyEnabled(['enabled_one'])).toBe(true)
    })

    it('returns false for single disabled flag', async () => {
      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { isAnyEnabled } = useFeatureFlags()

      expect(isAnyEnabled(['disabled_one'])).toBe(false)
    })

    it('returns true even if only one of many flags is enabled', async () => {
      mockState.flags = {
        flag1: false,
        flag2: false,
        flag3: false,
        flag4: true,
        flag5: false,
      }

      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { isAnyEnabled } = useFeatureFlags()

      expect(isAnyEnabled(['flag1', 'flag2', 'flag3', 'flag4', 'flag5'])).toBe(true)
    })
  })

  // ==========================================================================
  // clearFlags Tests
  // ==========================================================================

  describe('clearFlags', () => {
    it('resets flags to empty object', async () => {
      mockState.flags = { flag1: true, flag2: false }

      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { clearFlags } = useFeatureFlags()

      clearFlags()

      expect(mockState.flags).toEqual({})
    })

    it('resets loading to false', async () => {
      mockState.loading = true

      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { clearFlags } = useFeatureFlags()

      clearFlags()

      expect(mockState.loading).toBe(false)
    })

    it('resets error to null', async () => {
      mockState.error = new Error('Some error')

      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { clearFlags } = useFeatureFlags()

      clearFlags()

      expect(mockState.error).toBeNull()
    })

    it('resets lastFetchedAt to null', async () => {
      mockState.lastFetchedAt = Date.now()

      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { clearFlags } = useFeatureFlags()

      clearFlags()

      expect(mockState.lastFetchedAt).toBeNull()
    })

    it('resets all state properties in a single call', async () => {
      mockState.flags = { flag: true }
      mockState.loading = true
      mockState.error = new Error('Error')
      mockState.lastFetchedAt = Date.now()

      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { clearFlags } = useFeatureFlags()

      clearFlags()

      expect(mockState.flags).toEqual({})
      expect(mockState.loading).toBe(false)
      expect(mockState.error).toBeNull()
      expect(mockState.lastFetchedAt).toBeNull()
    })

    it('allows fetchFlags to work after clearFlags (invalidates cache)', async () => {
      mockState.flags = { old_flag: true }
      mockState.lastFetchedAt = Date.now()

      mockFetch.mockResolvedValueOnce([createMockFeatureFlag({ name: 'new_flag', is_active: true })])

      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { clearFlags, fetchFlags } = useFeatureFlags()

      clearFlags()
      await fetchFlags()

      expect(mockFetch).toHaveBeenCalled()
      expect(mockState.flags).toEqual({ new_flag: true })
    })
  })

  // ==========================================================================
  // Edge Cases
  // ==========================================================================

  describe('edge cases', () => {
    it('handles rapid sequential fetchFlags calls', async () => {
      mockFetch.mockResolvedValue(createMockFeatureFlags())

      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { fetchFlags } = useFeatureFlags()

      // Rapid calls - due to caching, only first should hit API
      await fetchFlags()
      await fetchFlags()
      await fetchFlags()

      // First call sets cache, subsequent calls use cache
      expect(mockFetch).toHaveBeenCalledTimes(1)
    })

    it('handles API returning flags with same name (uses last value)', async () => {
      const duplicateFlags = [
        createMockFeatureFlag({ name: 'duplicate', is_active: false }),
        createMockFeatureFlag({ name: 'duplicate', is_active: true }),
      ]
      mockFetch.mockResolvedValueOnce(duplicateFlags)

      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { fetchFlags, isEnabled } = useFeatureFlags()

      await fetchFlags()

      // Last value should win
      expect(isEnabled('duplicate')).toBe(true)
    })

    it('handles flag name that is an empty string', async () => {
      mockState.flags = { '': true, normal_flag: false }

      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { isEnabled } = useFeatureFlags()

      expect(isEnabled('')).toBe(true)
    })

    it('handles extremely long flag names', async () => {
      const longName = 'a'.repeat(1000)
      mockState.flags = { [longName]: true }

      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { isEnabled } = useFeatureFlags()

      expect(isEnabled(longName)).toBe(true)
    })

    it('handles unicode flag names', async () => {
      mockState.flags = { 'feature_日本語': true, 'фича_русский': true }

      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { isEnabled } = useFeatureFlags()

      expect(isEnabled('feature_日本語')).toBe(true)
      expect(isEnabled('фича_русский')).toBe(true)
    })

    it('handles clearFlags followed by immediate isEnabled check', async () => {
      mockState.flags = { feature: true }

      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { clearFlags, isEnabled } = useFeatureFlags()

      clearFlags()

      // Should return false immediately after clear
      expect(isEnabled('feature')).toBe(false)
    })
  })

  // ==========================================================================
  // Integration Scenarios
  // ==========================================================================

  describe('integration scenarios', () => {
    it('complete lifecycle: fetch, check, clear, refetch', async () => {
      const initialFlags = [createMockFeatureFlag({ name: 'v1_feature', is_active: true })]
      const updatedFlags = [createMockFeatureFlag({ name: 'v2_feature', is_active: true })]

      mockFetch
        .mockResolvedValueOnce(initialFlags)
        .mockResolvedValueOnce(updatedFlags)

      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { fetchFlags, isEnabled, clearFlags } = useFeatureFlags()

      // Initial fetch
      await fetchFlags()
      expect(isEnabled('v1_feature')).toBe(true)
      expect(isEnabled('v2_feature')).toBe(false)

      // Clear and refetch
      clearFlags()
      await fetchFlags()
      expect(isEnabled('v1_feature')).toBe(false)
      expect(isEnabled('v2_feature')).toBe(true)
    })

    it('handles user logout scenario (clear flags on logout)', async () => {
      mockFetch.mockResolvedValueOnce(createMockFeatureFlags())

      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { fetchFlags, isEnabled, clearFlags } = useFeatureFlags()

      // User logged in, flags fetched
      await fetchFlags()
      expect(isEnabled('feature_one')).toBe(true)

      // User logs out
      clearFlags()

      // All flags should be false/unavailable
      expect(isEnabled('feature_one')).toBe(false)
      expect(isEnabled('feature_two')).toBe(false)
    })

    it('handles feature gating with multiple flag requirements', async () => {
      mockState.flags = {
        premium_user: true,
        beta_tester: true,
        feature_enabled: true,
        regional_access: false,
      }

      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { areAllEnabled, isAnyEnabled } = useFeatureFlags()

      // Feature requires premium AND beta
      const canAccessBetaFeature = areAllEnabled(['premium_user', 'beta_tester', 'feature_enabled'])
      expect(canAccessBetaFeature).toBe(true)

      // Feature requires at least one access method
      const hasAnyAccess = isAnyEnabled(['premium_user', 'regional_access'])
      expect(hasAnyAccess).toBe(true)

      // Feature requires all conditions including regional
      const fullAccess = areAllEnabled(['premium_user', 'beta_tester', 'regional_access'])
      expect(fullAccess).toBe(false)
    })

    it('handles API timeout by preserving existing state', async () => {
      mockState.flags = { existing_flag: true }
      mockState.lastFetchedAt = Date.now() - (10 * 60 * 1000) // 10 minutes ago (expired)

      const timeoutError = new Error('Request timeout')
      mockFetch.mockRejectedValueOnce(timeoutError)

      const { useFeatureFlags } = await import('./useFeatureFlags')
      const { fetchFlags, isEnabled } = useFeatureFlags()

      await fetchFlags()

      // Existing flags should be preserved
      expect(isEnabled('existing_flag')).toBe(true)
      expect(mockState.error).toEqual(timeoutError)
    })
  })
})
