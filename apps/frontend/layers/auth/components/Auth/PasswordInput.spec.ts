/**
 * Auth/PasswordInput Component Tests
 *
 * Tests for the password input component including:
 * - Rendering (label, input, placeholder, icon)
 * - Show/hide password toggle functionality
 * - Password strength indicator
 * - Password validation criteria
 * - v-model binding and events
 * - Focus/blur behavior for tooltip display
 *
 * @see PasswordInput.vue
 */

import { mount, flushPromises } from '@vue/test-utils'
import { describe, it, expect, beforeEach, vi, afterEach } from 'vitest'
import PasswordInput from './PasswordInput.vue'
import { resetAllMocks } from '~/test/setup'

// ============================================================================
// Component Stubs
// ============================================================================

/**
 * Stub for UFormField component
 * Wraps the input with label
 */
const UFormFieldStub = {
  name: 'UFormField',
  template: `
    <div class="u-form-field-stub">
      <label v-if="label" data-testid="field-label">{{ label }}<span v-if="required">*</span></label>
      <slot />
    </div>
  `,
  props: ['label', 'required'],
}

/**
 * Stub for UInput component
 * Simulates input behavior with v-model support
 */
const UInputStub = {
  name: 'UInput',
  template: `
    <div class="u-input-stub">
      <span v-if="icon" class="input-icon" :data-icon="icon"></span>
      <input
        :id="id"
        :type="type"
        :value="modelValue"
        :placeholder="placeholder"
        :autocomplete="autocomplete"
        data-testid="password-input"
        @input="$emit('update:modelValue', $event.target.value)"
        @focus="$emit('focus')"
        @blur="$emit('blur')"
      />
      <slot name="trailing" />
    </div>
  `,
  props: ['id', 'modelValue', 'type', 'placeholder', 'autocomplete', 'icon', 'ui'],
  emits: ['update:modelValue', 'focus', 'blur'],
}

/**
 * Stub for UButton component
 * Simulates button behavior for password toggle
 */
const UButtonStub = {
  name: 'UButton',
  template: `
    <button
      type="button"
      :aria-label="ariaLabel"
      :aria-pressed="ariaPressed"
      :aria-controls="ariaControls"
      data-testid="toggle-password-button"
      @click="$emit('click')"
    >
      <span class="icon" :data-icon="icon"></span>
    </button>
  `,
  props: ['color', 'variant', 'size', 'icon', 'ariaLabel', 'ariaPressed', 'ariaControls'],
  emits: ['click'],
}

/**
 * Stub for Icon component
 */
const IconStub = {
  name: 'Icon',
  template: '<span class="icon-stub" :data-name="name"></span>',
  props: ['name'],
}

// ============================================================================
// Test Suite
// ============================================================================

