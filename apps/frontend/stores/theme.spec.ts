/**
 * Theme Store Tests
 *
 * Tests for the Pinia theme store including:
 * - Initial state values
 * - Theme getters (hasCustomTheme, effectiveThemeValues, logoUrl, etc.)
 * - Theme fetching (fetchTheme action)
 * - Theme application (applyTheme, applyDefaultTheme actions)
 * - Preview mode (previewTheme, revertPreview actions)
 * - Theme persistence (saveTheme, deleteTheme actions)
 * - Theme reset (resetToDefault action)
 * - Error handling (clearError action)
 *
 * @see theme.ts
 */

import { describe, it, expect, beforeEach, vi, afterEach } from 'vitest'
import { setActivePinia, createPinia } from 'pinia'
import { useThemeStore, type ITheme, type IThemeValues } from './theme'
import { resetAllMocks, createMockResponse, createMockErrorResponse } from '~/test/setup'

// ============================================================================
// Mock Dependencies
// ============================================================================

// Mock fetch for API calls
const mockFetch = vi.fn()
vi.stubGlobal('fetch', mockFetch)

// Mock document.documentElement for DOM operations
const mockSetProperty = vi.fn()
const mockRemoveProperty = vi.fn()
const mockDocumentElement = {
  style: {
    setProperty: mockSetProperty,
    removeProperty: mockRemoveProperty,
  },
}

// Store original document reference
const originalDocument = global.document

// Mock useAuthStore
const mockAuthStore = {
  access: null as string | null,
}

vi.mock('./auth', () => ({
  useAuthStore: () => mockAuthStore,
}))

// Also stub globally for the theme store's internal usage
vi.stubGlobal('useAuthStore', () => mockAuthStore)

// ============================================================================
// Test Data Fixtures
// ============================================================================

/**
 * Default theme values used when no custom theme is configured
 */
const DEFAULT_THEME_VALUES: IThemeValues = {
  primary_color: '#3b82f6',
  secondary_color: '#10b981',
  accent_color: null,
  background_color: null,
  text_color: null,
  font_family: 'Inter',
  heading_font_family: null,
  logo_url: null,
}

/**
 * Sample theme data for testing
 */
const createMockTheme = (overrides: Partial<ITheme> = {}): ITheme => ({
  id: 'theme-1',
  organization: 'org-1',
  organization_name: 'Test Organization',
  logo_url: 'https://example.com/logo.png',
  primary_color: '#ff0000',
  secondary_color: '#00ff00',
  accent_color: '#0000ff',
  background_color: '#ffffff',
  text_color: '#000000',
  font_family: 'Roboto',
  heading_font_family: 'Montserrat',
  is_active: true,
  created_at: '2024-01-01T00:00:00Z',
  updated_at: '2024-01-01T00:00:00Z',
  ...overrides,
})

/**
 * Sample theme values for testing
 */
const createMockThemeValues = (overrides: Partial<IThemeValues> = {}): IThemeValues => ({
  primary_color: '#ff0000',
  secondary_color: '#00ff00',
  accent_color: '#0000ff',
  background_color: '#ffffff',
  text_color: '#000000',
  font_family: 'Roboto',
  heading_font_family: 'Montserrat',
  logo_url: 'https://example.com/logo.png',
  ...overrides,
})

// ============================================================================
// Test Suite
// ============================================================================

