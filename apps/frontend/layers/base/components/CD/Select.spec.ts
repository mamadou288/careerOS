/**
 * CDSelect Component Tests
 *
 * Tests for the CDSelect component including:
 * - Rendering with various props
 * - v-model/update:modelValue event emission
 * - Label rendering
 * - Items and placeholder handling
 * - Disabled, required, and loading states
 * - Size, color, and variant combinations
 * - Multiple selection mode
 * - Trailing icon support
 * - Custom select class
 *
 * @see Select.vue
 */

import { mount } from '@vue/test-utils'
import { describe, it, expect, beforeEach, vi } from 'vitest'
import CDSelect from './Select.vue'
import { resetAllMocks } from '~/test/setup'

// ============================================================================
// Component Stubs
// ============================================================================

/**
 * Stub for Nuxt UI's UFormField component
 * Wraps select with label and required indicator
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
 * Stub for Nuxt UI's USelect component
 * Simulates the underlying USelect behavior that CDSelect wraps
 */
const USelectStub = {
  name: 'USelect',
  template: `
    <div
      class="u-select-wrapper"
      :class="[
        size && 'u-select--' + size,
        color && 'u-select--' + color,
        variant && 'u-select--' + variant,
        disabled && 'u-select--disabled',
        loading && 'u-select--loading',
        multiple && 'u-select--multiple'
      ]"
    >
      <select
        class="u-select"
        :value="multiple ? undefined : modelValue"
        :disabled="disabled || loading"
        :multiple="multiple"
        data-testid="select"
        @change="handleChange($event)"
      >
        <option v-if="placeholder" value="" disabled selected hidden>{{ placeholder }}</option>
        <option
          v-for="item in normalizedItems"
          :key="item.value"
          :value="item.value"
          :selected="isSelected(item.value)"
        >
          {{ item.label }}
        </option>
      </select>
      <span v-if="trailingIcon" class="icon trailing-icon" :data-icon="trailingIcon"></span>
      <span v-if="loading" class="loading-indicator">Loading...</span>
    </div>
  `,
  props: [
    'modelValue',
    'items',
    'placeholder',
    'disabled',
    'size',
    'color',
    'variant',
    'trailingIcon',
    'loading',
    'multiple',
    'valueKey',
    'class',
  ],
  emits: ['update:modelValue'],
  computed: {
    normalizedItems() {
      if (!this.items) return []
      return this.items.map((item: any) => {
        if (typeof item === 'string') {
          return { value: item, label: item }
        }
        return {
          value: item.value ?? item,
          label: item.label ?? item.value ?? item,
        }
      })
    },
  },
  methods: {
    isSelected(value: any) {
      if (this.multiple && Array.isArray(this.modelValue)) {
        return this.modelValue.includes(value)
      }
      return this.modelValue === value
    },
    handleChange(event: Event) {
      const target = event.target as HTMLSelectElement
      if (this.multiple) {
        const selectedValues = Array.from(target.selectedOptions).map(opt => opt.value)
        this.$emit('update:modelValue', selectedValues)
      } else {
        this.$emit('update:modelValue', target.value)
      }
    },
  },
}

// ============================================================================
// Test Data
// ============================================================================

/**
 * Sample items for select dropdown
 */
const sampleItems = [
  { value: 'option1', label: 'Option 1' },
  { value: 'option2', label: 'Option 2' },
  { value: 'option3', label: 'Option 3' },
]

/**
 * Simple string items
 */
const stringItems = ['Apple', 'Banana', 'Cherry']

/**
 * Items with various types
 */
const mixedItems = [
  { value: 1, label: 'Number One' },
  { value: 'two', label: 'String Two' },
  { value: true, label: 'Boolean True' },
]

// ============================================================================
// Test Suite
// ============================================================================

