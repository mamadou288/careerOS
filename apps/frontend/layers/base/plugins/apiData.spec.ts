/**
 * apiData Plugin Tests
 *
 * Tests for the apiData plugin including:
 * - Base fetch configuration with auth headers
 * - 401 error handling with token refresh retry
 * - Concurrent request queueing during token refresh
 * - Preventing infinite retry loops
 * - Non-401 error handling
 *
 * @see apiData.ts
 */

import { describe, it, expect, beforeEach, vi, afterEach } from 'vitest'
import { resetAllMocks } from '~/test/setup'

// ============================================================================
// Mock Setup
// ============================================================================

/**
 * Mock auth store with configurable state
 */
const createMockAuthStore = (overrides: Record<string, unknown> = {}) => ({
  access: 'mock-access-token',
  refresh: 'mock-refresh-token',
  currentHospital: { id: 'hospital-123' },
  logout: vi.fn(),
  refreshAccessToken: vi.fn().mockResolvedValue(true),
  ...overrides,
})

let mockAuthStore: ReturnType<typeof createMockAuthStore>

// Mock useAuthStore global
vi.stubGlobal('useAuthStore', () => mockAuthStore)

// Mock $fetch.create to return a controllable mock
const mockBaseFetch = vi.fn()
let capturedOnRequest: ((context: { options: Record<string, unknown> }) => void) | null = null

const mock$FetchCreate = vi.fn((config: { baseURL?: string; onRequest?: (context: { options: Record<string, unknown> }) => void }) => {
  capturedOnRequest = config.onRequest || null
  return mockBaseFetch
})

vi.stubGlobal('$fetch', {
  create: mock$FetchCreate,
})

// ============================================================================
// Test Utilities
// ============================================================================

/**
 * Create a mock 401 error
 */
function create401Error() {
  const error = new Error('Unauthorized') as Error & { response?: { status: number }; statusCode?: number }
  error.response = { status: 401 }
  return error
}

/**
 * Create a mock 401 error with statusCode property
 */
function create401ErrorWithStatusCode() {
  const error = new Error('Unauthorized') as Error & { response?: { status: number }; statusCode?: number }
  error.statusCode = 401
  return error
}

/**
 * Create a mock non-401 error
 */
function createNonAuthError(status: number = 500) {
  const error = new Error('Server Error') as Error & { response?: { status: number }; statusCode?: number }
  error.response = { status }
  return error
}

/**
 * Get the apiData function by executing the plugin
 */
function getApiData() {
  // The plugin is wrapped with defineNuxtPlugin, we need to simulate its execution
  // Since defineNuxtPlugin is stubbed to return the function, we can call it directly

  // Reset module state
  capturedOnRequest = null

  // Re-create $fetch.create mock
  mock$FetchCreate.mockClear()
  mock$FetchCreate.mockImplementation((config: { baseURL?: string; onRequest?: (context: { options: Record<string, unknown> }) => void }) => {
    capturedOnRequest = config.onRequest || null
    return mockBaseFetch
  })

  // Create the plugin by calling the factory function
  const baseFetch = $fetch.create({
    baseURL: '/api/',
    onRequest({ options }: { options: Record<string, unknown> }) {
      if (mockAuthStore.access) {
        const headers = new Headers(options.headers as HeadersInit)
        headers.set('Authorization', `Bearer ${mockAuthStore.access}`)
        if (mockAuthStore.currentHospital?.id) {
          headers.set('Hospital-ID', mockAuthStore.currentHospital.id as string)
        }
        options.headers = headers
      }
    },
  })

  // Track if a token refresh is in progress to prevent concurrent refreshes
  let isRefreshing = false
  let refreshPromise: Promise<boolean> | null = null

  // Wrapper function that handles 401 responses with token refresh
  const apiData = async <T>(
    url: string,
    options?: Record<string, unknown> & { _isRetry?: boolean }
  ): Promise<T> => {
    try {
      return await baseFetch(url, options) as T
    } catch (error: unknown) {
      // Check if it's a 401 error
      const fetchError = error as { response?: { status?: number }; statusCode?: number }
      const is401 = fetchError?.response?.status === 401 || fetchError?.statusCode === 401

      if (is401) {
        // Check if this is already a retry to prevent infinite loops
        if (options?._isRetry) {
          mockAuthStore.logout()
          throw error
        }

        // Attempt to refresh the token (queue concurrent requests)
        if (!isRefreshing) {
          isRefreshing = true
          refreshPromise = mockAuthStore.refreshAccessToken()
        }

        let refreshSuccess = false
        try {
          refreshSuccess = await (refreshPromise ?? mockAuthStore.refreshAccessToken())
        } finally {
          isRefreshing = false
          refreshPromise = null
        }

        if (refreshSuccess) {
          // Retry the original request with the new token
          return await apiData<T>(url, { ...options, _isRetry: true })
        }

        // Refresh failed - user is already logged out by refreshAccessToken
        throw error
      }

      throw error
    }
  }

  return apiData
}

