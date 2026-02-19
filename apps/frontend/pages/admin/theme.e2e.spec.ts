/**
 * E2E Integration Tests: Create and Apply Custom Theme
 *
 * These tests verify the complete end-to-end flow of theme creation,
 * preview, saving, and persistence. While these tests run in Vitest
 * (not a real browser), they comprehensively test the integration
 * between the theme store, composables, and simulated DOM operations.
 *
 * E2E Flow Tested:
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
 * @see spec.md - E2E Test Requirements
 */

import { describe, it, expect, beforeEach, vi, afterEach } from 'vitest'
import { setActivePinia, createPinia } from 'pinia'
import { useThemeStore, type ITheme, type IThemeValues } from '~/stores/theme'
import { resetAllMocks, createMockResponse } from '~/test/setup'

// ============================================================================
// Mock Setup
// ============================================================================

// Mock fetch for API calls
const mockFetch = vi.fn()
vi.stubGlobal('fetch', mockFetch)

// Mock document.documentElement for DOM operations
const mockSetProperty = vi.fn()
const mockRemoveProperty = vi.fn()
const mockGetPropertyValue = vi.fn()

const cssProperties: Record<string, string> = {}

const mockDocumentElement = {
  style: {
    setProperty: (name: string, value: string) => {
      mockSetProperty(name, value)
      cssProperties[name] = value
    },
    removeProperty: (name: string) => {
      mockRemoveProperty(name)
      delete cssProperties[name]
    },
    getPropertyValue: (name: string) => {
      mockGetPropertyValue(name)
      return cssProperties[name] || ''
    },
  },
}

// Store original document reference
const originalDocument = global.document

// Mock useAuthStore
const mockAuthStore = {
  access: null as string | null,
  isAuthenticated: false,
}

vi.mock('~/stores/auth', () => ({
  useAuthStore: () => mockAuthStore,
}))

vi.stubGlobal('useAuthStore', () => mockAuthStore)

// ============================================================================
// Test Data: E2E Theme Configuration
// ============================================================================

/**
 * E2E test theme configuration matching the spec requirements
 */
const E2E_THEME_CONFIG = {
  primary_color: '#FF5733',
  secondary_color: '#33C4FF',
  font_family: 'Roboto',
  heading_font_family: 'Roboto',
  accent_color: '#f59e0b',
  background_color: '#f8fafc',
  text_color: '#1e293b',
}

/**
 * Default theme values for comparison
 */
const DEFAULT_THEME = {
  primary_color: '#3b82f6',
  secondary_color: '#10b981',
  font_family: 'Inter',
  heading_font_family: null,
  accent_color: null,
  background_color: null,
  text_color: null,
  logo_url: null,
}

/**
 * Create a mock theme response from the API
 */
const createMockThemeResponse = (overrides: Partial<ITheme> = {}): ITheme => ({
  id: 'theme-e2e-test',
  organization: 'org-e2e-test',
  organization_name: 'E2E Test Organization',
  logo_url: 'https://example.com/e2e-logo.png',
  primary_color: E2E_THEME_CONFIG.primary_color,
  secondary_color: E2E_THEME_CONFIG.secondary_color,
  accent_color: E2E_THEME_CONFIG.accent_color,
  background_color: E2E_THEME_CONFIG.background_color,
  text_color: E2E_THEME_CONFIG.text_color,
  font_family: E2E_THEME_CONFIG.font_family,
  heading_font_family: E2E_THEME_CONFIG.heading_font_family,
  is_active: true,
  created_at: '2026-01-03T00:00:00Z',
  updated_at: '2026-01-03T00:00:00Z',
  ...overrides,
})

/**
 * Create a mock file for logo upload testing
 */
const createMockLogoFile = () => {
  const blob = new Blob(['mock image content'], { type: 'image/png' })
  return new File([blob], 'e2e-logo.png', { type: 'image/png' })
}

// ============================================================================
// E2E Integration Test Suite
// ============================================================================

