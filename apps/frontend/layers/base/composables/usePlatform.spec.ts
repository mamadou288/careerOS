/**
 * usePlatform Composable Tests
 *
 * Tests for the platform detection composable including:
 * - Platform detection (web, ios, android)
 * - Native vs web platform detection
 * - Computed platform booleans (isNative, isWeb, isIOS, isAndroid)
 * - getPlatformInfo utility function
 * - Capacitor integration
 *
 * @see usePlatform.ts
 */

import { describe, it, expect, beforeEach, vi, afterEach } from 'vitest'
import { ref } from 'vue'
import { usePlatform } from './usePlatform'
import { resetAllMocks } from '~/test/setup'

// ============================================================================
// Type Definitions
// ============================================================================

type Platform = 'web' | 'ios' | 'android'

interface PlatformInfo {
  platform: Platform
  isNative: boolean
  isWeb: boolean
  isIOS: boolean
  isAndroid: boolean
}

// ============================================================================
// Mock Setup
// ============================================================================

/**
 * Mock Capacitor state
 */
let mockPlatform: Platform = 'web'
let mockIsNativePlatform: boolean = false

/**
 * Mock Capacitor module
 */
vi.mock('@capacitor/core', () => ({
  Capacitor: {
    getPlatform: () => mockPlatform,
    isNativePlatform: () => mockIsNativePlatform,
  },
}))

/**
 * Mock useState to use a simple ref
 * This simulates Nuxt's useState behavior for testing
 */
vi.stubGlobal('useState', <T>(key: string, init: () => T) => {
  return ref(init())
})

// ============================================================================
// Test Suite
// ============================================================================

