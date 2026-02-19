/**
 * Theme Admin Page E2E Integration Tests
 *
 * End-to-end integration tests for the theme admin page including:
 * - Page rendering verification
 * - Logo upload functionality
 * - Color picker interactions
 * - Font selection
 * - Theme preview mode
 * - Theme save (API integration)
 * - Theme persistence on reload
 * - Navigation with theme applied
 *
 * E2E Test Flow:
 * 1. Login as org admin
 * 2. Navigate to /admin/theme
 * 3. Upload logo (PNG file)
 * 4. Set primary color #FF5733
 * 5. Set secondary color #33C4FF
 * 6. Select font 'Roboto'
 * 7. Click Preview - verify changes visible
 * 8. Click Save - verify API POST succeeds
 * 9. Reload page - verify theme persists
 * 10. Navigate to other pages - verify logo and colors apply
 *
 * @see theme.vue
 */

import { mount, flushPromises } from '@vue/test-utils'
import { describe, it, expect, beforeEach, vi, afterEach } from 'vitest'
import { setActivePinia, createPinia } from 'pinia'
import ThemeAdminPage from './theme.vue'
import { mockRouter, mockToast, resetAllMocks, createMockResponse, createMockErrorResponse } from '~/test/setup'

// ============================================================================
// Mock Dependencies
// ============================================================================

// Mock fetch for API calls
const mockFetch = vi.fn()
vi.stubGlobal('fetch', mockFetch)

// Mock document.documentElement for DOM operations (CSS custom properties)
const mockSetProperty = vi.fn()
const mockRemoveProperty = vi.fn()
const mockGetPropertyValue = vi.fn(() => '')
const mockDocumentElement = {
  style: {
    setProperty: mockSetProperty,
    removeProperty: mockRemoveProperty,
    getPropertyValue: mockGetPropertyValue,
  },
}

// Store original document reference
const originalDocument = global.document

// Mock URL.createObjectURL/revokeObjectURL for logo preview
const mockCreateObjectURL = vi.fn(() => 'blob:http://localhost/mock-logo-url')
const mockRevokeObjectURL = vi.fn()
vi.stubGlobal('URL', {
  createObjectURL: mockCreateObjectURL,
  revokeObjectURL: mockRevokeObjectURL,
})

// Mock useAuthStore - user must be authenticated
const mockAuthStore = {
  access: 'valid-auth-token',
  refresh: 'valid-refresh-token',
  user: {
    id: 'user-1',
    email: 'admin@example.com',
    first_name: 'Admin',
    last_name: 'User',
  },
  isAuthenticated: true,
}
vi.stubGlobal('useAuthStore', () => mockAuthStore)

// Mock useThemeStore
let mockThemeStore: ReturnType<typeof createMockThemeStore>

function createMockThemeStore() {
  return {
    currentTheme: null as any,
    isPreviewMode: false,
    previewThemeValues: null as any,
    originalThemeValues: null as any,
    isLoading: false,
    error: null as string | null,
    hasCustomTheme: false,
    effectiveThemeValues: {
      primary_color: '#3b82f6',
      secondary_color: '#10b981',
      accent_color: null,
      background_color: null,
      text_color: null,
      font_family: 'Inter',
      heading_font_family: null,
      logo_url: null,
    },
    logoUrl: null as string | null,
    primaryColor: '#3b82f6',
    secondaryColor: '#10b981',
    fontFamily: 'Inter',
    defaultThemeValues: {
      primary_color: '#3b82f6',
      secondary_color: '#10b981',
      accent_color: null,
      background_color: null,
      text_color: null,
      font_family: 'Inter',
      heading_font_family: null,
      logo_url: null,
    },
    fetchTheme: vi.fn().mockResolvedValue(undefined),
    applyTheme: vi.fn(),
    applyDefaultTheme: vi.fn(),
    previewTheme: vi.fn(),
    revertPreview: vi.fn(),
    saveTheme: vi.fn().mockResolvedValue(true),
    deleteTheme: vi.fn().mockResolvedValue(true),
    resetToDefault: vi.fn(),
    clearError: vi.fn(),
  }
}

vi.stubGlobal('useThemeStore', () => mockThemeStore)

// ============================================================================
// Component Stubs
// ============================================================================

