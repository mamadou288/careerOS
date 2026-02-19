/**
 * Global Test Setup for Vitest
 *
 * This file configures the test environment with global mocks for:
 * - Nuxt composables (useRouter, useNuxtApp, useFetch, etc.)
 * - Vue Router navigation
 * - Global fetch API
 * - localStorage/sessionStorage for Pinia persistence
 * - Custom application composables
 *
 * @see https://vitest.dev/config/#setupfiles
 */

import { vi } from 'vitest'

// ============================================================================
// Vue Router Mock
// ============================================================================

/**
 * Mock Vue Router instance
 * Used by components that call useRouter() for navigation
 */
export const mockRouter = {
  push: vi.fn(),
  replace: vi.fn(),
  go: vi.fn(),
  back: vi.fn(),
  forward: vi.fn(),
  currentRoute: {
    value: {
      path: '/',
      name: 'index',
      params: {},
      query: {},
      hash: '',
      fullPath: '/',
      matched: [],
      meta: {},
    },
  },
  resolve: vi.fn(() => ({ href: '/' })),
  beforeEach: vi.fn(),
  afterEach: vi.fn(),
}

/**
 * Mock route object
 * Used by components that call useRoute()
 */
export const mockRoute = {
  path: '/',
  name: 'index',
  params: {},
  query: {},
  hash: '',
  fullPath: '/',
  matched: [],
  meta: {},
}

// ============================================================================
// Nuxt Composables Mocks
// ============================================================================

/**
 * Mock useRouter composable
 * Returns the mockRouter instance for navigation testing
 */
vi.stubGlobal('useRouter', () => mockRouter)

/**
 * Mock useRoute composable
 * Returns the mockRoute object for route information testing
 */
vi.stubGlobal('useRoute', () => mockRoute)

/**
 * Mock $apiData function
 * Simulates the apiData plugin behavior for tests
 */
export const mockApiData = vi.fn()

/**
 * Mock useNuxtApp composable
 * Provides access to Nuxt app context in tests
 */
vi.stubGlobal('useNuxtApp', () => ({
  $fetch: vi.fn(),
  $apiData: mockApiData,
  payload: {},
  provide: vi.fn(),
  hooks: {
    hook: vi.fn(),
    callHook: vi.fn(),
  },
}))

/**
 * Mock useRuntimeConfig composable
 * Returns environment configuration for tests
 */
vi.stubGlobal('useRuntimeConfig', () => ({
  public: {
    baseUrl: 'http://localhost:8000',
    apiBase: '/api',
  },
  app: {
    baseURL: '/',
  },
}))

/**
 * Mock useFetch composable
 * Returns a mock fetch result for data fetching tests
 */
vi.stubGlobal('useFetch', vi.fn(() => ({
  data: { value: null },
  pending: { value: false },
  error: { value: null },
  refresh: vi.fn(),
  execute: vi.fn(),
})))

/**
 * Mock $fetch utility
 * Nuxt's fetch wrapper for API calls
 */
vi.stubGlobal('$fetch', vi.fn())

/**
 * Mock navigateTo utility
 * Used for programmatic navigation in Nuxt
 */
vi.stubGlobal('navigateTo', vi.fn())

/**
 * Mock definePageMeta
 * Used for defining page metadata (layout, middleware, etc.)
 */
vi.stubGlobal('definePageMeta', vi.fn())

/**
 * Mock defineNuxtRouteMiddleware
 * Used for defining route middleware
 */
vi.stubGlobal('defineNuxtRouteMiddleware', vi.fn())

// ============================================================================
// Vue Reactivity Mocks (Auto-imported by Nuxt)
// ============================================================================

// Note: ref, computed, reactive, watch, etc. are auto-imported by Vitest
// when using the Vue plugin, so we don't need to mock them

// ============================================================================
// Custom Toast Mock
// ============================================================================

/**
 * Mock toast notification object
 * Tracks toast calls for assertion in tests
 */
export const mockToast = {
  add: vi.fn(),
  remove: vi.fn(),
  clear: vi.fn(),
}

/**
 * Mock useCustomToast composable
 * Used by components for displaying toast notifications
 */
vi.stubGlobal('useCustomToast', () => mockToast)

/**
 * Mock useToast composable (Nuxt UI)
 */
vi.stubGlobal('useToast', () => mockToast)

// ============================================================================
// Storage Mocks (for Pinia Persistence)
// ============================================================================

/**
 * In-memory storage implementation
 * Prevents localStorage conflicts between test cases
 */
class MockStorage implements Storage {
  private store: Record<string, string> = {}

  get length(): number {
    return Object.keys(this.store).length
  }

  clear(): void {
    this.store = {}
  }

  getItem(key: string): string | null {
    return this.store[key] ?? null
  }

  key(index: number): string | null {
    const keys = Object.keys(this.store)
    return keys[index] ?? null
  }

  removeItem(key: string): void {
    delete this.store[key]
  }

  setItem(key: string, value: string): void {
    this.store[key] = value
  }
}