describe('usePlatform Composable', () => {
  beforeEach(() => {
    // Reset all mocks
    resetAllMocks()
    vi.clearAllMocks()

    // Reset platform state to defaults
    mockPlatform = 'web'
    mockIsNativePlatform = false
  })

  afterEach(() => {
    vi.restoreAllMocks()
  })

  // ==========================================================================
  // Basic Composable Tests
  // ==========================================================================

  describe('composable initialization', () => {
    it('returns all expected properties and methods', () => {
      const result = usePlatform()

      // Platform state
      expect(result.platform).toBeDefined()
      expect(result.platform.value).toBeDefined()

      // Computed booleans
      expect(result.isNative).toBeDefined()
      expect(result.isWeb).toBeDefined()
      expect(result.isIOS).toBeDefined()
      expect(result.isAndroid).toBeDefined()

      // Utility function
      expect(typeof result.getPlatformInfo).toBe('function')
    })

    it('initializes platform from Capacitor.getPlatform()', () => {
      mockPlatform = 'ios'

      const { platform } = usePlatform()

      expect(platform.value).toBe('ios')
    })

    it('initializes with web platform by default', () => {
      mockPlatform = 'web'

      const { platform } = usePlatform()

      expect(platform.value).toBe('web')
    })
  })

  // ==========================================================================
  // Web Platform Tests
  // ==========================================================================

  describe('web platform', () => {
    beforeEach(() => {
      mockPlatform = 'web'
      mockIsNativePlatform = false
    })

    it('returns platform as web', () => {
      const { platform } = usePlatform()

      expect(platform.value).toBe('web')
    })

    it('isWeb returns true', () => {
      const { isWeb } = usePlatform()

      expect(isWeb.value).toBe(true)
    })

    it('isNative returns false', () => {
      const { isNative } = usePlatform()

      expect(isNative.value).toBe(false)
    })

    it('isIOS returns false', () => {
      const { isIOS } = usePlatform()

      expect(isIOS.value).toBe(false)
    })

    it('isAndroid returns false', () => {
      const { isAndroid } = usePlatform()

      expect(isAndroid.value).toBe(false)
    })
  })

  // ==========================================================================
  // iOS Platform Tests
  // ==========================================================================

  describe('iOS platform', () => {
    beforeEach(() => {
      mockPlatform = 'ios'
      mockIsNativePlatform = true
    })

    it('returns platform as ios', () => {
      const { platform } = usePlatform()

      expect(platform.value).toBe('ios')
    })

    it('isIOS returns true', () => {
      const { isIOS } = usePlatform()

      expect(isIOS.value).toBe(true)
    })

    it('isNative returns true', () => {
      const { isNative } = usePlatform()

      expect(isNative.value).toBe(true)
    })

    it('isWeb returns false', () => {
      const { isWeb } = usePlatform()

      expect(isWeb.value).toBe(false)
    })

    it('isAndroid returns false', () => {
      const { isAndroid } = usePlatform()

      expect(isAndroid.value).toBe(false)
    })
  })

  // ==========================================================================
  // Android Platform Tests
  // ==========================================================================

  describe('Android platform', () => {
    beforeEach(() => {
      mockPlatform = 'android'
      mockIsNativePlatform = true
    })

    it('returns platform as android', () => {
      const { platform } = usePlatform()

      expect(platform.value).toBe('android')
    })

    it('isAndroid returns true', () => {
      const { isAndroid } = usePlatform()

      expect(isAndroid.value).toBe(true)
    })

    it('isNative returns true', () => {
      const { isNative } = usePlatform()

      expect(isNative.value).toBe(true)
    })

    it('isWeb returns false', () => {
      const { isWeb } = usePlatform()

      expect(isWeb.value).toBe(false)
    })

    it('isIOS returns false', () => {
      const { isIOS } = usePlatform()

      expect(isIOS.value).toBe(false)
    })
  })

  // ==========================================================================
  // getPlatformInfo Tests
  // ==========================================================================

  describe('getPlatformInfo', () => {
    it('returns complete platform info for web', () => {
      mockPlatform = 'web'
      mockIsNativePlatform = false

      const { getPlatformInfo } = usePlatform()
      const info = getPlatformInfo()

      expect(info).toEqual({
        platform: 'web',
        isNative: false,
        isWeb: true,
        isIOS: false,
        isAndroid: false,
      })
    })

    it('returns complete platform info for iOS', () => {
      mockPlatform = 'ios'
      mockIsNativePlatform = true

      const { getPlatformInfo } = usePlatform()
      const info = getPlatformInfo()

      expect(info).toEqual({
        platform: 'ios',
        isNative: true,
        isWeb: false,
        isIOS: true,
        isAndroid: false,
      })
    })

    it('returns complete platform info for Android', () => {
      mockPlatform = 'android'
      mockIsNativePlatform = true

      const { getPlatformInfo } = usePlatform()
      const info = getPlatformInfo()

      expect(info).toEqual({
        platform: 'android',
        isNative: true,
        isWeb: false,
        isIOS: false,
        isAndroid: true,
      })
    })

    it('returns correct type for PlatformInfo', () => {
      const { getPlatformInfo } = usePlatform()
      const info = getPlatformInfo()

      // Type checks
      expect(typeof info.platform).toBe('string')
      expect(typeof info.isNative).toBe('boolean')
      expect(typeof info.isWeb).toBe('boolean')
      expect(typeof info.isIOS).toBe('boolean')
      expect(typeof info.isAndroid).toBe('boolean')
    })
  })

  // ==========================================================================
  // Computed Reactivity Tests
  // ==========================================================================

  describe('computed properties behavior', () => {
    it('isNative is a computed ref', () => {
      const { isNative } = usePlatform()

      // Computed refs have a .value property
      expect('value' in isNative).toBe(true)
    })

    it('isWeb is a computed ref', () => {
      const { isWeb } = usePlatform()

      expect('value' in isWeb).toBe(true)
    })

    it('isIOS is a computed ref', () => {
      const { isIOS } = usePlatform()

      expect('value' in isIOS).toBe(true)
    })

    it('isAndroid is a computed ref', () => {
      const { isAndroid } = usePlatform()

      expect('value' in isAndroid).toBe(true)
    })

    it('platform is a ref', () => {
      const { platform } = usePlatform()

      expect('value' in platform).toBe(true)
    })
  })

  // ==========================================================================
  // Edge Cases
  // ==========================================================================

  describe('edge cases', () => {
    it('handles all valid platform values', () => {
      const platforms: Platform[] = ['web', 'ios', 'android']

      platforms.forEach((plat) => {
        mockPlatform = plat
        const { platform } = usePlatform()
        expect(platform.value).toBe(plat)
      })
    })

    it('only one platform boolean is true at a time for web', () => {
      mockPlatform = 'web'
      mockIsNativePlatform = false

      const { isWeb, isIOS, isAndroid } = usePlatform()

      const trueCount = [isWeb.value, isIOS.value, isAndroid.value].filter(Boolean).length
      expect(trueCount).toBe(1)
      expect(isWeb.value).toBe(true)
    })

    it('only one platform boolean is true at a time for iOS', () => {
      mockPlatform = 'ios'
      mockIsNativePlatform = true

      const { isWeb, isIOS, isAndroid } = usePlatform()

      const trueCount = [isWeb.value, isIOS.value, isAndroid.value].filter(Boolean).length
      expect(trueCount).toBe(1)
      expect(isIOS.value).toBe(true)
    })

    it('only one platform boolean is true at a time for Android', () => {
      mockPlatform = 'android'
      mockIsNativePlatform = true

      const { isWeb, isIOS, isAndroid } = usePlatform()

      const trueCount = [isWeb.value, isIOS.value, isAndroid.value].filter(Boolean).length
      expect(trueCount).toBe(1)
      expect(isAndroid.value).toBe(true)
    })

    it('isNative correlates with non-web platforms', () => {
      // Test iOS
      mockPlatform = 'ios'
      mockIsNativePlatform = true
      let result = usePlatform()
      expect(result.isNative.value).toBe(true)
      expect(result.isWeb.value).toBe(false)

      // Test Android
      mockPlatform = 'android'
      mockIsNativePlatform = true
      result = usePlatform()
      expect(result.isNative.value).toBe(true)
      expect(result.isWeb.value).toBe(false)

      // Test Web
      mockPlatform = 'web'
      mockIsNativePlatform = false
      result = usePlatform()
      expect(result.isNative.value).toBe(false)
      expect(result.isWeb.value).toBe(true)
    })
  })

  // ==========================================================================
  // Multiple Calls Consistency
  // ==========================================================================

  describe('multiple calls consistency', () => {
    it('returns consistent values across multiple calls', () => {
      mockPlatform = 'ios'
      mockIsNativePlatform = true

      const result1 = usePlatform()
      const result2 = usePlatform()

      expect(result1.platform.value).toBe(result2.platform.value)
      expect(result1.isNative.value).toBe(result2.isNative.value)
      expect(result1.isWeb.value).toBe(result2.isWeb.value)
      expect(result1.isIOS.value).toBe(result2.isIOS.value)
      expect(result1.isAndroid.value).toBe(result2.isAndroid.value)
    })

    it('getPlatformInfo returns consistent snapshot', () => {
      mockPlatform = 'android'
      mockIsNativePlatform = true

      const { getPlatformInfo } = usePlatform()
      const info1 = getPlatformInfo()
      const info2 = getPlatformInfo()

      expect(info1).toEqual(info2)
    })
  })
})