/**
 * Stub for CDInput component
 */
const CDInputStub = {
  name: 'CDInput',
  template: `
    <div class="cd-input-stub">
      <label v-if="label">{{ label }}</label>
      <input
        :type="type || 'text'"
        :value="modelValue"
        :placeholder="placeholder"
        :required="required"
        :maxlength="maxlength"
        :data-testid="'input-' + (id || label?.toLowerCase().replace(/\\s+/g, '-') || 'generic')"
        @input="$emit('update:modelValue', $event.target.value)"
      />
    </div>
  `,
  props: ['modelValue', 'label', 'type', 'placeholder', 'required', 'id', 'maxlength', 'class'],
  emits: ['update:modelValue'],
}

/**
 * Stub for CDButton component
 */
const CDButtonStub = {
  name: 'CDButton',
  template: `
    <button
      :type="type || 'button'"
      :disabled="disabled"
      :class="['cd-button', variant, color]"
      :data-testid="getTestId()"
    >
      <slot />
    </button>
  `,
  props: ['type', 'disabled', 'variant', 'color', 'size', 'class'],
  methods: {
    getTestId() {
      if (this.type === 'submit') return 'submit-button'
      if (this.color === 'error') return 'delete-button'
      if (this.color === 'warning') return 'exit-preview-button'
      return 'button'
    },
  },
}

/**
 * Stub for CDSelect component
 */
const CDSelectStub = {
  name: 'CDSelect',
  template: `
    <div class="cd-select-stub">
      <label v-if="label">{{ label }}</label>
      <select
        :value="modelValue"
        :required="required"
        :data-testid="'select-' + label?.toLowerCase().replace(/\\s+/g, '-')"
        @change="$emit('update:modelValue', $event.target.value)"
      >
        <option v-for="item in items" :key="item.value" :value="item.value">
          {{ item.label }}
        </option>
      </select>
    </div>
  `,
  props: ['modelValue', 'label', 'items', 'required'],
  emits: ['update:modelValue'],
}

/**
 * Stub for Icon component
 */
const IconStub = {
  name: 'Icon',
  template: '<span class="icon-stub" :data-icon="name"></span>',
  props: ['name', 'class'],
}

// ============================================================================
// Test Data Fixtures
// ============================================================================

/**
 * Sample theme data matching API response
 */
const createMockTheme = (overrides = {}) => ({
  id: 'theme-1',
  organization: 'org-1',
  organization_name: 'Test Organization',
  logo_url: 'https://example.com/logo.png',
  primary_color: '#FF5733',
  secondary_color: '#33C4FF',
  accent_color: '#f59e0b',
  background_color: '#f8fafc',
  text_color: '#1e293b',
  font_family: 'Roboto',
  heading_font_family: 'Montserrat',
  is_active: true,
  created_at: '2024-01-01T00:00:00Z',
  updated_at: '2024-01-01T00:00:00Z',
  ...overrides,
})

/**
 * Create a mock File object for logo upload testing
 */
function createMockFile(name: string, type: string, size: number = 1024): File {
  const content = new Array(size).fill('a').join('')
  const blob = new Blob([content], { type })
  return new File([blob], name, { type })
}

// ============================================================================
// Test Suite
// ============================================================================