describe('Theme Store', () => {
  beforeEach(() => {
    // Create fresh Pinia instance for each test
    setActivePinia(createPinia())

    // Reset all mocks between tests
    resetAllMocks()
    mockFetch.mockReset()
    mockSetProperty.mockReset()
    mockRemoveProperty.mockReset()

    // Reset auth store mock
    mockAuthStore.access = null

    // Setup document mock
    Object.defineProperty(global, 'document', {
      value: mockDocumentElement,
      writable: true,
    })
  })

  afterEach(() => {
    // Restore original document
    Object.defineProperty(global, 'document', {
      value: originalDocument,
      writable: true,
    })
  })

  // ==========================================================================
  // Initial State Tests
  // ==========================================================================

  describe('initial state', () => {
    it('initializes with null currentTheme', () => {
      const store = useThemeStore()
      expect(store.currentTheme).toBeNull()
    })

    it('initializes with isPreviewMode as false', () => {
      const store = useThemeStore()
      expect(store.isPreviewMode).toBe(false)
    })

    it('initializes with null previewThemeValues', () => {
      const store = useThemeStore()
      expect(store.previewThemeValues).toBeNull()
    })

    it('initializes with null originalThemeValues', () => {
      const store = useThemeStore()
      expect(store.originalThemeValues).toBeNull()
    })

    it('initializes with isLoading as false', () => {
      const store = useThemeStore()
      expect(store.isLoading).toBe(false)
    })

    it('initializes with null error', () => {
      const store = useThemeStore()
      expect(store.error).toBeNull()
    })
  })

  // ==========================================================================
  // hasCustomTheme Getter Tests
  // ==========================================================================

  describe('hasCustomTheme getter', () => {
    it('returns false when currentTheme is null', () => {
      const store = useThemeStore()
      store.currentTheme = null
      expect(store.hasCustomTheme).toBe(false)
    })

    it('returns true when currentTheme is set', () => {
      const store = useThemeStore()
      store.currentTheme = createMockTheme()
      expect(store.hasCustomTheme).toBe(true)
    })
  })

  // ==========================================================================
  // effectiveThemeValues Getter Tests
  // ==========================================================================

  describe('effectiveThemeValues getter', () => {
    it('returns preview values when in preview mode', () => {
      const store = useThemeStore()
      const previewValues = createMockThemeValues({ primary_color: '#purple' })
      store.isPreviewMode = true
      store.previewThemeValues = previewValues

      expect(store.effectiveThemeValues).toEqual(previewValues)
    })

    it('returns extracted theme values when currentTheme is set', () => {
      const store = useThemeStore()
      const theme = createMockTheme()
      store.currentTheme = theme

      const effectiveValues = store.effectiveThemeValues
      expect(effectiveValues.primary_color).toBe(theme.primary_color)
      expect(effectiveValues.secondary_color).toBe(theme.secondary_color)
      expect(effectiveValues.font_family).toBe(theme.font_family)
    })

    it('returns default theme values when no theme is configured', () => {
      const store = useThemeStore()

      expect(store.effectiveThemeValues).toEqual(DEFAULT_THEME_VALUES)
    })

    it('prioritizes preview mode over current theme', () => {
      const store = useThemeStore()
      store.currentTheme = createMockTheme({ primary_color: '#red' })
      const previewValues = createMockThemeValues({ primary_color: '#blue' })
      store.isPreviewMode = true
      store.previewThemeValues = previewValues

      expect(store.effectiveThemeValues.primary_color).toBe('#blue')
    })
  })

  // ==========================================================================
  // logoUrl Getter Tests
  // ==========================================================================

  describe('logoUrl getter', () => {
    it('returns preview logo URL when in preview mode', () => {
      const store = useThemeStore()
      store.isPreviewMode = true
      store.previewThemeValues = createMockThemeValues({ logo_url: 'https://preview.com/logo.png' })

      expect(store.logoUrl).toBe('https://preview.com/logo.png')
    })

    it('returns current theme logo URL when not in preview mode', () => {
      const store = useThemeStore()
      store.currentTheme = createMockTheme({ logo_url: 'https://current.com/logo.png' })

      expect(store.logoUrl).toBe('https://current.com/logo.png')
    })

    it('returns null when no theme is configured', () => {
      const store = useThemeStore()

      expect(store.logoUrl).toBeNull()
    })
  })

  // ==========================================================================
  // primaryColor Getter Tests
  // ==========================================================================

  describe('primaryColor getter', () => {
    it('returns preview primary color when in preview mode', () => {
      const store = useThemeStore()
      store.isPreviewMode = true
      store.previewThemeValues = createMockThemeValues({ primary_color: '#preview' })

      expect(store.primaryColor).toBe('#preview')
    })

    it('returns current theme primary color when not in preview mode', () => {
      const store = useThemeStore()
      store.currentTheme = createMockTheme({ primary_color: '#theme' })

      expect(store.primaryColor).toBe('#theme')
    })

    it('returns default primary color when no theme is configured', () => {
      const store = useThemeStore()

      expect(store.primaryColor).toBe(DEFAULT_THEME_VALUES.primary_color)
    })
  })

  // ==========================================================================
  // secondaryColor Getter Tests
  // ==========================================================================

  describe('secondaryColor getter', () => {
    it('returns preview secondary color when in preview mode', () => {
      const store = useThemeStore()
      store.isPreviewMode = true
      store.previewThemeValues = createMockThemeValues({ secondary_color: '#preview' })

      expect(store.secondaryColor).toBe('#preview')
    })

    it('returns current theme secondary color when not in preview mode', () => {
      const store = useThemeStore()
      store.currentTheme = createMockTheme({ secondary_color: '#theme' })

      expect(store.secondaryColor).toBe('#theme')
    })

    it('returns default secondary color when no theme is configured', () => {
      const store = useThemeStore()

      expect(store.secondaryColor).toBe(DEFAULT_THEME_VALUES.secondary_color)
    })
  })

  // ==========================================================================
  // fontFamily Getter Tests
  // ==========================================================================

  describe('fontFamily getter', () => {
    it('returns preview font family when in preview mode', () => {
      const store = useThemeStore()
      store.isPreviewMode = true
      store.previewThemeValues = createMockThemeValues({ font_family: 'PreviewFont' })

      expect(store.fontFamily).toBe('PreviewFont')
    })

    it('returns current theme font family when not in preview mode', () => {
      const store = useThemeStore()
      store.currentTheme = createMockTheme({ font_family: 'ThemeFont' })

      expect(store.fontFamily).toBe('ThemeFont')
    })

    it('returns default font family when no theme is configured', () => {
      const store = useThemeStore()

      expect(store.fontFamily).toBe(DEFAULT_THEME_VALUES.font_family)
    })
  })

  // ==========================================================================
  // defaultThemeValues Getter Tests
  // ==========================================================================

  describe('defaultThemeValues getter', () => {
    it('returns a copy of default theme values', () => {
      const store = useThemeStore()
      const defaults = store.defaultThemeValues

      expect(defaults).toEqual(DEFAULT_THEME_VALUES)
    })

    it('returns a new object reference each time', () => {
      const store = useThemeStore()
      const defaults1 = store.defaultThemeValues
      const defaults2 = store.defaultThemeValues

      expect(defaults1).not.toBe(defaults2)
      expect(defaults1).toEqual(defaults2)
    })
  })

  // ==========================================================================
  // fetchTheme Action Tests
  // ==========================================================================

  describe('fetchTheme action', () => {
    it('applies default theme when not authenticated', async () => {
      const store = useThemeStore()
      mockAuthStore.access = null

      await store.fetchTheme()

      expect(mockFetch).not.toHaveBeenCalled()
      expect(mockSetProperty).toHaveBeenCalledWith('--color-primary', DEFAULT_THEME_VALUES.primary_color)
    })

    it('sets isLoading to true while fetching', async () => {
      const store = useThemeStore()
      mockAuthStore.access = 'valid-token'
      mockFetch.mockResolvedValue(createMockResponse([]))

      const promise = store.fetchTheme()
      expect(store.isLoading).toBe(true)

      await promise
      expect(store.isLoading).toBe(false)
    })

    it('clears error before fetching', async () => {
      const store = useThemeStore()
      store.error = 'previous error'
      mockAuthStore.access = 'valid-token'
      mockFetch.mockResolvedValue(createMockResponse([]))

      await store.fetchTheme()

      // Error should be cleared during fetch
      expect(store.error).toBeNull()
    })

    it('calls fetch with correct URL and headers', async () => {
      const store = useThemeStore()
      mockAuthStore.access = 'valid-token'
      mockFetch.mockResolvedValue(createMockResponse([]))

      await store.fetchTheme()

      expect(mockFetch).toHaveBeenCalledWith('/api/organizations/themes/', {
        method: 'GET',
        headers: {
          Authorization: 'Bearer valid-token',
          'Content-Type': 'application/json',
        },
      })
    })

    it('sets currentTheme when API returns theme data', async () => {
      const store = useThemeStore()
      mockAuthStore.access = 'valid-token'
      const mockTheme = createMockTheme()
      mockFetch.mockResolvedValue(createMockResponse([mockTheme]))

      await store.fetchTheme()

      expect(store.currentTheme).toEqual(mockTheme)
    })

    it('applies default theme when API returns 404', async () => {
      const store = useThemeStore()
      mockAuthStore.access = 'valid-token'
      mockFetch.mockResolvedValue(createMockErrorResponse(404, 'Not Found'))

      await store.fetchTheme()

      expect(store.currentTheme).toBeNull()
      expect(mockSetProperty).toHaveBeenCalledWith('--color-primary', DEFAULT_THEME_VALUES.primary_color)
    })

    it('applies default theme when API returns empty array', async () => {
      const store = useThemeStore()
      mockAuthStore.access = 'valid-token'
      mockFetch.mockResolvedValue(createMockResponse([]))

      await store.fetchTheme()

      expect(store.currentTheme).toBeNull()
    })

    it('sets error on fetch failure', async () => {
      const store = useThemeStore()
      mockAuthStore.access = 'valid-token'
      mockFetch.mockResolvedValue(createMockErrorResponse(500, 'Server Error'))

      await store.fetchTheme()

      expect(store.error).toBe('Failed to fetch theme: 500')
    })

    it('sets error on network failure', async () => {
      const store = useThemeStore()
      mockAuthStore.access = 'valid-token'
      mockFetch.mockRejectedValue(new Error('Network error'))

      await store.fetchTheme()

      expect(store.error).toBe('Network error')
    })

    it('sets isLoading to false after fetch completes', async () => {
      const store = useThemeStore()
      mockAuthStore.access = 'valid-token'
      mockFetch.mockRejectedValue(new Error('Network error'))

      await store.fetchTheme()

      expect(store.isLoading).toBe(false)
    })
  })

  // ==========================================================================
  // applyTheme Action Tests
  // ==========================================================================

  describe('applyTheme action', () => {
    it('applies current theme to DOM when theme exists', () => {
      const store = useThemeStore()
      const theme = createMockTheme()
      store.currentTheme = theme

      store.applyTheme()

      expect(mockSetProperty).toHaveBeenCalledWith('--color-primary', theme.primary_color)
      expect(mockSetProperty).toHaveBeenCalledWith('--color-secondary', theme.secondary_color)
    })

    it('applies default theme when no current theme', () => {
      const store = useThemeStore()
      store.currentTheme = null

      store.applyTheme()

      expect(mockSetProperty).toHaveBeenCalledWith('--color-primary', DEFAULT_THEME_VALUES.primary_color)
    })
  })

  // ==========================================================================
  // applyDefaultTheme Action Tests
  // ==========================================================================

  describe('applyDefaultTheme action', () => {
    it('applies default theme values to DOM', () => {
      const store = useThemeStore()

      store.applyDefaultTheme()

      expect(mockSetProperty).toHaveBeenCalledWith('--color-primary', DEFAULT_THEME_VALUES.primary_color)
      expect(mockSetProperty).toHaveBeenCalledWith('--color-secondary', DEFAULT_THEME_VALUES.secondary_color)
      expect(mockSetProperty).toHaveBeenCalledWith('--font-family', DEFAULT_THEME_VALUES.font_family)
    })
  })

  // ==========================================================================
  // previewTheme Action Tests
  // ==========================================================================

  describe('previewTheme action', () => {
    it('stores original theme values when entering preview mode', () => {
      const store = useThemeStore()
      const theme = createMockTheme()
      store.currentTheme = theme

      store.previewTheme({ primary_color: '#new-color' })

      expect(store.originalThemeValues).not.toBeNull()
      expect(store.originalThemeValues?.primary_color).toBe(theme.primary_color)
    })

    it('stores default values as original when no current theme', () => {
      const store = useThemeStore()
      store.currentTheme = null

      store.previewTheme({ primary_color: '#new-color' })

      expect(store.originalThemeValues).not.toBeNull()
      expect(store.originalThemeValues?.primary_color).toBe(DEFAULT_THEME_VALUES.primary_color)
    })

    it('sets isPreviewMode to true', () => {
      const store = useThemeStore()

      store.previewTheme({ primary_color: '#new-color' })

      expect(store.isPreviewMode).toBe(true)
    })

    it('merges preview values with base values', () => {
      const store = useThemeStore()
      const theme = createMockTheme({ primary_color: '#original' })
      store.currentTheme = theme

      store.previewTheme({ primary_color: '#preview' })

      expect(store.previewThemeValues?.primary_color).toBe('#preview')
      expect(store.previewThemeValues?.secondary_color).toBe(theme.secondary_color)
    })

    it('applies preview values to DOM', () => {
      const store = useThemeStore()

      store.previewTheme({ primary_color: '#preview-color' })

      expect(mockSetProperty).toHaveBeenCalledWith('--color-primary', '#preview-color')
    })

    it('does not overwrite original values when already in preview mode', () => {
      const store = useThemeStore()
      const theme = createMockTheme({ primary_color: '#original' })
      store.currentTheme = theme

      store.previewTheme({ primary_color: '#first-preview' })
      const originalValues = store.originalThemeValues

      store.previewTheme({ primary_color: '#second-preview' })

      expect(store.originalThemeValues).toEqual(originalValues)
    })
  })

  // ==========================================================================
  // revertPreview Action Tests
  // ==========================================================================

  describe('revertPreview action', () => {
    it('does nothing when not in preview mode', () => {
      const store = useThemeStore()
      store.isPreviewMode = false

      store.revertPreview()

      expect(mockSetProperty).not.toHaveBeenCalled()
    })

    it('sets isPreviewMode to false', () => {
      const store = useThemeStore()
      store.isPreviewMode = true
      store.previewThemeValues = createMockThemeValues()
      store.originalThemeValues = createMockThemeValues()

      store.revertPreview()

      expect(store.isPreviewMode).toBe(false)
    })

    it('clears previewThemeValues', () => {
      const store = useThemeStore()
      store.isPreviewMode = true
      store.previewThemeValues = createMockThemeValues()
      store.originalThemeValues = createMockThemeValues()

      store.revertPreview()

      expect(store.previewThemeValues).toBeNull()
    })

    it('restores original theme values to DOM', () => {
      const store = useThemeStore()
      const originalValues = createMockThemeValues({ primary_color: '#original' })
      store.isPreviewMode = true
      store.previewThemeValues = createMockThemeValues({ primary_color: '#preview' })
      store.originalThemeValues = originalValues

      store.revertPreview()

      expect(mockSetProperty).toHaveBeenCalledWith('--color-primary', '#original')
    })

    it('clears originalThemeValues after reverting', () => {
      const store = useThemeStore()
      store.isPreviewMode = true
      store.previewThemeValues = createMockThemeValues()
      store.originalThemeValues = createMockThemeValues()

      store.revertPreview()

      expect(store.originalThemeValues).toBeNull()
    })
  })

  // ==========================================================================
  // saveTheme Action Tests
  // ==========================================================================

  describe('saveTheme action', () => {
    it('returns false when not authenticated', async () => {
      const store = useThemeStore()
      mockAuthStore.access = null

      const result = await store.saveTheme({ primary_color: '#new' })

      expect(result).toBe(false)
      expect(store.error).toBe('Not authenticated')
    })

    it('sets isLoading while saving', async () => {
      const store = useThemeStore()
      mockAuthStore.access = 'valid-token'
      mockFetch.mockResolvedValue(createMockResponse(createMockTheme()))

      const promise = store.saveTheme({ primary_color: '#new' })
      expect(store.isLoading).toBe(true)

      await promise
      expect(store.isLoading).toBe(false)
    })

    it('uses POST method when creating new theme', async () => {
      const store = useThemeStore()
      mockAuthStore.access = 'valid-token'
      store.currentTheme = null
      mockFetch.mockResolvedValue(createMockResponse(createMockTheme()))

      await store.saveTheme({ primary_color: '#new' })

      expect(mockFetch).toHaveBeenCalledWith(
        '/api/organizations/themes/',
        expect.objectContaining({ method: 'POST' })
      )
    })

    it('uses PATCH method when updating existing theme', async () => {
      const store = useThemeStore()
      mockAuthStore.access = 'valid-token'
      store.currentTheme = createMockTheme({ id: 'theme-123' })
      mockFetch.mockResolvedValue(createMockResponse(createMockTheme()))

      await store.saveTheme({ primary_color: '#new' })

      expect(mockFetch).toHaveBeenCalledWith(
        '/api/organizations/themes/theme-123/',
        expect.objectContaining({ method: 'PATCH' })
      )
    })

    it('updates currentTheme on successful save', async () => {
      const store = useThemeStore()
      mockAuthStore.access = 'valid-token'
      const savedTheme = createMockTheme({ primary_color: '#saved' })
      mockFetch.mockResolvedValue(createMockResponse(savedTheme))

      await store.saveTheme({ primary_color: '#new' })

      expect(store.currentTheme).toEqual(savedTheme)
    })

    it('exits preview mode after successful save', async () => {
      const store = useThemeStore()
      mockAuthStore.access = 'valid-token'
      store.isPreviewMode = true
      store.previewThemeValues = createMockThemeValues()
      mockFetch.mockResolvedValue(createMockResponse(createMockTheme()))

      await store.saveTheme({ primary_color: '#new' })

      expect(store.isPreviewMode).toBe(false)
      expect(store.previewThemeValues).toBeNull()
    })

    it('returns true on successful save', async () => {
      const store = useThemeStore()
      mockAuthStore.access = 'valid-token'
      mockFetch.mockResolvedValue(createMockResponse(createMockTheme()))

      const result = await store.saveTheme({ primary_color: '#new' })

      expect(result).toBe(true)
    })

    it('returns false and sets error on save failure', async () => {
      const store = useThemeStore()
      mockAuthStore.access = 'valid-token'
      mockFetch.mockResolvedValue(createMockErrorResponse(400, 'Bad Request'))

      const result = await store.saveTheme({ primary_color: '#new' })

      expect(result).toBe(false)
      expect(store.error).toContain('Failed to save theme')
    })

    it('handles FormData properly without Content-Type header', async () => {
      const store = useThemeStore()
      mockAuthStore.access = 'valid-token'
      mockFetch.mockResolvedValue(createMockResponse(createMockTheme()))
      const formData = new FormData()
      formData.append('primary_color', '#new')

      await store.saveTheme(formData)

      const callArgs = mockFetch.mock.calls[0]
      expect(callArgs[1].headers).not.toHaveProperty('Content-Type')
    })
  })

  // ==========================================================================
  // deleteTheme Action Tests
  // ==========================================================================

  describe('deleteTheme action', () => {
    it('returns false when not authenticated', async () => {
      const store = useThemeStore()
      mockAuthStore.access = null
      store.currentTheme = createMockTheme()

      const result = await store.deleteTheme()

      expect(result).toBe(false)
    })

    it('returns false when no current theme', async () => {
      const store = useThemeStore()
      mockAuthStore.access = 'valid-token'
      store.currentTheme = null

      const result = await store.deleteTheme()

      expect(result).toBe(false)
    })

    it('calls DELETE endpoint with theme ID', async () => {
      const store = useThemeStore()
      mockAuthStore.access = 'valid-token'
      store.currentTheme = createMockTheme({ id: 'theme-to-delete' })
      mockFetch.mockResolvedValue(createMockResponse(null, { status: 204 }))

      await store.deleteTheme()

      expect(mockFetch).toHaveBeenCalledWith(
        '/api/organizations/themes/theme-to-delete/',
        expect.objectContaining({ method: 'DELETE' })
      )
    })

    it('clears currentTheme on successful delete', async () => {
      const store = useThemeStore()
      mockAuthStore.access = 'valid-token'
      store.currentTheme = createMockTheme()
      mockFetch.mockResolvedValue(createMockResponse(null, { status: 204 }))

      await store.deleteTheme()

      expect(store.currentTheme).toBeNull()
    })

    it('applies default theme after delete', async () => {
      const store = useThemeStore()
      mockAuthStore.access = 'valid-token'
      store.currentTheme = createMockTheme()
      mockFetch.mockResolvedValue(createMockResponse(null, { status: 204 }))

      await store.deleteTheme()

      expect(mockSetProperty).toHaveBeenCalledWith('--color-primary', DEFAULT_THEME_VALUES.primary_color)
    })

    it('clears preview state on successful delete', async () => {
      const store = useThemeStore()
      mockAuthStore.access = 'valid-token'
      store.currentTheme = createMockTheme()
      store.isPreviewMode = true
      store.previewThemeValues = createMockThemeValues()
      mockFetch.mockResolvedValue(createMockResponse(null, { status: 204 }))

      await store.deleteTheme()

      expect(store.isPreviewMode).toBe(false)
      expect(store.previewThemeValues).toBeNull()
    })

    it('returns true on successful delete', async () => {
      const store = useThemeStore()
      mockAuthStore.access = 'valid-token'
      store.currentTheme = createMockTheme()
      mockFetch.mockResolvedValue(createMockResponse(null, { status: 204 }))

      const result = await store.deleteTheme()

      expect(result).toBe(true)
    })

    it('returns false and sets error on delete failure', async () => {
      const store = useThemeStore()
      mockAuthStore.access = 'valid-token'
      store.currentTheme = createMockTheme()
      mockFetch.mockResolvedValue(createMockErrorResponse(500, 'Server Error'))

      const result = await store.deleteTheme()

      expect(result).toBe(false)
      expect(store.error).toContain('Failed to delete theme')
    })
  })

  // ==========================================================================
  // resetToDefault Action Tests
  // ==========================================================================

  describe('resetToDefault action', () => {
    it('removes custom CSS properties from DOM', () => {
      const store = useThemeStore()

      store.resetToDefault()

      expect(mockRemoveProperty).toHaveBeenCalledWith('--color-primary')
      expect(mockRemoveProperty).toHaveBeenCalledWith('--color-secondary')
    })

    it('applies default theme values to DOM', () => {
      const store = useThemeStore()

      store.resetToDefault()

      expect(mockSetProperty).toHaveBeenCalledWith('--color-primary', DEFAULT_THEME_VALUES.primary_color)
      expect(mockSetProperty).toHaveBeenCalledWith('--color-secondary', DEFAULT_THEME_VALUES.secondary_color)
    })
  })

  // ==========================================================================
  // clearError Action Tests
  // ==========================================================================

  describe('clearError action', () => {
    it('sets error to null', () => {
      const store = useThemeStore()
      store.error = 'Some error message'

      store.clearError()

      expect(store.error).toBeNull()
    })

    it('does nothing when error is already null', () => {
      const store = useThemeStore()
      store.error = null

      store.clearError()

      expect(store.error).toBeNull()
    })
  })

  // ==========================================================================
  // Persistence Configuration Tests
  // ==========================================================================

  describe('persistence configuration', () => {
    it('store has persist option enabled', () => {
      const store = useThemeStore()
      expect(store.$persist).toBeDefined()
    })
  })
})
