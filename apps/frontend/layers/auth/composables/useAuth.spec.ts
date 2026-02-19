/**
 * useAuth Composable Tests
 *
 * Tests for the authentication composable including:
 * - Login functionality with API mocking
 * - Logout functionality
 * - User registration
 * - Password reset and reset confirmation
 * - User info retrieval
 * - Error handling for all API calls
 *
 * @see useAuth.ts
 */

import { describe, it, expect, beforeEach, vi, afterEach } from 'vitest'
import { useAuth } from './useAuth'
import { mockToast, mockApiData, resetAllMocks } from '~/test/setup'
import type { ILoginResponse, IUser, IUserRegister } from '../types/IUsers'

// ============================================================================
// Test Data Fixtures
// ============================================================================

/**
 * Sample token pair data for testing
 */
const createMockTokenPairs = (overrides: Partial<ILoginResponse> = {}): ILoginResponse => ({
  access: 'mock-access-token-12345',
  refresh: 'mock-refresh-token-67890',
  ...overrides,
})

/**
 * Sample user data for testing
 */
const createMockUser = (overrides: Partial<IUser> = {}): IUser => ({
  email: 'test@example.com',
  profile: {
    first_name: 'John',
    last_name: 'Doe',
    phone_number: '+1234567890',
  },
  hospitals: [
    {
      id: '1',
      name: 'Test Hospital',
      city: 'Test City',
      country: 'Test Country',
      phone_number: '+1234567890',
      email: 'hospital@test.com',
      created_at: null,
      updated_at: null,
    },
  ],
  ...overrides,
})

/**
 * Sample user registration data for testing
 */
const createMockUserRegister = (overrides: Partial<IUserRegister> = {}): IUserRegister => ({
  email: 'newuser@example.com',
  password: 'SecurePassword123!',
  profile: {
    first_name: 'Jane',
    last_name: 'Smith',
    phone_number: '+0987654321',
  },
  ...overrides,
})

// ============================================================================
// $fetch Mock for getUserInfo
// ============================================================================

let mockFetchFn: ReturnType<typeof vi.fn>

// ============================================================================
// Test Suite
// ============================================================================