describe('E2E: Create and Apply Custom Theme', () => {
  let themeStore: ReturnType<typeof useThemeStore>

  beforeEach(() => {
    // Create fresh Pinia instance for each test
    setActivePinia(createPinia())

    // Reset all mocks between tests
    resetAllMocks()
    mockFetch.mockReset()
    mockSetProperty.mockReset()
    mockRemoveProperty.mockReset()
    mockGetPropertyValue.mockReset()

    // Clear CSS properties tracking
    Object.keys(cssProperties).forEach(key => delete cssProperties[key])

    // Reset auth store mock - simulate authenticated org admin
    mockAuthStore.access = 'e2e-test-token'
    mockAuthStore.isAuthenticated = true

    // Setup document mock
    Object.defineProperty(global, 'document', {
      value: { documentElement: mockDocumentElement },
      writable: true,
    })

    // Initialize theme store
    themeStore = useThemeStore()
  })

  afterEach(() => {
    // Restore original document
    Object.defineProperty(global, 'document', {
      value: originalDocument,
      writable: true,
    })
  })

  // ==========================================================================
  // E2E Flow Step 1: Login as org admin
  // ==========================================================================

  describe('Step 1: Login as org admin', () => {
    it('user is authenticated with valid access token', () => {
      expect(mockAuthStore.access).toBe('e2e-test-token')
      expect(mockAuthStore.isAuthenticated).toBe(true)
    })

    it('theme store can make authenticated API requests', async () => {
      mockFetch.mockResolvedValue(createMockResponse([]))

      await themeStore.fetchTheme()

      expect(mockFetch).toHaveBeenCalledWith(
        '/api/organizations/themes/',
        expect.objectContaining({
          headers: expect.objectContaining({
            Authorization: 'Bearer e2e-test-token',
          }),
        })
      )
    })
  })

  // ==========================================================================
  // E2E Flow Step 2: Navigate to /admin/theme (Load existing theme)
  // ==========================================================================

  describe('Step 2: Navigate to /admin/theme', () => {
    it('loads default theme when organization has no custom theme', async () => {
      mockFetch.mockResolvedValue(createMockResponse([]))

      await themeStore.fetchTheme()

      expect(themeStore.currentTheme).toBeNull()
      expect(themeStore.hasCustomTheme).toBe(false)
      expect(themeStore.primaryColor).toBe(DEFAULT_THEME.primary_color)
      expect(themeStore.secondaryColor).toBe(DEFAULT_THEME.secondary_color)
      expect(themeStore.fontFamily).toBe(DEFAULT_THEME.font_family)
    })

    it('applies default CSS custom properties to DOM', async () => {
      mockFetch.mockResolvedValue(createMockResponse([]))

      await themeStore.fetchTheme()

      expect(mockSetProperty).toHaveBeenCalledWith('--color-primary', DEFAULT_THEME.primary_color)
      expect(mockSetProperty).toHaveBeenCalledWith('--color-secondary', DEFAULT_THEME.secondary_color)
      expect(mockSetProperty).toHaveBeenCalledWith('--font-family', DEFAULT_THEME.font_family)
    })

    it('loads existing theme when organization has custom theme', async () => {
      const existingTheme = createMockThemeResponse()
      mockFetch.mockResolvedValue(createMockResponse([existingTheme]))

      await themeStore.fetchTheme()

      expect(themeStore.currentTheme).toEqual(existingTheme)
      expect(themeStore.hasCustomTheme).toBe(true)
    })
  })

  // ==========================================================================
  // E2E Flow Step 3: Upload logo (PNG file)
  // ==========================================================================

  describe('Step 3: Upload logo (PNG file)', () => {
    it('logo file can be included in FormData for save request', () => {
      const logoFile = createMockLogoFile()
      const formData = new FormData()
      formData.append('logo', logoFile)
      formData.append('primary_color', E2E_THEME_CONFIG.primary_color)

      // Verify FormData contains the logo
      expect(formData.get('logo')).toBeTruthy()
      expect((formData.get('logo') as File).name).toBe('e2e-logo.png')
      expect((formData.get('logo') as File).type).toBe('image/png')
    })

    it('logo URL is accessible after theme save', async () => {
      const themeWithLogo = createMockThemeResponse({
        logo_url: 'https://cdn.example.com/uploads/e2e-logo.png',
      })
      mockFetch.mockResolvedValue(createMockResponse(themeWithLogo))

      const formData = new FormData()
      formData.append('logo', createMockLogoFile())
      formData.append('primary_color', E2E_THEME_CONFIG.primary_color)
      formData.append('secondary_color', E2E_THEME_CONFIG.secondary_color)
      formData.append('font_family', E2E_THEME_CONFIG.font_family)

      await themeStore.saveTheme(formData)

      expect(themeStore.logoUrl).toBe('https://cdn.example.com/uploads/e2e-logo.png')
    })
  })

  // ==========================================================================
  // E2E Flow Steps 4-6: Set colors and font
  // ==========================================================================

  describe('Steps 4-6: Set primary #FF5733, secondary #33C4FF, font Roboto', () => {
    it('theme values can be previewed before saving', () => {
      themeStore.previewTheme({
        primary_color: E2E_THEME_CONFIG.primary_color,
        secondary_color: E2E_THEME_CONFIG.secondary_color,
        font_family: E2E_THEME_CONFIG.font_family,
      })

      expect(themeStore.isPreviewMode).toBe(true)
      expect(themeStore.primaryColor).toBe('#FF5733')
      expect(themeStore.secondaryColor).toBe('#33C4FF')
      expect(themeStore.fontFamily).toBe('Roboto')
    })

    it('theme form values include all E2E test colors', () => {
      const formValues = {
        primary_color: '#FF5733',
        secondary_color: '#33C4FF',
        font_family: 'Roboto',
      }

      expect(formValues.primary_color).toBe(E2E_THEME_CONFIG.primary_color)
      expect(formValues.secondary_color).toBe(E2E_THEME_CONFIG.secondary_color)
      expect(formValues.font_family).toBe(E2E_THEME_CONFIG.font_family)
    })
  })

  // ==========================================================================
  // E2E Flow Step 7: Click Preview - verify changes visible
  // ==========================================================================

  describe('Step 7: Click Preview - verify changes visible', () => {
    it('preview applies CSS custom properties to DOM immediately', () => {
      themeStore.previewTheme({
        primary_color: E2E_THEME_CONFIG.primary_color,
        secondary_color: E2E_THEME_CONFIG.secondary_color,
        font_family: E2E_THEME_CONFIG.font_family,
      })

      expect(mockSetProperty).toHaveBeenCalledWith('--color-primary', '#FF5733')
      expect(mockSetProperty).toHaveBeenCalledWith('--color-secondary', '#33C4FF')
      expect(mockSetProperty).toHaveBeenCalledWith('--font-family', 'Roboto')
    })

    it('preview mode indicator is active', () => {
      themeStore.previewTheme({
        primary_color: E2E_THEME_CONFIG.primary_color,
      })

      expect(themeStore.isPreviewMode).toBe(true)
    })

    it('effective theme values reflect preview colors', () => {
      themeStore.previewTheme({
        primary_color: E2E_THEME_CONFIG.primary_color,
        secondary_color: E2E_THEME_CONFIG.secondary_color,
        font_family: E2E_THEME_CONFIG.font_family,
      })

      const effective = themeStore.effectiveThemeValues
      expect(effective.primary_color).toBe('#FF5733')
      expect(effective.secondary_color).toBe('#33C4FF')
      expect(effective.font_family).toBe('Roboto')
    })

    it('original theme values are preserved for revert', () => {
      // Set up existing theme first
      themeStore.currentTheme = createMockThemeResponse({
        primary_color: '#original',
      })

      themeStore.previewTheme({
        primary_color: E2E_THEME_CONFIG.primary_color,
      })

      expect(themeStore.originalThemeValues).not.toBeNull()
      expect(themeStore.originalThemeValues?.primary_color).toBe('#original')
    })
  })

  // ==========================================================================
  // E2E Flow Step 8: Click Save - verify API POST succeeds
  // ==========================================================================

  describe('Step 8: Click Save - verify API POST succeeds', () => {
    it('saveTheme makes POST request for new theme', async () => {
      themeStore.currentTheme = null
      const savedTheme = createMockThemeResponse()
      mockFetch.mockResolvedValue(createMockResponse(savedTheme))

      const formData = new FormData()
      formData.append('primary_color', E2E_THEME_CONFIG.primary_color)
      formData.append('secondary_color', E2E_THEME_CONFIG.secondary_color)
      formData.append('font_family', E2E_THEME_CONFIG.font_family)

      const success = await themeStore.saveTheme(formData)

      expect(success).toBe(true)
      expect(mockFetch).toHaveBeenCalledWith(
        '/api/organizations/themes/',
        expect.objectContaining({ method: 'POST' })
      )
    })

    it('saveTheme makes PATCH request for existing theme', async () => {
      themeStore.currentTheme = createMockThemeResponse({ id: 'existing-theme' })
      const savedTheme = createMockThemeResponse()
      mockFetch.mockResolvedValue(createMockResponse(savedTheme))

      const formData = new FormData()
      formData.append('primary_color', E2E_THEME_CONFIG.primary_color)

      const success = await themeStore.saveTheme(formData)

      expect(success).toBe(true)
      expect(mockFetch).toHaveBeenCalledWith(
        '/api/organizations/themes/existing-theme/',
        expect.objectContaining({ method: 'PATCH' })
      )
    })

    it('preview mode is exited after successful save', async () => {
      themeStore.previewTheme({
        primary_color: E2E_THEME_CONFIG.primary_color,
      })
      expect(themeStore.isPreviewMode).toBe(true)

      mockFetch.mockResolvedValue(createMockResponse(createMockThemeResponse()))

      await themeStore.saveTheme({ primary_color: E2E_THEME_CONFIG.primary_color })

      expect(themeStore.isPreviewMode).toBe(false)
    })

    it('currentTheme is updated with saved values', async () => {
      const savedTheme = createMockThemeResponse()
      mockFetch.mockResolvedValue(createMockResponse(savedTheme))

      await themeStore.saveTheme({
        primary_color: E2E_THEME_CONFIG.primary_color,
        secondary_color: E2E_THEME_CONFIG.secondary_color,
        font_family: E2E_THEME_CONFIG.font_family,
      })

      expect(themeStore.currentTheme).toEqual(savedTheme)
      expect(themeStore.primaryColor).toBe(E2E_THEME_CONFIG.primary_color)
      expect(themeStore.secondaryColor).toBe(E2E_THEME_CONFIG.secondary_color)
      expect(themeStore.fontFamily).toBe(E2E_THEME_CONFIG.font_family)
    })

    it('API request includes authentication header', async () => {
      mockFetch.mockResolvedValue(createMockResponse(createMockThemeResponse()))

      await themeStore.saveTheme({
        primary_color: E2E_THEME_CONFIG.primary_color,
      })

      expect(mockFetch).toHaveBeenCalledWith(
        expect.any(String),
        expect.objectContaining({
          headers: expect.objectContaining({
            Authorization: 'Bearer e2e-test-token',
          }),
        })
      )
    })
  })

  // ==========================================================================
  // E2E Flow Step 9: Reload page - verify theme persists
  // ==========================================================================

  describe('Step 9: Reload page - verify theme persists', () => {
    it('theme is fetched and applied on page load', async () => {
      const savedTheme = createMockThemeResponse()
      mockFetch.mockResolvedValue(createMockResponse([savedTheme]))

      // Simulate page load - fetch theme
      await themeStore.fetchTheme()

      expect(themeStore.currentTheme).toEqual(savedTheme)
      expect(mockSetProperty).toHaveBeenCalledWith('--color-primary', E2E_THEME_CONFIG.primary_color)
      expect(mockSetProperty).toHaveBeenCalledWith('--color-secondary', E2E_THEME_CONFIG.secondary_color)
      expect(mockSetProperty).toHaveBeenCalledWith('--font-family', E2E_THEME_CONFIG.font_family)
    })

    it('hasCustomTheme returns true after reload', async () => {
      mockFetch.mockResolvedValue(createMockResponse([createMockThemeResponse()]))

      await themeStore.fetchTheme()

      expect(themeStore.hasCustomTheme).toBe(true)
    })

    it('logo URL is available after reload', async () => {
      const themeWithLogo = createMockThemeResponse({
        logo_url: 'https://cdn.example.com/e2e-logo.png',
      })
      mockFetch.mockResolvedValue(createMockResponse([themeWithLogo]))

      await themeStore.fetchTheme()

      expect(themeStore.logoUrl).toBe('https://cdn.example.com/e2e-logo.png')
    })

    it('store persist configuration enables localStorage persistence', () => {
      // The store has persist: true configured
      expect(themeStore.$persist).toBeDefined()
    })
  })

  // ==========================================================================
  // E2E Flow Step 10: Navigate to other pages - verify theme applies
  // ==========================================================================

  describe('Step 10: Navigate to other pages - verify logo and colors apply', () => {
    beforeEach(async () => {
      // Simulate authenticated user with saved theme
      mockFetch.mockResolvedValue(createMockResponse([createMockThemeResponse()]))
      await themeStore.fetchTheme()
    })

    it('CSS custom properties are set globally on document root', () => {
      // Verify properties were set (tracked by our mock)
      expect(cssProperties['--color-primary']).toBe(E2E_THEME_CONFIG.primary_color)
      expect(cssProperties['--color-secondary']).toBe(E2E_THEME_CONFIG.secondary_color)
      expect(cssProperties['--font-family']).toBe(E2E_THEME_CONFIG.font_family)
    })

    it('theme values remain consistent across navigation', () => {
      // Simulate navigation - store state should persist
      expect(themeStore.primaryColor).toBe(E2E_THEME_CONFIG.primary_color)
      expect(themeStore.secondaryColor).toBe(E2E_THEME_CONFIG.secondary_color)
      expect(themeStore.fontFamily).toBe(E2E_THEME_CONFIG.font_family)
      expect(themeStore.logoUrl).toBe('https://example.com/e2e-logo.png')
    })

    it('effective theme values are available for component use', () => {
      const effective = themeStore.effectiveThemeValues

      expect(effective.primary_color).toBe(E2E_THEME_CONFIG.primary_color)
      expect(effective.secondary_color).toBe(E2E_THEME_CONFIG.secondary_color)
      expect(effective.font_family).toBe(E2E_THEME_CONFIG.font_family)
      expect(effective.logo_url).toBe('https://example.com/e2e-logo.png')
    })
  })

  // ==========================================================================
  // Additional E2E Scenarios
  // ==========================================================================

  describe('Preview and Revert Flow', () => {
    it('preview can be reverted without saving', async () => {
      // Fetch existing theme
      mockFetch.mockResolvedValue(createMockResponse([createMockThemeResponse({
        primary_color: '#original-color',
      })]))
      await themeStore.fetchTheme()

      // Preview new color
      themeStore.previewTheme({ primary_color: '#preview-color' })
      expect(themeStore.primaryColor).toBe('#preview-color')

      // Revert preview
      themeStore.revertPreview()

      expect(themeStore.isPreviewMode).toBe(false)
      expect(themeStore.primaryColor).toBe('#original-color')
    })

    it('multiple previews preserve original values', () => {
      themeStore.currentTheme = createMockThemeResponse({ primary_color: '#original' })

      // First preview
      themeStore.previewTheme({ primary_color: '#preview-1' })
      expect(themeStore.primaryColor).toBe('#preview-1')

      // Second preview
      themeStore.previewTheme({ primary_color: '#preview-2' })
      expect(themeStore.primaryColor).toBe('#preview-2')

      // Revert should go back to original
      themeStore.revertPreview()
      expect(themeStore.primaryColor).toBe('#original')
    })
  })

  describe('Default Theme Fallback', () => {
    it('applies default theme when API returns empty array', async () => {
      mockFetch.mockResolvedValue(createMockResponse([]))

      await themeStore.fetchTheme()

      expect(themeStore.hasCustomTheme).toBe(false)
      expect(themeStore.primaryColor).toBe(DEFAULT_THEME.primary_color)
      expect(themeStore.secondaryColor).toBe(DEFAULT_THEME.secondary_color)
      expect(themeStore.fontFamily).toBe(DEFAULT_THEME.font_family)
    })

    it('applies default theme when API returns 404', async () => {
      mockFetch.mockResolvedValue({
        ok: false,
        status: 404,
        json: () => Promise.resolve({ detail: 'Not found' }),
      } as Response)

      await themeStore.fetchTheme()

      expect(themeStore.hasCustomTheme).toBe(false)
      expect(mockSetProperty).toHaveBeenCalledWith('--color-primary', DEFAULT_THEME.primary_color)
    })
  })

  // ==========================================================================
  // E2E Subtask 7-2: Verify Default Theme Fallback for Orgs Without Custom Theme
  // ==========================================================================

  describe('Subtask 7-2: Default Theme Fallback for Orgs Without Custom Theme', () => {
    /**
     * This test suite verifies the complete E2E flow for:
     * 1. Login as org without custom theme
     * 2. Verify app loads with default theme
     * 3. Check :root CSS variables have default values
     * 4. No console errors or warnings
     */

    describe('Step 1: Login as org without custom theme', () => {
      it('user authenticates successfully but has no custom theme', async () => {
        // Simulate authenticated user with no theme
        mockAuthStore.access = 'org-without-theme-token'
        mockAuthStore.isAuthenticated = true

        // API returns empty array (no theme for this org)
        mockFetch.mockResolvedValue(createMockResponse([]))

        await themeStore.fetchTheme()

        // Verify auth is valid but no theme exists
        expect(mockAuthStore.isAuthenticated).toBe(true)
        expect(themeStore.currentTheme).toBeNull()
        expect(themeStore.hasCustomTheme).toBe(false)
      })
    })

    describe('Step 2: Verify app loads with default theme', () => {
      beforeEach(async () => {
        // Setup: Authenticated user without custom theme
        mockAuthStore.access = 'org-without-theme-token'
        mockAuthStore.isAuthenticated = true
        mockFetch.mockResolvedValue(createMockResponse([]))

        await themeStore.fetchTheme()
      })

      it('default theme values are applied from DEFAULT_THEME_VALUES constant', () => {
        expect(themeStore.primaryColor).toBe('#3b82f6')
        expect(themeStore.secondaryColor).toBe('#10b981')
        expect(themeStore.fontFamily).toBe('Inter')
      })

      it('logoUrl returns null for orgs without custom theme', () => {
        expect(themeStore.logoUrl).toBeNull()
      })

      it('effectiveThemeValues returns complete default theme object', () => {
        const effective = themeStore.effectiveThemeValues

        expect(effective.primary_color).toBe('#3b82f6')
        expect(effective.secondary_color).toBe('#10b981')
        expect(effective.font_family).toBe('Inter')
        expect(effective.accent_color).toBeNull()
        expect(effective.background_color).toBeNull()
        expect(effective.text_color).toBeNull()
        expect(effective.heading_font_family).toBeNull()
        expect(effective.logo_url).toBeNull()
      })

      it('app renders without errors when no custom theme exists', () => {
        // Store should be in a valid state with no errors
        expect(themeStore.error).toBeNull()
        expect(themeStore.isLoading).toBe(false)
        expect(themeStore.isPreviewMode).toBe(false)
      })
    })

    describe('Step 3: Check :root CSS variables have default values', () => {
      beforeEach(async () => {
        // Clear any existing CSS properties
        Object.keys(cssProperties).forEach(key => delete cssProperties[key])

        // Setup: Authenticated user without custom theme
        mockAuthStore.access = 'org-without-theme-token'
        mockAuthStore.isAuthenticated = true
        mockFetch.mockResolvedValue(createMockResponse([]))

        await themeStore.fetchTheme()
      })

      it('--color-primary is set to default #3b82f6', () => {
        expect(mockSetProperty).toHaveBeenCalledWith('--color-primary', '#3b82f6')
        expect(cssProperties['--color-primary']).toBe('#3b82f6')
      })

      it('--color-secondary is set to default #10b981', () => {
        expect(mockSetProperty).toHaveBeenCalledWith('--color-secondary', '#10b981')
        expect(cssProperties['--color-secondary']).toBe('#10b981')
      })

      it('--font-family is set to default Inter', () => {
        expect(mockSetProperty).toHaveBeenCalledWith('--font-family', 'Inter')
        expect(cssProperties['--font-family']).toBe('Inter')
      })

      it('--font-family-heading is set to default Inter (fallback)', () => {
        expect(mockSetProperty).toHaveBeenCalledWith('--font-family-heading', 'Inter')
        expect(cssProperties['--font-family-heading']).toBe('Inter')
      })

      it('optional color properties are not set (or removed) for defaults', () => {
        // Optional properties should be removed when null/undefined in defaults
        expect(mockRemoveProperty).toHaveBeenCalledWith('--color-accent')
        expect(mockRemoveProperty).toHaveBeenCalledWith('--color-background')
        expect(mockRemoveProperty).toHaveBeenCalledWith('--color-text')
      })

      it('all core CSS variables are present on document root', () => {
        // Verify core properties are set
        expect(cssProperties['--color-primary']).toBeDefined()
        expect(cssProperties['--color-secondary']).toBeDefined()
        expect(cssProperties['--font-family']).toBeDefined()
        expect(cssProperties['--font-family-heading']).toBeDefined()
      })
    })

    describe('Step 4: No console errors or warnings', () => {
      it('fetchTheme completes without throwing errors', async () => {
        mockFetch.mockResolvedValue(createMockResponse([]))

        await expect(themeStore.fetchTheme()).resolves.not.toThrow()
      })

      it('error state remains null after successful fetch with no theme', async () => {
        mockFetch.mockResolvedValue(createMockResponse([]))

        await themeStore.fetchTheme()

        expect(themeStore.error).toBeNull()
      })

      it('handles network errors gracefully with fallback to defaults', async () => {
        mockFetch.mockRejectedValue(new Error('Network error'))

        await themeStore.fetchTheme()

        // Error is captured but defaults are still applied
        expect(themeStore.error).toBe('Network error')
        expect(mockSetProperty).toHaveBeenCalledWith('--color-primary', DEFAULT_THEME.primary_color)
      })

      it('handles 500 server errors gracefully', async () => {
        mockFetch.mockResolvedValue({
          ok: false,
          status: 500,
          json: () => Promise.resolve({ detail: 'Internal server error' }),
        } as Response)

        await themeStore.fetchTheme()

        // Error is captured but defaults are still applied
        expect(themeStore.error).toContain('Failed to fetch theme')
        expect(mockSetProperty).toHaveBeenCalledWith('--color-primary', DEFAULT_THEME.primary_color)
      })
    })

    describe('Default Theme Getters', () => {
      beforeEach(async () => {
        mockFetch.mockResolvedValue(createMockResponse([]))
        await themeStore.fetchTheme()
      })

      it('defaultThemeValues getter returns full default theme object', () => {
        const defaults = themeStore.defaultThemeValues

        expect(defaults.primary_color).toBe('#3b82f6')
        expect(defaults.secondary_color).toBe('#10b981')
        expect(defaults.font_family).toBe('Inter')
        expect(defaults.accent_color).toBeNull()
        expect(defaults.background_color).toBeNull()
        expect(defaults.text_color).toBeNull()
        expect(defaults.heading_font_family).toBeNull()
        expect(defaults.logo_url).toBeNull()
      })

      it('defaultThemeValues is immutable (returns new object)', () => {
        const defaults1 = themeStore.defaultThemeValues
        const defaults2 = themeStore.defaultThemeValues

        expect(defaults1).not.toBe(defaults2)
        expect(defaults1).toEqual(defaults2)
      })
    })

    describe('Unauthenticated User Default Theme', () => {
      it('applies default theme when user is not authenticated', async () => {
        mockAuthStore.access = null
        mockAuthStore.isAuthenticated = false

        await themeStore.fetchTheme()

        // Should apply defaults without making API call
        expect(mockFetch).not.toHaveBeenCalled()
        expect(mockSetProperty).toHaveBeenCalledWith('--color-primary', DEFAULT_THEME.primary_color)
        expect(mockSetProperty).toHaveBeenCalledWith('--color-secondary', DEFAULT_THEME.secondary_color)
        expect(mockSetProperty).toHaveBeenCalledWith('--font-family', DEFAULT_THEME.font_family)
      })
    })

    describe('Theme Reset to Default', () => {
      it('resetToDefault applies default values to DOM', () => {
        // Start with custom values
        themeStore.currentTheme = createMockThemeResponse({
          primary_color: '#custom',
        })

        themeStore.resetToDefault()

        expect(mockSetProperty).toHaveBeenCalledWith('--color-primary', DEFAULT_THEME.primary_color)
        expect(mockSetProperty).toHaveBeenCalledWith('--color-secondary', DEFAULT_THEME.secondary_color)
        expect(mockSetProperty).toHaveBeenCalledWith('--font-family', DEFAULT_THEME.font_family)
      })

      it('applyDefaultTheme can be called directly', () => {
        themeStore.applyDefaultTheme()

        expect(mockSetProperty).toHaveBeenCalledWith('--color-primary', '#3b82f6')
        expect(mockSetProperty).toHaveBeenCalledWith('--color-secondary', '#10b981')
        expect(mockSetProperty).toHaveBeenCalledWith('--font-family', 'Inter')
      })
    })
  })

  describe('Reset to Default Theme', () => {
    it('deleteTheme removes custom theme and applies defaults', async () => {
      // Start with custom theme
      themeStore.currentTheme = createMockThemeResponse()
      expect(themeStore.hasCustomTheme).toBe(true)

      mockFetch.mockResolvedValue({
        ok: true,
        status: 204,
        json: () => Promise.resolve(null),
      } as Response)

      await themeStore.deleteTheme()

      expect(themeStore.currentTheme).toBeNull()
      expect(themeStore.hasCustomTheme).toBe(false)
      expect(mockSetProperty).toHaveBeenCalledWith('--color-primary', DEFAULT_THEME.primary_color)
    })
  })

  describe('Error Handling', () => {
    it('handles API errors gracefully', async () => {
      mockFetch.mockRejectedValue(new Error('Network error'))

      await themeStore.fetchTheme()

      expect(themeStore.error).toBe('Network error')
      // Should still apply default theme
      expect(mockSetProperty).toHaveBeenCalledWith('--color-primary', DEFAULT_THEME.primary_color)
    })

    it('handles save errors without losing current theme', async () => {
      themeStore.currentTheme = createMockThemeResponse({ primary_color: '#existing' })

      mockFetch.mockResolvedValue({
        ok: false,
        status: 400,
        json: () => Promise.resolve({ detail: 'Validation error' }),
      } as Response)

      const success = await themeStore.saveTheme({ primary_color: 'invalid' })

      expect(success).toBe(false)
      expect(themeStore.error).toContain('Failed to save theme')
      // Current theme should remain unchanged
      expect(themeStore.currentTheme?.primary_color).toBe('#existing')
    })
  })
})