// Replace browser storage with mock implementations
const mockLocalStorage = new MockStorage()
const mockSessionStorage = new MockStorage()

vi.stubGlobal('localStorage', mockLocalStorage)
vi.stubGlobal('sessionStorage', mockSessionStorage)

// ============================================================================
// Global Fetch Mock
// ============================================================================

/**
 * Default mock fetch implementation
 * Returns a successful empty response by default
 *
 * Override in individual tests:
 * ```ts
 * vi.mocked(global.fetch).mockResolvedValueOnce({
 *   ok: true,
 *   json: () => Promise.resolve({ data: 'test' }),
 * } as Response)
 * ```
 */
const mockFetch = vi.fn(() =>
  Promise.resolve({
    ok: true,
    status: 200,
    statusText: 'OK',
    json: () => Promise.resolve({}),
    text: () => Promise.resolve(''),
    blob: () => Promise.resolve(new Blob()),
    headers: new Headers(),
    redirected: false,
    type: 'basic' as ResponseType,
    url: '',
    clone: vi.fn(),
    body: null,
    bodyUsed: false,
    arrayBuffer: () => Promise.resolve(new ArrayBuffer(0)),
    formData: () => Promise.resolve(new FormData()),
  } as Response)
)

vi.stubGlobal('fetch', mockFetch)

// ============================================================================
// ResizeObserver Mock (for UI components)
// ============================================================================

/**
 * Mock ResizeObserver
 * Required by some UI components that observe element size changes
 */
const ResizeObserverMock = vi.fn(() => ({
  observe: vi.fn(),
  unobserve: vi.fn(),
  disconnect: vi.fn(),
}))

vi.stubGlobal('ResizeObserver', ResizeObserverMock)

// ============================================================================
// IntersectionObserver Mock (for lazy loading)
// ============================================================================

/**
 * Mock IntersectionObserver
 * Required by components that use intersection-based lazy loading
 */
const IntersectionObserverMock = vi.fn(() => ({
  observe: vi.fn(),
  unobserve: vi.fn(),
  disconnect: vi.fn(),
  root: null,
  rootMargin: '',
  thresholds: [],
  takeRecords: vi.fn(() => []),
}))

vi.stubGlobal('IntersectionObserver', IntersectionObserverMock)

// ============================================================================
// Window/Document Mocks
// ============================================================================

/**
 * Mock window.matchMedia
 * Required by components that use media queries
 */
Object.defineProperty(window, 'matchMedia', {
  writable: true,
  value: vi.fn().mockImplementation((query: string) => ({
    matches: false,
    media: query,
    onchange: null,
    addListener: vi.fn(),
    removeListener: vi.fn(),
    addEventListener: vi.fn(),
    removeEventListener: vi.fn(),
    dispatchEvent: vi.fn(),
  })),
})

/**
 * Mock window.scrollTo
 * Required by components that scroll the page
 */
Object.defineProperty(window, 'scrollTo', {
  writable: true,
  value: vi.fn(),
})

// ============================================================================
// Test Utilities Export
// ============================================================================

/**
 * Reset all mocks between tests
 * Call this in beforeEach or afterEach hooks if needed
 */
export function resetAllMocks(): void {
  mockRouter.push.mockClear()
  mockRouter.replace.mockClear()
  mockRouter.go.mockClear()
  mockRouter.back.mockClear()
  mockRouter.forward.mockClear()
  mockToast.add.mockClear()
  mockToast.remove.mockClear()
  mockToast.clear.mockClear()
  mockFetch.mockClear()
  mockApiData.mockClear()
  mockLocalStorage.clear()
  mockSessionStorage.clear()
}

/**
 * Create a mock API response
 * Utility for mocking fetch responses in tests
 */
export function createMockResponse<T>(data: T, options: Partial<Response> = {}): Response {
  return {
    ok: true,
    status: 200,
    statusText: 'OK',
    json: () => Promise.resolve(data),
    text: () => Promise.resolve(JSON.stringify(data)),
    blob: () => Promise.resolve(new Blob([JSON.stringify(data)])),
    headers: new Headers(),
    redirected: false,
    type: 'basic' as ResponseType,
    url: '',
    clone: vi.fn(),
    body: null,
    bodyUsed: false,
    arrayBuffer: () => Promise.resolve(new ArrayBuffer(0)),
    formData: () => Promise.resolve(new FormData()),
    ...options,
  } as Response
}

/**
 * Create a mock error response
 * Utility for testing error handling
 */
export function createMockErrorResponse(
  status: number,
  message: string
): Response {
  return {
    ok: false,
    status,
    statusText: message,
    json: () => Promise.resolve({ error: message }),
    text: () => Promise.resolve(message),
    blob: () => Promise.resolve(new Blob()),
    headers: new Headers(),
    redirected: false,
    type: 'basic' as ResponseType,
    url: '',
    clone: vi.fn(),
    body: null,
    bodyUsed: false,
    arrayBuffer: () => Promise.resolve(new ArrayBuffer(0)),
    formData: () => Promise.resolve(new FormData()),
  } as Response
}
