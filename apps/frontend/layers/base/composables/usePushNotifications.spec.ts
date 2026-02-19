/**
 * usePushNotifications Composable Tests
 *
 * Tests for the push notifications composable including:
 * - Permission request and checking
 * - Device registration with Capacitor
 * - Backend device registration/unregistration
 * - Push notification listeners
 * - Notification management
 * - Error handling for all operations
 *
 * @see usePushNotifications.ts
 */

import { describe, it, expect, beforeEach, vi, afterEach } from 'vitest'
import { usePushNotifications } from './usePushNotifications'
import { mockToast, resetAllMocks, createMockResponse, createMockErrorResponse } from '~/test/setup'
import type { PermissionStatus, Token, PushNotificationSchema, ActionPerformed } from '@capacitor/push-notifications'

// ============================================================================
// Capacitor PushNotifications Mock
// ============================================================================

const mockPushNotifications = {
  checkPermissions: vi.fn(),
  requestPermissions: vi.fn(),
  register: vi.fn(),
  addListener: vi.fn(),
  removeAllListeners: vi.fn(),
  getDeliveredNotifications: vi.fn(),
  removeDeliveredNotifications: vi.fn(),
  removeAllDeliveredNotifications: vi.fn(),
}

vi.mock('@capacitor/push-notifications', () => ({
  PushNotifications: mockPushNotifications,
}))

// ============================================================================
// Platform Mock
// ============================================================================

const mockIsNative = { value: true }
const mockPlatformValue = { value: 'ios' as 'web' | 'ios' | 'android' }

vi.stubGlobal('usePlatform', () => ({
  isNative: mockIsNative,
  platform: mockPlatformValue,
}))

// ============================================================================
// Auth Store Mock
// ============================================================================

const mockAuthStore = {
  access: 'mock-access-token',
}

vi.stubGlobal('useAuthStore', () => mockAuthStore)

// ============================================================================
// useState Mock
// ============================================================================

const mockState = {
  value: {
    isRegistered: false,
    permissionStatus: null as PermissionStatus | null,
    deviceToken: null as string | null,
  },
}

vi.stubGlobal('useState', () => mockState)

// ============================================================================
// Test Data Fixtures
// ============================================================================

/**
 * Create a mock permission status
 */
const createMockPermissionStatus = (
  receive: 'granted' | 'denied' | 'prompt' = 'granted'
): PermissionStatus => ({
  receive,
})

/**
 * Create a mock device token
 */
const createMockToken = (value: string = 'mock-device-token-12345'): Token => ({
  value,
})

/**
 * Create a mock push notification
 */
const createMockNotification = (overrides: Partial<PushNotificationSchema> = {}): PushNotificationSchema => ({
  id: 'notification-1',
  title: 'Test Notification',
  body: 'This is a test notification',
  data: { key: 'value' },
  ...overrides,
})

/**
 * Create a mock action performed
 */
const createMockActionPerformed = (overrides: Partial<ActionPerformed> = {}): ActionPerformed => ({
  notification: createMockNotification(),
  actionId: 'tap',
  ...overrides,
})

// ============================================================================
// Test Suite
// ============================================================================