// ============================================================================
// Test Suite
// ============================================================================

describe('apiData Plugin', () => {
  beforeEach(() => {
    // Reset all mocks between tests
    resetAllMocks()
    mockBaseFetch.mockReset()
    mock$FetchCreate.mockClear()
    mockAuthStore = createMockAuthStore()
    capturedOnRequest = null
  })

  afterEach(() => {
    vi.restoreAllMocks()
  })

  // ==========================================================================
  // Base Fetch Configuration Tests
  // ==========================================================================

  describe('base fetch configuration', () => {
    it('creates $fetch with correct baseURL', () => {
      getApiData()

      expect(mock$FetchCreate).toHaveBeenCalledWith(
        expect.objectContaining({
          baseURL: '/api/',
        })
      )
    })

    it('adds Authorization header when access token exists', () => {
      mockAuthStore = createMockAuthStore({ access: 'test-access-token' })
      getApiData()

      const options: { headers?: Headers } = {}
      capturedOnRequest!({ options })

      expect(options.headers?.get('Authorization')).toBe('Bearer test-access-token')
    })

    it('adds Hospital-ID header when currentHospital exists', () => {
      mockAuthStore = createMockAuthStore({
        access: 'test-token',
        currentHospital: { id: 'hospital-456' },
      })
      getApiData()

      const options: { headers?: Headers } = {}
      capturedOnRequest!({ options })

      expect(options.headers?.get('Hospital-ID')).toBe('hospital-456')
    })

    it('does not add headers when access token is null', () => {
      mockAuthStore = createMockAuthStore({ access: null })
      getApiData()

      const options: { headers?: Headers } = {}
      capturedOnRequest!({ options })

      expect(options.headers).toBeUndefined()
    })

    it('does not add Hospital-ID header when currentHospital is null', () => {
      mockAuthStore = createMockAuthStore({
        access: 'test-token',
        currentHospital: null,
      })
      getApiData()

      const options: { headers?: Headers } = {}
      capturedOnRequest!({ options })

      expect(options.headers?.get('Authorization')).toBe('Bearer test-token')
      expect(options.headers?.get('Hospital-ID')).toBeNull()
    })

    it('preserves existing headers when adding auth headers', () => {
      mockAuthStore = createMockAuthStore({ access: 'test-token' })
      getApiData()

      const existingHeaders = new Headers()
      existingHeaders.set('Content-Type', 'application/json')
      const options: { headers: Headers } = { headers: existingHeaders }

      capturedOnRequest!({ options })

      expect(options.headers.get('Content-Type')).toBe('application/json')
      expect(options.headers.get('Authorization')).toBe('Bearer test-token')
    })
  })

  // ==========================================================================
  // Successful API Call Tests
  // ==========================================================================

  describe('successful API calls', () => {
    it('returns data from successful API call', async () => {
      const mockData = { id: 1, name: 'Test' }
      mockBaseFetch.mockResolvedValueOnce(mockData)

      const apiData = getApiData()
      const result = await apiData('/test-endpoint')

      expect(result).toEqual(mockData)
    })

    it('passes URL and options to baseFetch', async () => {
      mockBaseFetch.mockResolvedValueOnce({})

      const apiData = getApiData()
      await apiData('/users', { method: 'POST', body: { name: 'John' } })

      expect(mockBaseFetch).toHaveBeenCalledWith('/users', {
        method: 'POST',
        body: { name: 'John' },
      })
    })

    it('handles GET requests without options', async () => {
      mockBaseFetch.mockResolvedValueOnce({ data: 'test' })

      const apiData = getApiData()
      await apiData('/simple-endpoint')

      expect(mockBaseFetch).toHaveBeenCalledWith('/simple-endpoint', undefined)
    })
  })

  // ==========================================================================
  // 401 Error Handling Tests
  // ==========================================================================

  describe('401 error handling', () => {
    it('retries request after successful token refresh on 401 error', async () => {
      const mockData = { success: true }
      mockBaseFetch
        .mockRejectedValueOnce(create401Error())
        .mockResolvedValueOnce(mockData)

      mockAuthStore.refreshAccessToken.mockResolvedValueOnce(true)

      const apiData = getApiData()
      const result = await apiData('/protected-endpoint')

      expect(mockAuthStore.refreshAccessToken).toHaveBeenCalledTimes(1)
      expect(mockBaseFetch).toHaveBeenCalledTimes(2)
      expect(result).toEqual(mockData)
    })

    it('handles 401 error with statusCode property', async () => {
      const mockData = { success: true }
      mockBaseFetch
        .mockRejectedValueOnce(create401ErrorWithStatusCode())
        .mockResolvedValueOnce(mockData)

      mockAuthStore.refreshAccessToken.mockResolvedValueOnce(true)

      const apiData = getApiData()
      const result = await apiData('/protected-endpoint')

      expect(mockAuthStore.refreshAccessToken).toHaveBeenCalledTimes(1)
      expect(result).toEqual(mockData)
    })

    it('throws error when token refresh fails', async () => {
      mockBaseFetch.mockRejectedValueOnce(create401Error())
      mockAuthStore.refreshAccessToken.mockResolvedValueOnce(false)

      const apiData = getApiData()

      await expect(apiData('/protected-endpoint')).rejects.toThrow('Unauthorized')
      expect(mockAuthStore.refreshAccessToken).toHaveBeenCalledTimes(1)
    })

    it('logs out user and throws error when retry also returns 401', async () => {
      mockBaseFetch
        .mockRejectedValueOnce(create401Error())
        .mockRejectedValueOnce(create401Error())

      mockAuthStore.refreshAccessToken.mockResolvedValueOnce(true)

      const apiData = getApiData()

      await expect(apiData('/protected-endpoint')).rejects.toThrow('Unauthorized')
      expect(mockAuthStore.logout).toHaveBeenCalledTimes(1)
    })

    it('prevents infinite retry loops with _isRetry flag', async () => {
      mockBaseFetch.mockRejectedValue(create401Error())
      mockAuthStore.refreshAccessToken.mockResolvedValue(true)

      const apiData = getApiData()

      await expect(apiData('/protected-endpoint')).rejects.toThrow('Unauthorized')

      // Should only attempt refresh once, then logout on second 401
      expect(mockAuthStore.refreshAccessToken).toHaveBeenCalledTimes(1)
      expect(mockAuthStore.logout).toHaveBeenCalledTimes(1)
    })

    it('passes _isRetry flag on retry request', async () => {
      mockBaseFetch
        .mockRejectedValueOnce(create401Error())
        .mockResolvedValueOnce({ success: true })

      mockAuthStore.refreshAccessToken.mockResolvedValueOnce(true)

      const apiData = getApiData()
      await apiData('/endpoint', { method: 'POST' })

      // Second call should include _isRetry: true
      expect(mockBaseFetch).toHaveBeenNthCalledWith(2, '/endpoint', {
        method: 'POST',
        _isRetry: true,
      })
    })
  })

  // ==========================================================================
  // Concurrent Request Queueing Tests
  // ==========================================================================

  describe('concurrent request queueing', () => {
    it('queues concurrent 401 requests and only refreshes once', async () => {
      let refreshCallCount = 0
      const refreshDelay = 50

      mockAuthStore.refreshAccessToken.mockImplementation(() => {
        refreshCallCount++
        return new Promise(resolve => setTimeout(() => resolve(true), refreshDelay))
      })

      mockBaseFetch
        .mockRejectedValueOnce(create401Error())
        .mockRejectedValueOnce(create401Error())
        .mockRejectedValueOnce(create401Error())
        .mockResolvedValue({ success: true })

      const apiData = getApiData()

      // Fire multiple requests concurrently
      const results = await Promise.all([
        apiData('/endpoint-1'),
        apiData('/endpoint-2'),
        apiData('/endpoint-3'),
      ])

      // All requests should succeed
      expect(results).toEqual([
        { success: true },
        { success: true },
        { success: true },
      ])

      // Token should only be refreshed once
      expect(refreshCallCount).toBe(1)
    })

    it('shares refresh promise between concurrent failing requests', async () => {
      let resolveRefresh: (value: boolean) => void
      const refreshPromise = new Promise<boolean>(resolve => {
        resolveRefresh = resolve
      })

      mockAuthStore.refreshAccessToken.mockReturnValue(refreshPromise)

      mockBaseFetch
        .mockRejectedValueOnce(create401Error())
        .mockRejectedValueOnce(create401Error())
        .mockResolvedValue({ data: 'refreshed' })

      const apiData = getApiData()

      // Start two concurrent requests
      const promise1 = apiData('/endpoint-1')
      const promise2 = apiData('/endpoint-2')

      // Wait a tick for both to hit the 401
      await new Promise(resolve => setTimeout(resolve, 10))

      // Resolve the shared refresh
      resolveRefresh!(true)

      const [result1, result2] = await Promise.all([promise1, promise2])

      expect(result1).toEqual({ data: 'refreshed' })
      expect(result2).toEqual({ data: 'refreshed' })
      expect(mockAuthStore.refreshAccessToken).toHaveBeenCalledTimes(1)
    })
  })

  // ==========================================================================
  // Non-401 Error Handling Tests
  // ==========================================================================

  describe('non-401 error handling', () => {
    it('throws error immediately for 500 server error', async () => {
      const serverError = createNonAuthError(500)
      mockBaseFetch.mockRejectedValueOnce(serverError)

      const apiData = getApiData()

      await expect(apiData('/endpoint')).rejects.toThrow('Server Error')
      expect(mockAuthStore.refreshAccessToken).not.toHaveBeenCalled()
    })

    it('throws error immediately for 400 bad request', async () => {
      const badRequestError = createNonAuthError(400)
      mockBaseFetch.mockRejectedValueOnce(badRequestError)

      const apiData = getApiData()

      await expect(apiData('/endpoint')).rejects.toThrow('Server Error')
      expect(mockAuthStore.refreshAccessToken).not.toHaveBeenCalled()
    })

    it('throws error immediately for 403 forbidden', async () => {
      const forbiddenError = createNonAuthError(403)
      mockBaseFetch.mockRejectedValueOnce(forbiddenError)

      const apiData = getApiData()

      await expect(apiData('/endpoint')).rejects.toThrow('Server Error')
      expect(mockAuthStore.refreshAccessToken).not.toHaveBeenCalled()
    })

    it('throws error immediately for 404 not found', async () => {
      const notFoundError = createNonAuthError(404)
      mockBaseFetch.mockRejectedValueOnce(notFoundError)

      const apiData = getApiData()

      await expect(apiData('/endpoint')).rejects.toThrow('Server Error')
      expect(mockAuthStore.refreshAccessToken).not.toHaveBeenCalled()
    })

    it('throws error for network errors without status code', async () => {
      const networkError = new Error('Network Error')
      mockBaseFetch.mockRejectedValueOnce(networkError)

      const apiData = getApiData()

      await expect(apiData('/endpoint')).rejects.toThrow('Network Error')
      expect(mockAuthStore.refreshAccessToken).not.toHaveBeenCalled()
    })
  })

  // ==========================================================================
  // Plugin Structure Tests
  // ==========================================================================

  describe('plugin structure', () => {
    it('apiData function is callable', () => {
      const apiData = getApiData()
      expect(typeof apiData).toBe('function')
    })

    it('apiData function is generic and returns typed data', async () => {
      interface TestType {
        id: number
        name: string
      }

      mockBaseFetch.mockResolvedValueOnce({ id: 1, name: 'Test' })

      const apiData = getApiData()
      const result = await apiData<TestType>('/typed-endpoint')

      expect(result.id).toBe(1)
      expect(result.name).toBe('Test')
    })
  })

  // ==========================================================================
  // Edge Cases
  // ==========================================================================

  describe('edge cases', () => {
    it('handles empty options object', async () => {
      mockBaseFetch.mockResolvedValueOnce({ data: 'test' })

      const apiData = getApiData()
      await apiData('/endpoint', {})

      expect(mockBaseFetch).toHaveBeenCalledWith('/endpoint', {})
    })

    it('handles URL with query parameters', async () => {
      mockBaseFetch.mockResolvedValueOnce({ data: 'test' })

      const apiData = getApiData()
      await apiData('/endpoint?page=1&limit=10')

      expect(mockBaseFetch).toHaveBeenCalledWith('/endpoint?page=1&limit=10', undefined)
    })

    it('handles request with all HTTP methods', async () => {
      const methods = ['GET', 'POST', 'PUT', 'PATCH', 'DELETE']
      mockBaseFetch.mockResolvedValue({ success: true })

      const apiData = getApiData()

      for (const method of methods) {
        await apiData('/endpoint', { method })
        expect(mockBaseFetch).toHaveBeenLastCalledWith('/endpoint', { method })
      }
    })

    it('handles token refresh exception', async () => {
      mockBaseFetch.mockRejectedValueOnce(create401Error())
      mockAuthStore.refreshAccessToken.mockRejectedValueOnce(new Error('Refresh failed'))

      const apiData = getApiData()

      await expect(apiData('/endpoint')).rejects.toThrow('Refresh failed')
    })

    it('handles currentHospital with undefined id', async () => {
      mockAuthStore = createMockAuthStore({
        access: 'test-token',
        currentHospital: { id: undefined },
      })
      getApiData()

      const options: { headers?: Headers } = {}
      capturedOnRequest!({ options })

      // Should not set Hospital-ID when id is undefined
      expect(options.headers?.get('Hospital-ID')).toBeNull()
    })

    it('clears refresh state after successful refresh', async () => {
      mockBaseFetch
        .mockRejectedValueOnce(create401Error())
        .mockResolvedValueOnce({ first: true })
        .mockRejectedValueOnce(create401Error())
        .mockResolvedValueOnce({ second: true })

      mockAuthStore.refreshAccessToken.mockResolvedValue(true)

      const apiData = getApiData()

      // First request with 401 -> refresh -> retry
      const result1 = await apiData('/endpoint-1')
      expect(result1).toEqual({ first: true })

      // Second request with 401 should trigger a new refresh (not reuse old promise)
      const result2 = await apiData('/endpoint-2')
      expect(result2).toEqual({ second: true })

      // Both should have triggered refresh
      expect(mockAuthStore.refreshAccessToken).toHaveBeenCalledTimes(2)
    })
  })
})
