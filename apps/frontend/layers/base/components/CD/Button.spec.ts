/**
 * CDButton Component Tests
 *
 * Tests for the CDButton component including:
 * - Rendering with various props
 * - Click event emission
 * - Slot content rendering
 * - Disabled and loading states
 * - Color, size, and variant combinations
 * - Icon support
 * - Block mode
 *
 * @see Button.vue
 */

import { mount } from '@vue/test-utils'
import { describe, it, expect, beforeEach, vi } from 'vitest'
import CDButton from './Button.vue'
import { resetAllMocks } from '~/test/setup'

// ============================================================================
// Component Stubs
// ============================================================================

/**
 * Stub for Nuxt UI's UButton component
 * Simulates the underlying UButton behavior that CDButton wraps
 */
const UButtonStub = {
  name: 'UButton',
  template: `
    <button
      :type="type || 'button'"
      :disabled="disabled || loading"
      :class="[
        'u-button',
        size && 'u-button--' + size,
        color && 'u-button--' + color,
        variant && 'u-button--' + variant,
        block && 'u-button--block',
        loading && 'u-button--loading'
      ]"
      :data-testid="'button'"
      @click="!disabled && !loading && $emit('click', $event)"
    >
      <span v-if="icon" class="icon leading-icon" :data-icon="icon"></span>
      <span v-if="label">{{ label }}</span>
      <slot />
      <span v-if="trailingIcon" class="icon trailing-icon" :data-icon="trailingIcon"></span>
      <span v-if="loading" class="loading-indicator">Loading...</span>
    </button>
  `,
  props: [
    'label',
    'type',
    'size',
    'color',
    'variant',
    'icon',
    'trailingIcon',
    'disabled',
    'loading',
    'block',
    'class',
  ],
  emits: ['click'],
}

// ============================================================================
// Test Suite
// ============================================================================

