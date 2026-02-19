/**
 * Auth Store Tests
 *
 * Tests for the Pinia authentication store including:
 * - Initial state values
 * - Token management (setTokenPairs)
 * - User management (setUser, getUser)
 * - Hospital management (setCurrentHospital, getCurrentHospital)
 * - Authentication state (isAuthenticated getter)
 * - User refresh (refreshUser action)
 * - Token refresh (refreshAccessToken action)
 * - Logout functionality
 *
 * @see auth.ts
 */

import { describe, it, expect, beforeEach, vi } from 'vitest'
import { setActivePinia, createPinia } from 'pinia'
import { useAuthStore } from './auth'
import { mockRouter, resetAllMocks } from '~/test/setup'
import type { ILoginResponse, IUser, IHospital } from '../types/IUsers'
import { createMockJwt } from '../utils/jwt'

// ============================================================================
// Mock Dependencies
// ============================================================================

// Mock useAuth composable for refreshUser action
const mockGetUserInfo = vi.fn()
const mockAuthComposable = {
  login: vi.fn(),
  logout: vi.fn(),
  register: vi.fn(),
  reset: vi.fn(),
  resetConfirm: vi.fn(),
  getUserInfo: mockGetUserInfo,
}
vi.stubGlobal('useAuth', () => mockAuthComposable)

// Mock fetch for refreshAccessToken action
const mockFetch = vi.fn()
vi.stubGlobal('fetch', mockFetch)

// ============================================================================
// Test Data Fixtures
// ============================================================================

/**
 * Sample hospital data for testing
 */
const createMockHospital = (overrides: Partial<IHospital> = {}): IHospital => ({
  id: '1',
  name: 'Test Hospital',
  city: 'Test City',
  country: 'Test Country',
  phone_number: '+1234567890',
  email: 'hospital@test.com',
  created_at: null,
  updated_at: null,
  ...overrides,
})

/**
 * Sample user data for testing
 */
const createMockUser = (overrides: Partial<IUser> = {}): IUser => ({
  email: 'test@example.com',
  profile: {
    first_name: 'Test',
    last_name: 'User',
    phone_number: '+1234567890',
  },
  hospitals: [
    createMockHospital({ id: '1', name: 'Hospital One' }),
    createMockHospital({ id: '2', name: 'Hospital Two' }),
  ],
  ...overrides,
})

/**
 * Sample token pair data for testing
 */
const createMockTokenPairs = (overrides: Partial<ILoginResponse> = {}): ILoginResponse => ({
  access: 'mock-access-token',
  refresh: 'mock-refresh-token',
  ...overrides,
})

// ============================================================================
// Test Suite
// ============================================================================