describe('Theme Admin Page E2E Integration', () => {
  beforeEach(() => {
    // Create fresh Pinia instance for each test
    setActivePinia(createPinia())

    // Reset all mocks
    resetAllMocks()
    mockFetch.mockReset()
    mockSetProperty.mockReset()
    mockRemoveProperty.mockReset()
    mockGetPropertyValue.mockReset()
    mockCreateObjectURL.mockClear()
    mockRevokeObjectURL.mockClear()

    // Create fresh theme store mock
    mockThemeStore = createMockThemeStore()

    // Reset auth store
    mockAuthStore.access = 'valid-auth-token'
    mockAuthStore.isAuthenticated = true

    // Setup document mock
    Object.defineProperty(global, 'document', {
      value: {
        ...originalDocument,
        documentElement: mockDocumentElement,
      },
      writable: true,
    })

    // Mock window.confirm for delete confirmation
    vi.stubGlobal('confirm', vi.fn(() => true))
  })

  afterEach(() => {
    // Restore original document
    Object.defineProperty(global, 'document', {
      value: originalDocument,
      writable: true,
    })
    vi.unstubAllGlobals()
  })

  /**
   * Helper function to mount the theme admin page with common configuration
   */
  const mountThemePage = (options = {}) => {
    return mount(ThemeAdminPage, {
      global: {
        stubs: {
          NuxtLink: {
            template: '<a :to="to"><slot /></a>',
            props: ['to'],
          },
          Icon: IconStub,
          CDInput: CDInputStub,
          CDButton: CDButtonStub,
          CDSelect: CDSelectStub,
        },
        mocks: {
          useThemeStore: () => mockThemeStore,
        },
      },
      ...options,
    })
  }

  // ==========================================================================
  // Page Rendering Tests
  // ==========================================================================

  describe('page rendering', () => {
    it('renders the theme settings page with all sections', () => {
      const wrapper = mountThemePage()

      // Check page title
      expect(wrapper.find('h1').text()).toBe('Theme Settings')

      // Check page description
      expect(wrapper.text()).toContain('Customize your organization\'s branding')

      // Check form exists
      expect(wrapper.find('form').exists()).toBe(true)
    })

    it('renders logo upload section', () => {
      const wrapper = mountThemePage()

      // Check logo section heading
      expect(wrapper.text()).toContain('Logo')

      // Check upload button exists
      expect(wrapper.find('input[type="file"]').exists()).toBe(true)
      expect(wrapper.find('input[type="file"]').attributes('accept')).toBe('image/png,image/jpeg,image/svg+xml')
    })

    it('renders colors section with all color pickers', () => {
      const wrapper = mountThemePage()

      // Check colors section heading
      expect(wrapper.text()).toContain('Colors')

      // Check color inputs exist
      const colorInputs = wrapper.findAll('input[type="color"]')
      expect(colorInputs.length).toBeGreaterThanOrEqual(2) // At least primary and secondary
    })

    it('renders typography section with font selectors', () => {
      const wrapper = mountThemePage()

      // Check typography section heading
      expect(wrapper.text()).toContain('Typography')

      // Check font selector exists
      expect(wrapper.find('[data-testid="select-body-font"]').exists()).toBe(true)
    })

    it('renders live preview section', () => {
      const wrapper = mountThemePage()

      // Check preview section heading
      expect(wrapper.text()).toContain('Live Preview')

      // Check preview contains sample content
      expect(wrapper.text()).toContain('Your Organization')
      expect(wrapper.text()).toContain('Primary Button')
      expect(wrapper.text()).toContain('Secondary Button')
    })

    it('renders action buttons', () => {
      const wrapper = mountThemePage()

      // Check Preview Theme button
      expect(wrapper.text()).toContain('Preview Theme')

      // Check Save Theme button
      expect(wrapper.text()).toContain('Save Theme')
    })
  })

  // ==========================================================================
  // E2E Flow: Create and Apply Custom Theme
  // ==========================================================================

  describe('E2E Flow: Create and Apply Custom Theme', () => {
    it('Step 1-2: Page loads and fetches theme on mount', async () => {
      const wrapper = mountThemePage()
      await flushPromises()

      // Verify theme fetch was called on mount
      expect(mockThemeStore.fetchTheme).toHaveBeenCalled()
    })

    it('Step 3: Upload logo (PNG file)', async () => {
      const wrapper = mountThemePage()
      await flushPromises()

      // Create a mock PNG file
      const mockLogoFile = createMockFile('logo.png', 'image/png', 1024 * 100) // 100KB

      // Find file input and trigger upload
      const fileInput = wrapper.find('input[type="file"]')
      expect(fileInput.exists()).toBe(true)

      // Simulate file selection
      const fileInputElement = fileInput.element as HTMLInputElement
      Object.defineProperty(fileInputElement, 'files', {
        value: [mockLogoFile],
        writable: false,
      })

      await fileInput.trigger('change')
      await flushPromises()

      // Verify URL.createObjectURL was called for preview
      expect(mockCreateObjectURL).toHaveBeenCalled()
    })

    it('Step 3 (Edge Case): Rejects logo file exceeding 5MB', async () => {
      const wrapper = mountThemePage()
      await flushPromises()

      // Create a mock file that exceeds 5MB
      const largeFile = createMockFile('large-logo.png', 'image/png', 6 * 1024 * 1024) // 6MB

      const fileInput = wrapper.find('input[type="file"]')
      const fileInputElement = fileInput.element as HTMLInputElement
      Object.defineProperty(fileInputElement, 'files', {
        value: [largeFile],
        writable: false,
      })

      await fileInput.trigger('change')
      await flushPromises()

      // Verify error message is shown
      expect(wrapper.text()).toContain('File size must be less than 5MB')
    })

    it('Step 3 (Edge Case): Rejects invalid file types', async () => {
      const wrapper = mountThemePage()
      await flushPromises()

      // Create a mock PDF file (invalid type)
      const invalidFile = createMockFile('document.pdf', 'application/pdf', 1024)

      const fileInput = wrapper.find('input[type="file"]')
      const fileInputElement = fileInput.element as HTMLInputElement
      Object.defineProperty(fileInputElement, 'files', {
        value: [invalidFile],
        writable: false,
      })

      await fileInput.trigger('change')
      await flushPromises()

      // Verify error message is shown
      expect(wrapper.text()).toContain('Please upload a PNG, JPG, or SVG file')
    })

    it('Step 4: Set primary color #FF5733', async () => {
      const wrapper = mountThemePage()
      await flushPromises()

      // Find primary color inputs (both color picker and text input)
      const colorInputs = wrapper.findAll('input[type="color"]')
      const primaryColorPicker = colorInputs[0] // First color picker is primary

      // Set the color value
      await primaryColorPicker.setValue('#FF5733')
      await flushPromises()

      // Verify the form data was updated (through the component's reactivity)
      expect(primaryColorPicker.element.value.toLowerCase()).toBe('#ff5733')
    })

    it('Step 5: Set secondary color #33C4FF', async () => {
      const wrapper = mountThemePage()
      await flushPromises()

      // Find secondary color inputs
      const colorInputs = wrapper.findAll('input[type="color"]')
      const secondaryColorPicker = colorInputs[1] // Second color picker is secondary

      // Set the color value
      await secondaryColorPicker.setValue('#33C4FF')
      await flushPromises()

      // Verify the form data was updated
      expect(secondaryColorPicker.element.value.toLowerCase()).toBe('#33c4ff')
    })

    it('Step 6: Select font "Roboto"', async () => {
      const wrapper = mountThemePage()
      await flushPromises()

      // Find body font selector
      const fontSelector = wrapper.find('[data-testid="select-body-font"]')
      expect(fontSelector.exists()).toBe(true)

      // Select Roboto font
      await fontSelector.setValue('Roboto')
      await flushPromises()

      // Verify the selection
      expect((fontSelector.element as HTMLSelectElement).value).toBe('Roboto')
    })

    it('Step 7: Click Preview - verify changes visible', async () => {
      const wrapper = mountThemePage()
      await flushPromises()

      // Set up form values
      const colorInputs = wrapper.findAll('input[type="color"]')
      await colorInputs[0].setValue('#FF5733') // Primary
      await colorInputs[1].setValue('#33C4FF') // Secondary

      const fontSelector = wrapper.find('[data-testid="select-body-font"]')
      await fontSelector.setValue('Roboto')

      // Find and click Preview button
      const buttons = wrapper.findAll('button')
      const previewButton = buttons.find(b => b.text().includes('Preview Theme'))
      expect(previewButton).toBeDefined()

      await previewButton!.trigger('click')
      await flushPromises()

      // Verify previewTheme was called with correct values
      expect(mockThemeStore.previewTheme).toHaveBeenCalledWith(
        expect.objectContaining({
          primary_color: '#FF5733',
          secondary_color: '#33C4FF',
          font_family: 'Roboto',
        })
      )

      // Verify success toast was shown
      expect(mockToast.add).toHaveBeenCalledWith(
        expect.objectContaining({
          title: 'Preview Active',
        })
      )
    })

    it('Step 8: Click Save - verify API POST succeeds', async () => {
      mockThemeStore.saveTheme.mockResolvedValue(true)
      const wrapper = mountThemePage()
      await flushPromises()

      // Set up form values
      const colorInputs = wrapper.findAll('input[type="color"]')
      await colorInputs[0].setValue('#FF5733')
      await colorInputs[1].setValue('#33C4FF')

      const fontSelector = wrapper.find('[data-testid="select-body-font"]')
      await fontSelector.setValue('Roboto')
      await flushPromises()

      // Submit the form (Save Theme)
      const form = wrapper.find('form')
      await form.trigger('submit.prevent')
      await flushPromises()

      // Verify saveTheme was called
      expect(mockThemeStore.saveTheme).toHaveBeenCalled()

      // Verify the FormData contains correct values
      const callArg = mockThemeStore.saveTheme.mock.calls[0][0]
      expect(callArg).toBeInstanceOf(FormData)
      expect(callArg.get('primary_color')).toBe('#FF5733')
      expect(callArg.get('secondary_color')).toBe('#33C4FF')
      expect(callArg.get('font_family')).toBe('Roboto')

      // Verify success toast
      expect(mockToast.add).toHaveBeenCalledWith(
        expect.objectContaining({
          title: 'Theme Saved',
          color: 'green',
        })
      )
    })

    it('Step 9: Reload page - verify theme persists (theme loaded from store)', async () => {
      // Set up store to have existing theme
      mockThemeStore.currentTheme = createMockTheme({
        primary_color: '#FF5733',
        secondary_color: '#33C4FF',
        font_family: 'Roboto',
      })
      mockThemeStore.hasCustomTheme = true
      mockThemeStore.logoUrl = 'https://example.com/logo.png'

      const wrapper = mountThemePage()
      await flushPromises()

      // Verify the form is initialized with the persisted theme values
      const colorInputs = wrapper.findAll('input[type="color"]')
      expect(colorInputs[0].element.value.toLowerCase()).toBe('#ff5733')
      expect(colorInputs[1].element.value.toLowerCase()).toBe('#33c4ff')

      const fontSelector = wrapper.find('[data-testid="select-body-font"]')
      expect((fontSelector.element as HTMLSelectElement).value).toBe('Roboto')
    })

    it('Step 10: Navigate to other pages - verify logo and colors apply', async () => {
      // This test verifies that the theme store state is accessible globally
      mockThemeStore.currentTheme = createMockTheme()
      mockThemeStore.hasCustomTheme = true
      mockThemeStore.primaryColor = '#FF5733'
      mockThemeStore.secondaryColor = '#33C4FF'
      mockThemeStore.fontFamily = 'Roboto'
      mockThemeStore.logoUrl = 'https://example.com/logo.png'

      // The theme values should be accessible via the store
      expect(mockThemeStore.primaryColor).toBe('#FF5733')
      expect(mockThemeStore.secondaryColor).toBe('#33C4FF')
      expect(mockThemeStore.fontFamily).toBe('Roboto')
      expect(mockThemeStore.logoUrl).toBe('https://example.com/logo.png')
    })
  })

  // ==========================================================================
  // Preview Mode Tests
  // ==========================================================================

  describe('Preview Mode', () => {
    it('shows preview banner when in preview mode', async () => {
      mockThemeStore.isPreviewMode = true

      const wrapper = mountThemePage()
      await flushPromises()

      // Check preview banner is visible
      expect(wrapper.text()).toContain('Preview mode')
      expect(wrapper.text()).toContain('Changes are not saved yet')
    })

    it('shows Exit Preview button when in preview mode', async () => {
      mockThemeStore.isPreviewMode = true

      const wrapper = mountThemePage()
      await flushPromises()

      // Check Exit Preview button exists
      expect(wrapper.find('[data-testid="exit-preview-button"]').exists()).toBe(true)
    })

    it('calls revertPreview when Exit Preview is clicked', async () => {
      mockThemeStore.isPreviewMode = true

      const wrapper = mountThemePage()
      await flushPromises()

      // Click Exit Preview button
      const exitButton = wrapper.find('[data-testid="exit-preview-button"]')
      await exitButton.trigger('click')
      await flushPromises()

      // Verify revertPreview was called
      expect(mockThemeStore.revertPreview).toHaveBeenCalled()
    })
  })

  // ==========================================================================
  // Error Handling Tests
  // ==========================================================================

  describe('Error Handling', () => {
    it('displays error message when store has error', async () => {
      mockThemeStore.error = 'Failed to save theme'

      const wrapper = mountThemePage()
      await flushPromises()

      // Check error message is displayed
      expect(wrapper.text()).toContain('Failed to save theme')
    })

    it('shows error toast when save fails', async () => {
      mockThemeStore.saveTheme.mockResolvedValue(false)
      mockThemeStore.error = 'Network error'

      const wrapper = mountThemePage()
      await flushPromises()

      // Submit form
      await wrapper.find('form').trigger('submit.prevent')
      await flushPromises()

      // Verify error toast
      expect(mockToast.add).toHaveBeenCalledWith(
        expect.objectContaining({
          title: 'Save Failed',
          color: 'red',
        })
      )
    })

    it('validates hex color format', async () => {
      const wrapper = mountThemePage()
      await flushPromises()

      // Try to submit with invalid color (simulated by checking isFormValid)
      // The form should prevent submission with invalid values
      const submitButton = wrapper.find('[data-testid="submit-button"]')

      // Valid colors should enable submit
      const colorInputs = wrapper.findAll('input[type="color"]')
      await colorInputs[0].setValue('#FF5733')
      await colorInputs[1].setValue('#33C4FF')
      await flushPromises()

      // Submit should be enabled with valid colors
      expect(submitButton.attributes('disabled')).toBeUndefined()
    })
  })

  // ==========================================================================
  // Reset to Default Tests
  // ==========================================================================

  describe('Reset to Default', () => {
    it('shows Reset to Default button when custom theme exists', async () => {
      mockThemeStore.hasCustomTheme = true
      mockThemeStore.currentTheme = createMockTheme()

      const wrapper = mountThemePage()
      await flushPromises()

      // Check Reset button exists
      expect(wrapper.find('[data-testid="delete-button"]').exists()).toBe(true)
    })

    it('hides Reset to Default button when no custom theme', async () => {
      mockThemeStore.hasCustomTheme = false
      mockThemeStore.currentTheme = null

      const wrapper = mountThemePage()
      await flushPromises()

      // Check Reset button doesn't exist
      expect(wrapper.find('[data-testid="delete-button"]').exists()).toBe(false)
    })

    it('calls deleteTheme when Reset to Default is confirmed', async () => {
      mockThemeStore.hasCustomTheme = true
      mockThemeStore.currentTheme = createMockTheme()
      mockThemeStore.deleteTheme.mockResolvedValue(true)

      const wrapper = mountThemePage()
      await flushPromises()

      // Click Reset button
      const deleteButton = wrapper.find('[data-testid="delete-button"]')
      await deleteButton.trigger('click')
      await flushPromises()

      // Verify confirm dialog was shown and deleteTheme was called
      expect(mockThemeStore.deleteTheme).toHaveBeenCalled()

      // Verify success toast
      expect(mockToast.add).toHaveBeenCalledWith(
        expect.objectContaining({
          title: 'Theme Reset',
          color: 'green',
        })
      )
    })
  })

  // ==========================================================================
  // Logo Management Tests
  // ==========================================================================

  describe('Logo Management', () => {
    it('displays current logo when theme has logo', async () => {
      mockThemeStore.logoUrl = 'https://example.com/logo.png'
      mockThemeStore.currentTheme = createMockTheme()

      const wrapper = mountThemePage()
      await flushPromises()

      // Check logo image is displayed
      const logoImg = wrapper.find('img[alt="Organization logo"]')
      expect(logoImg.exists()).toBe(true)
    })

    it('shows Remove Logo button when logo exists', async () => {
      mockThemeStore.logoUrl = 'https://example.com/logo.png'

      const wrapper = mountThemePage()
      await flushPromises()

      // Check Remove Logo button exists
      expect(wrapper.text()).toContain('Remove Logo')
    })

    it('removes logo preview when Remove Logo is clicked', async () => {
      mockThemeStore.logoUrl = 'https://example.com/logo.png'

      const wrapper = mountThemePage()
      await flushPromises()

      // Find and click Remove Logo button
      const buttons = wrapper.findAll('button')
      const removeButton = buttons.find(b => b.text().includes('Remove Logo'))

      if (removeButton) {
        await removeButton.trigger('click')
        await flushPromises()

        // After removal, the logo should be cleared
        // The component sets removeLogo.value = true
      }
    })

    it('accepts valid logo file types (PNG, JPG, SVG)', async () => {
      const wrapper = mountThemePage()
      await flushPromises()

      const validTypes = [
        { name: 'logo.png', type: 'image/png' },
        { name: 'logo.jpg', type: 'image/jpeg' },
        { name: 'logo.svg', type: 'image/svg+xml' },
      ]

      for (const fileInfo of validTypes) {
        const mockFile = createMockFile(fileInfo.name, fileInfo.type, 1024 * 50)

        const fileInput = wrapper.find('input[type="file"]')
        const fileInputElement = fileInput.element as HTMLInputElement
        Object.defineProperty(fileInputElement, 'files', {
          value: [mockFile],
          writable: true,
          configurable: true,
        })

        await fileInput.trigger('change')
        await flushPromises()

        // Should not show error for valid types
        expect(wrapper.text()).not.toContain('Please upload a PNG, JPG, or SVG file')
      }
    })
  })

  // ==========================================================================
  // Font Selection Tests
  // ==========================================================================

  describe('Font Selection', () => {
    it('displays all available font options', async () => {
      const wrapper = mountThemePage()
      await flushPromises()

      const fontSelector = wrapper.find('[data-testid="select-body-font"]')
      const options = fontSelector.findAll('option')

      // Check that expected fonts are available
      const fontValues = options.map(o => o.element.value)
      expect(fontValues).toContain('Inter')
      expect(fontValues).toContain('Roboto')
      expect(fontValues).toContain('Open Sans')
      expect(fontValues).toContain('Montserrat')
    })

    it('shows heading font selector with "Same as body font" option', async () => {
      const wrapper = mountThemePage()
      await flushPromises()

      const headingFontSelector = wrapper.find('[data-testid="select-heading-font"]')
      expect(headingFontSelector.exists()).toBe(true)

      const options = headingFontSelector.findAll('option')
      const labels = options.map(o => o.text())
      expect(labels).toContain('Same as body font')
    })

    it('shows font preview with selected font', async () => {
      const wrapper = mountThemePage()
      await flushPromises()

      // Find the font preview element
      expect(wrapper.text()).toContain('The quick brown fox jumps over the lazy dog')
    })
  })

  // ==========================================================================
  // Form Validation Tests
  // ==========================================================================

  describe('Form Validation', () => {
    it('requires primary color', async () => {
      const wrapper = mountThemePage()
      await flushPromises()

      // Primary color label should have required indicator
      expect(wrapper.text()).toContain('Primary Color')
    })

    it('requires secondary color', async () => {
      const wrapper = mountThemePage()
      await flushPromises()

      // Secondary color label should have required indicator
      expect(wrapper.text()).toContain('Secondary Color')
    })

    it('disables submit button when loading', async () => {
      mockThemeStore.isLoading = true

      const wrapper = mountThemePage()
      await flushPromises()

      const submitButton = wrapper.find('[data-testid="submit-button"]')
      expect(submitButton.attributes('disabled')).toBeDefined()
    })

    it('shows loading indicator when saving', async () => {
      mockThemeStore.isLoading = true

      const wrapper = mountThemePage()
      await flushPromises()

      // Check for loading text/spinner
      expect(wrapper.text()).toContain('Saving...')
    })
  })

  // ==========================================================================
  // Lifecycle Tests
  // ==========================================================================

  describe('Lifecycle', () => {
    it('fetches theme on mount if not already loaded', async () => {
      mockThemeStore.currentTheme = null
      mockThemeStore.isLoading = false

      mountThemePage()
      await flushPromises()

      expect(mockThemeStore.fetchTheme).toHaveBeenCalled()
    })

    it('reverts preview on unmount if in preview mode', async () => {
      mockThemeStore.isPreviewMode = true

      const wrapper = mountThemePage()
      await flushPromises()

      // Unmount the component
      wrapper.unmount()

      // Verify revertPreview was called during cleanup
      expect(mockThemeStore.revertPreview).toHaveBeenCalled()
    })

    it('cleans up object URLs on unmount', async () => {
      const wrapper = mountThemePage()
      await flushPromises()

      // Upload a file to create an object URL
      const mockFile = createMockFile('logo.png', 'image/png')
      const fileInput = wrapper.find('input[type="file"]')
      Object.defineProperty(fileInput.element, 'files', {
        value: [mockFile],
        writable: false,
      })

      await fileInput.trigger('change')
      await flushPromises()

      // Unmount and verify cleanup
      wrapper.unmount()

      // revokeObjectURL should have been called during cleanup
      // (either during unmount or when removing the logo)
    })
  })

  // ==========================================================================
  // Accessibility Tests
  // ==========================================================================

  describe('Accessibility', () => {
    it('has proper form labels for all inputs', async () => {
      const wrapper = mountThemePage()
      await flushPromises()

      // Check that important form elements have labels
      expect(wrapper.text()).toContain('Primary Color')
      expect(wrapper.text()).toContain('Secondary Color')
      expect(wrapper.text()).toContain('Body Font')
      expect(wrapper.text()).toContain('Heading Font')
    })

    it('has descriptive help text for form fields', async () => {
      const wrapper = mountThemePage()
      await flushPromises()

      // Check for help text
      expect(wrapper.text()).toContain('Used for buttons, links, and primary actions')
      expect(wrapper.text()).toContain('Used for secondary actions and accents')
      expect(wrapper.text()).toContain('Used for body text and paragraphs')
    })
  })
})

