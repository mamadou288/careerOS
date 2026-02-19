/**
 * CDToast Component Tests
 *
 * Tests for the CDToast component including:
 * - Rendering with no toasts
 * - Rendering with toasts (title and description)
 * - Color variant styling (green, red, yellow, blue)
 * - Close button functionality
 * - Multiple toast rendering
 * - TransitionGroup animations
 * - Toast removal via close button
 *
 * @see Toast.vue
 */

import { mount, flushPromises } from '@vue/test-utils'
import { describe, it, expect, beforeEach, vi, afterEach } from 'vitest'
import CDToast from './Toast.vue'
import { resetAllMocks } from '~/test/setup'

// ============================================================================
// Test Data Fixtures
// ============================================================================

/**
 * Toast interface matching the composable
 */
interface Toast {
  id: string
  title: string
  description?: string
  color?: 'green' | 'red' | 'yellow' | 'blue'
  duration?: number
}

/**
 * Create a mock toast for testing
 */
const createMockToast = (overrides: Partial<Toast> = {}): Toast => ({
  id: 'toast-1',
  title: 'Test Toast',
  description: 'This is a test description',
  color: 'green',
  ...overrides,
})

/**
 * Create mock success toast
 */
const createSuccessToast = (id: string = 'success-toast'): Toast => ({
  id,
  title: 'Success',
  description: 'Operation completed successfully',
  color: 'green',
})

/**
 * Create mock error toast
 */
const createErrorToast = (id: string = 'error-toast'): Toast => ({
  id,
  title: 'Error',
  description: 'Something went wrong',
  color: 'red',
})

/**
 * Create mock warning toast
 */
const createWarningToast = (id: string = 'warning-toast'): Toast => ({
  id,
  title: 'Warning',
  description: 'Please be careful',
  color: 'yellow',
})

/**
 * Create mock info toast
 */
const createInfoToast = (id: string = 'info-toast'): Toast => ({
  id,
  title: 'Info',
  description: 'For your information',
  color: 'blue',
})

// ============================================================================
// Mock Setup
// ============================================================================

/**
 * Mock toasts array
 */
let mockToastsArray: Toast[] = []

/**
 * Mock remove function
 */
const mockRemove = vi.fn()

/**
 * Create mock useCustomToast composable
 */
const createMockUseCustomToast = () => ({
  toasts: { value: mockToastsArray },
  remove: mockRemove,
  add: vi.fn(),
})

// Stub useCustomToast globally
vi.stubGlobal('useCustomToast', () => createMockUseCustomToast())

// ============================================================================
// Component Stubs
// ============================================================================

/**
 * Stub for Iconify Icon component
 */
const IconStub = {
  name: 'Icon',
  template: '<span class="icon-stub" :data-icon="icon"></span>',
  props: ['icon', 'class'],
}

// ============================================================================
// Test Suite
// ============================================================================

