/**
 * useTheme Composable Tests
 *
 * Tests for the theming composable including:
 * - Applying theme values to DOM via CSS custom properties
 * - Resetting theme to default values
 * - Clearing theme from DOM
 * - Reading current CSS property values
 * - Integration with theme store computed properties
 * - SSR safety (document undefined handling)
 *
 * @see useTheme.ts
 */

import { describe, it, expect, beforeEach, vi, afterEach } from 'vitest'
import { useTheme } from './useTheme'
import { resetAllMocks } from '~/test/setup'
import type { IThemeValues, ITheme } from '~/stores/theme'

// ============================================================================
// Test Data Fixtures
// ============================================================================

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

/**
 * Sample partial theme values for testing
 */
const createPartialThemeValues = (overrides: Partial<IThemeValues> = {}): Partial<IThemeValues> => ({
  primary_color: '#ff5500',
  secondary_color: '#00ff55',
  ...overrides,
})

/**
 * Sample full theme object from API
 */
const createMockTheme = (overrides: Partial<ITheme> = {}): ITheme => ({
  id: 'theme-123',
  organization: 'org-456',
  organization_name: 'Test Organization',
  logo_url: 'https://example.com/logo.png',
  primary_color: '#3b82f6',
  secondary_color: '#10b981',
  accent_color: '#f59e0b',
  background_color: '#f3f4f6',
  text_color: '#1f2937',
  font_family: 'Inter',
  heading_font_family: 'Poppins',
  is_active: true,
  created_at: '2024-01-01T00:00:00Z',
  updated_at: '2024-01-01T00:00:00Z',
  ...overrides,
})

/**
 * Default theme values expected by the composable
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

// ============================================================================
// Mock Setup
// ============================================================================

/**
 * Mock theme store state and methods
 */
const createMockThemeStore = (overrides: Record<string, unknown> = {}) => ({
  currentTheme: null as ITheme | null,
  isPreviewMode: false,
  previewThemeValues: null as IThemeValues | null,
  isLoading: false,
  error: null as string | null,
  effectiveThemeValues: DEFAULT_THEME_VALUES,
  hasCustomTheme: false,
  logoUrl: null as string | null,
  fetchTheme: vi.fn().mockResolvedValue(undefined),
  applyTheme: vi.fn(),
  applyDefaultTheme: vi.fn(),
  previewTheme: vi.fn(),
  revertPreview: vi.fn(),
  saveTheme: vi.fn().mockResolvedValue(true),
  deleteTheme: vi.fn().mockResolvedValue(true),
  resetToDefault: vi.fn(),
  clearError: vi.fn(),
  ...overrides,
})

let mockThemeStore: ReturnType<typeof createMockThemeStore>

// Mock useThemeStore before tests
vi.stubGlobal('useThemeStore', () => mockThemeStore)

// ============================================================================
// DOM Mock Helpers
// ============================================================================

/**
 * Mock CSS properties storage
 */
let mockCSSProperties: Map<string, string>

/**
 * Create mock document.documentElement.style
 */
const createMockStyle = () => ({
  setProperty: vi.fn((name: string, value: string) => {
    mockCSSProperties.set(name, value)
  }),
  removeProperty: vi.fn((name: string) => {
    mockCSSProperties.delete(name)
  }),
  getPropertyValue: vi.fn((name: string) => mockCSSProperties.get(name) || ''),
})

let mockStyle: ReturnType<typeof createMockStyle>

/**
 * Mock getComputedStyle
 */
const createMockGetComputedStyle = () => ({
  getPropertyValue: (name: string) => mockCSSProperties.get(name) || '',
})

// ============================================================================
// Test Suite
// ============================================================================

