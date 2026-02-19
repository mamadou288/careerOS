import { defineStore } from "pinia";

/**
 * Theme configuration interface matching the backend API response
 */
export interface ITheme {
  id: string;
  organization: string;
  organization_name: string;
  logo_url: string | null;
  primary_color: string;
  secondary_color: string;
  accent_color: string | null;
  background_color: string | null;
  text_color: string | null;
  font_family: string;
  heading_font_family: string | null;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

/**
 * Theme values that can be applied to the DOM
 */
export interface IThemeValues {
  primary_color: string;
  secondary_color: string;
  accent_color: string | null;
  background_color: string | null;
  text_color: string | null;
  font_family: string;
  heading_font_family: string | null;
  logo_url: string | null;
}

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
 * Apply theme values to the DOM by setting CSS custom properties
 */
function applyThemeToDOM(theme: IThemeValues): void {
  if (typeof document === "undefined") {
    return;
  }

  const root = document.documentElement;

  // Core color properties
  root.style.setProperty("--color-primary", theme.primary_color);
  root.style.setProperty("--color-secondary", theme.secondary_color);

  // Optional color properties
  if (theme.accent_color) {
    root.style.setProperty("--color-accent", theme.accent_color);
  } else {
    root.style.removeProperty("--color-accent");
  }

  if (theme.background_color) {
    root.style.setProperty("--color-background", theme.background_color);
  } else {
    root.style.removeProperty("--color-background");
  }

  if (theme.text_color) {
    root.style.setProperty("--color-text", theme.text_color);
  } else {
    root.style.removeProperty("--color-text");
  }

  // Typography properties
  root.style.setProperty("--font-family", theme.font_family);
  root.style.setProperty(
    "--font-family-heading",
    theme.heading_font_family || theme.font_family
  );
}

/**
 * Reset theme to default values by removing custom properties
 */
function resetThemeDOM(): void {
  if (typeof document === "undefined") {
    return;
  }

  const root = document.documentElement;
  const properties = [
    "--color-primary",
    "--color-secondary",
    "--color-accent",
    "--color-background",
    "--color-text",
    "--font-family",
    "--font-family-heading",
  ];

  properties.forEach((prop) => root.style.removeProperty(prop));
}

/**
 * Extract theme values from a full theme object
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

export const useThemeStore = defineStore("theme", {
  state: () => {
    return {
      currentTheme: null as ITheme | null,
      isPreviewMode: false,
      previewThemeValues: null as IThemeValues | null,
      originalThemeValues: null as IThemeValues | null,
      isLoading: false,
      error: null as string | null,
    };
  },

  getters: {
    /**
     * Check if a custom theme is configured
     */
    hasCustomTheme: (state): boolean => !!state.currentTheme,

    /**
     * Get the effective theme values (preview or current)
     */
    effectiveThemeValues: (state): IThemeValues => {
      if (state.isPreviewMode && state.previewThemeValues) {
        return state.previewThemeValues;
      }
      if (state.currentTheme) {
        return extractThemeValues(state.currentTheme);
      }
      return { ...DEFAULT_THEME_VALUES };
    },

    /**
     * Get the logo URL from the current theme
     */
    logoUrl: (state): string | null => {
      if (state.isPreviewMode && state.previewThemeValues) {
        return state.previewThemeValues.logo_url;
      }
      return state.currentTheme?.logo_url || null;
    },

    /**
     * Get the primary color
     */
    primaryColor: (state): string => {
      if (state.isPreviewMode && state.previewThemeValues) {
        return state.previewThemeValues.primary_color;
      }
      return state.currentTheme?.primary_color || DEFAULT_THEME_VALUES.primary_color;
    },

    /**
     * Get the secondary color
     */
    secondaryColor: (state): string => {
      if (state.isPreviewMode && state.previewThemeValues) {
        return state.previewThemeValues.secondary_color;
      }
      return state.currentTheme?.secondary_color || DEFAULT_THEME_VALUES.secondary_color;
    },

    /**
     * Get the font family
     */
    fontFamily: (state): string => {
      if (state.isPreviewMode && state.previewThemeValues) {
        return state.previewThemeValues.font_family;
      }
      return state.currentTheme?.font_family || DEFAULT_THEME_VALUES.font_family;
    },

