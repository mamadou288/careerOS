import type { ITheme, IThemeValues } from "~/stores/theme";

/**
 * Default theme values used when no custom theme is configured
 */
const DEFAULT_THEME_VALUES: IThemeValues = {
  primary_color: "#3b82f6", // Blue
  secondary_color: "#10b981", // Green
  accent_color: null,
  background_color: null,
  text_color: null,
  font_family: "Inter",
  heading_font_family: null,
  logo_url: null,
};

/**
 * CSS custom property names mapped to theme values
 */
const CSS_PROPERTY_MAP = {
  primary_color: "--color-primary",
  secondary_color: "--color-secondary",
  accent_color: "--color-accent",
  background_color: "--color-background",
  text_color: "--color-text",
  font_family: "--font-family",
  heading_font_family: "--font-family-heading",
} as const;

/**
 * Apply theme values to the DOM by setting CSS custom properties
 * @param theme - Theme values to apply
 */
function applyThemeToDOM(theme: Partial<IThemeValues>): void {
  if (typeof document === "undefined") {
    return;
  }

  const root = document.documentElement;

  // Core color properties
  if (theme.primary_color) {
    root.style.setProperty(CSS_PROPERTY_MAP.primary_color, theme.primary_color);
  }

  if (theme.secondary_color) {
    root.style.setProperty(CSS_PROPERTY_MAP.secondary_color, theme.secondary_color);
  }

  // Optional color properties
  if (theme.accent_color) {
    root.style.setProperty(CSS_PROPERTY_MAP.accent_color, theme.accent_color);
  } else if (theme.accent_color === null) {
    root.style.removeProperty(CSS_PROPERTY_MAP.accent_color);
  }

  if (theme.background_color) {
    root.style.setProperty(CSS_PROPERTY_MAP.background_color, theme.background_color);
  } else if (theme.background_color === null) {
    root.style.removeProperty(CSS_PROPERTY_MAP.background_color);
  }

  if (theme.text_color) {
    root.style.setProperty(CSS_PROPERTY_MAP.text_color, theme.text_color);
  } else if (theme.text_color === null) {
    root.style.removeProperty(CSS_PROPERTY_MAP.text_color);
  }

  // Typography properties
  if (theme.font_family) {
    root.style.setProperty(CSS_PROPERTY_MAP.font_family, theme.font_family);
  }

  if (theme.heading_font_family) {
    root.style.setProperty(CSS_PROPERTY_MAP.heading_font_family, theme.heading_font_family);
  } else if (theme.font_family) {
    // Fall back to main font family if no heading font specified
    root.style.setProperty(CSS_PROPERTY_MAP.heading_font_family, theme.font_family);
  }
}

/**
 * Reset all theme CSS custom properties to default values
 */
function resetToDefault(): void {
  if (typeof document === "undefined") {
    return;
  }

  const root = document.documentElement;

  // Remove all custom properties first
  Object.values(CSS_PROPERTY_MAP).forEach((prop) => {
    root.style.removeProperty(prop);
  });

  // Apply default theme values
  applyThemeToDOM(DEFAULT_THEME_VALUES);
}

/**
 * Remove all theme CSS custom properties
 */
function clearThemeFromDOM(): void {
  if (typeof document === "undefined") {
    return;
  }

  const root = document.documentElement;
  Object.values(CSS_PROPERTY_MAP).forEach((prop) => {
    root.style.removeProperty(prop);
  });
}

/**
 * Get the current value of a CSS custom property
 * @param property - CSS property name (e.g., "--color-primary")
 * @returns The current value or empty string if not set
 */
function getCSSPropertyValue(property: string): string {
  if (typeof document === "undefined") {
    return "";
  }

  return getComputedStyle(document.documentElement).getPropertyValue(property).trim();
}

/**
 * Extract theme values from a full ITheme object
 * @param theme - Full theme object from API
 * @returns Extracted theme values for DOM application
 */