describe('usePushNotifications Composable', () => {
  let fetchMock: ReturnType<typeof vi.fn>

  beforeEach(() => {
    // Reset all mocks between tests
    resetAllMocks()

    // Reset state
    mockState.value = {
      isRegistered: false,
      permissionStatus: null,
      deviceToken: null,
    }

    // Reset platform to native (iOS)
    mockIsNative.value = true
    mockPlatformValue.value = 'ios'

    // Reset auth store
    mockAuthStore.access = 'mock-access-token'

    // Reset Capacitor mocks
    mockPushNotifications.checkPermissions.mockReset()
    mockPushNotifications.requestPermissions.mockReset()
    mockPushNotifications.register.mockReset()
    mockPushNotifications.addListener.mockReset()
    mockPushNotifications.removeAllListeners.mockReset()
    mockPushNotifications.getDeliveredNotifications.mockReset()
    mockPushNotifications.removeDeliveredNotifications.mockReset()
    mockPushNotifications.removeAllDeliveredNotifications.mockReset()

    // Reset the global fetch mock
    fetchMock = vi.fn()
    vi.stubGlobal('fetch', fetchMock)
  })

  afterEach(() => {
    vi.restoreAllMocks()
  })

  // ==========================================================================
  // Request Permission Tests
  // ==========================================================================

  describe('requestPermission', () => {
    it('returns null when not on native platform', async () => {
      mockIsNative.value = false

      const { requestPermission } = usePushNotifications()
      const result = await requestPermission()

      expect(result).toBeNull()
      expect(mockPushNotifications.checkPermissions).not.toHaveBeenCalled()
    })

    it('checks permissions first on native platform', async () => {
      const mockPermStatus = createMockPermissionStatus('granted')
      mockPushNotifications.checkPermissions.mockResolvedValueOnce(mockPermStatus)

      const { requestPermission } = usePushNotifications()
      await requestPermission()

      expect(mockPushNotifications.checkPermissions).toHaveBeenCalled()
    })

    it('requests permissions when status is prompt', async () => {
      const promptStatus = createMockPermissionStatus('prompt')
      const grantedStatus = createMockPermissionStatus('granted')

      mockPushNotifications.checkPermissions.mockResolvedValueOnce(promptStatus)
      mockPushNotifications.requestPermissions.mockResolvedValueOnce(grantedStatus)

      const { requestPermission } = usePushNotifications()
      const result = await requestPermission()

      expect(mockPushNotifications.requestPermissions).toHaveBeenCalled()
      expect(result).toEqual(grantedStatus)
    })

    it('does not request permissions when already granted', async () => {
      const grantedStatus = createMockPermissionStatus('granted')
      mockPushNotifications.checkPermissions.mockResolvedValueOnce(grantedStatus)

      const { requestPermission } = usePushNotifications()
      const result = await requestPermission()

      expect(mockPushNotifications.requestPermissions).not.toHaveBeenCalled()
      expect(result).toEqual(grantedStatus)
    })

    it('does not request permissions when already denied', async () => {
      const deniedStatus = createMockPermissionStatus('denied')
      mockPushNotifications.checkPermissions.mockResolvedValueOnce(deniedStatus)

      const { requestPermission } = usePushNotifications()
      const result = await requestPermission()

      expect(mockPushNotifications.requestPermissions).not.toHaveBeenCalled()
      expect(result).toEqual(deniedStatus)
    })

    it('updates state with permission status', async () => {
      const grantedStatus = createMockPermissionStatus('granted')
      mockPushNotifications.checkPermissions.mockResolvedValueOnce(grantedStatus)

      const { requestPermission } = usePushNotifications()
      await requestPermission()

      expect(mockState.value.permissionStatus).toEqual(grantedStatus)
    })

    it('shows error toast when permission request fails', async () => {
      mockPushNotifications.checkPermissions.mockRejectedValueOnce(new Error('Permission error'))

      const { requestPermission } = usePushNotifications()
      const result = await requestPermission()

      expect(result).toBeNull()
      expect(mockToast.add).toHaveBeenCalledWith({
        title: 'Error',
        description: 'Failed to request notification permissions.',
        color: 'red',
      })
    })
  })

  // ==========================================================================
  // Check Permissions Tests
  // ==========================================================================

  describe('checkPermissions', () => {
    it('returns null when not on native platform', async () => {
      mockIsNative.value = false

      const { checkPermissions } = usePushNotifications()
      const result = await checkPermissions()

      expect(result).toBeNull()
      expect(mockPushNotifications.checkPermissions).not.toHaveBeenCalled()
    })

    it('returns permission status on native platform', async () => {
      const grantedStatus = createMockPermissionStatus('granted')
      mockPushNotifications.checkPermissions.mockResolvedValueOnce(grantedStatus)

      const { checkPermissions } = usePushNotifications()
      const result = await checkPermissions()

      expect(result).toEqual(grantedStatus)
    })

    it('updates state with permission status', async () => {
      const grantedStatus = createMockPermissionStatus('granted')
      mockPushNotifications.checkPermissions.mockResolvedValueOnce(grantedStatus)

      const { checkPermissions } = usePushNotifications()
      await checkPermissions()

      expect(mockState.value.permissionStatus).toEqual(grantedStatus)
    })

    it('returns null when check fails', async () => {
      mockPushNotifications.checkPermissions.mockRejectedValueOnce(new Error('Check error'))

      const { checkPermissions } = usePushNotifications()
      const result = await checkPermissions()

      expect(result).toBeNull()
    })
  })

  // ==========================================================================
  // Register Tests
  // ==========================================================================

  describe('register', () => {
    it('does nothing when not on native platform', async () => {
      mockIsNative.value = false

      const { register } = usePushNotifications()
      await register()

      expect(mockPushNotifications.register).not.toHaveBeenCalled()
    })

    it('calls Capacitor register on native platform', async () => {
      mockPushNotifications.register.mockResolvedValueOnce(undefined)

      const { register } = usePushNotifications()
      await register()

      expect(mockPushNotifications.register).toHaveBeenCalled()
    })

    it('shows error toast when registration fails', async () => {
      mockPushNotifications.register.mockRejectedValueOnce(new Error('Registration error'))

      const { register } = usePushNotifications()
      await register()

      expect(mockToast.add).toHaveBeenCalledWith({
        title: 'Error',
        description: 'Failed to register for push notifications.',
        color: 'red',
      })
    })
  })

  // ==========================================================================
  // Register Device With Backend Tests
  // ==========================================================================

  describe('registerDeviceWithBackend', () => {
    it('returns null when no access token is available', async () => {
      mockAuthStore.access = null

      const { registerDeviceWithBackend } = usePushNotifications()
      const result = await registerDeviceWithBackend('device-token')

      expect(result).toBeNull()
      expect(fetchMock).not.toHaveBeenCalled()
    })

    it('calls backend API with correct parameters', async () => {
      fetchMock.mockResolvedValueOnce(createMockResponse({ success: true }))

      const { registerDeviceWithBackend } = usePushNotifications()
      await registerDeviceWithBackend('device-token-123')

      expect(fetchMock).toHaveBeenCalledWith('/api/mobile/register-device/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': 'Bearer mock-access-token',
        },
        body: JSON.stringify({
          device_token: 'device-token-123',
          platform: 'ios',
          device_name: undefined,
          app_version: undefined,
        }),
      })
    })

    it('includes optional device info when provided', async () => {
      fetchMock.mockResolvedValueOnce(createMockResponse({ success: true }))

      const { registerDeviceWithBackend } = usePushNotifications()
      await registerDeviceWithBackend('device-token-123', {
        platform: 'android',
        deviceName: 'Pixel 6',
        appVersion: '1.2.3',
      })

      expect(fetchMock).toHaveBeenCalledWith('/api/mobile/register-device/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': 'Bearer mock-access-token',
        },
        body: JSON.stringify({
          device_token: 'device-token-123',
          platform: 'android',
          device_name: 'Pixel 6',
          app_version: '1.2.3',
        }),
      })
    })

    it('updates state on successful registration', async () => {
      fetchMock.mockResolvedValueOnce(createMockResponse({ success: true }))

      const { registerDeviceWithBackend } = usePushNotifications()
      await registerDeviceWithBackend('device-token-123')

      expect(mockState.value.isRegistered).toBe(true)
      expect(mockState.value.deviceToken).toBe('device-token-123')
    })

    it('returns response on successful registration', async () => {
      const mockResponse = createMockResponse({ success: true })
      fetchMock.mockResolvedValueOnce(mockResponse)

      const { registerDeviceWithBackend } = usePushNotifications()
      const result = await registerDeviceWithBackend('device-token-123')

      expect(result).toBeDefined()
      expect(result?.ok).toBe(true)
    })

    it('shows error toast when API returns non-ok response', async () => {
      fetchMock.mockResolvedValueOnce(createMockErrorResponse(500, 'Server error'))

      const { registerDeviceWithBackend } = usePushNotifications()
      const result = await registerDeviceWithBackend('device-token-123')

      expect(result).toBeNull()
      expect(mockToast.add).toHaveBeenCalledWith({
        title: 'Error',
        description: 'Failed to register device with server.',
        color: 'red',
      })
    })

    it('shows error toast when API call throws', async () => {
      fetchMock.mockRejectedValueOnce(new Error('Network error'))

      const { registerDeviceWithBackend } = usePushNotifications()
      const result = await registerDeviceWithBackend('device-token-123')

      expect(result).toBeNull()
      expect(mockToast.add).toHaveBeenCalledWith({
        title: 'Error',
        description: 'Failed to register device with server.',
        color: 'red',
      })
    })
  })

  // ==========================================================================
  // Unregister Device Tests
  // ==========================================================================

  describe('unregisterDevice', () => {
    it('returns null when no device token is available', async () => {
      mockState.value.deviceToken = null

      const { unregisterDevice } = usePushNotifications()
      const result = await unregisterDevice()

      expect(result).toBeNull()
      expect(fetchMock).not.toHaveBeenCalled()
    })

    it('returns null when no access token is available', async () => {
      mockState.value.deviceToken = 'existing-token'
      mockAuthStore.access = null

      const { unregisterDevice } = usePushNotifications()
      const result = await unregisterDevice()

      expect(result).toBeNull()
      expect(fetchMock).not.toHaveBeenCalled()
    })

    it('calls backend API with correct parameters', async () => {
      mockState.value.deviceToken = 'device-token-to-unregister'
      fetchMock.mockResolvedValueOnce(createMockResponse({ success: true }))

      const { unregisterDevice } = usePushNotifications()
      await unregisterDevice()

      expect(fetchMock).toHaveBeenCalledWith('/api/mobile/unregister-device/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': 'Bearer mock-access-token',
        },
        body: JSON.stringify({
          device_token: 'device-token-to-unregister',
        }),
      })
    })

    it('clears state on successful unregistration', async () => {
      mockState.value.deviceToken = 'device-token-to-unregister'
      mockState.value.isRegistered = true
      fetchMock.mockResolvedValueOnce(createMockResponse({ success: true }))

      const { unregisterDevice } = usePushNotifications()
      await unregisterDevice()

      expect(mockState.value.isRegistered).toBe(false)
      expect(mockState.value.deviceToken).toBeNull()
    })

    it('does not clear state on failed unregistration', async () => {
      mockState.value.deviceToken = 'device-token-to-unregister'
      mockState.value.isRegistered = true
      fetchMock.mockResolvedValueOnce(createMockErrorResponse(500, 'Server error'))

      const { unregisterDevice } = usePushNotifications()
      await unregisterDevice()

      expect(mockState.value.isRegistered).toBe(true)
      expect(mockState.value.deviceToken).toBe('device-token-to-unregister')
    })

    it('returns null when API call throws', async () => {
      mockState.value.deviceToken = 'device-token-to-unregister'
      fetchMock.mockRejectedValueOnce(new Error('Network error'))

      const { unregisterDevice } = usePushNotifications()
      const result = await unregisterDevice()

      expect(result).toBeNull()
    })
  })

  // ==========================================================================
  // Listener Tests
  // ==========================================================================

  describe('addRegistrationListener', () => {
    it('does nothing when not on native platform', () => {
      mockIsNative.value = false

      const { addRegistrationListener } = usePushNotifications()
      const callback = vi.fn()
      addRegistrationListener(callback)

      expect(mockPushNotifications.addListener).not.toHaveBeenCalled()
    })

    it('adds registration listener on native platform', () => {
      const { addRegistrationListener } = usePushNotifications()
      const callback = vi.fn()
      addRegistrationListener(callback)

      expect(mockPushNotifications.addListener).toHaveBeenCalledWith('registration', callback)
    })
  })

  describe('addRegistrationErrorListener', () => {
    it('does nothing when not on native platform', () => {
      mockIsNative.value = false

      const { addRegistrationErrorListener } = usePushNotifications()
      const callback = vi.fn()
      addRegistrationErrorListener(callback)

      expect(mockPushNotifications.addListener).not.toHaveBeenCalled()
    })

    it('adds registration error listener on native platform', () => {
      const { addRegistrationErrorListener } = usePushNotifications()
      const callback = vi.fn()
      addRegistrationErrorListener(callback)

      expect(mockPushNotifications.addListener).toHaveBeenCalledWith('registrationError', callback)
    })
  })

  describe('addNotificationReceivedListener', () => {
    it('does nothing when not on native platform', () => {
      mockIsNative.value = false

      const { addNotificationReceivedListener } = usePushNotifications()
      const callback = vi.fn()
      addNotificationReceivedListener(callback)

      expect(mockPushNotifications.addListener).not.toHaveBeenCalled()
    })

    it('adds notification received listener on native platform', () => {
      const { addNotificationReceivedListener } = usePushNotifications()
      const callback = vi.fn()
      addNotificationReceivedListener(callback)

      expect(mockPushNotifications.addListener).toHaveBeenCalledWith('pushNotificationReceived', callback)
    })
  })

  describe('addNotificationActionListener', () => {
    it('does nothing when not on native platform', () => {
      mockIsNative.value = false

      const { addNotificationActionListener } = usePushNotifications()
      const callback = vi.fn()
      addNotificationActionListener(callback)

      expect(mockPushNotifications.addListener).not.toHaveBeenCalled()
    })

    it('adds notification action listener on native platform', () => {
      const { addNotificationActionListener } = usePushNotifications()
      const callback = vi.fn()
      addNotificationActionListener(callback)

      expect(mockPushNotifications.addListener).toHaveBeenCalledWith('pushNotificationActionPerformed', callback)
    })
  })

  describe('removeAllListeners', () => {
    it('does nothing when not on native platform', async () => {
      mockIsNative.value = false

      const { removeAllListeners } = usePushNotifications()
      await removeAllListeners()

      expect(mockPushNotifications.removeAllListeners).not.toHaveBeenCalled()
    })

    it('removes all listeners on native platform', async () => {
      mockPushNotifications.removeAllListeners.mockResolvedValueOnce(undefined)

      const { removeAllListeners } = usePushNotifications()
      await removeAllListeners()

      expect(mockPushNotifications.removeAllListeners).toHaveBeenCalled()
    })
  })

  // ==========================================================================
  // Notification Management Tests
  // ==========================================================================

  describe('getDeliveredNotifications', () => {
    it('returns empty array when not on native platform', async () => {
      mockIsNative.value = false

      const { getDeliveredNotifications } = usePushNotifications()
      const result = await getDeliveredNotifications()

      expect(result).toEqual({ notifications: [] })
      expect(mockPushNotifications.getDeliveredNotifications).not.toHaveBeenCalled()
    })

    it('returns delivered notifications on native platform', async () => {
      const mockNotifications = {
        notifications: [
          createMockNotification({ id: '1' }),
          createMockNotification({ id: '2' }),
        ],
      }
      mockPushNotifications.getDeliveredNotifications.mockResolvedValueOnce(mockNotifications)

      const { getDeliveredNotifications } = usePushNotifications()
      const result = await getDeliveredNotifications()

      expect(result).toEqual(mockNotifications)
    })
  })

  describe('removeDeliveredNotifications', () => {
    it('does nothing when not on native platform', async () => {
      mockIsNative.value = false

      const { removeDeliveredNotifications } = usePushNotifications()
      await removeDeliveredNotifications([{ id: '1' }])

      expect(mockPushNotifications.removeDeliveredNotifications).not.toHaveBeenCalled()
    })

    it('removes specified notifications on native platform', async () => {
      mockPushNotifications.removeDeliveredNotifications.mockResolvedValueOnce(undefined)

      const { removeDeliveredNotifications } = usePushNotifications()
      await removeDeliveredNotifications([{ id: '1' }, { id: '2' }])

      expect(mockPushNotifications.removeDeliveredNotifications).toHaveBeenCalledWith({
        notifications: [{ id: '1' }, { id: '2' }],
      })
    })
  })

  describe('removeAllDeliveredNotifications', () => {
    it('does nothing when not on native platform', async () => {
      mockIsNative.value = false

      const { removeAllDeliveredNotifications } = usePushNotifications()
      await removeAllDeliveredNotifications()

      expect(mockPushNotifications.removeAllDeliveredNotifications).not.toHaveBeenCalled()
    })

    it('removes all notifications on native platform', async () => {
      mockPushNotifications.removeAllDeliveredNotifications.mockResolvedValueOnce(undefined)

      const { removeAllDeliveredNotifications } = usePushNotifications()
      await removeAllDeliveredNotifications()

      expect(mockPushNotifications.removeAllDeliveredNotifications).toHaveBeenCalled()
    })
  })

  // ==========================================================================
  // Initialize Tests
  // ==========================================================================

  describe('initialize', () => {
    it('returns null when not on native platform', async () => {
      mockIsNative.value = false

      const { initialize } = usePushNotifications()
      const result = await initialize()

      expect(result).toBeNull()
    })

    it('returns null when permission is not granted', async () => {
      const deniedStatus = createMockPermissionStatus('denied')
      mockPushNotifications.checkPermissions.mockResolvedValueOnce(deniedStatus)

      const { initialize } = usePushNotifications()
      const result = await initialize()

      expect(result).toBeNull()
    })

    it('registers and returns token when permission is granted', async () => {
      const grantedStatus = createMockPermissionStatus('granted')
      mockPushNotifications.checkPermissions.mockResolvedValueOnce(grantedStatus)
      mockPushNotifications.register.mockResolvedValueOnce(undefined)

      // Mock the listener to simulate receiving a token
      mockPushNotifications.addListener.mockImplementation((event, callback) => {
        if (event === 'registration') {
          // Simulate async token receipt
          setTimeout(() => callback(createMockToken('initialized-token')), 0)
        }
      })

      const { initialize } = usePushNotifications()
      const result = await initialize()

      expect(result).toBe('initialized-token')
      expect(mockState.value.deviceToken).toBe('initialized-token')
    })

    it('returns null when registration fails', async () => {
      const grantedStatus = createMockPermissionStatus('granted')
      mockPushNotifications.checkPermissions.mockResolvedValueOnce(grantedStatus)
      mockPushNotifications.register.mockResolvedValueOnce(undefined)

      // Mock the listener to simulate registration error
      mockPushNotifications.addListener.mockImplementation((event, callback) => {
        if (event === 'registrationError') {
          // Simulate async error
          setTimeout(() => callback({ error: 'Registration failed' }), 0)
        }
      })

      const { initialize } = usePushNotifications()
      const result = await initialize()

      expect(result).toBeNull()
      expect(mockToast.add).toHaveBeenCalledWith({
        title: 'Error',
        description: 'Failed to register for push notifications.',
        color: 'red',
      })
    })

    it('requests permission when status is prompt', async () => {
      const promptStatus = createMockPermissionStatus('prompt')
      const grantedStatus = createMockPermissionStatus('granted')

      mockPushNotifications.checkPermissions.mockResolvedValueOnce(promptStatus)
      mockPushNotifications.requestPermissions.mockResolvedValueOnce(grantedStatus)
      mockPushNotifications.register.mockResolvedValueOnce(undefined)

      // Mock the listener to simulate receiving a token
      mockPushNotifications.addListener.mockImplementation((event, callback) => {
        if (event === 'registration') {
          setTimeout(() => callback(createMockToken('token-after-prompt')), 0)
        }
      })

      const { initialize } = usePushNotifications()
      const result = await initialize()

      expect(mockPushNotifications.requestPermissions).toHaveBeenCalled()
      expect(result).toBe('token-after-prompt')
    })
  })

  // ==========================================================================
  // Composable Return Value Tests
  // ==========================================================================

  describe('composable structure', () => {
    it('returns all expected properties and functions', () => {
      const pushNotifications = usePushNotifications()

      // State
      expect(pushNotifications.state).toBeDefined()

      // Permission methods
      expect(typeof pushNotifications.requestPermission).toBe('function')
      expect(typeof pushNotifications.checkPermissions).toBe('function')

      // Registration methods
      expect(typeof pushNotifications.register).toBe('function')
      expect(typeof pushNotifications.registerDeviceWithBackend).toBe('function')
      expect(typeof pushNotifications.unregisterDevice).toBe('function')
      expect(typeof pushNotifications.initialize).toBe('function')

      // Listener methods
      expect(typeof pushNotifications.addRegistrationListener).toBe('function')
      expect(typeof pushNotifications.addRegistrationErrorListener).toBe('function')
      expect(typeof pushNotifications.addNotificationReceivedListener).toBe('function')
      expect(typeof pushNotifications.addNotificationActionListener).toBe('function')
      expect(typeof pushNotifications.removeAllListeners).toBe('function')

      // Notification management
      expect(typeof pushNotifications.getDeliveredNotifications).toBe('function')
      expect(typeof pushNotifications.removeDeliveredNotifications).toBe('function')
      expect(typeof pushNotifications.removeAllDeliveredNotifications).toBe('function')
    })

    it('returns correct number of properties', () => {
      const pushNotifications = usePushNotifications()
      const keys = Object.keys(pushNotifications)

      expect(keys).toHaveLength(14)
    })
  })

  // ==========================================================================
  // Integration Scenarios
  // ==========================================================================

  describe('integration scenarios', () => {
    it('handles complete push notification setup flow', async () => {
      const grantedStatus = createMockPermissionStatus('granted')
      mockPushNotifications.checkPermissions.mockResolvedValueOnce(grantedStatus)
      mockPushNotifications.register.mockResolvedValueOnce(undefined)
      fetchMock.mockResolvedValueOnce(createMockResponse({ success: true }))

      // Mock the listener to simulate receiving a token
      mockPushNotifications.addListener.mockImplementation((event, callback) => {
        if (event === 'registration') {
          setTimeout(() => callback(createMockToken('setup-flow-token')), 0)
        }
      })

      const { initialize, registerDeviceWithBackend } = usePushNotifications()

      // Initialize push notifications
      const token = await initialize()
      expect(token).toBe('setup-flow-token')

      // Register with backend
      if (token) {
        const response = await registerDeviceWithBackend(token)
        expect(response?.ok).toBe(true)
        expect(mockState.value.isRegistered).toBe(true)
      }
    })

    it('handles logout flow with unregistration', async () => {
      // Setup: device is registered
      mockState.value.deviceToken = 'logout-test-token'
      mockState.value.isRegistered = true

      fetchMock.mockResolvedValueOnce(createMockResponse({ success: true }))
      mockPushNotifications.removeAllListeners.mockResolvedValueOnce(undefined)

      const { unregisterDevice, removeAllListeners } = usePushNotifications()

      // Unregister from backend
      await unregisterDevice()
      expect(mockState.value.isRegistered).toBe(false)
      expect(mockState.value.deviceToken).toBeNull()

      // Remove listeners
      await removeAllListeners()
      expect(mockPushNotifications.removeAllListeners).toHaveBeenCalled()
    })

    it('handles notification management flow', async () => {
      const mockDeliveredNotifications = {
        notifications: [
          createMockNotification({ id: '1' }),
          createMockNotification({ id: '2' }),
          createMockNotification({ id: '3' }),
        ],
      }

      mockPushNotifications.getDeliveredNotifications.mockResolvedValueOnce(mockDeliveredNotifications)
      mockPushNotifications.removeDeliveredNotifications.mockResolvedValueOnce(undefined)
      mockPushNotifications.removeAllDeliveredNotifications.mockResolvedValueOnce(undefined)

      const {
        getDeliveredNotifications,
        removeDeliveredNotifications,
        removeAllDeliveredNotifications,
      } = usePushNotifications()

      // Get delivered notifications
      const notifications = await getDeliveredNotifications()
      expect(notifications.notifications).toHaveLength(3)

      // Remove specific notification
      await removeDeliveredNotifications([{ id: '1' }])
      expect(mockPushNotifications.removeDeliveredNotifications).toHaveBeenCalledWith({
        notifications: [{ id: '1' }],
      })

      // Clear all
      await removeAllDeliveredNotifications()
      expect(mockPushNotifications.removeAllDeliveredNotifications).toHaveBeenCalled()
    })

    it('handles web platform gracefully', async () => {
      mockIsNative.value = false

      const {
        requestPermission,
        checkPermissions,
        register,
        initialize,
        getDeliveredNotifications,
        addRegistrationListener,
        removeAllListeners,
      } = usePushNotifications()

      // All operations should return null or do nothing on web
      expect(await requestPermission()).toBeNull()
      expect(await checkPermissions()).toBeNull()
      await register() // Should not throw
      expect(await initialize()).toBeNull()
      expect(await getDeliveredNotifications()).toEqual({ notifications: [] })
      addRegistrationListener(vi.fn()) // Should not throw
      await removeAllListeners() // Should not throw

      // Capacitor should never be called
      expect(mockPushNotifications.checkPermissions).not.toHaveBeenCalled()
      expect(mockPushNotifications.register).not.toHaveBeenCalled()
      expect(mockPushNotifications.addListener).not.toHaveBeenCalled()
    })
  })

  // ==========================================================================
  // Edge Cases
  // ==========================================================================

  describe('edge cases', () => {
    it('handles empty device token in registerDeviceWithBackend', async () => {
      fetchMock.mockResolvedValueOnce(createMockResponse({ success: true }))

      const { registerDeviceWithBackend } = usePushNotifications()
      await registerDeviceWithBackend('')

      expect(fetchMock).toHaveBeenCalledWith('/api/mobile/register-device/', expect.objectContaining({
        body: expect.stringContaining('"device_token":""'),
      }))
    })

    it('handles very long device tokens', async () => {
      const longToken = 'a'.repeat(500)
      fetchMock.mockResolvedValueOnce(createMockResponse({ success: true }))

      const { registerDeviceWithBackend } = usePushNotifications()
      await registerDeviceWithBackend(longToken)

      expect(fetchMock).toHaveBeenCalledWith('/api/mobile/register-device/', expect.objectContaining({
        body: expect.stringContaining(`"device_token":"${longToken}"`),
      }))
    })

    it('handles Android platform correctly', async () => {
      mockPlatformValue.value = 'android'
      fetchMock.mockResolvedValueOnce(createMockResponse({ success: true }))

      const { registerDeviceWithBackend } = usePushNotifications()
      await registerDeviceWithBackend('android-token')

      expect(fetchMock).toHaveBeenCalledWith('/api/mobile/register-device/', expect.objectContaining({
        body: expect.stringContaining('"platform":"android"'),
      }))
    })

    it('handles permission status transitions', async () => {
      // First check returns prompt
      const promptStatus = createMockPermissionStatus('prompt')
      mockPushNotifications.checkPermissions.mockResolvedValueOnce(promptStatus)

      // User grants permission
      const grantedStatus = createMockPermissionStatus('granted')
      mockPushNotifications.requestPermissions.mockResolvedValueOnce(grantedStatus)

      const { requestPermission } = usePushNotifications()
      const result = await requestPermission()

      expect(result?.receive).toBe('granted')
      expect(mockState.value.permissionStatus?.receive).toBe('granted')
    })

    it('handles multiple listeners being added', () => {
      const {
        addRegistrationListener,
        addNotificationReceivedListener,
        addNotificationActionListener,
      } = usePushNotifications()

      const callback1 = vi.fn()
      const callback2 = vi.fn()
      const callback3 = vi.fn()

      addRegistrationListener(callback1)
      addNotificationReceivedListener(callback2)
      addNotificationActionListener(callback3)

      expect(mockPushNotifications.addListener).toHaveBeenCalledTimes(3)
      expect(mockPushNotifications.addListener).toHaveBeenCalledWith('registration', callback1)
      expect(mockPushNotifications.addListener).toHaveBeenCalledWith('pushNotificationReceived', callback2)
      expect(mockPushNotifications.addListener).toHaveBeenCalledWith('pushNotificationActionPerformed', callback3)
    })
  })
})
