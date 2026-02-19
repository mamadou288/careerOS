/**
 * useCustomToast Composable Tests
 *
 * Tests for the toast notification composable including:
 * - Adding toast notifications
 * - Removing toast notifications by ID
 * - Auto-removal after duration timeout
 * - Default duration handling
 * - Toast color variants
 * - Multiple toast management
 *
 * @see useCustomToast.ts
 */

import { describe, it, expect, beforeEach, vi, afterEach } from 'vitest'
import { useCustomToast } from './useCustomToast'
import { resetAllMocks } from '~/test/setup'

// ============================================================================
// Test Data Fixtures
// ============================================================================

/**
 * Sample toast notification for testing
 */
const createMockToast = (overrides: Partial<Omit<Parameters<ReturnType<typeof useCustomToast>['add']>[0], 'id'>> = {}) => ({
  title: 'Test Toast',
  description: 'This is a test toast message',
  color: 'green' as const,
  duration: 3000,
  ...overrides,
})

/**
 * Sample error toast for testing
 */
const createErrorToast = (overrides: Partial<Omit<Parameters<ReturnType<typeof useCustomToast>['add']>[0], 'id'>> = {}) => ({
  title: 'Error',
  description: 'Something went wrong',
  color: 'red' as const,
  duration: 5000,
  ...overrides,
})

/**
 * Sample warning toast for testing
 */
const createWarningToast = (overrides: Partial<Omit<Parameters<ReturnType<typeof useCustomToast>['add']>[0], 'id'>> = {}) => ({
  title: 'Warning',
  description: 'Please be careful',
  color: 'yellow' as const,
  duration: 4000,
  ...overrides,
})

/**
 * Sample info toast for testing
 */
const createInfoToast = (overrides: Partial<Omit<Parameters<ReturnType<typeof useCustomToast>['add']>[0], 'id'>> = {}) => ({
  title: 'Info',
  description: 'For your information',
  color: 'blue' as const,
  duration: 3000,
  ...overrides,
})

// ============================================================================
// Mock Setup
// ============================================================================

/**
 * Mock toasts array storage
 * Simulates useState behavior
 */
let mockToastsArray: { id: string; title: string; description?: string; color?: string; duration?: number }[]

/**
 * Create mock useState implementation
 */
const createMockUseState = () => {
  return vi.fn((key: string, init: () => unknown[]) => {
    // Initialize on first call
    if (key === 'toasts' && mockToastsArray === undefined) {
      mockToastsArray = init() as typeof mockToastsArray
    }
    return {
      value: mockToastsArray,
    }
  })
}

// Mock useState before importing the composable
vi.stubGlobal('useState', createMockUseState())

// ============================================================================
// Test Suite
// ============================================================================