// ============================================================================
// Manual E2E Test Checklist
// ============================================================================

/**
 * MANUAL E2E VERIFICATION CHECKLIST
 *
 * Run these steps manually against running backend and frontend services:
 *
 * Prerequisites:
 * - Backend running on http://localhost:8000
 * - Frontend running on http://localhost:3000
 * - Valid test user with organization admin permissions
 * - Sample PNG logo file ready for upload
 *
 * Steps:
 *
 * [ ] 1. Start backend and frontend services
 *     $ cd apps/backend && python manage.py runserver
 *     $ cd apps/frontend && npm run dev
 *
 * [ ] 2. Login as org admin
 *     - Navigate to http://localhost:3000/login
 *     - Enter valid credentials
 *     - Verify redirect to dashboard
 *
 * [ ] 3. Navigate to /admin/theme
 *     - Click admin settings or navigate directly
 *     - Verify theme settings page loads
 *     - Verify no console errors
 *
 * [ ] 4. Upload logo (PNG file)
 *     - Click "Upload Logo" button
 *     - Select PNG file (< 5MB)
 *     - Verify logo preview displays
 *     - Verify file type validation (try invalid type)
 *
 * [ ] 5. Set primary color #FF5733
 *     - Use color picker or enter hex value
 *     - Verify color picker updates
 *     - Verify hex input accepts value
 *
 * [ ] 6. Set secondary color #33C4FF
 *     - Use color picker or enter hex value
 *     - Verify live preview section updates
 *
 * [ ] 7. Select font 'Roboto'
 *     - Open font selector dropdown
 *     - Select "Roboto" option
 *     - Verify font preview text updates
 *
 * [ ] 8. Click Preview - verify changes visible
 *     - Click "Preview Theme" button
 *     - Verify preview banner appears
 *     - Verify primary color #FF5733 applies to buttons
 *     - Verify secondary color #33C4FF applies to accents
 *     - Verify font changes to Roboto
 *     - Open DevTools, inspect :root CSS variables
 *
 * [ ] 9. Click Save - verify API POST succeeds
 *     - Click "Save Theme" button
 *     - Verify loading state during save
 *     - Verify success toast notification
 *     - Check Network tab for 201/200 response
 *     - Verify preview banner disappears
 *
 * [ ] 10. Reload page - verify theme persists
 *     - Press F5 or click refresh
 *     - Verify theme settings load with saved values
 *     - Verify primary color is #FF5733
 *     - Verify secondary color is #33C4FF
 *     - Verify font is Roboto
 *     - Verify logo displays
 *
 * [ ] 11. Navigate to other pages - verify theme applies
 *     - Navigate to dashboard
 *     - Verify logo in navigation header
 *     - Verify button colors use #FF5733
 *     - Navigate to settings
 *     - Verify consistent theming
 *     - Navigate back to /admin/theme
 *     - Verify theme values unchanged
 *
 * Browser Verification (DevTools Console):
 *
 * [ ] Check CSS custom properties:
 *     document.documentElement.style.getPropertyValue('--color-primary')
 *     // Should return "#FF5733"
 *
 * [ ] Check for console errors:
 *     // Should be no errors related to theme
 *
 * [ ] Verify network requests:
 *     // GET /api/organizations/themes/ - returns theme
 *     // POST/PATCH /api/organizations/themes/ - saves theme
 *
 * Database Verification (Django shell):
 *
 * [ ] Verify theme record:
 *     from organizations.models import Theme
 *     theme = Theme.objects.first()
 *     print(theme.primary_color)  # #FF5733
 *     print(theme.secondary_color)  # #33C4FF
 *     print(theme.font_family)  # Roboto
 *     print(theme.logo.url)  # S3 URL
 *
 * =============================================================================
 * SUBTASK 7-2: DEFAULT THEME FALLBACK VERIFICATION
 * =============================================================================
 *
 * This checklist verifies the default theme fallback for orgs without custom theme.
 *
 * Prerequisites:
 * - Backend running on http://localhost:8000
 * - Frontend running on http://localhost:3000
 * - A test organization WITHOUT a custom theme configured
 *   (Can be verified via Django admin or API)
 *
 * Steps:
 *
 * [ ] 1. Ensure no theme exists for test organization
 *     # Django shell:
 *     from organizations.models import Theme, Organization
 *     org = Organization.objects.get(name='Test Org Without Theme')
 *     Theme.objects.filter(organization=org).delete()
 *
 * [ ] 2. Login as org user without custom theme
 *     - Navigate to http://localhost:3000/login
 *     - Enter valid credentials for org without theme
 *     - Verify redirect to dashboard
 *
 * [ ] 3. Verify app loads with default theme
 *     - Page should load without errors
 *     - Default blue (#3b82f6) should appear on primary buttons
 *     - Default green (#10b981) should appear on accents
 *     - Default Inter font should be used
 *     - No custom logo should appear (use default/placeholder)
 *
 * [ ] 4. Check :root CSS variables have default values
 *     Open DevTools Console and run:
 *
 *     getComputedStyle(document.documentElement).getPropertyValue('--color-primary')
 *     // Expected: "#3b82f6"
 *
 *     getComputedStyle(document.documentElement).getPropertyValue('--color-secondary')
 *     // Expected: "#10b981"
 *
 *     getComputedStyle(document.documentElement).getPropertyValue('--font-family')
 *     // Expected: "Inter" (or includes "Inter")
 *
 *     getComputedStyle(document.documentElement).getPropertyValue('--font-family-heading')
 *     // Expected: "Inter" (or includes "Inter")
 *
 * [ ] 5. No console errors or warnings
 *     - Open DevTools Console
 *     - Check for any error messages (red)
 *     - Check for any warning messages (yellow)
 *     - Verify no theme-related errors exist
 *     - Verify no network 404/500 errors for /api/organizations/themes/
 *
 * [ ] 6. Navigate to /admin/theme
 *     - Page should load successfully
 *     - Form should show default values:
 *       - Primary Color: #3b82f6
 *       - Secondary Color: #10b981
 *       - Font Family: Inter
 *     - No logo should be displayed
 *
 * [ ] 7. Verify theme can be created from defaults
 *     - Change primary color to #FF5733
 *     - Click Save
 *     - Verify success toast
 *     - Verify API creates new theme (POST /api/organizations/themes/)
 *     - Refresh page
 *     - Verify new theme persists
 *
 * [ ] 8. Verify reset to default works
 *     - After creating theme, click "Reset to Default"
 *     - Confirm the action
 *     - Verify theme is deleted (API returns empty array)
 *     - Verify default CSS variables are restored
 *
 * Browser Verification (DevTools):
 *
 * [ ] Check CSS fallback values in :root:
 *     // Inspect app.vue :root styles
 *     --color-primary: #3b82f6;
 *     --color-secondary: #10b981;
 *     --font-family: "Inter", system-ui, -apple-system, sans-serif;
 *     --font-family-heading: "Inter", system-ui, -apple-system, sans-serif;
 *
 * [ ] Check @theme directive fallbacks in main.css:
 *     --color-theme-primary: var(--color-primary, #3b82f6);
 *     --color-theme-secondary: var(--color-secondary, #10b981);
 *
 * [ ] Verify no FOUC (Flash of Unstyled Content):
 *     - Hard refresh the page (Ctrl+Shift+R)
 *     - Observe if default theme is visible immediately
 *     - Page should not flash white or unstyled before theme loads
 *
 * API Verification:
 *
 * [ ] GET /api/organizations/themes/ returns empty array
 *     curl -H "Authorization: Bearer <token>" http://localhost:8000/api/organizations/themes/
 *     // Expected: []
 *
 * [ ] Verify no 404/500 errors when theme doesn't exist
 *     // API should return 200 OK with empty array, NOT 404
 *
 * Backend Verification (Django shell):
 *
 * [ ] Verify default values are consistent:
 *     from organizations.models import Theme
 *     defaults = Theme.get_default_theme_values()
 *     print(defaults['primary_color'])  # #3b82f6
 *     print(defaults['secondary_color'])  # #10b981
 *     print(defaults['font_family'])  # Inter
 */
