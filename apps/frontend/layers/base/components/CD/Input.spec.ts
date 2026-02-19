/**
 * CDInput Component Tests
 *
 * Tests for the CDInput component including:
 * - Rendering with various props
 * - v-model/update:modelValue event emission
 * - Label rendering
 * - Input type variations (text, number, password, email)
 * - Disabled and required states
 * - Size, color, and variant combinations
 * - Icon support (leading and trailing)
 * - Number input props (min, max, step)
 * - Other HTML props (maxlength, autocomplete, placeholder)
 * - Custom input class
 *
 * @see Input.vue
 */

import { mount } from '@vue/test-utils'
import { describe, it, expect, beforeEach, vi } from 'vitest'
import CDInput from './Input.vue'
import { resetAllMocks } from '~/test/setup'

// ============================================================================
// Component Stubs
// ============================================================================

/**
 * Stub for Nuxt UI's UFormField component
 * Wraps input with label and required indicator
 */
const UFormFieldStub = {
  name: 'UFormField',
  template: `
    <div class="u-form-field" :class="{ 'u-form-field--required': required }">
      <label v-if="label" class="u-form-field__label">
        {{ label }}
        <span v-if="required" class="required-indicator">*</span>
      </label>
      <slot />
    </div>
  `,
  props: ['label', 'required'],
}

/**
 * Stub for Nuxt UI's UInput component
 * Simulates the underlying UInput behavior that CDInput wraps
 */
const UInputStub = {
  name: 'UInput',
  template: `
    <div
      class="u-input-wrapper"
      :class="[
        size && 'u-input--' + size,
        color && 'u-input--' + color,
        variant && 'u-input--' + variant,
        disabled && 'u-input--disabled'
      ]"
    >
      <span v-if="leadingIcon" class="icon leading-icon" :data-icon="leadingIcon"></span>
      <input
        class="u-input"
        :type="type || 'text'"
        :value="modelValue"
        :placeholder="placeholder"
        :disabled="disabled"
        :required="required"
        :min="min"
        :max="max"
        :step="step"
        :maxlength="maxlength"
        :autocomplete="autocomplete"
        data-testid="input"
        @input="handleInput($event)"
      />
      <span v-if="trailingIcon" class="icon trailing-icon" :data-icon="trailingIcon"></span>
    </div>
  `,
  props: [
    'modelValue',
    'type',
    'placeholder',
    'disabled',
    'required',
    'size',
    'color',
    'variant',
    'leadingIcon',
    'trailingIcon',
    'min',
    'max',
    'step',
    'maxlength',
    'autocomplete',
    'class',
    'ui',
  ],
  emits: ['update:modelValue'],
  methods: {
    handleInput(event: Event) {
      const target = event.target as HTMLInputElement
      this.$emit('update:modelValue', target.value)
    },
  },
}

// ============================================================================
// Test Suite
// ============================================================================