function extractThemeValues(theme: ITheme): IThemeValues {
  return {
    primary_color: theme.primary_color,
    secondary_color: theme.secondary_color,
    accent_color: theme.accent_color,
    background_color: theme.background_color,
    text_color: theme.text_color,
    font_family: theme.font_family,
    heading_font_family: theme.heading_font_family,
    logo_url: theme.logo_url,
  };
}

/**
 * Composable for managing CSS custom properties for theming
 *
 * Provides functions to apply, reset, and read theme CSS custom properties
 * from the DOM. Works in conjunction with the theme Pinia store.
 *
 * @example
 * ```ts
 * const { applyTheme, resetTheme, themeStore } = useTheme();
 *
 * // Apply custom theme values
 * applyTheme({ primary_color: '#ff0000', secondary_color: '#00ff00' });
 *
 * // Reset to default theme
 * resetTheme();
 *
 * // Access store for full theme management
 * await themeStore.fetchTheme();
 * ```
 */
export const useTheme = () => {
  const themeStore = useThemeStore();

  /**
   * Apply theme values to the DOM
   * @param theme - Partial theme values to apply
   */
  const applyTheme = (theme: Partial<IThemeValues>): void => {
    applyThemeToDOM(theme);
  };

  /**
   * Reset theme to default values
   */
  const resetTheme = (): void => {
    resetToDefault();
  };

  /**
   * Clear all theme CSS properties from the DOM
   */
  const clearTheme = (): void => {
    clearThemeFromDOM();
  };

  /**
   * Initialize theme on app startup
   * Fetches theme from API and applies to DOM
   */
  const initializeTheme = async (): Promise<void> => {
    await themeStore.fetchTheme();
  };

  /**
   * Apply the current theme from the store to the DOM
   */
  const applyCurrentTheme = (): void => {
    const effectiveTheme = themeStore.effectiveThemeValues;
    applyThemeToDOM(effectiveTheme);
  };

  /**
   * Get the current primary color from CSS
   */
  const getCurrentPrimaryColor = (): string => {
    return getCSSPropertyValue(CSS_PROPERTY_MAP.primary_color) || DEFAULT_THEME_VALUES.primary_color;
  };

  /**
   * Get the current secondary color from CSS
   */
  const getCurrentSecondaryColor = (): string => {
    return getCSSPropertyValue(CSS_PROPERTY_MAP.secondary_color) || DEFAULT_THEME_VALUES.secondary_color;
  };

  /**
   * Get the current font family from CSS
   */
  const getCurrentFontFamily = (): string => {
    return getCSSPropertyValue(CSS_PROPERTY_MAP.font_family) || DEFAULT_THEME_VALUES.font_family;
  };

  /**
   * Check if a custom theme is currently applied
   */
  const hasCustomTheme = computed(() => themeStore.hasCustomTheme);

  /**
   * Check if currently in preview mode
   */
  const isPreviewMode = computed(() => themeStore.isPreviewMode);

  /**
   * Get the current logo URL
   */
  const logoUrl = computed(() => themeStore.logoUrl);

  /**
   * Get the effective theme values (preview or current)
   */
  const effectiveThemeValues = computed(() => themeStore.effectiveThemeValues);

  /**
   * Loading state from the store
   */
  const isLoading = computed(() => themeStore.isLoading);

  /**
   * Error state from the store
   */
  const error = computed(() => themeStore.error);

  return {
    // Core theme application functions
    applyTheme,
    resetTheme,
    clearTheme,
    initializeTheme,
    applyCurrentTheme,

    // CSS property readers
    getCurrentPrimaryColor,
    getCurrentSecondaryColor,
    getCurrentFontFamily,

    // Computed state from store
    hasCustomTheme,
    isPreviewMode,
    logoUrl,
    effectiveThemeValues,
    isLoading,
    error,

    // Store reference for advanced usage
    themeStore,

    // Utilities
    extractThemeValues,
    defaultThemeValues: DEFAULT_THEME_VALUES,
    cssPropertyMap: CSS_PROPERTY_MAP,
  };
};