describe('useTheme Composable', () => {
  beforeEach(() => {
    // Reset all mocks
    resetAllMocks()
    vi.clearAllMocks()

    // Reset CSS properties storage
    mockCSSProperties = new Map()

    // Create fresh mocks
    mockThemeStore = createMockThemeStore()
    mockStyle = createMockStyle()

    // Mock document.documentElement
    vi.stubGlobal('document', {
      documentElement: {
        style: mockStyle,
      },
    })

    // Mock getComputedStyle
    vi.stubGlobal('getComputedStyle', () => createMockGetComputedStyle())
  })

  afterEach(() => {
    vi.restoreAllMocks()
    vi.unstubAllGlobals()
  })

  // ==========================================================================
  // Basic Composable Tests
  // ==========================================================================

  describe('composable initialization', () => {
    it('returns all expected properties and methods', () => {
      const theme = useTheme()

      // Core theme application functions
      expect(typeof theme.applyTheme).toBe('function')
      expect(typeof theme.resetTheme).toBe('function')
      expect(typeof theme.clearTheme).toBe('function')
      expect(typeof theme.initializeTheme).toBe('function')
      expect(typeof theme.applyCurrentTheme).toBe('function')

      // CSS property readers
      expect(typeof theme.getCurrentPrimaryColor).toBe('function')
      expect(typeof theme.getCurrentSecondaryColor).toBe('function')
      expect(typeof theme.getCurrentFontFamily).toBe('function')

      // Computed state from store
      expect(theme.hasCustomTheme).toBeDefined()
      expect(theme.isPreviewMode).toBeDefined()
      expect(theme.logoUrl).toBeDefined()
      expect(theme.effectiveThemeValues).toBeDefined()
      expect(theme.isLoading).toBeDefined()
      expect(theme.error).toBeDefined()

      // Store reference
      expect(theme.themeStore).toBeDefined()

      // Utilities
      expect(typeof theme.extractThemeValues).toBe('function')
      expect(theme.defaultThemeValues).toBeDefined()
      expect(theme.cssPropertyMap).toBeDefined()
    })

    it('provides access to the theme store', () => {
      const { themeStore } = useTheme()

      expect(themeStore).toBe(mockThemeStore)
    })

    it('exports default theme values', () => {
      const { defaultThemeValues } = useTheme()

      expect(defaultThemeValues.primary_color).toBe('#3b82f6')
      expect(defaultThemeValues.secondary_color).toBe('#10b981')
      expect(defaultThemeValues.font_family).toBe('Inter')
    })

    it('exports CSS property map', () => {
      const { cssPropertyMap } = useTheme()

      expect(cssPropertyMap.primary_color).toBe('--color-primary')
      expect(cssPropertyMap.secondary_color).toBe('--color-secondary')
      expect(cssPropertyMap.accent_color).toBe('--color-accent')
      expect(cssPropertyMap.background_color).toBe('--color-background')
      expect(cssPropertyMap.text_color).toBe('--color-text')
      expect(cssPropertyMap.font_family).toBe('--font-family')
      expect(cssPropertyMap.heading_font_family).toBe('--font-family-heading')
    })
  })

  // ==========================================================================
  // applyTheme Tests
  // ==========================================================================

  describe('applyTheme', () => {
    it('sets primary color CSS custom property', () => {
      const { applyTheme } = useTheme()

      applyTheme({ primary_color: '#ff0000' })

      expect(mockStyle.setProperty).toHaveBeenCalledWith('--color-primary', '#ff0000')
    })

    it('sets secondary color CSS custom property', () => {
      const { applyTheme } = useTheme()

      applyTheme({ secondary_color: '#00ff00' })

      expect(mockStyle.setProperty).toHaveBeenCalledWith('--color-secondary', '#00ff00')
    })

    it('sets accent color CSS custom property', () => {
      const { applyTheme } = useTheme()

      applyTheme({ accent_color: '#0000ff' })

      expect(mockStyle.setProperty).toHaveBeenCalledWith('--color-accent', '#0000ff')
    })

    it('removes accent color CSS property when null', () => {
      const { applyTheme } = useTheme()

      applyTheme({ accent_color: null })

      expect(mockStyle.removeProperty).toHaveBeenCalledWith('--color-accent')
    })

    it('sets background color CSS custom property', () => {
      const { applyTheme } = useTheme()

      applyTheme({ background_color: '#ffffff' })

      expect(mockStyle.setProperty).toHaveBeenCalledWith('--color-background', '#ffffff')
    })

    it('removes background color CSS property when null', () => {
      const { applyTheme } = useTheme()

      applyTheme({ background_color: null })

      expect(mockStyle.removeProperty).toHaveBeenCalledWith('--color-background')
    })

    it('sets text color CSS custom property', () => {
      const { applyTheme } = useTheme()

      applyTheme({ text_color: '#000000' })

      expect(mockStyle.setProperty).toHaveBeenCalledWith('--color-text', '#000000')
    })

    it('removes text color CSS property when null', () => {
      const { applyTheme } = useTheme()

      applyTheme({ text_color: null })

      expect(mockStyle.removeProperty).toHaveBeenCalledWith('--color-text')
    })

    it('sets font family CSS custom property', () => {
      const { applyTheme } = useTheme()

      applyTheme({ font_family: 'Roboto' })

      expect(mockStyle.setProperty).toHaveBeenCalledWith('--font-family', 'Roboto')
    })

    it('sets heading font family CSS custom property', () => {
      const { applyTheme } = useTheme()

      applyTheme({ heading_font_family: 'Montserrat' })

      expect(mockStyle.setProperty).toHaveBeenCalledWith('--font-family-heading', 'Montserrat')
    })

    it('falls back to font_family for heading when heading_font_family is not set', () => {
      const { applyTheme } = useTheme()

      applyTheme({ font_family: 'Roboto' })

      expect(mockStyle.setProperty).toHaveBeenCalledWith('--font-family', 'Roboto')
      expect(mockStyle.setProperty).toHaveBeenCalledWith('--font-family-heading', 'Roboto')
    })

    it('applies multiple theme values at once', () => {
      const { applyTheme } = useTheme()
      const themeValues = createMockThemeValues()

      applyTheme(themeValues)

      expect(mockStyle.setProperty).toHaveBeenCalledWith('--color-primary', '#ff0000')
      expect(mockStyle.setProperty).toHaveBeenCalledWith('--color-secondary', '#00ff00')
      expect(mockStyle.setProperty).toHaveBeenCalledWith('--color-accent', '#0000ff')
      expect(mockStyle.setProperty).toHaveBeenCalledWith('--color-background', '#ffffff')
      expect(mockStyle.setProperty).toHaveBeenCalledWith('--color-text', '#000000')
      expect(mockStyle.setProperty).toHaveBeenCalledWith('--font-family', 'Roboto')
      expect(mockStyle.setProperty).toHaveBeenCalledWith('--font-family-heading', 'Montserrat')
    })

    it('handles partial theme values', () => {
      const { applyTheme } = useTheme()

      applyTheme(createPartialThemeValues())

      expect(mockStyle.setProperty).toHaveBeenCalledWith('--color-primary', '#ff5500')
      expect(mockStyle.setProperty).toHaveBeenCalledWith('--color-secondary', '#00ff55')
    })
  })

  // ==========================================================================
  // resetTheme Tests
  // ==========================================================================

  describe('resetTheme', () => {
    it('removes all custom CSS properties', () => {
      const { resetTheme } = useTheme()

      resetTheme()

      expect(mockStyle.removeProperty).toHaveBeenCalledWith('--color-primary')
      expect(mockStyle.removeProperty).toHaveBeenCalledWith('--color-secondary')
      expect(mockStyle.removeProperty).toHaveBeenCalledWith('--color-accent')
      expect(mockStyle.removeProperty).toHaveBeenCalledWith('--color-background')
      expect(mockStyle.removeProperty).toHaveBeenCalledWith('--color-text')
      expect(mockStyle.removeProperty).toHaveBeenCalledWith('--font-family')
      expect(mockStyle.removeProperty).toHaveBeenCalledWith('--font-family-heading')
    })

    it('applies default theme values after removing properties', () => {
      const { resetTheme } = useTheme()

      resetTheme()

      // Should apply default values after removing
      expect(mockStyle.setProperty).toHaveBeenCalledWith('--color-primary', '#3b82f6')
      expect(mockStyle.setProperty).toHaveBeenCalledWith('--color-secondary', '#10b981')
      expect(mockStyle.setProperty).toHaveBeenCalledWith('--font-family', 'Inter')
    })
  })

  // ==========================================================================
  // clearTheme Tests
  // ==========================================================================

  describe('clearTheme', () => {
    it('removes all theme CSS properties from the DOM', () => {
      const { clearTheme } = useTheme()

      clearTheme()

      expect(mockStyle.removeProperty).toHaveBeenCalledWith('--color-primary')
      expect(mockStyle.removeProperty).toHaveBeenCalledWith('--color-secondary')
      expect(mockStyle.removeProperty).toHaveBeenCalledWith('--color-accent')
      expect(mockStyle.removeProperty).toHaveBeenCalledWith('--color-background')
      expect(mockStyle.removeProperty).toHaveBeenCalledWith('--color-text')
      expect(mockStyle.removeProperty).toHaveBeenCalledWith('--font-family')
      expect(mockStyle.removeProperty).toHaveBeenCalledWith('--font-family-heading')
    })

    it('does not apply default values (unlike resetTheme)', () => {
      const { clearTheme } = useTheme()

      clearTheme()

      // clearTheme should only remove, not apply defaults
      expect(mockStyle.setProperty).not.toHaveBeenCalled()
    })
  })

  // ==========================================================================
  // initializeTheme Tests
  // ==========================================================================

  describe('initializeTheme', () => {
    it('calls themeStore.fetchTheme', async () => {
      const { initializeTheme } = useTheme()

      await initializeTheme()

      expect(mockThemeStore.fetchTheme).toHaveBeenCalled()
    })

    it('awaits fetchTheme completion', async () => {
      let resolved = false
      mockThemeStore.fetchTheme = vi.fn().mockImplementation(async () => {
        await new Promise((resolve) => setTimeout(resolve, 10))
        resolved = true
      })

      const { initializeTheme } = useTheme()
      const promise = initializeTheme()

      expect(resolved).toBe(false)
      await promise
      expect(resolved).toBe(true)
    })
  })

  // ==========================================================================
  // applyCurrentTheme Tests
  // ==========================================================================

  describe('applyCurrentTheme', () => {
    it('applies effective theme values from store to DOM', () => {
      const customValues = createMockThemeValues()
      mockThemeStore = createMockThemeStore({
        effectiveThemeValues: customValues,
      })

      const { applyCurrentTheme } = useTheme()
      applyCurrentTheme()

      expect(mockStyle.setProperty).toHaveBeenCalledWith('--color-primary', '#ff0000')
      expect(mockStyle.setProperty).toHaveBeenCalledWith('--color-secondary', '#00ff00')
    })

    it('applies default values when no custom theme is set', () => {
      mockThemeStore = createMockThemeStore({
        effectiveThemeValues: DEFAULT_THEME_VALUES,
      })

      const { applyCurrentTheme } = useTheme()
      applyCurrentTheme()

      expect(mockStyle.setProperty).toHaveBeenCalledWith('--color-primary', '#3b82f6')
      expect(mockStyle.setProperty).toHaveBeenCalledWith('--color-secondary', '#10b981')
    })
  })

  // ==========================================================================
  // CSS Property Reader Tests
  // ==========================================================================

  describe('getCurrentPrimaryColor', () => {
    it('returns the current primary color from CSS', () => {
      mockCSSProperties.set('--color-primary', '#ff0000')

      const { getCurrentPrimaryColor } = useTheme()
      const result = getCurrentPrimaryColor()

      expect(result).toBe('#ff0000')
    })

    it('returns default primary color when not set', () => {
      const { getCurrentPrimaryColor } = useTheme()
      const result = getCurrentPrimaryColor()

      expect(result).toBe('#3b82f6')
    })
  })

  describe('getCurrentSecondaryColor', () => {
    it('returns the current secondary color from CSS', () => {
      mockCSSProperties.set('--color-secondary', '#00ff00')

      const { getCurrentSecondaryColor } = useTheme()
      const result = getCurrentSecondaryColor()

      expect(result).toBe('#00ff00')
    })

    it('returns default secondary color when not set', () => {
      const { getCurrentSecondaryColor } = useTheme()
      const result = getCurrentSecondaryColor()

      expect(result).toBe('#10b981')
    })
  })

  describe('getCurrentFontFamily', () => {
    it('returns the current font family from CSS', () => {
      mockCSSProperties.set('--font-family', 'Roboto')

      const { getCurrentFontFamily } = useTheme()
      const result = getCurrentFontFamily()

      expect(result).toBe('Roboto')
    })

    it('returns default font family when not set', () => {
      const { getCurrentFontFamily } = useTheme()
      const result = getCurrentFontFamily()

      expect(result).toBe('Inter')
    })
  })

  // ==========================================================================
  // Computed State Tests
  // ==========================================================================

  describe('computed state from store', () => {
    it('hasCustomTheme reflects store state', () => {
      mockThemeStore = createMockThemeStore({
        hasCustomTheme: true,
      })

      const { hasCustomTheme } = useTheme()

      expect(hasCustomTheme.value).toBe(true)
    })

    it('isPreviewMode reflects store state', () => {
      mockThemeStore = createMockThemeStore({
        isPreviewMode: true,
      })

      const { isPreviewMode } = useTheme()

      expect(isPreviewMode.value).toBe(true)
    })

    it('logoUrl reflects store state', () => {
      mockThemeStore = createMockThemeStore({
        logoUrl: 'https://example.com/logo.png',
      })

      const { logoUrl } = useTheme()

      expect(logoUrl.value).toBe('https://example.com/logo.png')
    })

    it('effectiveThemeValues reflects store state', () => {
      const customValues = createMockThemeValues()
      mockThemeStore = createMockThemeStore({
        effectiveThemeValues: customValues,
      })

      const { effectiveThemeValues } = useTheme()

      expect(effectiveThemeValues.value).toEqual(customValues)
    })

    it('isLoading reflects store state', () => {
      mockThemeStore = createMockThemeStore({
        isLoading: true,
      })

      const { isLoading } = useTheme()

      expect(isLoading.value).toBe(true)
    })

    it('error reflects store state', () => {
      mockThemeStore = createMockThemeStore({
        error: 'Failed to fetch theme',
      })

      const { error } = useTheme()

      expect(error.value).toBe('Failed to fetch theme')
    })
  })

  // ==========================================================================
  // extractThemeValues Tests
  // ==========================================================================

  describe('extractThemeValues', () => {
    it('extracts theme values from a full theme object', () => {
      const { extractThemeValues } = useTheme()
      const fullTheme = createMockTheme()

      const result = extractThemeValues(fullTheme)

      expect(result).toEqual({
        primary_color: '#3b82f6',
        secondary_color: '#10b981',
        accent_color: '#f59e0b',
        background_color: '#f3f4f6',
        text_color: '#1f2937',
        font_family: 'Inter',
        heading_font_family: 'Poppins',
        logo_url: 'https://example.com/logo.png',
      })
    })

    it('preserves null values for optional fields', () => {
      const { extractThemeValues } = useTheme()
      const themeWithNulls = createMockTheme({
        accent_color: null,
        background_color: null,
        text_color: null,
        heading_font_family: null,
        logo_url: null,
      })

      const result = extractThemeValues(themeWithNulls)

      expect(result.accent_color).toBeNull()
      expect(result.background_color).toBeNull()
      expect(result.text_color).toBeNull()
      expect(result.heading_font_family).toBeNull()
      expect(result.logo_url).toBeNull()
    })
  })

  // ==========================================================================
  // SSR Safety Tests
  // ==========================================================================

  describe('SSR safety', () => {
    it('applyTheme does nothing when document is undefined', () => {
      vi.stubGlobal('document', undefined)

      const { applyTheme } = useTheme()

      // Should not throw
      expect(() => applyTheme({ primary_color: '#ff0000' })).not.toThrow()
    })

    it('resetTheme does nothing when document is undefined', () => {
      vi.stubGlobal('document', undefined)

      const { resetTheme } = useTheme()

      // Should not throw
      expect(() => resetTheme()).not.toThrow()
    })

    it('clearTheme does nothing when document is undefined', () => {
      vi.stubGlobal('document', undefined)

      const { clearTheme } = useTheme()

      // Should not throw
      expect(() => clearTheme()).not.toThrow()
    })

    it('getCurrentPrimaryColor returns empty string when document is undefined', () => {
      vi.stubGlobal('document', undefined)

      const { getCurrentPrimaryColor } = useTheme()
      const result = getCurrentPrimaryColor()

      // Returns default since getCSSPropertyValue returns empty string
      expect(result).toBe('#3b82f6')
    })

    it('getCurrentSecondaryColor returns empty string when document is undefined', () => {
      vi.stubGlobal('document', undefined)

      const { getCurrentSecondaryColor } = useTheme()
      const result = getCurrentSecondaryColor()

      // Returns default since getCSSPropertyValue returns empty string
      expect(result).toBe('#10b981')
    })

    it('getCurrentFontFamily returns empty string when document is undefined', () => {
      vi.stubGlobal('document', undefined)

      const { getCurrentFontFamily } = useTheme()
      const result = getCurrentFontFamily()

      // Returns default since getCSSPropertyValue returns empty string
      expect(result).toBe('Inter')
    })
  })

  // ==========================================================================
  // Edge Cases
  // ==========================================================================

  describe('edge cases', () => {
    it('handles empty theme object', () => {
      const { applyTheme } = useTheme()

      // Should not throw
      expect(() => applyTheme({})).not.toThrow()
    })

    it('handles theme with only required fields', () => {
      const { applyTheme } = useTheme()
      const minimalTheme: Partial<IThemeValues> = {
        primary_color: '#ff0000',
        secondary_color: '#00ff00',
      }

      applyTheme(minimalTheme)

      expect(mockStyle.setProperty).toHaveBeenCalledWith('--color-primary', '#ff0000')
      expect(mockStyle.setProperty).toHaveBeenCalledWith('--color-secondary', '#00ff00')
    })

    it('handles special characters in color values', () => {
      const { applyTheme } = useTheme()

      applyTheme({ primary_color: 'rgb(255, 0, 0)' })

      expect(mockStyle.setProperty).toHaveBeenCalledWith('--color-primary', 'rgb(255, 0, 0)')
    })

    it('handles font family with spaces', () => {
      const { applyTheme } = useTheme()

      applyTheme({ font_family: 'Open Sans' })

      expect(mockStyle.setProperty).toHaveBeenCalledWith('--font-family', 'Open Sans')
    })

    it('handles multiple font families', () => {
      const { applyTheme } = useTheme()

      applyTheme({ font_family: '"Open Sans", sans-serif' })

      expect(mockStyle.setProperty).toHaveBeenCalledWith('--font-family', '"Open Sans", sans-serif')
    })
  })
})