    /**
     * Get default theme values for fallback
     */
    defaultThemeValues: (): IThemeValues => ({ ...DEFAULT_THEME_VALUES }),
  },

  actions: {
    /**
     * Fetch the current organization's theme from the API
     */
    async fetchTheme(): Promise<void> {
      const authStore = useAuthStore();

      if (!authStore.access) {
        this.applyDefaultTheme();
        return;
      }

      this.isLoading = true;
      this.error = null;

      try {
        const response = await fetch("/api/organizations/themes/", {
          method: "GET",
          headers: {
            Authorization: `Bearer ${authStore.access}`,
            "Content-Type": "application/json",
          },
        });

        if (!response.ok) {
          if (response.status === 404) {
            // No theme configured, use defaults
            this.applyDefaultTheme();
            return;
          }
          throw new Error(`Failed to fetch theme: ${response.status}`);
        }

        const data = await response.json();

        // API returns a list, get the first (and should be only) theme for the org
        if (data && Array.isArray(data) && data.length > 0) {
          this.currentTheme = data[0] as ITheme;
          this.applyTheme();
        } else {
          this.applyDefaultTheme();
        }
      } catch (error) {
        this.error = error instanceof Error ? error.message : "Failed to fetch theme";
        this.applyDefaultTheme();
      } finally {
        this.isLoading = false;
      }
    },

    /**
     * Apply the current theme to the DOM
     */
    applyTheme(): void {
      if (this.currentTheme) {
        const themeValues = extractThemeValues(this.currentTheme);
        applyThemeToDOM(themeValues);
      } else {
        this.applyDefaultTheme();
      }
    },

    /**
     * Apply default theme values to the DOM
     */
    applyDefaultTheme(): void {
      applyThemeToDOM(DEFAULT_THEME_VALUES);
    },

    /**
     * Preview theme changes without saving
     * Stores the original values for reverting
     */
    previewTheme(themeValues: Partial<IThemeValues>): void {
      // Store original values if not already in preview mode
      if (!this.isPreviewMode) {
        if (this.currentTheme) {
          this.originalThemeValues = extractThemeValues(this.currentTheme);
        } else {
          this.originalThemeValues = { ...DEFAULT_THEME_VALUES };
        }
      }

      // Create preview values by merging with current/default values
      const baseValues = this.originalThemeValues || { ...DEFAULT_THEME_VALUES };
      this.previewThemeValues = {
        ...baseValues,
        ...themeValues,
      };

      this.isPreviewMode = true;

      // Apply preview to DOM
      applyThemeToDOM(this.previewThemeValues);
    },

    /**
     * Revert preview changes and restore original theme
     */
    revertPreview(): void {
      if (!this.isPreviewMode) {
        return;
      }

      this.isPreviewMode = false;
      this.previewThemeValues = null;

      // Restore original theme
      if (this.originalThemeValues) {
        applyThemeToDOM(this.originalThemeValues);
      } else if (this.currentTheme) {
        this.applyTheme();
      } else {
        this.applyDefaultTheme();
      }

      this.originalThemeValues = null;
    },

    /**
     * Save theme changes to the backend
     */
    async saveTheme(themeData: FormData | Partial<ITheme>): Promise<boolean> {
      const authStore = useAuthStore();

      if (!authStore.access) {
        this.error = "Not authenticated";
        return false;
      }

      this.isLoading = true;
      this.error = null;

      try {
        const isFormData = themeData instanceof FormData;
        const headers: HeadersInit = {
          Authorization: `Bearer ${authStore.access}`,
        };

        // Don't set Content-Type for FormData (browser sets it with boundary)
        if (!isFormData) {
          headers["Content-Type"] = "application/json";
        }

        let url = "/api/organizations/themes/";
        let method = "POST";

        // If we have an existing theme, update it
        if (this.currentTheme?.id) {
          url = `/api/organizations/themes/${this.currentTheme.id}/`;
          method = "PATCH";
        }

        const response = await fetch(url, {
          method,
          headers,
          body: isFormData ? themeData : JSON.stringify(themeData),
        });

        if (!response.ok) {
          const errorData = await response.json().catch(() => null);
          throw new Error(
            errorData?.detail || `Failed to save theme: ${response.status}`
          );
        }

        const savedTheme = await response.json();
        this.currentTheme = savedTheme as ITheme;

        // Exit preview mode and apply saved theme
        this.isPreviewMode = false;
        this.previewThemeValues = null;
        this.originalThemeValues = null;
        this.applyTheme();

        return true;
      } catch (error) {
        this.error = error instanceof Error ? error.message : "Failed to save theme";
        return false;
      } finally {
        this.isLoading = false;
      }
    },

    /**
     * Delete the current theme
     */
    async deleteTheme(): Promise<boolean> {
      const authStore = useAuthStore();

      if (!authStore.access || !this.currentTheme?.id) {
        return false;
      }

      this.isLoading = true;
      this.error = null;

      try {
        const response = await fetch(
          `/api/organizations/themes/${this.currentTheme.id}/`,
          {
            method: "DELETE",
            headers: {
              Authorization: `Bearer ${authStore.access}`,
            },
          }
        );

        if (!response.ok && response.status !== 204) {
          throw new Error(`Failed to delete theme: ${response.status}`);
        }

        this.currentTheme = null;
        this.isPreviewMode = false;
        this.previewThemeValues = null;
        this.originalThemeValues = null;
        this.applyDefaultTheme();

        return true;
      } catch (error) {
        this.error = error instanceof Error ? error.message : "Failed to delete theme";
        return false;
      } finally {
        this.isLoading = false;
      }
    },

    /**
     * Reset the theme DOM to default values
     */
    resetToDefault(): void {
      resetThemeDOM();
      applyThemeToDOM(DEFAULT_THEME_VALUES);
    },

    /**
     * Clear error state
     */
    clearError(): void {
      this.error = null;
    },
  },

  persist: true,
});