describe('Auth Store', () => {
  beforeEach(() => {
    // Create fresh Pinia instance for each test
    setActivePinia(createPinia())

    // Reset all mocks between tests
    resetAllMocks()
    mockGetUserInfo.mockReset()
    mockFetch.mockReset()
  })

  // ==========================================================================
  // Initial State Tests
  // ==========================================================================

  describe('initial state', () => {
    it('initializes with null access token', () => {
      const store = useAuthStore()
      expect(store.access).toBeNull()
    })

    it('initializes with null refresh token', () => {
      const store = useAuthStore()
      expect(store.refresh).toBeNull()
    })

    it('initializes with null user', () => {
      const store = useAuthStore()
      expect(store.user).toBeNull()
    })

    it('initializes with null currentHospital', () => {
      const store = useAuthStore()
      expect(store.currentHospital).toBeNull()
    })

    it('initializes with isAuthenticated as false', () => {
      const store = useAuthStore()
      expect(store.isAuthenticated).toBe(false)
    })
  })

  // ==========================================================================
  // isAuthenticated Getter Tests
  // ==========================================================================

  describe('isAuthenticated getter', () => {
    it('returns false when access token is null', () => {
      const store = useAuthStore()
      store.access = null
      expect(store.isAuthenticated).toBe(false)
    })

    it('returns false when access token is empty string', () => {
      const store = useAuthStore()
      store.access = ''
      expect(store.isAuthenticated).toBe(false)
    })

    it('returns true when access token is present', () => {
      const store = useAuthStore()
      store.access = 'valid-access-token'
      expect(store.isAuthenticated).toBe(true)
    })
  })

  // ==========================================================================
  // Token Expiration Getters Tests
  // ==========================================================================

  describe('accessTokenExpirationInfo getter', () => {
    it('returns null when access token is null', () => {
      const store = useAuthStore()
      store.access = null
      expect(store.accessTokenExpirationInfo).toBeNull()
    })

    it('returns null when access token is empty string', () => {
      const store = useAuthStore()
      store.access = ''
      expect(store.accessTokenExpirationInfo).toBeNull()
    })

    it('returns expiration info for valid JWT token', () => {
      const store = useAuthStore()
      const now = Math.floor(Date.now() / 1000)
      const token = createMockJwt({
        exp: now + 3600, // Expires in 1 hour
        iat: now - 600, // Issued 10 minutes ago
      })
      store.access = token

      const info = store.accessTokenExpirationInfo
      expect(info).not.toBeNull()
      expect(info!.isExpired).toBe(false)
      expect(info!.expiresAt).toBe((now + 3600) * 1000)
      expect(info!.issuedAt).toBe((now - 600) * 1000)
    })

    it('returns isExpired true for expired token', () => {
      const store = useAuthStore()
      const now = Math.floor(Date.now() / 1000)
      const token = createMockJwt({
        exp: now - 3600, // Expired 1 hour ago
        iat: now - 7200, // Issued 2 hours ago
      })
      store.access = token

      const info = store.accessTokenExpirationInfo
      expect(info).not.toBeNull()
      expect(info!.isExpired).toBe(true)
    })

    it('returns needsRefresh true when token is past 80% lifetime', () => {
      const store = useAuthStore()
      const now = Math.floor(Date.now() / 1000)
      // Token with 100 second lifetime, 90 seconds have passed (90%)
      const token = createMockJwt({
        exp: now + 10, // Expires in 10 seconds
        iat: now - 90, // Issued 90 seconds ago
      })
      store.access = token

      const info = store.accessTokenExpirationInfo
      expect(info).not.toBeNull()
      expect(info!.needsRefresh).toBe(true)
      expect(info!.isExpired).toBe(false)
    })

    it('returns needsRefresh false when token is fresh', () => {
      const store = useAuthStore()
      const now = Math.floor(Date.now() / 1000)
      // Token with 100 second lifetime, only 10 seconds have passed (10%)
      const token = createMockJwt({
        exp: now + 90, // Expires in 90 seconds
        iat: now - 10, // Issued 10 seconds ago
      })
      store.access = token

      const info = store.accessTokenExpirationInfo
      expect(info).not.toBeNull()
      expect(info!.needsRefresh).toBe(false)
      expect(info!.isExpired).toBe(false)
    })
  })

  describe('accessTokenNeedsRefresh getter', () => {
    it('returns false when access token is null', () => {
      const store = useAuthStore()
      store.access = null
      expect(store.accessTokenNeedsRefresh).toBe(false)
    })

    it('returns false when access token is empty string', () => {
      const store = useAuthStore()
      store.access = ''
      expect(store.accessTokenNeedsRefresh).toBe(false)
    })

    it('returns true for expired token', () => {
      const store = useAuthStore()
      const now = Math.floor(Date.now() / 1000)
      const token = createMockJwt({
        exp: now - 3600, // Expired 1 hour ago
        iat: now - 7200,
      })
      store.access = token
      expect(store.accessTokenNeedsRefresh).toBe(true)
    })

    it('returns true when token is past 80% lifetime', () => {
      const store = useAuthStore()
      const now = Math.floor(Date.now() / 1000)
      // Token with 1000 second lifetime, 850 seconds have passed (85%)
      const token = createMockJwt({
        exp: now + 150, // 150 seconds left
        iat: now - 850, // 850 seconds ago
      })
      store.access = token
      expect(store.accessTokenNeedsRefresh).toBe(true)
    })

    it('returns false when token is fresh (under 80% lifetime)', () => {
      const store = useAuthStore()
      const now = Math.floor(Date.now() / 1000)
      // Token with 1000 second lifetime, only 100 seconds have passed (10%)
      const token = createMockJwt({
        exp: now + 900, // 900 seconds left
        iat: now - 100, // 100 seconds ago
      })
      store.access = token
      expect(store.accessTokenNeedsRefresh).toBe(false)
    })

    it('returns true for malformed token (safety fallback)', () => {
      const store = useAuthStore()
      store.access = 'invalid-jwt-token'
      expect(store.accessTokenNeedsRefresh).toBe(true)
    })
  })

  describe('accessTokenExpiresAt getter', () => {
    it('returns null when access token is null', () => {
      const store = useAuthStore()
      store.access = null
      expect(store.accessTokenExpiresAt).toBeNull()
    })

    it('returns null when access token is empty string', () => {
      const store = useAuthStore()
      store.access = ''
      expect(store.accessTokenExpiresAt).toBeNull()
    })

    it('returns expiration timestamp in milliseconds for valid token', () => {
      const store = useAuthStore()
      const now = Math.floor(Date.now() / 1000)
      const expirationTime = now + 3600
      const token = createMockJwt({
        exp: expirationTime,
        iat: now,
      })
      store.access = token

      expect(store.accessTokenExpiresAt).toBe(expirationTime * 1000)
    })

    it('returns null for token without exp claim', () => {
      const store = useAuthStore()
      const token = createMockJwt({
        iat: Math.floor(Date.now() / 1000),
        // No exp claim
      })
      store.access = token
      expect(store.accessTokenExpiresAt).toBeNull()
    })

    it('returns null for malformed token', () => {
      const store = useAuthStore()
      store.access = 'not-a-valid-jwt'
      expect(store.accessTokenExpiresAt).toBeNull()
    })
  })

  describe('accessTokenIsExpired getter', () => {
    it('returns false when access token is null', () => {
      const store = useAuthStore()
      store.access = null
      expect(store.accessTokenIsExpired).toBe(false)
    })

    it('returns false when access token is empty string', () => {
      const store = useAuthStore()
      store.access = ''
      expect(store.accessTokenIsExpired).toBe(false)
    })

    it('returns false for non-expired token', () => {
      const store = useAuthStore()
      const now = Math.floor(Date.now() / 1000)
      const token = createMockJwt({
        exp: now + 3600, // Expires in 1 hour
        iat: now,
      })
      store.access = token
      expect(store.accessTokenIsExpired).toBe(false)
    })

    it('returns true for expired token', () => {
      const store = useAuthStore()
      const now = Math.floor(Date.now() / 1000)
      const token = createMockJwt({
        exp: now - 3600, // Expired 1 hour ago
        iat: now - 7200,
      })
      store.access = token
      expect(store.accessTokenIsExpired).toBe(true)
    })

    it('returns true for malformed token (safety fallback)', () => {
      const store = useAuthStore()
      store.access = 'not-a-valid-jwt'
      expect(store.accessTokenIsExpired).toBe(true)
    })

    it('returns true for token that just expired', () => {
      const store = useAuthStore()
      const now = Math.floor(Date.now() / 1000)
      const token = createMockJwt({
        exp: now - 1, // Expired 1 second ago
        iat: now - 3600,
      })
      store.access = token
      expect(store.accessTokenIsExpired).toBe(true)
    })
  })

  // ==========================================================================
  // setTokenPairs Action Tests
  // ==========================================================================

  describe('setTokenPairs action', () => {
    it('sets access token from token pairs', () => {
      const store = useAuthStore()
      const tokenPairs = createMockTokenPairs()

      store.setTokenPairs(tokenPairs)

      expect(store.access).toBe('mock-access-token')
    })

    it('sets refresh token from token pairs', () => {
      const store = useAuthStore()
      const tokenPairs = createMockTokenPairs()

      store.setTokenPairs(tokenPairs)

      expect(store.refresh).toBe('mock-refresh-token')
    })

    it('updates isAuthenticated to true after setting tokens', () => {
      const store = useAuthStore()
      const tokenPairs = createMockTokenPairs()

      expect(store.isAuthenticated).toBe(false)
      store.setTokenPairs(tokenPairs)
      expect(store.isAuthenticated).toBe(true)
    })

    it('overwrites existing tokens with new values', () => {
      const store = useAuthStore()
      store.access = 'old-access-token'
      store.refresh = 'old-refresh-token'

      const newTokenPairs = createMockTokenPairs({
        access: 'new-access-token',
        refresh: 'new-refresh-token',
      })

      store.setTokenPairs(newTokenPairs)

      expect(store.access).toBe('new-access-token')
      expect(store.refresh).toBe('new-refresh-token')
    })
  })

  // ==========================================================================
  // setUser Action Tests
  // ==========================================================================

  describe('setUser action', () => {
    it('sets user data in store', () => {
      const store = useAuthStore()
      const mockUser = createMockUser()

      store.setUser(mockUser)

      expect(store.user).toEqual(mockUser)
    })

    it('sets first hospital as currentHospital when no hospital is selected', () => {
      const store = useAuthStore()
      const mockUser = createMockUser()

      store.setUser(mockUser)

      expect(store.currentHospital).toEqual(mockUser.hospitals[0])
    })

    it('preserves currentHospital if it exists in user hospitals list', () => {
      const store = useAuthStore()
      const hospital2 = createMockHospital({ id: '2', name: 'Hospital Two' })
      store.currentHospital = hospital2

      const mockUser = createMockUser()
      store.setUser(mockUser)

      expect(store.currentHospital?.id).toBe('2')
    })

    it('falls back to first hospital when currentHospital is not in user hospitals', () => {
      const store = useAuthStore()
      const nonExistentHospital = createMockHospital({ id: '999', name: 'Non-Existent' })
      store.currentHospital = nonExistentHospital

      const mockUser = createMockUser()
      store.setUser(mockUser)

      expect(store.currentHospital).toEqual(mockUser.hospitals[0])
    })

    it('keeps currentHospital null when user has no hospitals', () => {
      const store = useAuthStore()
      const mockUser = createMockUser({ hospitals: [] })

      store.setUser(mockUser)

      expect(store.currentHospital).toBeNull()
    })

    it('handles user with single hospital', () => {
      const store = useAuthStore()
      const singleHospital = createMockHospital({ id: '1', name: 'Only Hospital' })
      const mockUser = createMockUser({ hospitals: [singleHospital] })

      store.setUser(mockUser)

      expect(store.currentHospital).toEqual(singleHospital)
    })
  })

  // ==========================================================================
  // setCurrentHospital Action Tests
  // ==========================================================================

  describe('setCurrentHospital action', () => {
    it('sets currentHospital by id from user hospitals', () => {
      const store = useAuthStore()
      const mockUser = createMockUser()
      store.user = mockUser

      store.setCurrentHospital('2')

      expect(store.currentHospital?.id).toBe('2')
      expect(store.currentHospital?.name).toBe('Hospital Two')
    })

    it('sets currentHospital to undefined when id does not match any hospital', () => {
      const store = useAuthStore()
      const mockUser = createMockUser()
      store.user = mockUser

      store.setCurrentHospital('non-existent-id')

      expect(store.currentHospital).toBeUndefined()
    })

    it('changes currentHospital from one to another', () => {
      const store = useAuthStore()
      const mockUser = createMockUser()
      store.user = mockUser
      store.currentHospital = mockUser.hospitals[0]

      store.setCurrentHospital('2')

      expect(store.currentHospital?.id).toBe('2')
    })
  })

  // ==========================================================================
  // getUser Action Tests
  // ==========================================================================

  describe('getUser action', () => {
    it('returns null when no user is set', () => {
      const store = useAuthStore()

      const result = store.getUser()

      expect(result).toBeNull()
    })

    it('returns user when user is set', () => {
      const store = useAuthStore()
      const mockUser = createMockUser()
      store.user = mockUser

      const result = store.getUser()

      expect(result).toEqual(mockUser)
    })
  })

  // ==========================================================================
  // getCurrentHospital Action Tests
  // ==========================================================================

  describe('getCurrentHospital action', () => {
    it('returns null when no hospital is selected', () => {
      const store = useAuthStore()

      const result = store.getCurrentHospital()

      expect(result).toBeNull()
    })

    it('returns currentHospital when hospital is selected', () => {
      const store = useAuthStore()
      const mockHospital = createMockHospital()
      store.currentHospital = mockHospital

      const result = store.getCurrentHospital()

      expect(result).toEqual(mockHospital)
    })
  })

  // ==========================================================================
  // refreshUser Action Tests
  // ==========================================================================

  describe('refreshUser action', () => {
    it('calls getUserInfo with current access token', async () => {
      const store = useAuthStore()
      store.access = 'current-access-token'
      store.currentHospital = createMockHospital({ id: '1' })
      const mockUser = createMockUser()
      mockGetUserInfo.mockResolvedValue(mockUser)

      await store.refreshUser()

      expect(mockGetUserInfo).toHaveBeenCalledWith('current-access-token')
    })

    it('updates user when getUserInfo succeeds', async () => {
      const store = useAuthStore()
      store.access = 'current-access-token'
      store.currentHospital = createMockHospital({ id: '1' })
      const mockUser = createMockUser()
      mockGetUserInfo.mockResolvedValue(mockUser)

      await store.refreshUser()

      expect(store.user).toEqual(mockUser)
    })

    it('calls logout when getUserInfo returns null', async () => {
      const store = useAuthStore()
      store.access = 'current-access-token'
      store.currentHospital = createMockHospital({ id: '1' })
      mockGetUserInfo.mockResolvedValue(null)

      await store.refreshUser()

      expect(store.access).toBeNull()
      expect(store.refresh).toBeNull()
      expect(store.user).toBeNull()
      expect(mockRouter.push).toHaveBeenCalledWith('/login')
    })

    it('calls logout when getUserInfo throws an error', async () => {
      const store = useAuthStore()
      store.access = 'current-access-token'
      store.currentHospital = createMockHospital({ id: '1' })
      mockGetUserInfo.mockRejectedValue(new Error('Network error'))

      await store.refreshUser()

      expect(store.access).toBeNull()
      expect(store.refresh).toBeNull()
      expect(store.user).toBeNull()
      expect(mockRouter.push).toHaveBeenCalledWith('/login')
    })

    it('preserves currentHospital after successful refresh', async () => {
      const store = useAuthStore()
      store.access = 'current-access-token'
      const currentHospital = createMockHospital({ id: '2', name: 'Hospital Two' })
      store.currentHospital = currentHospital
      const mockUser = createMockUser()
      mockGetUserInfo.mockResolvedValue(mockUser)

      await store.refreshUser()

      expect(store.currentHospital?.id).toBe('2')
    })
  })

  // ==========================================================================
  // refreshAccessToken Action Tests
  // ==========================================================================

  describe('refreshAccessToken action', () => {
    it('returns false and calls logout when refresh token is missing', async () => {
      const store = useAuthStore()
      store.refresh = null
      store.access = 'some-access-token'

      const result = await store.refreshAccessToken()

      expect(result).toBe(false)
      expect(store.access).toBeNull()
      expect(store.refresh).toBeNull()
      expect(mockRouter.push).toHaveBeenCalledWith('/login')
    })

    it('calls fetch with correct endpoint and payload', async () => {
      const store = useAuthStore()
      store.refresh = 'valid-refresh-token'
      mockFetch.mockResolvedValue({
        ok: true,
        status: 200,
        json: () => Promise.resolve({ access: 'new-access-token' }),
      })

      await store.refreshAccessToken()

      expect(mockFetch).toHaveBeenCalledWith('/api/token/refresh/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ refresh: 'valid-refresh-token' }),
      })
    })

    it('updates access token and returns true on successful refresh', async () => {
      const store = useAuthStore()
      store.refresh = 'valid-refresh-token'
      store.access = 'old-access-token'
      mockFetch.mockResolvedValue({
        ok: true,
        status: 200,
        json: () => Promise.resolve({ access: 'new-access-token' }),
      })

      const result = await store.refreshAccessToken()

      expect(result).toBe(true)
      expect(store.access).toBe('new-access-token')
      expect(store.refresh).toBe('valid-refresh-token')
    })

    it('returns false and calls logout on fetch error', async () => {
      const store = useAuthStore()
      store.refresh = 'valid-refresh-token'
      store.access = 'old-access-token'
      mockFetch.mockResolvedValue({
        ok: false,
        status: 401,
      })

      const result = await store.refreshAccessToken()

      expect(result).toBe(false)
      expect(store.access).toBeNull()
      expect(store.refresh).toBeNull()
      expect(mockRouter.push).toHaveBeenCalledWith('/login')
    })

    it('returns false and calls logout on network error', async () => {
      const store = useAuthStore()
      store.refresh = 'valid-refresh-token'
      mockFetch.mockRejectedValue(new Error('Network error'))

      const result = await store.refreshAccessToken()

      expect(result).toBe(false)
      expect(store.access).toBeNull()
      expect(store.refresh).toBeNull()
      expect(mockRouter.push).toHaveBeenCalledWith('/login')
    })
  })

  // ==========================================================================
  // Logout Action Tests
  // ==========================================================================

  describe('logout action', () => {
    it('clears access token', () => {
      const store = useAuthStore()
      store.access = 'valid-access-token'

      store.logout()

      expect(store.access).toBeNull()
    })

    it('clears refresh token', () => {
      const store = useAuthStore()
      store.refresh = 'valid-refresh-token'

      store.logout()

      expect(store.refresh).toBeNull()
    })

    it('clears user data', () => {
      const store = useAuthStore()
      store.user = createMockUser()

      store.logout()

      expect(store.user).toBeNull()
    })

    it('sets isAuthenticated to false after logout', () => {
      const store = useAuthStore()
      store.access = 'valid-access-token'
      expect(store.isAuthenticated).toBe(true)

      store.logout()

      expect(store.isAuthenticated).toBe(false)
    })

    it('redirects to login page', () => {
      const store = useAuthStore()
      store.access = 'valid-access-token'

      store.logout()

      expect(mockRouter.push).toHaveBeenCalledWith('/login')
    })

    it('clears all auth state in single logout call', () => {
      const store = useAuthStore()
      store.access = 'valid-access-token'
      store.refresh = 'valid-refresh-token'
      store.user = createMockUser()

      store.logout()

      expect(store.access).toBeNull()
      expect(store.refresh).toBeNull()
      expect(store.user).toBeNull()
      expect(store.isAuthenticated).toBe(false)
    })
  })

  // ==========================================================================
  // Persistence Configuration Tests
  // ==========================================================================

  describe('persistence configuration', () => {
    it('store has persist option enabled', () => {
      const store = useAuthStore()
      expect(store.$persist).toBeDefined()
    })
  })
})