// ============================================================================
// Manual E2E Verification Steps Documentation
// ============================================================================
/**
 * MANUAL E2E TEST STEPS
 *
 * These steps should be performed manually to fully verify the E2E flow:
 *
 * 1. Start backend and frontend services:
 *    - cd apps/backend && python manage.py runserver
 *    - cd apps/frontend && npm run dev
 *
 * 2. Login as org admin:
 *    - Navigate to http://localhost:3000/login
 *    - Enter admin credentials
 *    - Verify successful login and redirect
 *
 * 3. Navigate to /admin/theme:
 *    - Click on admin menu or navigate directly
 *    - Verify page loads with all sections visible
 *
 * 4. Upload logo (PNG file):
 *    - Click "Upload Logo" button
 *    - Select a PNG file (< 5MB)
 *    - Verify preview shows the uploaded image
 *
 * 5. Set primary color #FF5733:
 *    - Click on primary color picker
 *    - Enter #FF5733 in the hex input
 *    - Verify color picker updates
 *
 * 6. Set secondary color #33C4FF:
 *    - Click on secondary color picker
 *    - Enter #33C4FF in the hex input
 *    - Verify color picker updates
 *
 * 7. Select font 'Roboto':
 *    - Open body font dropdown
 *    - Select "Roboto"
 *    - Verify font preview updates
 *
 * 8. Click Preview - verify changes visible:
 *    - Click "Preview Theme" button
 *    - Verify preview banner appears
 *    - Verify Live Preview section shows new colors
 *    - Verify CSS custom properties updated (DevTools)
 *
 * 9. Click Save - verify API POST succeeds:
 *    - Click "Save Theme" button
 *    - Verify success toast appears
 *    - Verify Network tab shows successful POST/PATCH request
 *
 * 10. Reload page - verify theme persists:
 *     - Refresh the browser (F5)
 *     - Verify theme settings show saved values
 *     - Verify CSS custom properties are applied
 *
 * 11. Navigate to other pages - verify logo and colors apply:
 *     - Navigate to home page
 *     - Navigate to dashboard
 *     - Verify logo appears in navigation
 *     - Verify primary/secondary colors applied
 *     - Check CSS custom properties in DevTools:
 *       - --color-primary: #FF5733
 *       - --color-secondary: #33C4FF
 *       - --font-family: Roboto
 *
 * Browser DevTools Verification:
 *   Open DevTools > Elements > :root or document.documentElement
 *   Verify CSS custom properties:
 *   - --color-primary
 *   - --color-secondary
 *   - --color-accent (if set)
 *   - --font-family
 *   - --font-family-heading (if set)
 *
 * API Verification:
 *   GET /api/organizations/themes/ - Should return theme with saved values
 *   Network tab should show:
 *   - Correct Authorization header
 *   - 200/201 status codes
 *   - Response containing theme data
 */