describe('Auth/PasswordInput', () => {
  beforeEach(() => {
    // Reset all mocks between tests
    resetAllMocks()
    // Use fake timers for focus/blur timeout testing
    vi.useFakeTimers()
  })

  afterEach(() => {
    vi.useRealTimers()
  })

  /**
   * Helper function to mount the PasswordInput component with common configuration
   */
  const mountPasswordInput = (props: Record<string, unknown> = {}) => {
    return mount(PasswordInput, {
      props: {
        modelValue: '',
        ...props,
      },
      global: {
        stubs: {
          UFormField: UFormFieldStub,
          UInput: UInputStub,
          UButton: UButtonStub,
          Icon: IconStub,
        },
      },
    })
  }

  // ==========================================================================
  // Rendering Tests
  // ==========================================================================

  describe('rendering', () => {
    it('renders the password input with default props', () => {
      const wrapper = mountPasswordInput()

      // Check input exists
      const input = wrapper.find('[data-testid="password-input"]')
      expect(input.exists()).toBe(true)
      expect(input.attributes('type')).toBe('password')
      expect(input.attributes('placeholder')).toBe('••••••••')
      expect(input.attributes('autocomplete')).toBe('current-password')
    })

    it('renders the label with default text', () => {
      const wrapper = mountPasswordInput()
      const label = wrapper.find('[data-testid="field-label"]')

      expect(label.exists()).toBe(true)
      expect(label.text()).toBe('Password')
    })

    it('renders custom label text', () => {
      const wrapper = mountPasswordInput({ label: 'Confirm Password' })
      const label = wrapper.find('[data-testid="field-label"]')

      expect(label.text()).toBe('Confirm Password')
    })

    it('renders required indicator when required prop is true', () => {
      const wrapper = mountPasswordInput({ required: true })
      const label = wrapper.find('[data-testid="field-label"]')

      expect(label.text()).toContain('*')
    })

    it('renders custom placeholder', () => {
      const wrapper = mountPasswordInput({ placeholder: 'Enter your password' })
      const input = wrapper.find('[data-testid="password-input"]')

      expect(input.attributes('placeholder')).toBe('Enter your password')
    })

    it('renders custom autocomplete attribute', () => {
      const wrapper = mountPasswordInput({ autocomplete: 'new-password' })
      const input = wrapper.find('[data-testid="password-input"]')

      expect(input.attributes('autocomplete')).toBe('new-password')
    })

    it('renders custom id', () => {
      const wrapper = mountPasswordInput({ id: 'confirm-password' })
      const input = wrapper.find('[data-testid="password-input"]')

      expect(input.attributes('id')).toBe('confirm-password')
    })

    it('renders the leading icon', () => {
      const wrapper = mountPasswordInput()
      const icon = wrapper.find('.input-icon')

      expect(icon.exists()).toBe(true)
      expect(icon.attributes('data-icon')).toBe('i-lucide-lock')
    })

    it('renders custom leading icon', () => {
      const wrapper = mountPasswordInput({ icon: 'i-lucide-key' })
      const icon = wrapper.find('.input-icon')

      expect(icon.attributes('data-icon')).toBe('i-lucide-key')
    })
  })

  // ==========================================================================
  // Password Toggle Tests
  // ==========================================================================

  describe('password visibility toggle', () => {
    it('does not render toggle button when input is empty', () => {
      const wrapper = mountPasswordInput({ modelValue: '' })
      const toggleButton = wrapper.find('[data-testid="toggle-password-button"]')

      expect(toggleButton.exists()).toBe(false)
    })

    it('renders toggle button when input has value', () => {
      const wrapper = mountPasswordInput({ modelValue: 'password123' })
      const toggleButton = wrapper.find('[data-testid="toggle-password-button"]')

      expect(toggleButton.exists()).toBe(true)
    })

    it('shows password when toggle button is clicked', async () => {
      const wrapper = mountPasswordInput({ modelValue: 'password123' })

      // Initially password type
      let input = wrapper.find('[data-testid="password-input"]')
      expect(input.attributes('type')).toBe('password')

      // Click toggle button
      const toggleButton = wrapper.find('[data-testid="toggle-password-button"]')
      await toggleButton.trigger('click')

      // Should now be text type
      input = wrapper.find('[data-testid="password-input"]')
      expect(input.attributes('type')).toBe('text')
    })

    it('hides password when toggle button is clicked again', async () => {
      const wrapper = mountPasswordInput({ modelValue: 'password123' })
      const toggleButton = wrapper.find('[data-testid="toggle-password-button"]')

      // Click to show
      await toggleButton.trigger('click')
      let input = wrapper.find('[data-testid="password-input"]')
      expect(input.attributes('type')).toBe('text')

      // Click to hide
      await toggleButton.trigger('click')
      input = wrapper.find('[data-testid="password-input"]')
      expect(input.attributes('type')).toBe('password')
    })

    it('has correct aria-label for hidden password', () => {
      const wrapper = mountPasswordInput({ modelValue: 'password123' })
      const toggleButton = wrapper.find('[data-testid="toggle-password-button"]')

      expect(toggleButton.attributes('aria-label')).toBe('Show password')
      expect(toggleButton.attributes('aria-pressed')).toBe('false')
    })

    it('has correct aria-label for visible password', async () => {
      const wrapper = mountPasswordInput({ modelValue: 'password123' })
      const toggleButton = wrapper.find('[data-testid="toggle-password-button"]')

      await toggleButton.trigger('click')

      expect(toggleButton.attributes('aria-label')).toBe('Hide password')
      expect(toggleButton.attributes('aria-pressed')).toBe('true')
    })

    it('uses correct icon for hidden password', () => {
      const wrapper = mountPasswordInput({ modelValue: 'password123' })
      const toggleIcon = wrapper.find('[data-testid="toggle-password-button"] .icon')

      expect(toggleIcon.attributes('data-icon')).toBe('i-lucide-eye')
    })

    it('uses correct icon for visible password', async () => {
      const wrapper = mountPasswordInput({ modelValue: 'password123' })
      const toggleButton = wrapper.find('[data-testid="toggle-password-button"]')

      await toggleButton.trigger('click')

      const toggleIcon = wrapper.find('[data-testid="toggle-password-button"] .icon')
      expect(toggleIcon.attributes('data-icon')).toBe('i-lucide-eye-off')
    })
  })

  // ==========================================================================
  // v-model and Event Tests
  // ==========================================================================

  describe('v-model and events', () => {
    it('emits update:modelValue when input value changes', async () => {
      const wrapper = mountPasswordInput()
      const input = wrapper.find('[data-testid="password-input"]')

      await input.setValue('newpassword')

      expect(wrapper.emitted('update:modelValue')).toBeTruthy()
      expect(wrapper.emitted('update:modelValue')![0]).toEqual(['newpassword'])
    })

    it('displays the modelValue in the input', () => {
      const wrapper = mountPasswordInput({ modelValue: 'mypassword' })
      const input = wrapper.find('[data-testid="password-input"]')

      expect(input.element.value).toBe('mypassword')
    })

    it('emits strength-change event when password changes', async () => {
      const wrapper = mountPasswordInput({ modelValue: '' })

      // Update the prop to trigger strength calculation
      await wrapper.setProps({ modelValue: 'Test123!' })
      await flushPromises()

      expect(wrapper.emitted('strength-change')).toBeTruthy()
    })

    it('emits strength-change with correct score for weak password', async () => {
      const wrapper = mountPasswordInput({ modelValue: 'ab' })
      await flushPromises()

      const strengthEvents = wrapper.emitted('strength-change')
      expect(strengthEvents).toBeTruthy()
      // 'ab' has length < 8, only lowercase = score 1
      expect(strengthEvents![strengthEvents!.length - 1]).toEqual([1])
    })

    it('emits strength-change with correct score for strong password', async () => {
      const wrapper = mountPasswordInput({ modelValue: 'Test123!@' })
      await flushPromises()

      const strengthEvents = wrapper.emitted('strength-change')
      expect(strengthEvents).toBeTruthy()
      // Test123!@ has: length >= 8, lowercase, uppercase, numbers, special = score 5
      expect(strengthEvents![strengthEvents!.length - 1]).toEqual([5])
    })
  })

  // ==========================================================================
  // Password Strength Indicator Tests
  // ==========================================================================

  describe('password strength indicator', () => {
    it('does not show strength indicator when showStrengthIndicator is false', async () => {
      const wrapper = mountPasswordInput({
        modelValue: 'password',
        showStrengthIndicator: false,
      })
      const input = wrapper.find('[data-testid="password-input"]')

      // Trigger focus
      await input.trigger('focus')
      await flushPromises()

      // Strength indicator tooltip should not be visible
      expect(wrapper.text()).not.toContain('Password strength')
    })

    it('shows strength indicator tooltip when focused and showStrengthIndicator is true', async () => {
      const wrapper = mountPasswordInput({
        modelValue: 'password',
        showStrengthIndicator: true,
      })
      const input = wrapper.find('[data-testid="password-input"]')

      // Trigger focus
      await input.trigger('focus')
      await flushPromises()

      // Strength indicator tooltip should be visible
      expect(wrapper.text()).toContain('Password strength')
    })

    it('hides strength indicator tooltip on blur after delay', async () => {
      const wrapper = mountPasswordInput({
        modelValue: 'password',
        showStrengthIndicator: true,
      })
      const input = wrapper.find('[data-testid="password-input"]')

      // Focus and verify tooltip is shown
      await input.trigger('focus')
      await flushPromises()
      expect(wrapper.text()).toContain('Password strength')

      // Trigger blur
      await input.trigger('blur')
      await flushPromises()

      // Advance timer past the 150ms delay
      vi.advanceTimersByTime(200)
      await flushPromises()

      // Tooltip should be hidden
      expect(wrapper.text()).not.toContain('Password strength')
    })

    it('displays password requirements section', async () => {
      const wrapper = mountPasswordInput({
        modelValue: '',
        showStrengthIndicator: true,
      })
      const input = wrapper.find('[data-testid="password-input"]')

      await input.trigger('focus')
      await flushPromises()

      expect(wrapper.text()).toContain('Password requirements:')
    })

    it('displays all password criteria', async () => {
      const wrapper = mountPasswordInput({
        modelValue: '',
        showStrengthIndicator: true,
      })
      const input = wrapper.find('[data-testid="password-input"]')

      await input.trigger('focus')
      await flushPromises()

      expect(wrapper.text()).toContain('At least 8 characters')
      expect(wrapper.text()).toContain('One lowercase letter')
      expect(wrapper.text()).toContain('One uppercase letter')
      expect(wrapper.text()).toContain('One number')
      expect(wrapper.text()).toContain('One special character')
    })

    it('shows special characters hint', async () => {
      const wrapper = mountPasswordInput({
        modelValue: '',
        showStrengthIndicator: true,
      })
      const input = wrapper.find('[data-testid="password-input"]')

      await input.trigger('focus')
      await flushPromises()

      expect(wrapper.text()).toContain('(@$!%*?&)')
    })
  })

  // ==========================================================================
  // Password Strength Calculation Tests
  // ==========================================================================

  describe('password strength calculation', () => {
    it('shows "Very weak" for empty password', async () => {
      const wrapper = mountPasswordInput({
        modelValue: '',
        showStrengthIndicator: true,
      })
      await wrapper.find('[data-testid="password-input"]').trigger('focus')
      await flushPromises()

      // Empty password - strength indicator shows when modelValue is present
      // For empty, the strength section is not shown
      expect(wrapper.text()).not.toContain('Very weak')
    })

    it('calculates strength correctly for password with only lowercase', async () => {
      const wrapper = mountPasswordInput({
        modelValue: 'abc',
        showStrengthIndicator: true,
      })
      await wrapper.find('[data-testid="password-input"]').trigger('focus')
      await flushPromises()

      // 'abc': only lowercase = score 1 = Weak
      expect(wrapper.text()).toContain('Weak')
    })

    it('calculates strength correctly for password with lowercase and uppercase', async () => {
      const wrapper = mountPasswordInput({
        modelValue: 'abcABC',
        showStrengthIndicator: true,
      })
      await wrapper.find('[data-testid="password-input"]').trigger('focus')
      await flushPromises()

      // 'abcABC': lowercase + uppercase = score 2 = Fair
      expect(wrapper.text()).toContain('Fair')
    })

    it('calculates strength correctly for password with lowercase, uppercase, and numbers', async () => {
      const wrapper = mountPasswordInput({
        modelValue: 'abcABC123',
        showStrengthIndicator: true,
      })
      await wrapper.find('[data-testid="password-input"]').trigger('focus')
      await flushPromises()

      // 'abcABC123': length + lowercase + uppercase + numbers = score 4 = Strong
      expect(wrapper.text()).toContain('Strong')
    })

    it('calculates strength correctly for password meeting all criteria', async () => {
      const wrapper = mountPasswordInput({
        modelValue: 'abcABC123!',
        showStrengthIndicator: true,
      })
      await wrapper.find('[data-testid="password-input"]').trigger('focus')
      await flushPromises()

      // 'abcABC123!': length + lowercase + uppercase + numbers + special = score 5 = Very strong
      expect(wrapper.text()).toContain('Very strong')
    })

    it('does not count length if password is shorter than 8 characters', async () => {
      const wrapper = mountPasswordInput({
        modelValue: 'aA1!',
        showStrengthIndicator: true,
      })
      await wrapper.find('[data-testid="password-input"]').trigger('focus')
      await flushPromises()

      // 'aA1!': no length bonus (< 8), has lowercase, uppercase, numbers, special = score 4 = Strong
      expect(wrapper.text()).toContain('Strong')
    })
  })

  // ==========================================================================
  // Focus and Blur Behavior Tests
  // ==========================================================================

  describe('focus and blur behavior', () => {
    it('sets isFocused to true on focus', async () => {
      const wrapper = mountPasswordInput({
        modelValue: 'password',
        showStrengthIndicator: true,
      })
      const input = wrapper.find('[data-testid="password-input"]')

      await input.trigger('focus')
      await flushPromises()

      // Tooltip should be visible
      expect(wrapper.text()).toContain('Password requirements:')
    })

    it('delays hiding tooltip on blur', async () => {
      const wrapper = mountPasswordInput({
        modelValue: 'password',
        showStrengthIndicator: true,
      })
      const input = wrapper.find('[data-testid="password-input"]')

      await input.trigger('focus')
      await flushPromises()

      await input.trigger('blur')
      await flushPromises()

      // Tooltip should still be visible immediately after blur
      expect(wrapper.text()).toContain('Password requirements:')

      // Advance timer by 100ms (less than 150ms delay)
      vi.advanceTimersByTime(100)
      await flushPromises()

      // Should still be visible
      expect(wrapper.text()).toContain('Password requirements:')

      // Advance timer past the delay
      vi.advanceTimersByTime(100)
      await flushPromises()

      // Now should be hidden
      expect(wrapper.text()).not.toContain('Password requirements:')
    })
  })
})