describe('CDToast', () => {
  beforeEach(() => {
    // Reset all mocks between tests
    resetAllMocks()
    vi.clearAllMocks()

    // Reset toasts array
    mockToastsArray = []

    // Re-stub useCustomToast with fresh state
    vi.stubGlobal('useCustomToast', () => createMockUseCustomToast())
  })

  afterEach(() => {
    vi.restoreAllMocks()
  })

  /**
   * Helper function to mount the CDToast component with common configuration
   */
  const mountToast = () => {
    return mount(CDToast, {
      global: {
        stubs: {
          Icon: IconStub,
          TransitionGroup: {
            template: '<div class="transition-group-stub"><slot /></div>',
          },
        },
      },
    })
  }

  // ==========================================================================
  // Basic Rendering Tests
  // ==========================================================================

  describe('rendering', () => {
    it('renders the toast container', () => {
      const wrapper = mountToast()

      expect(wrapper.find('div').exists()).toBe(true)
    })

    it('renders with correct fixed positioning classes', () => {
      const wrapper = mountToast()

      const container = wrapper.find('div.fixed')
      expect(container.exists()).toBe(true)
      expect(container.classes()).toContain('top-4')
      expect(container.classes()).toContain('right-4')
      expect(container.classes()).toContain('z-50')
    })

    it('renders with flex column layout', () => {
      const wrapper = mountToast()

      const container = wrapper.find('div.fixed')
      expect(container.classes()).toContain('flex')
      expect(container.classes()).toContain('flex-col')
      expect(container.classes()).toContain('gap-2')
    })

    it('renders empty when no toasts exist', () => {
      mockToastsArray = []
      const wrapper = mountToast()

      // Should not render any toast items
      expect(wrapper.findAll('.shadow-lg')).toHaveLength(0)
    })

    it('renders a single toast when one exists', () => {
      mockToastsArray = [createMockToast()]
      const wrapper = mountToast()

      expect(wrapper.findAll('.shadow-lg')).toHaveLength(1)
    })

    it('renders multiple toasts', () => {
      mockToastsArray = [
        createMockToast({ id: 'toast-1' }),
        createMockToast({ id: 'toast-2' }),
        createMockToast({ id: 'toast-3' }),
      ]
      const wrapper = mountToast()

      expect(wrapper.findAll('.shadow-lg')).toHaveLength(3)
    })
  })

  // ==========================================================================
  // Toast Content Tests
  // ==========================================================================

  describe('toast content', () => {
    it('displays toast title', () => {
      mockToastsArray = [createMockToast({ title: 'My Custom Title' })]
      const wrapper = mountToast()

      expect(wrapper.text()).toContain('My Custom Title')
    })

    it('displays toast title in h3 element with font-medium class', () => {
      mockToastsArray = [createMockToast({ title: 'Test Title' })]
      const wrapper = mountToast()

      const title = wrapper.find('h3.font-medium')
      expect(title.exists()).toBe(true)
      expect(title.text()).toBe('Test Title')
    })

    it('displays toast description when provided', () => {
      mockToastsArray = [createMockToast({ description: 'My Custom Description' })]
      const wrapper = mountToast()

      expect(wrapper.text()).toContain('My Custom Description')
    })

    it('displays description in p element with text-sm class', () => {
      mockToastsArray = [createMockToast({ description: 'Test Description' })]
      const wrapper = mountToast()

      const description = wrapper.find('p.text-sm')
      expect(description.exists()).toBe(true)
      expect(description.text()).toBe('Test Description')
    })

    it('does not render description when not provided', () => {
      mockToastsArray = [createMockToast({ description: undefined })]
      const wrapper = mountToast()

      // The description paragraph should not exist
      expect(wrapper.find('p.text-sm').exists()).toBe(false)
    })

    it('renders content div with flex-1 class', () => {
      mockToastsArray = [createMockToast()]
      const wrapper = mountToast()

      expect(wrapper.find('div.flex-1').exists()).toBe(true)
    })
  })

  // ==========================================================================
  // Color Variant Tests
  // ==========================================================================

  describe('color variants', () => {
    it('applies green color classes for green variant', () => {
      mockToastsArray = [createSuccessToast()]
      const wrapper = mountToast()

      const toastElement = wrapper.find('.shadow-lg')
      expect(toastElement.classes()).toContain('bg-green-50')
      expect(toastElement.classes()).toContain('text-green-900')
    })

    it('applies red color classes for red variant', () => {
      mockToastsArray = [createErrorToast()]
      const wrapper = mountToast()

      const toastElement = wrapper.find('.shadow-lg')
      expect(toastElement.classes()).toContain('bg-red-50')
      expect(toastElement.classes()).toContain('text-red-900')
    })

    it('applies yellow color classes for yellow variant', () => {
      mockToastsArray = [createWarningToast()]
      const wrapper = mountToast()

      const toastElement = wrapper.find('.shadow-lg')
      expect(toastElement.classes()).toContain('bg-yellow-50')
      expect(toastElement.classes()).toContain('text-yellow-900')
    })

    it('applies blue color classes for default/blue variant', () => {
      mockToastsArray = [createInfoToast()]
      const wrapper = mountToast()

      const toastElement = wrapper.find('.shadow-lg')
      expect(toastElement.classes()).toContain('bg-blue-50')
      expect(toastElement.classes()).toContain('text-blue-900')
    })

    it('applies blue color classes when no color specified', () => {
      mockToastsArray = [createMockToast({ color: undefined })]
      const wrapper = mountToast()

      const toastElement = wrapper.find('.shadow-lg')
      expect(toastElement.classes()).toContain('bg-blue-50')
      expect(toastElement.classes()).toContain('text-blue-900')
    })

    it('renders different colored toasts simultaneously', () => {
      mockToastsArray = [
        createSuccessToast('success'),
        createErrorToast('error'),
        createWarningToast('warning'),
        createInfoToast('info'),
      ]
      const wrapper = mountToast()

      const toasts = wrapper.findAll('.shadow-lg')
      expect(toasts).toHaveLength(4)

      // Check each toast has appropriate color
      expect(toasts[0].classes()).toContain('bg-green-50')
      expect(toasts[1].classes()).toContain('bg-red-50')
      expect(toasts[2].classes()).toContain('bg-yellow-50')
      expect(toasts[3].classes()).toContain('bg-blue-50')
    })
  })

  // ==========================================================================
  // Close Button Tests
  // ==========================================================================

  describe('close button', () => {
    it('renders close button for each toast', () => {
      mockToastsArray = [createMockToast()]
      const wrapper = mountToast()

      const closeButton = wrapper.find('button')
      expect(closeButton.exists()).toBe(true)
    })

    it('renders close button with correct classes', () => {
      mockToastsArray = [createMockToast()]
      const wrapper = mountToast()

      const closeButton = wrapper.find('button')
      expect(closeButton.classes()).toContain('p-1')
      expect(closeButton.classes()).toContain('rounded')
      expect(closeButton.classes()).toContain('cursor-pointer')
    })

    it('renders close icon inside button', () => {
      mockToastsArray = [createMockToast()]
      const wrapper = mountToast()

      const icon = wrapper.find('.icon-stub')
      expect(icon.exists()).toBe(true)
      expect(icon.attributes('data-icon')).toBe('mdi:close')
    })

    it('calls remove with toast id when close button is clicked', async () => {
      const toastId = 'test-toast-id'
      mockToastsArray = [createMockToast({ id: toastId })]
      const wrapper = mountToast()

      const closeButton = wrapper.find('button')
      await closeButton.trigger('click')

      expect(mockRemove).toHaveBeenCalledWith(toastId)
      expect(mockRemove).toHaveBeenCalledTimes(1)
    })

    it('calls remove with correct id for specific toast', async () => {
      mockToastsArray = [
        createMockToast({ id: 'first-toast' }),
        createMockToast({ id: 'second-toast' }),
        createMockToast({ id: 'third-toast' }),
      ]
      const wrapper = mountToast()

      const closeButtons = wrapper.findAll('button')
      await closeButtons[1].trigger('click')

      expect(mockRemove).toHaveBeenCalledWith('second-toast')
    })

    it('renders multiple close buttons for multiple toasts', () => {
      mockToastsArray = [
        createMockToast({ id: 'toast-1' }),
        createMockToast({ id: 'toast-2' }),
      ]
      const wrapper = mountToast()

      expect(wrapper.findAll('button')).toHaveLength(2)
    })
  })

  // ==========================================================================
  // Toast Styling Tests
  // ==========================================================================

  describe('toast styling', () => {
    it('applies flex layout to toast item', () => {
      mockToastsArray = [createMockToast()]
      const wrapper = mountToast()

      const toastElement = wrapper.find('.shadow-lg')
      expect(toastElement.classes()).toContain('flex')
      expect(toastElement.classes()).toContain('items-start')
      expect(toastElement.classes()).toContain('gap-2')
    })

    it('applies padding to toast item', () => {
      mockToastsArray = [createMockToast()]
      const wrapper = mountToast()

      const toastElement = wrapper.find('.shadow-lg')
      expect(toastElement.classes()).toContain('p-4')
    })

    it('applies rounded corners to toast item', () => {
      mockToastsArray = [createMockToast()]
      const wrapper = mountToast()

      const toastElement = wrapper.find('.shadow-lg')
      expect(toastElement.classes()).toContain('rounded-lg')
    })

    it('applies minimum width to toast item', () => {
      mockToastsArray = [createMockToast()]
      const wrapper = mountToast()

      const toastElement = wrapper.find('.shadow-lg')
      expect(toastElement.classes()).toContain('min-w-[300px]')
    })

    it('applies transform transition classes', () => {
      mockToastsArray = [createMockToast()]
      const wrapper = mountToast()

      const toastElement = wrapper.find('.shadow-lg')
      expect(toastElement.classes()).toContain('transform')
      expect(toastElement.classes()).toContain('transition-all')
      expect(toastElement.classes()).toContain('duration-300')
    })
  })

  // ==========================================================================
  // Unique Key Tests
  // ==========================================================================

  describe('unique keys', () => {
    it('uses toast id as key for v-for', () => {
      mockToastsArray = [
        createMockToast({ id: 'unique-id-1' }),
        createMockToast({ id: 'unique-id-2' }),
      ]
      const wrapper = mountToast()

      // Verify multiple toasts are rendered (keys are internal but we can verify count)
      const toasts = wrapper.findAll('.shadow-lg')
      expect(toasts).toHaveLength(2)
    })

    it('handles toasts with different ids correctly', () => {
      const toast1Id = 'toast-alpha'
      const toast2Id = 'toast-beta'
      mockToastsArray = [
        createMockToast({ id: toast1Id, title: 'Alpha Toast' }),
        createMockToast({ id: toast2Id, title: 'Beta Toast' }),
      ]
      const wrapper = mountToast()

      expect(wrapper.text()).toContain('Alpha Toast')
      expect(wrapper.text()).toContain('Beta Toast')
    })
  })

  // ==========================================================================
  // Edge Cases
  // ==========================================================================

  describe('edge cases', () => {
    it('handles empty title', () => {
      mockToastsArray = [createMockToast({ title: '' })]
      const wrapper = mountToast()

      const title = wrapper.find('h3.font-medium')
      expect(title.exists()).toBe(true)
      expect(title.text()).toBe('')
    })

    it('handles very long title', () => {
      const longTitle = 'A'.repeat(200)
      mockToastsArray = [createMockToast({ title: longTitle })]
      const wrapper = mountToast()

      expect(wrapper.text()).toContain(longTitle)
    })

    it('handles very long description', () => {
      const longDescription = 'B'.repeat(500)
      mockToastsArray = [createMockToast({ description: longDescription })]
      const wrapper = mountToast()

      expect(wrapper.text()).toContain(longDescription)
    })

    it('handles special characters in title', () => {
      mockToastsArray = [createMockToast({ title: '<script>alert("xss")</script>' })]
      const wrapper = mountToast()

      expect(wrapper.text()).toContain('<script>alert("xss")</script>')
    })

    it('handles unicode characters in description', () => {
      mockToastsArray = [createMockToast({ description: '日本語 한국어 中文' })]
      const wrapper = mountToast()

      expect(wrapper.text()).toContain('日本語 한국어 中文')
    })

    it('handles emoji in toast messages', () => {
      mockToastsArray = [createMockToast({ title: '✅ Success!', description: '🎉 Congratulations!' })]
      const wrapper = mountToast()

      expect(wrapper.text()).toContain('✅ Success!')
      expect(wrapper.text()).toContain('🎉 Congratulations!')
    })

    it('handles large number of toasts', () => {
      mockToastsArray = Array.from({ length: 50 }, (_, i) =>
        createMockToast({ id: `toast-${i}`, title: `Toast ${i}` })
      )
      const wrapper = mountToast()

      expect(wrapper.findAll('.shadow-lg')).toHaveLength(50)
    })
  })

  // ==========================================================================
  // Accessibility Tests
  // ==========================================================================

  describe('accessibility', () => {
    it('close button is focusable', () => {
      mockToastsArray = [createMockToast()]
      const wrapper = mountToast()

      const closeButton = wrapper.find('button')
      // Buttons are focusable by default
      expect(closeButton.element.tagName).toBe('BUTTON')
    })

    it('title is rendered as heading element', () => {
      mockToastsArray = [createMockToast()]
      const wrapper = mountToast()

      expect(wrapper.find('h3').exists()).toBe(true)
    })

    it('description has reduced opacity for visual hierarchy', () => {
      mockToastsArray = [createMockToast({ description: 'Test' })]
      const wrapper = mountToast()

      const description = wrapper.find('p.text-sm')
      expect(description.classes()).toContain('opacity-90')
    })
  })

  // ==========================================================================
  // Integration Tests
  // ==========================================================================

  describe('integration', () => {
    it('displays success toast correctly', () => {
      mockToastsArray = [createSuccessToast()]
      const wrapper = mountToast()

      expect(wrapper.text()).toContain('Success')
      expect(wrapper.text()).toContain('Operation completed successfully')
      expect(wrapper.find('.bg-green-50').exists()).toBe(true)
    })

    it('displays error toast correctly', () => {
      mockToastsArray = [createErrorToast()]
      const wrapper = mountToast()

      expect(wrapper.text()).toContain('Error')
      expect(wrapper.text()).toContain('Something went wrong')
      expect(wrapper.find('.bg-red-50').exists()).toBe(true)
    })

    it('displays warning toast correctly', () => {
      mockToastsArray = [createWarningToast()]
      const wrapper = mountToast()

      expect(wrapper.text()).toContain('Warning')
      expect(wrapper.text()).toContain('Please be careful')
      expect(wrapper.find('.bg-yellow-50').exists()).toBe(true)
    })

    it('displays info toast correctly', () => {
      mockToastsArray = [createInfoToast()]
      const wrapper = mountToast()

      expect(wrapper.text()).toContain('Info')
      expect(wrapper.text()).toContain('For your information')
      expect(wrapper.find('.bg-blue-50').exists()).toBe(true)
    })

    it('allows closing all toasts one by one', async () => {
      mockToastsArray = [
        createMockToast({ id: 'toast-1' }),
        createMockToast({ id: 'toast-2' }),
        createMockToast({ id: 'toast-3' }),
      ]
      const wrapper = mountToast()

      const closeButtons = wrapper.findAll('button')
      expect(closeButtons).toHaveLength(3)

      // Close first toast
      await closeButtons[0].trigger('click')
      expect(mockRemove).toHaveBeenCalledWith('toast-1')

      // Close second toast
      await closeButtons[1].trigger('click')
      expect(mockRemove).toHaveBeenCalledWith('toast-2')

      // Close third toast
      await closeButtons[2].trigger('click')
      expect(mockRemove).toHaveBeenCalledWith('toast-3')

      expect(mockRemove).toHaveBeenCalledTimes(3)
    })
  })
})