describe('useCustomToast Composable', () => {
  beforeEach(() => {
    // Reset all mocks
    resetAllMocks()
    vi.clearAllMocks()
    vi.useFakeTimers()

    // Reset toasts array
    mockToastsArray = []

    // Re-mock useState with fresh state
    vi.stubGlobal('useState', createMockUseState())
  })

  afterEach(() => {
    vi.restoreAllMocks()
    vi.useRealTimers()
  })

  // ==========================================================================
  // Basic Composable Tests
  // ==========================================================================

  describe('composable initialization', () => {
    it('returns all expected properties and methods', () => {
      const toast = useCustomToast()

      expect(toast.toasts).toBeDefined()
      expect(typeof toast.add).toBe('function')
      expect(typeof toast.remove).toBe('function')
    })

    it('initializes with empty toasts array', () => {
      const { toasts } = useCustomToast()

      expect(toasts.value).toEqual([])
    })

    it('provides reactive toasts state', () => {
      const { toasts } = useCustomToast()

      expect(Array.isArray(toasts.value)).toBe(true)
    })
  })

  // ==========================================================================
  // add() Method Tests
  // ==========================================================================

  describe('add', () => {
    it('adds a toast to the toasts array', () => {
      const { toasts, add } = useCustomToast()
      const mockToast = createMockToast()

      add(mockToast)

      expect(toasts.value).toHaveLength(1)
      expect(toasts.value[0].title).toBe('Test Toast')
    })

    it('generates unique ID for each toast', () => {
      const { toasts, add } = useCustomToast()

      add(createMockToast({ title: 'Toast 1' }))
      add(createMockToast({ title: 'Toast 2' }))

      expect(toasts.value[0].id).toBeDefined()
      expect(toasts.value[1].id).toBeDefined()
      expect(toasts.value[0].id).not.toBe(toasts.value[1].id)
    })

    it('preserves toast title', () => {
      const { toasts, add } = useCustomToast()

      add(createMockToast({ title: 'Custom Title' }))

      expect(toasts.value[0].title).toBe('Custom Title')
    })

    it('preserves toast description', () => {
      const { toasts, add } = useCustomToast()

      add(createMockToast({ description: 'Custom description' }))

      expect(toasts.value[0].description).toBe('Custom description')
    })

    it('handles toast without description', () => {
      const { toasts, add } = useCustomToast()

      add({ title: 'Title Only' })

      expect(toasts.value[0].title).toBe('Title Only')
      expect(toasts.value[0].description).toBeUndefined()
    })

    it('preserves toast color', () => {
      const { toasts, add } = useCustomToast()

      add(createMockToast({ color: 'red' }))

      expect(toasts.value[0].color).toBe('red')
    })

    it('handles green color variant', () => {
      const { toasts, add } = useCustomToast()

      add(createMockToast({ color: 'green' }))

      expect(toasts.value[0].color).toBe('green')
    })

    it('handles red color variant', () => {
      const { toasts, add } = useCustomToast()

      add(createErrorToast())

      expect(toasts.value[0].color).toBe('red')
    })

    it('handles yellow color variant', () => {
      const { toasts, add } = useCustomToast()

      add(createWarningToast())

      expect(toasts.value[0].color).toBe('yellow')
    })

    it('handles blue color variant', () => {
      const { toasts, add } = useCustomToast()

      add(createInfoToast())

      expect(toasts.value[0].color).toBe('blue')
    })

    it('handles toast without color', () => {
      const { toasts, add } = useCustomToast()

      add({ title: 'No Color Toast' })

      expect(toasts.value[0].color).toBeUndefined()
    })

    it('preserves custom duration', () => {
      const { toasts, add } = useCustomToast()

      add(createMockToast({ duration: 5000 }))

      expect(toasts.value[0].duration).toBe(5000)
    })

    it('adds multiple toasts', () => {
      const { toasts, add } = useCustomToast()

      add(createMockToast({ title: 'First' }))
      add(createMockToast({ title: 'Second' }))
      add(createMockToast({ title: 'Third' }))

      expect(toasts.value).toHaveLength(3)
      expect(toasts.value[0].title).toBe('First')
      expect(toasts.value[1].title).toBe('Second')
      expect(toasts.value[2].title).toBe('Third')
    })

    it('adds toasts to the end of the array', () => {
      const { toasts, add } = useCustomToast()

      add(createMockToast({ title: 'First' }))
      add(createMockToast({ title: 'Second' }))

      const lastIndex = toasts.value.length - 1
      expect(toasts.value[lastIndex].title).toBe('Second')
    })
  })

  // ==========================================================================
  // remove() Method Tests
  // ==========================================================================

  describe('remove', () => {
    it('removes a toast by ID', () => {
      const { toasts, add, remove } = useCustomToast()

      add(createMockToast())
      const toastId = toasts.value[0].id

      remove(toastId)

      expect(toasts.value).toHaveLength(0)
    })

    it('only removes the toast with matching ID', () => {
      const { toasts, add, remove } = useCustomToast()

      add(createMockToast({ title: 'First' }))
      add(createMockToast({ title: 'Second' }))
      add(createMockToast({ title: 'Third' }))

      const secondToastId = toasts.value[1].id
      remove(secondToastId)

      expect(toasts.value).toHaveLength(2)
      expect(toasts.value[0].title).toBe('First')
      expect(toasts.value[1].title).toBe('Third')
    })

    it('does nothing when removing non-existent ID', () => {
      const { toasts, add, remove } = useCustomToast()

      add(createMockToast())
      const originalLength = toasts.value.length

      remove('non-existent-id')

      expect(toasts.value).toHaveLength(originalLength)
    })

    it('handles removing from empty array', () => {
      const { toasts, remove } = useCustomToast()

      // Should not throw
      expect(() => remove('any-id')).not.toThrow()
      expect(toasts.value).toHaveLength(0)
    })

    it('can remove all toasts one by one', () => {
      const { toasts, add, remove } = useCustomToast()

      add(createMockToast({ title: 'First' }))
      add(createMockToast({ title: 'Second' }))

      const firstId = toasts.value[0].id
      const secondId = toasts.value[1].id

      remove(firstId)
      remove(secondId)

      expect(toasts.value).toHaveLength(0)
    })
  })

  // ==========================================================================
  // Auto-Removal (Timeout) Tests
  // ==========================================================================

  describe('auto-removal via timeout', () => {
    it('auto-removes toast after default duration (3000ms)', () => {
      const { toasts, add } = useCustomToast()

      add({ title: 'Auto-remove Test' })

      expect(toasts.value).toHaveLength(1)

      vi.advanceTimersByTime(3000)

      expect(toasts.value).toHaveLength(0)
    })

    it('auto-removes toast after custom duration', () => {
      const { toasts, add } = useCustomToast()

      add(createMockToast({ duration: 5000 }))

      expect(toasts.value).toHaveLength(1)

      vi.advanceTimersByTime(4999)
      expect(toasts.value).toHaveLength(1)

      vi.advanceTimersByTime(1)
      expect(toasts.value).toHaveLength(0)
    })

    it('toast remains visible before duration expires', () => {
      const { toasts, add } = useCustomToast()

      add(createMockToast({ duration: 3000 }))

      vi.advanceTimersByTime(2999)

      expect(toasts.value).toHaveLength(1)
    })

    it('handles multiple toasts with different durations', () => {
      const { toasts, add } = useCustomToast()

      add(createMockToast({ title: 'Short', duration: 1000 }))
      add(createMockToast({ title: 'Long', duration: 5000 }))

      expect(toasts.value).toHaveLength(2)

      vi.advanceTimersByTime(1000)
      expect(toasts.value).toHaveLength(1)
      expect(toasts.value[0].title).toBe('Long')

      vi.advanceTimersByTime(4000)
      expect(toasts.value).toHaveLength(0)
    })

    it('uses default duration of 3000ms when not specified', () => {
      const { toasts, add } = useCustomToast()

      add({ title: 'Default Duration' })

      vi.advanceTimersByTime(2999)
      expect(toasts.value).toHaveLength(1)

      vi.advanceTimersByTime(1)
      expect(toasts.value).toHaveLength(0)
    })

    it('schedules timeout correctly for each toast', () => {
      const { toasts, add } = useCustomToast()

      add(createMockToast({ title: 'First', duration: 2000 }))

      vi.advanceTimersByTime(1000)

      add(createMockToast({ title: 'Second', duration: 2000 }))

      // At 2000ms, first should be removed
      vi.advanceTimersByTime(1000)
      expect(toasts.value).toHaveLength(1)
      expect(toasts.value[0].title).toBe('Second')

      // At 3000ms, second should be removed
      vi.advanceTimersByTime(1000)
      expect(toasts.value).toHaveLength(0)
    })
  })

  // ==========================================================================
  // Edge Cases
  // ==========================================================================

  describe('edge cases', () => {
    it('handles toast with empty title', () => {
      const { toasts, add } = useCustomToast()

      add({ title: '' })

      expect(toasts.value).toHaveLength(1)
      expect(toasts.value[0].title).toBe('')
    })

    it('handles toast with very long title', () => {
      const { toasts, add } = useCustomToast()
      const longTitle = 'A'.repeat(1000)

      add({ title: longTitle })

      expect(toasts.value[0].title).toBe(longTitle)
    })

    it('handles toast with very long description', () => {
      const { toasts, add } = useCustomToast()
      const longDescription = 'B'.repeat(5000)

      add({ title: 'Test', description: longDescription })

      expect(toasts.value[0].description).toBe(longDescription)
    })

    it('handles toast with zero duration', () => {
      const { toasts, add } = useCustomToast()

      add(createMockToast({ duration: 0 }))

      // With duration 0, it should use default (3000ms)
      // because 0 is falsy
      expect(toasts.value).toHaveLength(1)

      vi.advanceTimersByTime(3000)
      expect(toasts.value).toHaveLength(0)
    })

    it('handles toast with very short duration', () => {
      const { toasts, add } = useCustomToast()

      add(createMockToast({ duration: 1 }))

      expect(toasts.value).toHaveLength(1)

      vi.advanceTimersByTime(1)
      expect(toasts.value).toHaveLength(0)
    })

    it('handles toast with very long duration', () => {
      const { toasts, add } = useCustomToast()

      add(createMockToast({ duration: 60000 }))

      vi.advanceTimersByTime(59999)
      expect(toasts.value).toHaveLength(1)

      vi.advanceTimersByTime(1)
      expect(toasts.value).toHaveLength(0)
    })

    it('handles special characters in title', () => {
      const { toasts, add } = useCustomToast()

      add({ title: '<script>alert("xss")</script>' })

      expect(toasts.value[0].title).toBe('<script>alert("xss")</script>')
    })

    it('handles special characters in description', () => {
      const { toasts, add } = useCustomToast()

      add({ title: 'Test', description: '日本語 한국어 中文' })

      expect(toasts.value[0].description).toBe('日本語 한국어 中文')
    })

    it('handles emoji in toast messages', () => {
      const { toasts, add } = useCustomToast()

      add({ title: '✅ Success!', description: '🎉 Congratulations!' })

      expect(toasts.value[0].title).toBe('✅ Success!')
      expect(toasts.value[0].description).toBe('🎉 Congratulations!')
    })

    it('handles rapid successive additions', () => {
      const { toasts, add } = useCustomToast()

      for (let i = 0; i < 100; i++) {
        add({ title: `Toast ${i}`, duration: 1000 })
      }

      expect(toasts.value).toHaveLength(100)

      vi.advanceTimersByTime(1000)
      expect(toasts.value).toHaveLength(0)
    })

    it('handles manual removal before auto-removal', () => {
      const { toasts, add, remove } = useCustomToast()

      add(createMockToast({ duration: 5000 }))
      const toastId = toasts.value[0].id

      vi.advanceTimersByTime(1000)
      remove(toastId)

      expect(toasts.value).toHaveLength(0)

      // Advance timer to when auto-removal would have happened
      // Should not cause any issues
      vi.advanceTimersByTime(4000)
      expect(toasts.value).toHaveLength(0)
    })
  })

  // ==========================================================================
  // State Sharing Tests
  // ==========================================================================

  describe('state sharing', () => {
    it('shares toasts state between composable instances', () => {
      const toast1 = useCustomToast()
      const toast2 = useCustomToast()

      toast1.add(createMockToast({ title: 'From Instance 1' }))

      // Both instances should see the same toast
      expect(toast1.toasts.value).toHaveLength(1)
      expect(toast2.toasts.value).toHaveLength(1)
      expect(toast1.toasts.value[0].title).toBe('From Instance 1')
      expect(toast2.toasts.value[0].title).toBe('From Instance 1')
    })

    it('allows removal from any instance', () => {
      const toast1 = useCustomToast()
      const toast2 = useCustomToast()

      toast1.add(createMockToast())
      const toastId = toast1.toasts.value[0].id

      toast2.remove(toastId)

      expect(toast1.toasts.value).toHaveLength(0)
      expect(toast2.toasts.value).toHaveLength(0)
    })
  })
})