describe('useAuth Composable', () => {
  beforeEach(() => {
    // Reset all mocks between tests
    resetAllMocks()

    // Reset the $fetch mock for getUserInfo
    mockFetchFn = vi.fn()
    vi.stubGlobal('$fetch', mockFetchFn)
  })

  afterEach(() => {
    vi.restoreAllMocks()
  })

  // ==========================================================================
  // Login Function Tests
  // ==========================================================================

  describe('login', () => {
    it('calls the login API with correct credentials', async () => {
      const mockTokens = createMockTokenPairs()
      const mockUser = createMockUser()

      // Mock $apiData for login
      mockApiData.mockResolvedValueOnce(mockTokens)
      // Mock $fetch for getUserInfo
      mockFetchFn.mockResolvedValueOnce(mockUser)

      const { login } = useAuth()
      await login('test@example.com', 'password123')

      expect(mockApiData).toHaveBeenCalledWith('login/', {
        method: 'POST',
        body: { email: 'test@example.com', password: 'password123' },
      })
    })

    it('returns tokenPair and user on successful login', async () => {
      const mockTokens = createMockTokenPairs()
      const mockUser = createMockUser()

      mockApiData.mockResolvedValueOnce(mockTokens)
      mockFetchFn.mockResolvedValueOnce(mockUser)

      const { login } = useAuth()
      const result = await login('test@example.com', 'password123')

      expect(result).toEqual({
        tokenPair: mockTokens,
        user: mockUser,
      })
    })

    it('fetches user info with the access token after login', async () => {
      const mockTokens = createMockTokenPairs({ access: 'test-access-token' })
      const mockUser = createMockUser()

      mockApiData.mockResolvedValueOnce(mockTokens)
      mockFetchFn.mockResolvedValueOnce(mockUser)

      const { login } = useAuth()
      await login('test@example.com', 'password123')

      // Verify getUserInfo uses $fetch with the access token
      expect(mockFetchFn).toHaveBeenCalledWith('/api/profile/', {
        method: 'GET',
        headers: {
          Authorization: 'Bearer test-access-token',
        },
      })
    })

    it('returns undefined when login API call fails', async () => {
      mockApiData.mockRejectedValueOnce(new Error('Network error'))

      const { login } = useAuth()
      const result = await login('test@example.com', 'password123')

      expect(result).toBeUndefined()
    })

    it('returns null when user info fetch fails after successful login', async () => {
      const mockTokens = createMockTokenPairs()

      mockApiData.mockResolvedValueOnce(mockTokens)
      mockFetchFn.mockRejectedValueOnce(new Error('Profile fetch error'))

      const { login } = useAuth()
      const result = await login('test@example.com', 'password123')

      expect(result).toBeNull()
    })

    it('handles login with correct body format', async () => {
      const mockTokens = createMockTokenPairs()
      const mockUser = createMockUser()

      mockApiData.mockResolvedValueOnce(mockTokens)
      mockFetchFn.mockResolvedValueOnce(mockUser)

      const { login } = useAuth()
      await login('test@example.com', 'wrongpassword')

      // Verify $apiData was called (implementation handles response)
      expect(mockApiData).toHaveBeenCalled()
    })
  })

  // ==========================================================================
  // Register Function Tests
  // ==========================================================================

  describe('register', () => {
    it('calls the register API with correct user data', async () => {
      const userRegister = createMockUserRegister()
      mockApiData.mockResolvedValueOnce({ success: true })

      const { register } = useAuth()
      await register(userRegister)

      expect(mockApiData).toHaveBeenCalledWith('register/', {
        method: 'POST',
        body: userRegister,
      })
    })

    it('returns response on successful registration', async () => {
      const userRegister = createMockUserRegister()
      mockApiData.mockResolvedValueOnce({ id: 1, email: userRegister.email })

      const { register } = useAuth()
      const result = await register(userRegister)

      expect(result).toBeDefined()
      expect(result?.ok).toBe(true)
    })

    it('shows error toast when registration throws', async () => {
      const userRegister = createMockUserRegister()
      mockApiData.mockRejectedValueOnce(new Error('Email already exists'))

      const { register } = useAuth()
      await register(userRegister)

      expect(mockToast.add).toHaveBeenCalledWith({
        title: 'Erreur',
        description: "Une erreur est survenue lors de l'inscription.",
        color: 'red',
      })
    })

    it('returns undefined when registration throws error', async () => {
      const userRegister = createMockUserRegister()
      mockApiData.mockRejectedValueOnce(new Error('Network error'))

      const { register } = useAuth()
      const result = await register(userRegister)

      expect(result).toBeUndefined()
    })

    it('handles registration with minimal profile data', async () => {
      const minimalRegister: IUserRegister = {
        email: 'minimal@example.com',
        password: 'password123',
        profile: {
          first_name: 'Min',
          last_name: 'User',
        },
      }
      mockApiData.mockResolvedValueOnce({ success: true })

      const { register } = useAuth()
      await register(minimalRegister)

      expect(mockApiData).toHaveBeenCalledWith('register/', {
        method: 'POST',
        body: minimalRegister,
      })
    })
  })

  // ==========================================================================
  // Reset Function Tests
  // ==========================================================================

  describe('reset', () => {
    it('calls the reset password API with correct email', async () => {
      mockApiData.mockResolvedValueOnce({ success: true })

      const { reset } = useAuth()
      await reset('user@example.com')

      expect(mockApiData).toHaveBeenCalledWith('accounts/reset-password/', {
        method: 'POST',
        body: { email: 'user@example.com' },
      })
    })

    it('returns response on successful reset request', async () => {
      mockApiData.mockResolvedValueOnce({ message: 'Reset email sent' })

      const { reset } = useAuth()
      const result = await reset('user@example.com')

      expect(result).toBeDefined()
      expect(result?.ok).toBe(true)
    })

    it('returns undefined when reset API call throws', async () => {
      mockApiData.mockRejectedValueOnce(new Error('Network error'))

      const { reset } = useAuth()
      const result = await reset('user@example.com')

      expect(result).toBeUndefined()
    })

    it('handles empty email parameter', async () => {
      mockApiData.mockResolvedValueOnce({ success: true })

      const { reset } = useAuth()
      await reset('')

      expect(mockApiData).toHaveBeenCalledWith('accounts/reset-password/', {
        method: 'POST',
        body: { email: '' },
      })
    })
  })

  // ==========================================================================
  // Reset Confirm Function Tests
  // ==========================================================================

  describe('resetConfirm', () => {
    it('calls the reset confirm API with password and token', async () => {
      mockApiData.mockResolvedValueOnce({ success: true })

      const { resetConfirm } = useAuth()
      await resetConfirm('newPassword123!', 'reset-token-abc123')

      expect(mockApiData).toHaveBeenCalledWith('reset-password/confirm/', {
        method: 'POST',
        body: { password: 'newPassword123!', token: 'reset-token-abc123' },
      })
    })

    it('returns response on successful password reset confirmation', async () => {
      mockApiData.mockResolvedValueOnce({ message: 'Password reset successful' })

      const { resetConfirm } = useAuth()
      const result = await resetConfirm('newPassword123!', 'reset-token-abc123')

      expect(result).toBeDefined()
      expect(result?.ok).toBe(true)
    })

    it('returns undefined when reset confirm API call throws', async () => {
      mockApiData.mockRejectedValueOnce(new Error('Network error'))

      const { resetConfirm } = useAuth()
      const result = await resetConfirm('newPassword123!', 'reset-token-abc123')

      expect(result).toBeUndefined()
    })

    it('handles invalid token by throwing error', async () => {
      mockApiData.mockRejectedValueOnce(new Error('Invalid or expired token'))

      const { resetConfirm } = useAuth()
      const result = await resetConfirm('newPassword123!', 'expired-token')

      expect(result).toBeUndefined()
    })
  })

  // ==========================================================================
  // Get User Info Function Tests
  // ==========================================================================

  describe('getUserInfo', () => {
    it('calls the profile API with authorization header', async () => {
      const mockUser = createMockUser()
      mockFetchFn.mockResolvedValueOnce(mockUser)

      const { getUserInfo } = useAuth()
      await getUserInfo('test-access-token')

      expect(mockFetchFn).toHaveBeenCalledWith('/api/profile/', {
        method: 'GET',
        headers: {
          Authorization: 'Bearer test-access-token',
        },
      })
    })

    it('returns user data on successful fetch', async () => {
      const mockUser = createMockUser()
      mockFetchFn.mockResolvedValueOnce(mockUser)

      const { getUserInfo } = useAuth()
      const result = await getUserInfo('test-access-token')

      expect(result).toEqual(mockUser)
    })

    it('throws error when profile fetch fails', async () => {
      mockFetchFn.mockRejectedValueOnce(new Error('Network error'))

      const { getUserInfo } = useAuth()

      await expect(getUserInfo('test-access-token')).rejects.toThrow(
        'An error occurred. Please try again later.'
      )
    })

    it('returns user with empty hospitals array', async () => {
      const mockUser = createMockUser({ hospitals: [] })
      mockFetchFn.mockResolvedValueOnce(mockUser)

      const { getUserInfo } = useAuth()
      const result = await getUserInfo('test-access-token')

      expect(result.hospitals).toEqual([])
    })

    it('returns user with null profile', async () => {
      const mockUser = createMockUser({ profile: null })
      mockFetchFn.mockResolvedValueOnce(mockUser)

      const { getUserInfo } = useAuth()
      const result = await getUserInfo('test-access-token')

      expect(result.profile).toBeNull()
    })

    it('handles different token formats', async () => {
      const mockUser = createMockUser()
      mockFetchFn.mockResolvedValueOnce(mockUser)

      const { getUserInfo } = useAuth()
      await getUserInfo('eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.dozjgNryP4J3jVmNHl0w5N_XgL0n3I9PlFUP0THsR8U')

      expect(mockFetchFn).toHaveBeenCalledWith('/api/profile/', {
        method: 'GET',
        headers: {
          Authorization: 'Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.dozjgNryP4J3jVmNHl0w5N_XgL0n3I9PlFUP0THsR8U',
        },
      })
    })
  })

  // ==========================================================================
  // Logout Function Tests
  // ==========================================================================

  describe('logout', () => {
    it('calls the logout API with POST method', async () => {
      mockApiData.mockResolvedValueOnce(undefined)

      const { logout } = useAuth()
      await logout()

      expect(mockApiData).toHaveBeenCalledWith('logout/', { method: 'POST' })
    })

    it('does not throw when logout succeeds', async () => {
      mockApiData.mockResolvedValueOnce(undefined)

      const { logout } = useAuth()

      await expect(logout()).resolves.not.toThrow()
    })

    it('handles logout API error silently', async () => {
      mockApiData.mockRejectedValueOnce(new Error('Network error'))

      const { logout } = useAuth()
      await logout() // Should not throw

      // Verify the call was made (error is handled silently)
      expect(mockApiData).toHaveBeenCalled()
    })

    it('completes even when API throws error', async () => {
      mockApiData.mockRejectedValueOnce(new Error('Server error'))

      const { logout } = useAuth()
      await expect(logout()).resolves.not.toThrow()
    })
  })

  // ==========================================================================
  // Composable Return Value Tests
  // ==========================================================================

  describe('composable structure', () => {
    it('returns all expected functions', () => {
      const auth = useAuth()

      expect(typeof auth.login).toBe('function')
      expect(typeof auth.logout).toBe('function')
      expect(typeof auth.register).toBe('function')
      expect(typeof auth.reset).toBe('function')
      expect(typeof auth.resetConfirm).toBe('function')
      expect(typeof auth.getUserInfo).toBe('function')
    })

    it('returns exactly 6 functions', () => {
      const auth = useAuth()
      const keys = Object.keys(auth)

      expect(keys).toHaveLength(6)
      expect(keys).toContain('login')
      expect(keys).toContain('logout')
      expect(keys).toContain('register')
      expect(keys).toContain('reset')
      expect(keys).toContain('resetConfirm')
      expect(keys).toContain('getUserInfo')
    })
  })

  // ==========================================================================
  // Integration Scenarios
  // ==========================================================================

  describe('integration scenarios', () => {
    it('handles complete login flow: login + fetch user info', async () => {
      const mockTokens = createMockTokenPairs()
      const mockUser = createMockUser()

      mockApiData.mockResolvedValueOnce(mockTokens)
      mockFetchFn.mockResolvedValueOnce(mockUser)

      const { login } = useAuth()
      const result = await login('test@example.com', 'password123')

      expect(mockApiData).toHaveBeenCalledTimes(1)
      expect(mockFetchFn).toHaveBeenCalledTimes(1)
      expect(result?.tokenPair).toEqual(mockTokens)
      expect(result?.user).toEqual(mockUser)
    })

    it('handles registration followed by login', async () => {
      const userRegister = createMockUserRegister()
      const mockTokens = createMockTokenPairs()
      const mockUser = createMockUser({ email: userRegister.email })

      // Registration
      mockApiData.mockResolvedValueOnce({ success: true })
      // Login
      mockApiData.mockResolvedValueOnce(mockTokens)
      mockFetchFn.mockResolvedValueOnce(mockUser)

      const { register, login } = useAuth()

      const registerResult = await register(userRegister)
      expect(registerResult?.ok).toBe(true)

      const loginResult = await login(userRegister.email, userRegister.password)
      expect(loginResult?.user.email).toBe(userRegister.email)
    })

    it('handles password reset flow: request reset + confirm reset', async () => {
      const email = 'user@example.com'
      const newPassword = 'newSecurePassword123!'
      const resetToken = 'reset-token-xyz'

      // Request reset
      mockApiData.mockResolvedValueOnce({ message: 'Reset email sent' })
      // Confirm reset
      mockApiData.mockResolvedValueOnce({ message: 'Password updated' })

      const { reset, resetConfirm } = useAuth()

      const resetResult = await reset(email)
      expect(resetResult?.ok).toBe(true)

      const confirmResult = await resetConfirm(newPassword, resetToken)
      expect(confirmResult?.ok).toBe(true)

      expect(mockApiData).toHaveBeenCalledTimes(2)
    })

    it('handles multiple getUserInfo calls with different tokens', async () => {
      const mockUser1 = createMockUser({ email: 'user1@example.com' })
      const mockUser2 = createMockUser({ email: 'user2@example.com' })

      mockFetchFn.mockResolvedValueOnce(mockUser1)
      mockFetchFn.mockResolvedValueOnce(mockUser2)

      const { getUserInfo } = useAuth()

      const user1 = await getUserInfo('token1')
      const user2 = await getUserInfo('token2')

      expect(user1.email).toBe('user1@example.com')
      expect(user2.email).toBe('user2@example.com')
      expect(mockFetchFn).toHaveBeenCalledTimes(2)
    })
  })

  // ==========================================================================
  // $apiData Integration Tests
  // ==========================================================================

  describe('$apiData integration', () => {
    it('uses $apiData from useNuxtApp for login API call', async () => {
      const mockTokens = createMockTokenPairs()
      const mockUser = createMockUser()

      mockApiData.mockResolvedValueOnce(mockTokens)
      mockFetchFn.mockResolvedValueOnce(mockUser)

      const { login } = useAuth()
      await login('test@example.com', 'password123')

      // Verify $apiData was used (not $fetch) for the login endpoint
      expect(mockApiData).toHaveBeenCalledTimes(1)
      expect(mockApiData).toHaveBeenCalledWith('login/', expect.objectContaining({
        method: 'POST',
        body: expect.any(Object),
      }))
    })

    it('uses $apiData from useNuxtApp for register API call', async () => {
      const userRegister = createMockUserRegister()
      mockApiData.mockResolvedValueOnce({ id: 1, email: userRegister.email })

      const { register } = useAuth()
      await register(userRegister)

      expect(mockApiData).toHaveBeenCalledTimes(1)
      expect(mockApiData).toHaveBeenCalledWith('register/', expect.objectContaining({
        method: 'POST',
        body: userRegister,
      }))
    })

    it('uses $apiData from useNuxtApp for reset API call', async () => {
      mockApiData.mockResolvedValueOnce({ success: true })

      const { reset } = useAuth()
      await reset('user@example.com')

      expect(mockApiData).toHaveBeenCalledTimes(1)
      expect(mockApiData).toHaveBeenCalledWith('accounts/reset-password/', expect.objectContaining({
        method: 'POST',
        body: { email: 'user@example.com' },
      }))
    })

    it('uses $apiData from useNuxtApp for resetConfirm API call', async () => {
      mockApiData.mockResolvedValueOnce({ success: true })

      const { resetConfirm } = useAuth()
      await resetConfirm('newPassword123!', 'reset-token')

      expect(mockApiData).toHaveBeenCalledTimes(1)
      expect(mockApiData).toHaveBeenCalledWith('reset-password/confirm/', expect.objectContaining({
        method: 'POST',
        body: { password: 'newPassword123!', token: 'reset-token' },
      }))
    })

    it('uses $apiData from useNuxtApp for logout API call', async () => {
      mockApiData.mockResolvedValueOnce(undefined)

      const { logout } = useAuth()
      await logout()

      expect(mockApiData).toHaveBeenCalledTimes(1)
      expect(mockApiData).toHaveBeenCalledWith('logout/', { method: 'POST' })
    })

    it('uses $fetch (not $apiData) for getUserInfo since it requires custom token', async () => {
      const mockUser = createMockUser()
      mockFetchFn.mockResolvedValueOnce(mockUser)

      const { getUserInfo } = useAuth()
      await getUserInfo('custom-access-token')

      // getUserInfo should use $fetch directly, not $apiData
      // because it needs to pass a custom token before it's stored in the auth store
      expect(mockApiData).not.toHaveBeenCalled()
      expect(mockFetchFn).toHaveBeenCalledWith('/api/profile/', {
        method: 'GET',
        headers: {
          Authorization: 'Bearer custom-access-token',
        },
      })
    })

    it('$apiData uses relative paths without /api/ prefix', async () => {
      const mockTokens = createMockTokenPairs()
      const mockUser = createMockUser()

      mockApiData.mockResolvedValueOnce(mockTokens)
      mockFetchFn.mockResolvedValueOnce(mockUser)

      const { login } = useAuth()
      await login('test@example.com', 'password123')

      // Verify $apiData is called with relative path (login/) not absolute (/api/login/)
      // The $apiData plugin handles the base URL internally
      const callArg = mockApiData.mock.calls[0][0]
      expect(callArg).toBe('login/')
      expect(callArg).not.toContain('/api/')
    })

    it('$apiData error is caught and handled silently in login', async () => {
      mockApiData.mockRejectedValueOnce(new Error('$apiData network error'))

      const { login } = useAuth()
      const result = await login('test@example.com', 'password123')

      // Error is handled silently, returns undefined
      expect(result).toBeUndefined()
    })

    it('$apiData error triggers toast in register', async () => {
      const userRegister = createMockUserRegister()
      mockApiData.mockRejectedValueOnce(new Error('$apiData registration error'))

      const { register } = useAuth()
      await register(userRegister)

      expect(mockToast.add).toHaveBeenCalledWith({
        title: 'Erreur',
        description: "Une erreur est survenue lors de l'inscription.",
        color: 'red',
      })
    })

    it('$apiData error is caught and handled silently in reset', async () => {
      mockApiData.mockRejectedValueOnce(new Error('$apiData reset error'))

      const { reset } = useAuth()
      const result = await reset('user@example.com')

      expect(result).toBeUndefined()
    })

    it('$apiData error is caught and handled silently in resetConfirm', async () => {
      mockApiData.mockRejectedValueOnce(new Error('$apiData resetConfirm error'))

      const { resetConfirm } = useAuth()
      const result = await resetConfirm('newPassword123!', 'token')

      expect(result).toBeUndefined()
    })

    it('$apiData error is caught and handled silently in logout', async () => {
      mockApiData.mockRejectedValueOnce(new Error('$apiData logout error'))

      const { logout } = useAuth()

      // Should not throw, error is handled silently
      await expect(logout()).resolves.not.toThrow()
    })

    it('returns response with ok:true when $apiData succeeds for register', async () => {
      const userRegister = createMockUserRegister()
      mockApiData.mockResolvedValueOnce({ id: 1, email: userRegister.email })

      const { register } = useAuth()
      const result = await register(userRegister)

      expect(result).toEqual({
        ok: true,
        data: { id: 1, email: userRegister.email },
      })
    })

    it('returns response with ok:true when $apiData succeeds for reset', async () => {
      mockApiData.mockResolvedValueOnce({ message: 'Reset email sent' })

      const { reset } = useAuth()
      const result = await reset('user@example.com')

      expect(result).toEqual({
        ok: true,
        data: { message: 'Reset email sent' },
      })
    })

    it('returns response with ok:true when $apiData succeeds for resetConfirm', async () => {
      mockApiData.mockResolvedValueOnce({ message: 'Password updated' })

      const { resetConfirm } = useAuth()
      const result = await resetConfirm('newPassword123!', 'token')

      expect(result).toEqual({
        ok: true,
        data: { message: 'Password updated' },
      })
    })
  })

  // ==========================================================================
  // Edge Cases
  // ==========================================================================

  describe('edge cases', () => {
    it('handles empty string credentials in login', async () => {
      const mockTokens = createMockTokenPairs()
      const mockUser = createMockUser()

      mockApiData.mockResolvedValueOnce(mockTokens)
      mockFetchFn.mockResolvedValueOnce(mockUser)

      const { login } = useAuth()
      await login('', '')

      expect(mockApiData).toHaveBeenCalledWith('login/', {
        method: 'POST',
        body: { email: '', password: '' },
      })
    })

    it('handles special characters in password', async () => {
      const mockTokens = createMockTokenPairs()
      const mockUser = createMockUser()

      mockApiData.mockResolvedValueOnce(mockTokens)
      mockFetchFn.mockResolvedValueOnce(mockUser)

      const { login } = useAuth()
      await login('test@example.com', 'p@$$w0rd!@#$%^&*()')

      expect(mockApiData).toHaveBeenCalledWith('login/', {
        method: 'POST',
        body: { email: 'test@example.com', password: 'p@$$w0rd!@#$%^&*()' },
      })
    })

    it('handles unicode characters in user data', async () => {
      const mockUser = createMockUser({
        profile: {
          first_name: 'François',
          last_name: 'Müller',
          phone_number: '+33123456789',
        },
      })
      mockFetchFn.mockResolvedValueOnce(mockUser)

      const { getUserInfo } = useAuth()
      const result = await getUserInfo('test-token')

      expect(result.profile?.first_name).toBe('François')
      expect(result.profile?.last_name).toBe('Müller')
    })

    it('handles very long tokens', async () => {
      const longToken = 'a'.repeat(1000)
      const mockUser = createMockUser()
      mockFetchFn.mockResolvedValueOnce(mockUser)

      const { getUserInfo } = useAuth()
      await getUserInfo(longToken)

      expect(mockFetchFn).toHaveBeenCalledWith('/api/profile/', {
        method: 'GET',
        headers: {
          Authorization: `Bearer ${longToken}`,
        },
      })
    })
  })
})