describe('CDButton', () => {
  beforeEach(() => {
    // Reset all mocks between tests
    resetAllMocks()
    vi.clearAllMocks()
  })

  /**
   * Helper function to mount the CDButton component with common configuration
   */
  const mountButton = (props: Record<string, unknown> = {}, slots: Record<string, string> = {}) => {
    return mount(CDButton, {
      props,
      slots,
      global: {
        stubs: {
          UButton: UButtonStub,
        },
      },
    })
  }

  // ==========================================================================
  // Basic Rendering Tests
  // ==========================================================================

  describe('rendering', () => {
    it('renders a button element', () => {
      const wrapper = mountButton()

      expect(wrapper.find('button').exists()).toBe(true)
    })

    it('renders with default button type when not specified', () => {
      const wrapper = mountButton()

      expect(wrapper.find('button').attributes('type')).toBe('button')
    })

    it('renders with submit type when specified', () => {
      const wrapper = mountButton({ type: 'submit' })

      expect(wrapper.find('button').attributes('type')).toBe('submit')
    })

    it('renders with reset type when specified', () => {
      const wrapper = mountButton({ type: 'reset' })

      expect(wrapper.find('button').attributes('type')).toBe('reset')
    })

    it('renders label text when provided', () => {
      const wrapper = mountButton({ label: 'Click Me' })

      expect(wrapper.text()).toContain('Click Me')
    })

    it('renders without label when not provided', () => {
      const wrapper = mountButton()

      expect(wrapper.find('button').text()).toBe('')
    })

    it('applies cursor-pointer class', () => {
      const wrapper = mountButton()

      expect(wrapper.find('button').classes()).toContain('cursor-pointer')
    })
  })

  // ==========================================================================
  // Slot Tests
  // ==========================================================================

  describe('slots', () => {
    it('renders default slot content', () => {
      const wrapper = mountButton({}, { default: 'Slot Content' })

      expect(wrapper.text()).toContain('Slot Content')
    })

    it('renders slot content alongside label', () => {
      const wrapper = mountButton({ label: 'Label' }, { default: ' Extra' })

      expect(wrapper.text()).toContain('Label')
      expect(wrapper.text()).toContain('Extra')
    })

    it('renders HTML content in slot', () => {
      const wrapper = mountButton({}, { default: '<strong>Bold Text</strong>' })

      expect(wrapper.find('strong').exists()).toBe(true)
      expect(wrapper.find('strong').text()).toBe('Bold Text')
    })

    it('renders empty slot without issues', () => {
      const wrapper = mountButton({}, { default: '' })

      expect(wrapper.find('button').exists()).toBe(true)
    })
  })

  // ==========================================================================
  // Click Event Tests
  // ==========================================================================

  describe('click events', () => {
    it('emits click event when clicked', async () => {
      const wrapper = mountButton()

      await wrapper.find('button').trigger('click')

      expect(wrapper.emitted('click')).toBeTruthy()
      expect(wrapper.emitted('click')).toHaveLength(1)
    })

    it('emits multiple click events for multiple clicks', async () => {
      const wrapper = mountButton()

      await wrapper.find('button').trigger('click')
      await wrapper.find('button').trigger('click')
      await wrapper.find('button').trigger('click')

      expect(wrapper.emitted('click')).toHaveLength(3)
    })

    it('does not emit click when disabled', async () => {
      const wrapper = mountButton({ disabled: true })

      await wrapper.find('button').trigger('click')

      expect(wrapper.emitted('click')).toBeFalsy()
    })

    it('does not emit click when loading', async () => {
      const wrapper = mountButton({ loading: true })

      await wrapper.find('button').trigger('click')

      expect(wrapper.emitted('click')).toBeFalsy()
    })
  })

  // ==========================================================================
  // Disabled State Tests
  // ==========================================================================

  describe('disabled state', () => {
    it('sets disabled attribute when disabled prop is true', () => {
      const wrapper = mountButton({ disabled: true })

      expect(wrapper.find('button').attributes('disabled')).toBeDefined()
    })

    it('does not set disabled attribute when disabled prop is false', () => {
      const wrapper = mountButton({ disabled: false })

      expect(wrapper.find('button').attributes('disabled')).toBeUndefined()
    })

    it('does not set disabled attribute when disabled prop is not provided', () => {
      const wrapper = mountButton()

      expect(wrapper.find('button').attributes('disabled')).toBeUndefined()
    })
  })

  // ==========================================================================
  // Loading State Tests
  // ==========================================================================

  describe('loading state', () => {
    it('sets disabled attribute when loading is true', () => {
      const wrapper = mountButton({ loading: true })

      expect(wrapper.find('button').attributes('disabled')).toBeDefined()
    })

    it('applies loading class when loading is true', () => {
      const wrapper = mountButton({ loading: true })

      expect(wrapper.find('button').classes()).toContain('u-button--loading')
    })

    it('shows loading indicator when loading is true', () => {
      const wrapper = mountButton({ loading: true })

      expect(wrapper.find('.loading-indicator').exists()).toBe(true)
    })

    it('does not show loading indicator when loading is false', () => {
      const wrapper = mountButton({ loading: false })

      expect(wrapper.find('.loading-indicator').exists()).toBe(false)
    })
  })

  // ==========================================================================
  // Size Variant Tests
  // ==========================================================================

  describe('size variants', () => {
    it('applies xs size class', () => {
      const wrapper = mountButton({ size: 'xs' })

      expect(wrapper.find('button').classes()).toContain('u-button--xs')
    })

    it('applies sm size class', () => {
      const wrapper = mountButton({ size: 'sm' })

      expect(wrapper.find('button').classes()).toContain('u-button--sm')
    })

    it('applies md size class', () => {
      const wrapper = mountButton({ size: 'md' })

      expect(wrapper.find('button').classes()).toContain('u-button--md')
    })

    it('applies lg size class', () => {
      const wrapper = mountButton({ size: 'lg' })

      expect(wrapper.find('button').classes()).toContain('u-button--lg')
    })

    it('applies xl size class', () => {
      const wrapper = mountButton({ size: 'xl' })

      expect(wrapper.find('button').classes()).toContain('u-button--xl')
    })

    it('renders without size class when not specified', () => {
      const wrapper = mountButton()
      const classes = wrapper.find('button').classes()

      expect(classes.some((c: string) => c.startsWith('u-button--xs'))).toBe(false)
      expect(classes.some((c: string) => c.startsWith('u-button--sm'))).toBe(false)
      expect(classes.some((c: string) => c.startsWith('u-button--md'))).toBe(false)
      expect(classes.some((c: string) => c.startsWith('u-button--lg'))).toBe(false)
      expect(classes.some((c: string) => c.startsWith('u-button--xl'))).toBe(false)
    })
  })

  // ==========================================================================
  // Color Variant Tests
  // ==========================================================================

  describe('color variants', () => {
    it('applies primary color class', () => {
      const wrapper = mountButton({ color: 'primary' })

      expect(wrapper.find('button').classes()).toContain('u-button--primary')
    })

    it('applies secondary color class', () => {
      const wrapper = mountButton({ color: 'secondary' })

      expect(wrapper.find('button').classes()).toContain('u-button--secondary')
    })

    it('applies neutral color class', () => {
      const wrapper = mountButton({ color: 'neutral' })

      expect(wrapper.find('button').classes()).toContain('u-button--neutral')
    })

    it('applies success color class', () => {
      const wrapper = mountButton({ color: 'success' })

      expect(wrapper.find('button').classes()).toContain('u-button--success')
    })

    it('applies info color class', () => {
      const wrapper = mountButton({ color: 'info' })

      expect(wrapper.find('button').classes()).toContain('u-button--info')
    })

    it('applies warning color class', () => {
      const wrapper = mountButton({ color: 'warning' })

      expect(wrapper.find('button').classes()).toContain('u-button--warning')
    })

    it('applies error color class', () => {
      const wrapper = mountButton({ color: 'error' })

      expect(wrapper.find('button').classes()).toContain('u-button--error')
    })
  })

  // ==========================================================================
  // Style Variant Tests
  // ==========================================================================

  describe('style variants', () => {
    it('applies solid variant class', () => {
      const wrapper = mountButton({ variant: 'solid' })

      expect(wrapper.find('button').classes()).toContain('u-button--solid')
    })

    it('applies outline variant class', () => {
      const wrapper = mountButton({ variant: 'outline' })

      expect(wrapper.find('button').classes()).toContain('u-button--outline')
    })

    it('applies soft variant class', () => {
      const wrapper = mountButton({ variant: 'soft' })

      expect(wrapper.find('button').classes()).toContain('u-button--soft')
    })

    it('applies ghost variant class', () => {
      const wrapper = mountButton({ variant: 'ghost' })

      expect(wrapper.find('button').classes()).toContain('u-button--ghost')
    })

    it('applies link variant class', () => {
      const wrapper = mountButton({ variant: 'link' })

      expect(wrapper.find('button').classes()).toContain('u-button--link')
    })
  })

  // ==========================================================================
  // Icon Tests
  // ==========================================================================

  describe('icons', () => {
    it('renders leading icon when icon prop is provided', () => {
      const wrapper = mountButton({ icon: 'i-heroicons-plus' })

      const icon = wrapper.find('.leading-icon')
      expect(icon.exists()).toBe(true)
      expect(icon.attributes('data-icon')).toBe('i-heroicons-plus')
    })

    it('renders trailing icon when trailingIcon prop is provided', () => {
      const wrapper = mountButton({ trailingIcon: 'i-heroicons-arrow-right' })

      const icon = wrapper.find('.trailing-icon')
      expect(icon.exists()).toBe(true)
      expect(icon.attributes('data-icon')).toBe('i-heroicons-arrow-right')
    })

    it('renders both leading and trailing icons', () => {
      const wrapper = mountButton({
        icon: 'i-heroicons-plus',
        trailingIcon: 'i-heroicons-arrow-right',
      })

      expect(wrapper.find('.leading-icon').exists()).toBe(true)
      expect(wrapper.find('.trailing-icon').exists()).toBe(true)
    })

    it('does not render icons when not provided', () => {
      const wrapper = mountButton()

      expect(wrapper.find('.leading-icon').exists()).toBe(false)
      expect(wrapper.find('.trailing-icon').exists()).toBe(false)
    })

    it('renders icon with label', () => {
      const wrapper = mountButton({
        label: 'Add Item',
        icon: 'i-heroicons-plus',
      })

      expect(wrapper.find('.leading-icon').exists()).toBe(true)
      expect(wrapper.text()).toContain('Add Item')
    })
  })

  // ==========================================================================
  // Block Mode Tests
  // ==========================================================================

  describe('block mode', () => {
    it('applies block class when block prop is true', () => {
      const wrapper = mountButton({ block: true })

      expect(wrapper.find('button').classes()).toContain('u-button--block')
    })

    it('does not apply block class when block prop is false', () => {
      const wrapper = mountButton({ block: false })

      expect(wrapper.find('button').classes()).not.toContain('u-button--block')
    })

    it('does not apply block class when block prop is not provided', () => {
      const wrapper = mountButton()

      expect(wrapper.find('button').classes()).not.toContain('u-button--block')
    })
  })

  // ==========================================================================
  // Custom Class Tests
  // ==========================================================================

  describe('custom buttonClass', () => {
    it('applies custom buttonClass', () => {
      const wrapper = mountButton({ buttonClass: 'custom-class' })

      expect(wrapper.find('button').classes()).toContain('custom-class')
    })

    it('applies multiple custom classes', () => {
      const wrapper = mountButton({ buttonClass: 'class-one class-two' })

      expect(wrapper.find('button').classes()).toContain('class-one')
      expect(wrapper.find('button').classes()).toContain('class-two')
    })

    it('combines custom class with other classes', () => {
      const wrapper = mountButton({
        buttonClass: 'my-custom-class',
        color: 'primary',
        size: 'lg',
      })

      const classes = wrapper.find('button').classes()
      expect(classes).toContain('my-custom-class')
      expect(classes).toContain('u-button--primary')
      expect(classes).toContain('u-button--lg')
    })
  })

  // ==========================================================================
  // Combination Tests
  // ==========================================================================

  describe('prop combinations', () => {
    it('renders correctly with all props', () => {
      const wrapper = mountButton({
        label: 'Complete Button',
        type: 'submit',
        size: 'lg',
        color: 'primary',
        variant: 'solid',
        icon: 'i-heroicons-check',
        trailingIcon: 'i-heroicons-arrow-right',
        block: true,
        buttonClass: 'my-button',
      })

      const button = wrapper.find('button')
      expect(button.attributes('type')).toBe('submit')
      expect(button.classes()).toContain('u-button--lg')
      expect(button.classes()).toContain('u-button--primary')
      expect(button.classes()).toContain('u-button--solid')
      expect(button.classes()).toContain('u-button--block')
      expect(button.classes()).toContain('my-button')
      expect(wrapper.find('.leading-icon').exists()).toBe(true)
      expect(wrapper.find('.trailing-icon').exists()).toBe(true)
      expect(wrapper.text()).toContain('Complete Button')
    })

    it('handles disabled with loading both true', () => {
      const wrapper = mountButton({ disabled: true, loading: true })

      expect(wrapper.find('button').attributes('disabled')).toBeDefined()
    })

    it('renders warning button with outline variant', () => {
      const wrapper = mountButton({
        label: 'Warning',
        color: 'warning',
        variant: 'outline',
      })

      const classes = wrapper.find('button').classes()
      expect(classes).toContain('u-button--warning')
      expect(classes).toContain('u-button--outline')
    })

    it('renders small ghost button', () => {
      const wrapper = mountButton({
        label: 'Ghost',
        size: 'sm',
        variant: 'ghost',
      })

      const classes = wrapper.find('button').classes()
      expect(classes).toContain('u-button--sm')
      expect(classes).toContain('u-button--ghost')
    })
  })

  // ==========================================================================
  // Edge Cases
  // ==========================================================================

  describe('edge cases', () => {
    it('handles empty label string', () => {
      const wrapper = mountButton({ label: '' })

      expect(wrapper.find('button').exists()).toBe(true)
    })

    it('handles special characters in label', () => {
      const wrapper = mountButton({ label: '<>&"\'Test' })

      expect(wrapper.text()).toContain('<>&"\'Test')
    })

    it('handles unicode characters in label', () => {
      const wrapper = mountButton({ label: '日本語 한국어 中文' })

      expect(wrapper.text()).toContain('日本語 한국어 中文')
    })

    it('handles emoji in label', () => {
      const wrapper = mountButton({ label: '✅ Success!' })

      expect(wrapper.text()).toContain('✅ Success!')
    })

    it('handles very long label', () => {
      const longLabel = 'A'.repeat(200)
      const wrapper = mountButton({ label: longLabel })

      expect(wrapper.text()).toContain(longLabel)
    })

    it('handles undefined props gracefully', () => {
      const wrapper = mountButton({
        label: undefined,
        icon: undefined,
        disabled: undefined,
      })

      expect(wrapper.find('button').exists()).toBe(true)
      expect(wrapper.find('button').attributes('disabled')).toBeUndefined()
    })
  })
})