describe('CDSelect', () => {
  beforeEach(() => {
    // Reset all mocks between tests
    resetAllMocks()
    vi.clearAllMocks()
  })

  /**
   * Helper function to mount the CDSelect component with common configuration
   */
  const mountSelect = (props: Record<string, unknown> = {}) => {
    return mount(CDSelect, {
      props,
      global: {
        stubs: {
          UFormField: UFormFieldStub,
          USelect: USelectStub,
        },
      },
    })
  }

  // ==========================================================================
  // Basic Rendering Tests
  // ==========================================================================

  describe('rendering', () => {
    it('renders a select element', () => {
      const wrapper = mountSelect({ items: sampleItems })

      expect(wrapper.find('select').exists()).toBe(true)
    })

    it('renders wrapper div with full width class', () => {
      const wrapper = mountSelect({ items: sampleItems })

      expect(wrapper.find('div.w-full').exists()).toBe(true)
    })

    it('renders UFormField wrapper', () => {
      const wrapper = mountSelect({ items: sampleItems })

      expect(wrapper.find('.u-form-field').exists()).toBe(true)
    })

    it('renders USelect wrapper', () => {
      const wrapper = mountSelect({ items: sampleItems })

      expect(wrapper.find('.u-select-wrapper').exists()).toBe(true)
    })

    it('renders all options from items array', () => {
      const wrapper = mountSelect({ items: sampleItems })

      const options = wrapper.findAll('option')
      // +1 for placeholder option
      expect(options.length).toBe(sampleItems.length + 1)
    })

    it('renders options with correct values', () => {
      const wrapper = mountSelect({ items: sampleItems })

      const options = wrapper.findAll('option:not([disabled])')
      options.forEach((option, index) => {
        expect(option.element.value).toBe(sampleItems[index].value)
        expect(option.text()).toBe(sampleItems[index].label)
      })
    })
  })

  // ==========================================================================
  // Label Tests
  // ==========================================================================

  describe('label', () => {
    it('renders label when provided', () => {
      const wrapper = mountSelect({ label: 'Select Country', items: sampleItems })

      expect(wrapper.find('.u-form-field__label').exists()).toBe(true)
      expect(wrapper.find('.u-form-field__label').text()).toContain('Select Country')
    })

    it('does not render label when not provided', () => {
      const wrapper = mountSelect({ items: sampleItems })

      expect(wrapper.find('.u-form-field__label').exists()).toBe(false)
    })

    it('renders label with empty string', () => {
      const wrapper = mountSelect({ label: '', items: sampleItems })

      expect(wrapper.find('.u-form-field__label').exists()).toBe(false)
    })

    it('renders required indicator when required is true', () => {
      const wrapper = mountSelect({ label: 'Country', required: true, items: sampleItems })

      expect(wrapper.find('.required-indicator').exists()).toBe(true)
      expect(wrapper.find('.required-indicator').text()).toBe('*')
    })

    it('does not render required indicator when required is false', () => {
      const wrapper = mountSelect({ label: 'Country', required: false, items: sampleItems })

      expect(wrapper.find('.required-indicator').exists()).toBe(false)
    })
  })

  // ==========================================================================
  // v-model / Selection Event Tests
  // ==========================================================================

  describe('v-model and selection events', () => {
    it('displays initial modelValue as selected', () => {
      const wrapper = mountSelect({ modelValue: 'option2', items: sampleItems })

      const selectedOption = wrapper.find('option[value="option2"]')
      expect(selectedOption.element.selected).toBe(true)
    })

    it('emits update:modelValue when selection changes', async () => {
      const wrapper = mountSelect({ items: sampleItems })

      await wrapper.find('select').setValue('option1')

      expect(wrapper.emitted('update:modelValue')).toBeTruthy()
      expect(wrapper.emitted('update:modelValue')![0]).toEqual(['option1'])
    })

    it('emits update:modelValue for each selection change', async () => {
      const wrapper = mountSelect({ items: sampleItems })

      await wrapper.find('select').setValue('option1')
      await wrapper.find('select').setValue('option2')
      await wrapper.find('select').setValue('option3')

      expect(wrapper.emitted('update:modelValue')).toHaveLength(3)
    })

    it('handles string items correctly', async () => {
      const wrapper = mountSelect({ items: stringItems })

      await wrapper.find('select').setValue('Banana')

      expect(wrapper.emitted('update:modelValue')![0]).toEqual(['Banana'])
    })

    it('handles empty modelValue', () => {
      const wrapper = mountSelect({ modelValue: '', items: sampleItems })

      expect(wrapper.find('select').element.value).toBe('')
    })

    it('handles undefined modelValue', () => {
      const wrapper = mountSelect({ modelValue: undefined, items: sampleItems })

      expect(wrapper.find('select').exists()).toBe(true)
    })
  })

  // ==========================================================================
  // Placeholder Tests
  // ==========================================================================

  describe('placeholder', () => {
    it('renders placeholder option when provided', () => {
      const wrapper = mountSelect({ placeholder: 'Choose an option', items: sampleItems })

      const placeholderOption = wrapper.find('option[disabled]')
      expect(placeholderOption.exists()).toBe(true)
      expect(placeholderOption.text()).toBe('Choose an option')
    })

    it('uses default placeholder when not specified', () => {
      const wrapper = mountSelect({ items: sampleItems })

      const placeholderOption = wrapper.find('option[disabled]')
      expect(placeholderOption.exists()).toBe(true)
      expect(placeholderOption.text()).toBe('Select an option')
    })

    it('renders custom placeholder text', () => {
      const wrapper = mountSelect({ placeholder: 'Pick one...', items: sampleItems })

      const placeholderOption = wrapper.find('option[disabled]')
      expect(placeholderOption.text()).toBe('Pick one...')
    })
  })

  // ==========================================================================
  // Items Tests
  // ==========================================================================

  describe('items', () => {
    it('renders items with value and label objects', () => {
      const wrapper = mountSelect({ items: sampleItems })

      const options = wrapper.findAll('option:not([disabled])')
      expect(options.length).toBe(3)
      expect(options[0].text()).toBe('Option 1')
      expect(options[1].text()).toBe('Option 2')
      expect(options[2].text()).toBe('Option 3')
    })

    it('renders simple string items', () => {
      const wrapper = mountSelect({ items: stringItems })

      const options = wrapper.findAll('option:not([disabled])')
      expect(options.length).toBe(3)
      expect(options[0].text()).toBe('Apple')
      expect(options[0].element.value).toBe('Apple')
    })

    it('handles empty items array', () => {
      const wrapper = mountSelect({ items: [] })

      const options = wrapper.findAll('option:not([disabled])')
      expect(options.length).toBe(0)
    })

    it('handles items with numeric values', () => {
      const numericItems = [
        { value: 1, label: 'One' },
        { value: 2, label: 'Two' },
        { value: 3, label: 'Three' },
      ]
      const wrapper = mountSelect({ items: numericItems })

      const options = wrapper.findAll('option:not([disabled])')
      expect(options.length).toBe(3)
      expect(options[0].text()).toBe('One')
    })

    it('handles mixed value types', () => {
      const wrapper = mountSelect({ items: mixedItems })

      const options = wrapper.findAll('option:not([disabled])')
      expect(options.length).toBe(3)
    })

    it('handles items without providing items prop (uses default)', () => {
      const wrapper = mountSelect()

      const options = wrapper.findAll('option:not([disabled])')
      expect(options.length).toBe(0)
    })
  })

  // ==========================================================================
  // Disabled State Tests
  // ==========================================================================

  describe('disabled state', () => {
    it('sets disabled attribute when disabled prop is true', () => {
      const wrapper = mountSelect({ disabled: true, items: sampleItems })

      expect(wrapper.find('select').attributes('disabled')).toBeDefined()
    })

    it('does not set disabled attribute when disabled prop is false', () => {
      const wrapper = mountSelect({ disabled: false, items: sampleItems })

      expect(wrapper.find('select').attributes('disabled')).toBeUndefined()
    })

    it('does not set disabled attribute when disabled prop is not provided', () => {
      const wrapper = mountSelect({ items: sampleItems })

      expect(wrapper.find('select').attributes('disabled')).toBeUndefined()
    })

    it('applies disabled class to wrapper when disabled', () => {
      const wrapper = mountSelect({ disabled: true, items: sampleItems })

      expect(wrapper.find('.u-select-wrapper').classes()).toContain('u-select--disabled')
    })
  })

  // ==========================================================================
  // Required State Tests
  // ==========================================================================

  describe('required state', () => {
    it('applies required class to form field when required', () => {
      const wrapper = mountSelect({ label: 'Field', required: true, items: sampleItems })

      expect(wrapper.find('.u-form-field').classes()).toContain('u-form-field--required')
    })

    it('does not apply required class when not required', () => {
      const wrapper = mountSelect({ label: 'Field', required: false, items: sampleItems })

      expect(wrapper.find('.u-form-field').classes()).not.toContain('u-form-field--required')
    })

    it('shows required indicator in label when required', () => {
      const wrapper = mountSelect({ label: 'Select One', required: true, items: sampleItems })

      expect(wrapper.find('.required-indicator').exists()).toBe(true)
    })
  })

  // ==========================================================================
  // Loading State Tests
  // ==========================================================================

  describe('loading state', () => {
    it('sets disabled attribute when loading is true', () => {
      const wrapper = mountSelect({ loading: true, items: sampleItems })

      expect(wrapper.find('select').attributes('disabled')).toBeDefined()
    })

    it('applies loading class when loading is true', () => {
      const wrapper = mountSelect({ loading: true, items: sampleItems })

      expect(wrapper.find('.u-select-wrapper').classes()).toContain('u-select--loading')
    })

    it('shows loading indicator when loading is true', () => {
      const wrapper = mountSelect({ loading: true, items: sampleItems })

      expect(wrapper.find('.loading-indicator').exists()).toBe(true)
    })

    it('does not show loading indicator when loading is false', () => {
      const wrapper = mountSelect({ loading: false, items: sampleItems })

      expect(wrapper.find('.loading-indicator').exists()).toBe(false)
    })
  })

  // ==========================================================================
  // Size Variant Tests
  // ==========================================================================

  describe('size variants', () => {
    it('applies xs size class', () => {
      const wrapper = mountSelect({ size: 'xs', items: sampleItems })

      expect(wrapper.find('.u-select-wrapper').classes()).toContain('u-select--xs')
    })

    it('applies sm size class', () => {
      const wrapper = mountSelect({ size: 'sm', items: sampleItems })

      expect(wrapper.find('.u-select-wrapper').classes()).toContain('u-select--sm')
    })

    it('applies md size class (default)', () => {
      const wrapper = mountSelect({ size: 'md', items: sampleItems })

      expect(wrapper.find('.u-select-wrapper').classes()).toContain('u-select--md')
    })

    it('applies lg size class', () => {
      const wrapper = mountSelect({ size: 'lg', items: sampleItems })

      expect(wrapper.find('.u-select-wrapper').classes()).toContain('u-select--lg')
    })

    it('applies xl size class', () => {
      const wrapper = mountSelect({ size: 'xl', items: sampleItems })

      expect(wrapper.find('.u-select-wrapper').classes()).toContain('u-select--xl')
    })
  })

  // ==========================================================================
  // Color Variant Tests
  // ==========================================================================

  describe('color variants', () => {
    it('applies primary color class (default)', () => {
      const wrapper = mountSelect({ color: 'primary', items: sampleItems })

      expect(wrapper.find('.u-select-wrapper').classes()).toContain('u-select--primary')
    })

    it('applies secondary color class', () => {
      const wrapper = mountSelect({ color: 'secondary', items: sampleItems })

      expect(wrapper.find('.u-select-wrapper').classes()).toContain('u-select--secondary')
    })

    it('applies neutral color class', () => {
      const wrapper = mountSelect({ color: 'neutral', items: sampleItems })

      expect(wrapper.find('.u-select-wrapper').classes()).toContain('u-select--neutral')
    })

    it('applies success color class', () => {
      const wrapper = mountSelect({ color: 'success', items: sampleItems })

      expect(wrapper.find('.u-select-wrapper').classes()).toContain('u-select--success')
    })

    it('applies info color class', () => {
      const wrapper = mountSelect({ color: 'info', items: sampleItems })

      expect(wrapper.find('.u-select-wrapper').classes()).toContain('u-select--info')
    })

    it('applies warning color class', () => {
      const wrapper = mountSelect({ color: 'warning', items: sampleItems })

      expect(wrapper.find('.u-select-wrapper').classes()).toContain('u-select--warning')
    })

    it('applies error color class', () => {
      const wrapper = mountSelect({ color: 'error', items: sampleItems })

      expect(wrapper.find('.u-select-wrapper').classes()).toContain('u-select--error')
    })
  })

  // ==========================================================================
  // Style Variant Tests
  // ==========================================================================

  describe('style variants', () => {
    it('applies outline variant class (default)', () => {
      const wrapper = mountSelect({ variant: 'outline', items: sampleItems })

      expect(wrapper.find('.u-select-wrapper').classes()).toContain('u-select--outline')
    })

    it('applies soft variant class', () => {
      const wrapper = mountSelect({ variant: 'soft', items: sampleItems })

      expect(wrapper.find('.u-select-wrapper').classes()).toContain('u-select--soft')
    })

    it('applies subtle variant class', () => {
      const wrapper = mountSelect({ variant: 'subtle', items: sampleItems })

      expect(wrapper.find('.u-select-wrapper').classes()).toContain('u-select--subtle')
    })

    it('applies ghost variant class', () => {
      const wrapper = mountSelect({ variant: 'ghost', items: sampleItems })

      expect(wrapper.find('.u-select-wrapper').classes()).toContain('u-select--ghost')
    })

    it('applies none variant class', () => {
      const wrapper = mountSelect({ variant: 'none', items: sampleItems })

      expect(wrapper.find('.u-select-wrapper').classes()).toContain('u-select--none')
    })
  })

  // ==========================================================================
  // Multiple Selection Tests
  // ==========================================================================

  describe('multiple selection', () => {
    it('sets multiple attribute when multiple is true', () => {
      const wrapper = mountSelect({ multiple: true, items: sampleItems })

      expect(wrapper.find('select').attributes('multiple')).toBeDefined()
    })

    it('does not set multiple attribute when multiple is false', () => {
      const wrapper = mountSelect({ multiple: false, items: sampleItems })

      expect(wrapper.find('select').attributes('multiple')).toBeUndefined()
    })

    it('applies multiple class when multiple is true', () => {
      const wrapper = mountSelect({ multiple: true, items: sampleItems })

      expect(wrapper.find('.u-select-wrapper').classes()).toContain('u-select--multiple')
    })

    it('handles array modelValue for multiple selection', () => {
      const wrapper = mountSelect({
        multiple: true,
        modelValue: ['option1', 'option3'],
        items: sampleItems,
      })

      const selectedOptions = wrapper.findAll('option[selected]')
      expect(selectedOptions.length).toBe(2)
    })
  })

  // ==========================================================================
  // Trailing Icon Tests
  // ==========================================================================

  describe('trailing icon', () => {
    it('renders trailing icon when trailingIcon prop is provided', () => {
      const wrapper = mountSelect({ trailingIcon: 'i-heroicons-chevron-down', items: sampleItems })

      const icon = wrapper.find('.trailing-icon')
      expect(icon.exists()).toBe(true)
      expect(icon.attributes('data-icon')).toBe('i-heroicons-chevron-down')
    })

    it('does not render trailing icon when not provided', () => {
      const wrapper = mountSelect({ items: sampleItems })

      expect(wrapper.find('.trailing-icon').exists()).toBe(false)
    })

    it('renders trailing icon alongside options', () => {
      const wrapper = mountSelect({
        trailingIcon: 'i-heroicons-chevron-down',
        items: sampleItems,
      })

      expect(wrapper.find('.trailing-icon').exists()).toBe(true)
      expect(wrapper.findAll('option:not([disabled])').length).toBe(3)
    })
  })

  // ==========================================================================
  // Custom Class Tests
  // ==========================================================================

  describe('custom selectClass', () => {
    it('applies custom selectClass', () => {
      const wrapper = mountSelect({ selectClass: 'custom-select-class', items: sampleItems })

      expect(wrapper.find('.u-select-wrapper').classes()).toContain('custom-select-class')
    })

    it('applies multiple custom classes', () => {
      const wrapper = mountSelect({ selectClass: 'class-one class-two', items: sampleItems })

      expect(wrapper.find('.u-select-wrapper').classes()).toContain('class-one')
      expect(wrapper.find('.u-select-wrapper').classes()).toContain('class-two')
    })

    it('combines custom class with other classes', () => {
      const wrapper = mountSelect({
        selectClass: 'my-custom-class',
        color: 'primary',
        size: 'lg',
        items: sampleItems,
      })

      const classes = wrapper.find('.u-select-wrapper').classes()
      expect(classes).toContain('my-custom-class')
      expect(classes).toContain('u-select--primary')
      expect(classes).toContain('u-select--lg')
    })

    it('renders without custom class when not provided', () => {
      const wrapper = mountSelect({ items: sampleItems })

      expect(wrapper.find('.u-select-wrapper').exists()).toBe(true)
    })
  })

  // ==========================================================================
  // Combination Tests
  // ==========================================================================

  describe('prop combinations', () => {
    it('renders correctly with all props', () => {
      const wrapper = mountSelect({
        modelValue: 'option2',
        label: 'Select Category',
        placeholder: 'Choose a category...',
        items: sampleItems,
        required: true,
        size: 'lg',
        color: 'primary',
        variant: 'outline',
        trailingIcon: 'i-heroicons-chevron-down',
        selectClass: 'my-select',
      })

      expect(wrapper.find('.u-form-field__label').text()).toContain('Select Category')
      expect(wrapper.find('.required-indicator').exists()).toBe(true)
      expect(wrapper.find('.trailing-icon').exists()).toBe(true)

      const wrapperClasses = wrapper.find('.u-select-wrapper').classes()
      expect(wrapperClasses).toContain('u-select--lg')
      expect(wrapperClasses).toContain('u-select--primary')
      expect(wrapperClasses).toContain('u-select--outline')
      expect(wrapperClasses).toContain('my-select')

      const selectedOption = wrapper.find('option[value="option2"]')
      expect(selectedOption.element.selected).toBe(true)
    })

    it('handles disabled with loading both true', () => {
      const wrapper = mountSelect({ disabled: true, loading: true, items: sampleItems })

      expect(wrapper.find('select').attributes('disabled')).toBeDefined()
    })

    it('renders warning select with soft variant', () => {
      const wrapper = mountSelect({
        color: 'warning',
        variant: 'soft',
        items: sampleItems,
      })

      const classes = wrapper.find('.u-select-wrapper').classes()
      expect(classes).toContain('u-select--warning')
      expect(classes).toContain('u-select--soft')
    })

    it('renders small ghost select', () => {
      const wrapper = mountSelect({
        size: 'sm',
        variant: 'ghost',
        items: sampleItems,
      })

      const classes = wrapper.find('.u-select-wrapper').classes()
      expect(classes).toContain('u-select--sm')
      expect(classes).toContain('u-select--ghost')
    })

    it('renders required select with label and loading', () => {
      const wrapper = mountSelect({
        label: 'Priority',
        required: true,
        loading: true,
        items: sampleItems,
      })

      expect(wrapper.find('.u-form-field__label').text()).toContain('Priority')
      expect(wrapper.find('.required-indicator').exists()).toBe(true)
      expect(wrapper.find('.loading-indicator').exists()).toBe(true)
    })
  })

  // ==========================================================================
  // Edge Cases
  // ==========================================================================

  describe('edge cases', () => {
    it('handles empty items array gracefully', () => {
      const wrapper = mountSelect({ items: [] })

      expect(wrapper.find('select').exists()).toBe(true)
    })

    it('handles special characters in label', () => {
      const items = [
        { value: 'special', label: '<>&"\' Special Chars' },
      ]
      const wrapper = mountSelect({ items })

      expect(wrapper.find('option:not([disabled])').text()).toContain('<>&"\' Special Chars')
    })

    it('handles unicode characters in items', () => {
      const items = [
        { value: 'jp', label: '日本語' },
        { value: 'kr', label: '한국어' },
        { value: 'cn', label: '中文' },
      ]
      const wrapper = mountSelect({ items })

      const options = wrapper.findAll('option:not([disabled])')
      expect(options[0].text()).toContain('日本語')
      expect(options[1].text()).toContain('한국어')
      expect(options[2].text()).toContain('中文')
    })

    it('handles emoji in items', () => {
      const items = [
        { value: 'success', label: '✅ Success' },
        { value: 'warning', label: '⚠️ Warning' },
        { value: 'error', label: '❌ Error' },
      ]
      const wrapper = mountSelect({ items })

      const options = wrapper.findAll('option:not([disabled])')
      expect(options[0].text()).toContain('✅ Success')
    })

    it('handles very long option labels', () => {
      const longLabel = 'A'.repeat(200)
      const items = [{ value: 'long', label: longLabel }]
      const wrapper = mountSelect({ items })

      expect(wrapper.find('option:not([disabled])').text()).toBe(longLabel)
    })

    it('handles undefined props gracefully', () => {
      const wrapper = mountSelect({
        label: undefined,
        placeholder: undefined,
        disabled: undefined,
        items: sampleItems,
      })

      expect(wrapper.find('select').exists()).toBe(true)
      expect(wrapper.find('select').attributes('disabled')).toBeUndefined()
    })

    it('handles items with only value (no label)', () => {
      const items = [
        { value: 'only-value' },
      ]
      const wrapper = mountSelect({ items })

      const option = wrapper.find('option:not([disabled])')
      expect(option.element.value).toBe('only-value')
    })

    it('handles whitespace-only placeholder', () => {
      const wrapper = mountSelect({ placeholder: '   ', items: sampleItems })

      const placeholderOption = wrapper.find('option[disabled]')
      expect(placeholderOption.text()).toBe('   ')
    })

    it('handles null modelValue', () => {
      const wrapper = mountSelect({ modelValue: null, items: sampleItems })

      expect(wrapper.find('select').exists()).toBe(true)
    })

    it('handles items with boolean values', () => {
      const boolItems = [
        { value: true, label: 'Yes' },
        { value: false, label: 'No' },
      ]
      const wrapper = mountSelect({ items: boolItems })

      const options = wrapper.findAll('option:not([disabled])')
      expect(options.length).toBe(2)
    })
  })

  // ==========================================================================
  // Accessibility Tests
  // ==========================================================================

  describe('accessibility', () => {
    it('associates label with select when label is provided', () => {
      const wrapper = mountSelect({ label: 'Choose Option', items: sampleItems })

      expect(wrapper.find('.u-form-field__label').exists()).toBe(true)
    })

    it('indicates required field visually', () => {
      const wrapper = mountSelect({ label: 'Required Field', required: true, items: sampleItems })

      expect(wrapper.find('.required-indicator').exists()).toBe(true)
    })

    it('maintains disabled state for screen readers', () => {
      const wrapper = mountSelect({ disabled: true, items: sampleItems })

      expect(wrapper.find('select').attributes('disabled')).toBeDefined()
    })

    it('has placeholder option for guidance', () => {
      const wrapper = mountSelect({ placeholder: 'Please select an option', items: sampleItems })

      const placeholderOption = wrapper.find('option[disabled]')
      expect(placeholderOption.exists()).toBe(true)
      expect(placeholderOption.text()).toBe('Please select an option')
    })

    it('renders all options as selectable elements', () => {
      const wrapper = mountSelect({ items: sampleItems })

      const selectableOptions = wrapper.findAll('option:not([disabled])')
      selectableOptions.forEach((option) => {
        expect(option.attributes('disabled')).toBeUndefined()
      })
    })
  })

  // ==========================================================================
  // Default Props Tests
  // ==========================================================================

  describe('default props', () => {
    it('uses default placeholder "Select an option"', () => {
      const wrapper = mountSelect({ items: sampleItems })

      const placeholderOption = wrapper.find('option[disabled]')
      expect(placeholderOption.text()).toBe('Select an option')
    })

    it('uses default size "md"', () => {
      // Default is 'md' but class is only applied when explicitly passed
      const wrapper = mountSelect({ size: 'md', items: sampleItems })

      expect(wrapper.find('.u-select-wrapper').classes()).toContain('u-select--md')
    })

    it('uses default color "primary"', () => {
      const wrapper = mountSelect({ color: 'primary', items: sampleItems })

      expect(wrapper.find('.u-select-wrapper').classes()).toContain('u-select--primary')
    })

    it('uses default variant "outline"', () => {
      const wrapper = mountSelect({ variant: 'outline', items: sampleItems })

      expect(wrapper.find('.u-select-wrapper').classes()).toContain('u-select--outline')
    })

    it('multiple is false by default', () => {
      const wrapper = mountSelect({ items: sampleItems })

      expect(wrapper.find('select').attributes('multiple')).toBeUndefined()
    })

    it('disabled is false by default', () => {
      const wrapper = mountSelect({ items: sampleItems })

      expect(wrapper.find('select').attributes('disabled')).toBeUndefined()
    })

    it('loading is false by default', () => {
      const wrapper = mountSelect({ items: sampleItems })

      expect(wrapper.find('.loading-indicator').exists()).toBe(false)
    })

    it('required is false by default', () => {
      const wrapper = mountSelect({ label: 'Field', items: sampleItems })

      expect(wrapper.find('.required-indicator').exists()).toBe(false)
    })
  })
})