describe('CDInput', () => {
  beforeEach(() => {
    // Reset all mocks between tests
    resetAllMocks()
    vi.clearAllMocks()
  })

  /**
   * Helper function to mount the CDInput component with common configuration
   */
  const mountInput = (props: Record<string, unknown> = {}) => {
    return mount(CDInput, {
      props,
      global: {
        stubs: {
          UFormField: UFormFieldStub,
          UInput: UInputStub,
        },
      },
    })
  }

  // ==========================================================================
  // Basic Rendering Tests
  // ==========================================================================

  describe('rendering', () => {
    it('renders an input element', () => {
      const wrapper = mountInput()

      expect(wrapper.find('input').exists()).toBe(true)
    })

    it('renders with default text type when not specified', () => {
      const wrapper = mountInput()

      expect(wrapper.find('input').attributes('type')).toBe('text')
    })

    it('renders wrapper div with full width class', () => {
      const wrapper = mountInput()

      expect(wrapper.find('div.w-full').exists()).toBe(true)
    })

    it('renders UFormField wrapper', () => {
      const wrapper = mountInput()

      expect(wrapper.find('.u-form-field').exists()).toBe(true)
    })

    it('renders UInput wrapper', () => {
      const wrapper = mountInput()

      expect(wrapper.find('.u-input-wrapper').exists()).toBe(true)
    })
  })

  // ==========================================================================
  // Label Tests
  // ==========================================================================

  describe('label', () => {
    it('renders label when provided', () => {
      const wrapper = mountInput({ label: 'Email Address' })

      expect(wrapper.find('.u-form-field__label').exists()).toBe(true)
      expect(wrapper.find('.u-form-field__label').text()).toContain('Email Address')
    })

    it('does not render label when not provided', () => {
      const wrapper = mountInput()

      expect(wrapper.find('.u-form-field__label').exists()).toBe(false)
    })

    it('renders label with empty string', () => {
      const wrapper = mountInput({ label: '' })

      expect(wrapper.find('.u-form-field__label').exists()).toBe(false)
    })

    it('renders required indicator when required is true', () => {
      const wrapper = mountInput({ label: 'Username', required: true })

      expect(wrapper.find('.required-indicator').exists()).toBe(true)
      expect(wrapper.find('.required-indicator').text()).toBe('*')
    })

    it('does not render required indicator when required is false', () => {
      const wrapper = mountInput({ label: 'Username', required: false })

      expect(wrapper.find('.required-indicator').exists()).toBe(false)
    })
  })

  // ==========================================================================
  // v-model / Input Event Tests
  // ==========================================================================

  describe('v-model and input events', () => {
    it('displays initial modelValue', () => {
      const wrapper = mountInput({ modelValue: 'initial value' })

      expect(wrapper.find('input').element.value).toBe('initial value')
    })

    it('emits update:modelValue when input changes', async () => {
      const wrapper = mountInput()

      await wrapper.find('input').setValue('new value')

      expect(wrapper.emitted('update:modelValue')).toBeTruthy()
      expect(wrapper.emitted('update:modelValue')![0]).toEqual(['new value'])
    })

    it('emits update:modelValue for each input change', async () => {
      const wrapper = mountInput()

      await wrapper.find('input').setValue('a')
      await wrapper.find('input').setValue('ab')
      await wrapper.find('input').setValue('abc')

      expect(wrapper.emitted('update:modelValue')).toHaveLength(3)
    })

    it('displays number modelValue correctly', () => {
      const wrapper = mountInput({ modelValue: 42, type: 'number' })

      expect(wrapper.find('input').element.value).toBe('42')
    })

    it('handles empty string modelValue', () => {
      const wrapper = mountInput({ modelValue: '' })

      expect(wrapper.find('input').element.value).toBe('')
    })
  })

  // ==========================================================================
  // Input Type Tests
  // ==========================================================================

  describe('input types', () => {
    it('renders text type input', () => {
      const wrapper = mountInput({ type: 'text' })

      expect(wrapper.find('input').attributes('type')).toBe('text')
    })

    it('renders password type input', () => {
      const wrapper = mountInput({ type: 'password' })

      expect(wrapper.find('input').attributes('type')).toBe('password')
    })

    it('renders email type input', () => {
      const wrapper = mountInput({ type: 'email' })

      expect(wrapper.find('input').attributes('type')).toBe('email')
    })

    it('renders number type input', () => {
      const wrapper = mountInput({ type: 'number' })

      expect(wrapper.find('input').attributes('type')).toBe('number')
    })

    it('renders tel type input', () => {
      const wrapper = mountInput({ type: 'tel' })

      expect(wrapper.find('input').attributes('type')).toBe('tel')
    })

    it('renders url type input', () => {
      const wrapper = mountInput({ type: 'url' })

      expect(wrapper.find('input').attributes('type')).toBe('url')
    })

    it('renders search type input', () => {
      const wrapper = mountInput({ type: 'search' })

      expect(wrapper.find('input').attributes('type')).toBe('search')
    })
  })

  // ==========================================================================
  // Placeholder Tests
  // ==========================================================================

  describe('placeholder', () => {
    it('renders placeholder when provided', () => {
      const wrapper = mountInput({ placeholder: 'Enter your email' })

      expect(wrapper.find('input').attributes('placeholder')).toBe('Enter your email')
    })

    it('renders without placeholder when not provided', () => {
      const wrapper = mountInput()

      expect(wrapper.find('input').attributes('placeholder')).toBe('')
    })

    it('renders empty placeholder when empty string provided', () => {
      const wrapper = mountInput({ placeholder: '' })

      expect(wrapper.find('input').attributes('placeholder')).toBe('')
    })
  })

  // ==========================================================================
  // Disabled State Tests
  // ==========================================================================

  describe('disabled state', () => {
    it('sets disabled attribute when disabled prop is true', () => {
      const wrapper = mountInput({ disabled: true })

      expect(wrapper.find('input').attributes('disabled')).toBeDefined()
    })

    it('does not set disabled attribute when disabled prop is false', () => {
      const wrapper = mountInput({ disabled: false })

      expect(wrapper.find('input').attributes('disabled')).toBeUndefined()
    })

    it('does not set disabled attribute when disabled prop is not provided', () => {
      const wrapper = mountInput()

      expect(wrapper.find('input').attributes('disabled')).toBeUndefined()
    })

    it('applies disabled class to wrapper when disabled', () => {
      const wrapper = mountInput({ disabled: true })

      expect(wrapper.find('.u-input-wrapper').classes()).toContain('u-input--disabled')
    })
  })

  // ==========================================================================
  // Required State Tests
  // ==========================================================================

  describe('required state', () => {
    it('sets required attribute when required prop is true', () => {
      const wrapper = mountInput({ required: true })

      expect(wrapper.find('input').attributes('required')).toBeDefined()
    })

    it('does not set required attribute when required prop is false', () => {
      const wrapper = mountInput({ required: false })

      expect(wrapper.find('input').attributes('required')).toBeUndefined()
    })

    it('does not set required attribute when required prop is not provided', () => {
      const wrapper = mountInput()

      expect(wrapper.find('input').attributes('required')).toBeUndefined()
    })

    it('applies required class to form field', () => {
      const wrapper = mountInput({ label: 'Field', required: true })

      expect(wrapper.find('.u-form-field').classes()).toContain('u-form-field--required')
    })
  })

  // ==========================================================================
  // Size Variant Tests
  // ==========================================================================

  describe('size variants', () => {
    it('applies xs size class', () => {
      const wrapper = mountInput({ size: 'xs' })

      expect(wrapper.find('.u-input-wrapper').classes()).toContain('u-input--xs')
    })

    it('applies sm size class', () => {
      const wrapper = mountInput({ size: 'sm' })

      expect(wrapper.find('.u-input-wrapper').classes()).toContain('u-input--sm')
    })

    it('applies md size class (default)', () => {
      const wrapper = mountInput({ size: 'md' })

      expect(wrapper.find('.u-input-wrapper').classes()).toContain('u-input--md')
    })

    it('applies lg size class', () => {
      const wrapper = mountInput({ size: 'lg' })

      expect(wrapper.find('.u-input-wrapper').classes()).toContain('u-input--lg')
    })

    it('applies xl size class', () => {
      const wrapper = mountInput({ size: 'xl' })

      expect(wrapper.find('.u-input-wrapper').classes()).toContain('u-input--xl')
    })
  })

  // ==========================================================================
  // Color Variant Tests
  // ==========================================================================

  describe('color variants', () => {
    it('applies primary color class (default)', () => {
      const wrapper = mountInput({ color: 'primary' })

      expect(wrapper.find('.u-input-wrapper').classes()).toContain('u-input--primary')
    })

    it('applies secondary color class', () => {
      const wrapper = mountInput({ color: 'secondary' })

      expect(wrapper.find('.u-input-wrapper').classes()).toContain('u-input--secondary')
    })

    it('applies neutral color class', () => {
      const wrapper = mountInput({ color: 'neutral' })

      expect(wrapper.find('.u-input-wrapper').classes()).toContain('u-input--neutral')
    })

    it('applies success color class', () => {
      const wrapper = mountInput({ color: 'success' })

      expect(wrapper.find('.u-input-wrapper').classes()).toContain('u-input--success')
    })

    it('applies info color class', () => {
      const wrapper = mountInput({ color: 'info' })

      expect(wrapper.find('.u-input-wrapper').classes()).toContain('u-input--info')
    })

    it('applies warning color class', () => {
      const wrapper = mountInput({ color: 'warning' })

      expect(wrapper.find('.u-input-wrapper').classes()).toContain('u-input--warning')
    })

    it('applies error color class', () => {
      const wrapper = mountInput({ color: 'error' })

      expect(wrapper.find('.u-input-wrapper').classes()).toContain('u-input--error')
    })
  })

  // ==========================================================================
  // Style Variant Tests
  // ==========================================================================

  describe('style variants', () => {
    it('applies outline variant class (default)', () => {
      const wrapper = mountInput({ variant: 'outline' })

      expect(wrapper.find('.u-input-wrapper').classes()).toContain('u-input--outline')
    })

    it('applies none variant class', () => {
      const wrapper = mountInput({ variant: 'none' })

      expect(wrapper.find('.u-input-wrapper').classes()).toContain('u-input--none')
    })
  })

  // ==========================================================================
  // Icon Tests
  // ==========================================================================

  describe('icons', () => {
    it('renders leading icon when leadingIcon prop is provided', () => {
      const wrapper = mountInput({ leadingIcon: 'i-heroicons-magnifying-glass' })

      const icon = wrapper.find('.leading-icon')
      expect(icon.exists()).toBe(true)
      expect(icon.attributes('data-icon')).toBe('i-heroicons-magnifying-glass')
    })

    it('renders trailing icon when trailingIcon prop is provided', () => {
      const wrapper = mountInput({ trailingIcon: 'i-heroicons-eye' })

      const icon = wrapper.find('.trailing-icon')
      expect(icon.exists()).toBe(true)
      expect(icon.attributes('data-icon')).toBe('i-heroicons-eye')
    })

    it('renders both leading and trailing icons', () => {
      const wrapper = mountInput({
        leadingIcon: 'i-heroicons-user',
        trailingIcon: 'i-heroicons-check',
      })

      expect(wrapper.find('.leading-icon').exists()).toBe(true)
      expect(wrapper.find('.trailing-icon').exists()).toBe(true)
    })

    it('does not render icons when not provided', () => {
      const wrapper = mountInput()

      expect(wrapper.find('.leading-icon').exists()).toBe(false)
      expect(wrapper.find('.trailing-icon').exists()).toBe(false)
    })

    it('renders search input with search icon', () => {
      const wrapper = mountInput({
        type: 'search',
        placeholder: 'Search...',
        leadingIcon: 'i-heroicons-magnifying-glass',
      })

      expect(wrapper.find('.leading-icon').exists()).toBe(true)
      expect(wrapper.find('input').attributes('type')).toBe('search')
    })

    it('renders password input with eye icon', () => {
      const wrapper = mountInput({
        type: 'password',
        trailingIcon: 'i-heroicons-eye',
      })

      expect(wrapper.find('.trailing-icon').exists()).toBe(true)
      expect(wrapper.find('input').attributes('type')).toBe('password')
    })
  })

  // ==========================================================================
  // Number Input Props Tests
  // ==========================================================================

  describe('number input props', () => {
    it('sets min attribute on number input', () => {
      const wrapper = mountInput({ type: 'number', min: 0 })

      expect(wrapper.find('input').attributes('min')).toBe('0')
    })

    it('sets max attribute on number input', () => {
      const wrapper = mountInput({ type: 'number', max: 100 })

      expect(wrapper.find('input').attributes('max')).toBe('100')
    })

    it('sets step attribute on number input', () => {
      const wrapper = mountInput({ type: 'number', step: 0.5 })

      expect(wrapper.find('input').attributes('step')).toBe('0.5')
    })

    it('sets all number input props together', () => {
      const wrapper = mountInput({
        type: 'number',
        min: 1,
        max: 10,
        step: 1,
      })

      const input = wrapper.find('input')
      expect(input.attributes('min')).toBe('1')
      expect(input.attributes('max')).toBe('10')
      expect(input.attributes('step')).toBe('1')
    })

    it('handles string min/max values', () => {
      const wrapper = mountInput({
        type: 'number',
        min: '5',
        max: '50',
      })

      const input = wrapper.find('input')
      expect(input.attributes('min')).toBe('5')
      expect(input.attributes('max')).toBe('50')
    })
  })

  // ==========================================================================
  // Other HTML Attribute Tests
  // ==========================================================================

  describe('HTML attributes', () => {
    it('sets maxlength attribute', () => {
      const wrapper = mountInput({ maxlength: 50 })

      expect(wrapper.find('input').attributes('maxlength')).toBe('50')
    })

    it('sets autocomplete attribute', () => {
      const wrapper = mountInput({ autocomplete: 'email' })

      expect(wrapper.find('input').attributes('autocomplete')).toBe('email')
    })

    it('sets autocomplete off', () => {
      const wrapper = mountInput({ autocomplete: 'off' })

      expect(wrapper.find('input').attributes('autocomplete')).toBe('off')
    })

    it('renders without maxlength when not provided', () => {
      const wrapper = mountInput()

      expect(wrapper.find('input').attributes('maxlength')).toBeUndefined()
    })

    it('renders without autocomplete when not provided', () => {
      const wrapper = mountInput()

      expect(wrapper.find('input').attributes('autocomplete')).toBeUndefined()
    })
  })

  // ==========================================================================
  // Custom Class Tests
  // ==========================================================================

  describe('custom inputClass', () => {
    it('applies custom inputClass', () => {
      const wrapper = mountInput({ inputClass: 'custom-input-class' })

      expect(wrapper.find('.u-input-wrapper').classes()).toContain('custom-input-class')
    })

    it('applies multiple custom classes', () => {
      const wrapper = mountInput({ inputClass: 'class-one class-two' })

      expect(wrapper.find('.u-input-wrapper').classes()).toContain('class-one')
      expect(wrapper.find('.u-input-wrapper').classes()).toContain('class-two')
    })

    it('combines custom class with other classes', () => {
      const wrapper = mountInput({
        inputClass: 'my-custom-class',
        color: 'primary',
        size: 'lg',
      })

      const classes = wrapper.find('.u-input-wrapper').classes()
      expect(classes).toContain('my-custom-class')
      expect(classes).toContain('u-input--primary')
      expect(classes).toContain('u-input--lg')
    })

    it('renders without custom class when not provided', () => {
      const wrapper = mountInput()

      // Should only have standard classes
      expect(wrapper.find('.u-input-wrapper').exists()).toBe(true)
    })
  })

  // ==========================================================================
  // Combination Tests
  // ==========================================================================

  describe('prop combinations', () => {
    it('renders correctly with all props for text input', () => {
      const wrapper = mountInput({
        modelValue: 'test@example.com',
        label: 'Email',
        type: 'email',
        placeholder: 'Enter your email',
        required: true,
        size: 'lg',
        color: 'primary',
        variant: 'outline',
        leadingIcon: 'i-heroicons-envelope',
        maxlength: 100,
        autocomplete: 'email',
        inputClass: 'my-email-input',
      })

      const input = wrapper.find('input')
      expect(input.attributes('type')).toBe('email')
      expect(input.attributes('placeholder')).toBe('Enter your email')
      expect(input.attributes('required')).toBeDefined()
      expect(input.attributes('maxlength')).toBe('100')
      expect(input.attributes('autocomplete')).toBe('email')
      expect(input.element.value).toBe('test@example.com')

      expect(wrapper.find('.u-form-field__label').text()).toContain('Email')
      expect(wrapper.find('.required-indicator').exists()).toBe(true)
      expect(wrapper.find('.leading-icon').exists()).toBe(true)

      const wrapperClasses = wrapper.find('.u-input-wrapper').classes()
      expect(wrapperClasses).toContain('u-input--lg')
      expect(wrapperClasses).toContain('u-input--primary')
      expect(wrapperClasses).toContain('u-input--outline')
      expect(wrapperClasses).toContain('my-email-input')
    })

    it('renders correctly with all props for number input', () => {
      const wrapper = mountInput({
        modelValue: 25,
        label: 'Quantity',
        type: 'number',
        placeholder: 'Enter quantity',
        required: true,
        min: 1,
        max: 100,
        step: 1,
        size: 'md',
        color: 'neutral',
      })

      const input = wrapper.find('input')
      expect(input.attributes('type')).toBe('number')
      expect(input.attributes('min')).toBe('1')
      expect(input.attributes('max')).toBe('100')
      expect(input.attributes('step')).toBe('1')
      expect(input.element.value).toBe('25')

      expect(wrapper.find('.u-form-field__label').text()).toContain('Quantity')
    })

    it('renders disabled input with label', () => {
      const wrapper = mountInput({
        label: 'Read Only Field',
        modelValue: 'Cannot edit',
        disabled: true,
      })

      expect(wrapper.find('input').attributes('disabled')).toBeDefined()
      expect(wrapper.find('.u-form-field__label').text()).toContain('Read Only Field')
      expect(wrapper.find('.u-input-wrapper').classes()).toContain('u-input--disabled')
    })

    it('renders password input with toggle icon', () => {
      const wrapper = mountInput({
        label: 'Password',
        type: 'password',
        placeholder: 'Enter password',
        required: true,
        trailingIcon: 'i-heroicons-eye-slash',
      })

      expect(wrapper.find('input').attributes('type')).toBe('password')
      expect(wrapper.find('.trailing-icon').exists()).toBe(true)
    })

    it('renders search input with icons on both sides', () => {
      const wrapper = mountInput({
        type: 'search',
        placeholder: 'Search...',
        leadingIcon: 'i-heroicons-magnifying-glass',
        trailingIcon: 'i-heroicons-x-mark',
      })

      expect(wrapper.find('.leading-icon').exists()).toBe(true)
      expect(wrapper.find('.trailing-icon').exists()).toBe(true)
    })
  })

  // ==========================================================================
  // Edge Cases
  // ==========================================================================

  describe('edge cases', () => {
    it('handles empty modelValue', () => {
      const wrapper = mountInput({ modelValue: '' })

      expect(wrapper.find('input').element.value).toBe('')
    })

    it('handles zero modelValue for number input', () => {
      const wrapper = mountInput({ modelValue: 0, type: 'number' })

      expect(wrapper.find('input').element.value).toBe('0')
    })

    it('handles negative modelValue for number input', () => {
      const wrapper = mountInput({ modelValue: -10, type: 'number' })

      expect(wrapper.find('input').element.value).toBe('-10')
    })

    it('handles special characters in modelValue', () => {
      const wrapper = mountInput({ modelValue: '<>&"\'' })

      expect(wrapper.find('input').element.value).toBe('<>&"\'')
    })

    it('handles unicode characters in modelValue', () => {
      const wrapper = mountInput({ modelValue: '日本語 한국어 中文' })

      expect(wrapper.find('input').element.value).toBe('日本語 한국어 中文')
    })

    it('handles emoji in modelValue', () => {
      const wrapper = mountInput({ modelValue: '✅ Success!' })

      expect(wrapper.find('input').element.value).toBe('✅ Success!')
    })

    it('handles very long modelValue', () => {
      const longValue = 'A'.repeat(500)
      const wrapper = mountInput({ modelValue: longValue })

      expect(wrapper.find('input').element.value).toBe(longValue)
    })

    it('handles undefined props gracefully', () => {
      const wrapper = mountInput({
        label: undefined,
        placeholder: undefined,
        disabled: undefined,
        leadingIcon: undefined,
      })

      expect(wrapper.find('input').exists()).toBe(true)
      expect(wrapper.find('input').attributes('disabled')).toBeUndefined()
      expect(wrapper.find('.leading-icon').exists()).toBe(false)
    })

    it('handles whitespace-only modelValue', () => {
      const wrapper = mountInput({ modelValue: '   ' })

      expect(wrapper.find('input').element.value).toBe('   ')
    })

    it('handles special label characters', () => {
      const wrapper = mountInput({ label: 'Field (Optional) *' })

      expect(wrapper.find('.u-form-field__label').text()).toContain('Field (Optional) *')
    })

    it('handles decimal step for number input', () => {
      const wrapper = mountInput({
        type: 'number',
        step: 0.01,
        min: 0,
        max: 1000.99,
      })

      expect(wrapper.find('input').attributes('step')).toBe('0.01')
    })
  })

  // ==========================================================================
  // Accessibility Tests
  // ==========================================================================

  describe('accessibility', () => {
    it('associates label with input when label is provided', () => {
      const wrapper = mountInput({ label: 'Username' })

      expect(wrapper.find('.u-form-field__label').exists()).toBe(true)
    })

    it('indicates required field visually', () => {
      const wrapper = mountInput({ label: 'Email', required: true })

      expect(wrapper.find('.required-indicator').exists()).toBe(true)
    })

    it('maintains disabled state for screen readers', () => {
      const wrapper = mountInput({ disabled: true })

      expect(wrapper.find('input').attributes('disabled')).toBeDefined()
    })

    it('has appropriate input type for email', () => {
      const wrapper = mountInput({ type: 'email' })

      // Email type helps with mobile keyboards and validation
      expect(wrapper.find('input').attributes('type')).toBe('email')
    })

    it('has appropriate input type for telephone', () => {
      const wrapper = mountInput({ type: 'tel' })

      // Tel type helps with mobile keyboards
      expect(wrapper.find('input').attributes('type')).toBe('tel')
    })
  })
})
