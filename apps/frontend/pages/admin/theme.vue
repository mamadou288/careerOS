<template>
  <div class="max-w-4xl mx-auto">
    <!-- Page Header -->
    <div class="mb-8">
      <h1 class="text-3xl font-bold text-neutral-900 dark:text-white">
        Theme Settings
      </h1>
      <p class="mt-2 text-neutral-600 dark:text-neutral-400">
        Customize your organization's branding with custom colors, logo, and fonts
      </p>
    </div>

    <!-- Theme Preview Banner -->
    <div
      v-if="themeStore.isPreviewMode"
      class="mb-6 p-4 bg-amber-50 dark:bg-amber-900/20 border border-amber-200 dark:border-amber-800 rounded-lg flex items-center justify-between"
    >
      <div class="flex items-center gap-3">
        <Icon
          name="i-heroicons-eye-20-solid"
          class="w-5 h-5 text-amber-600 dark:text-amber-400"
        />
        <span class="text-amber-800 dark:text-amber-200">
          Preview mode - Changes are not saved yet
        </span>
      </div>
      <CDButton
        variant="ghost"
        color="warning"
        size="sm"
        @click="handleRevertPreview"
      >
        <Icon name="i-heroicons-x-mark-20-solid" class="w-4 h-4 mr-1" />
        Exit Preview
      </CDButton>
    </div>

    <!-- Error Message -->
    <div
      v-if="themeStore.error"
      class="mb-6 p-4 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg"
    >
      <div class="flex items-center gap-3">
        <Icon
          name="i-heroicons-exclamation-circle-20-solid"
          class="w-5 h-5 text-red-600 dark:text-red-400"
        />
        <span class="text-red-800 dark:text-red-200">
          {{ themeStore.error }}
        </span>
      </div>
    </div>

    <!-- Theme Form -->
    <form @submit.prevent="handleSave" class="space-y-8">
      <!-- Logo Upload Section -->
      <div
        class="bg-white dark:bg-neutral-800 rounded-lg shadow-lg p-6 space-y-6"
      >
        <div class="flex items-center gap-3 mb-4">
          <Icon
            name="i-heroicons-photo-20-solid"
            class="w-5 h-5 text-neutral-500"
          />
          <h2 class="text-xl font-semibold text-neutral-900 dark:text-white">
            Logo
          </h2>
        </div>

        <div class="flex flex-col md:flex-row gap-6">
          <!-- Current Logo Preview -->
          <div class="flex-shrink-0">
            <div
              class="w-32 h-32 border-2 border-dashed border-neutral-300 dark:border-neutral-600 rounded-lg flex items-center justify-center bg-neutral-50 dark:bg-neutral-900"
            >
              <img
                v-if="currentLogoPreview"
                :src="currentLogoPreview"
                alt="Organization logo"
                class="max-w-full max-h-full object-contain rounded"
              />
              <Icon
                v-else
                name="i-heroicons-building-office-20-solid"
                class="w-12 h-12 text-neutral-400"
              />
            </div>
          </div>

          <!-- Upload Controls -->
          <div class="flex-1 space-y-4">
            <p class="text-sm text-neutral-600 dark:text-neutral-400">
              Upload your organization's logo. Supported formats: PNG, JPG, SVG.
              Maximum size: 5MB.
            </p>

            <div class="flex flex-wrap gap-3">
              <label
                class="inline-flex items-center px-4 py-2 bg-primary-600 hover:bg-primary-700 text-white rounded-lg cursor-pointer transition-colors"
              >
                <Icon
                  name="i-heroicons-arrow-up-tray-20-solid"
                  class="w-4 h-4 mr-2"
                />
                Upload Logo
                <input
                  type="file"
                  accept="image/png,image/jpeg,image/svg+xml"
                  class="hidden"
                  @change="handleLogoUpload"
                />
              </label>

              <CDButton
                v-if="currentLogoPreview"
                type="button"
                variant="outline"
                color="error"
                @click="handleRemoveLogo"
              >
                <Icon name="i-heroicons-trash-20-solid" class="w-4 h-4 mr-2" />
                Remove Logo
              </CDButton>
            </div>

            <p v-if="logoError" class="text-sm text-red-600 dark:text-red-400">
              {{ logoError }}
            </p>
          </div>
        </div>
      </div>

      <!-- Colors Section -->
      <div
        class="bg-white dark:bg-neutral-800 rounded-lg shadow-lg p-6 space-y-6"
      >
        <div class="flex items-center gap-3 mb-4">
          <Icon
            name="i-heroicons-swatch-20-solid"
            class="w-5 h-5 text-neutral-500"
          />
          <h2 class="text-xl font-semibold text-neutral-900 dark:text-white">
            Colors
          </h2>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
          <!-- Primary Color -->
          <div class="space-y-2">
            <label
              class="block text-sm font-medium text-neutral-700 dark:text-neutral-300"
            >
              Primary Color <span class="text-red-500">*</span>
            </label>
            <div class="flex items-center gap-3">
              <div class="relative">
                <input
                  type="color"
                  v-model="formData.primary_color"
                  class="w-12 h-10 rounded cursor-pointer border border-neutral-300 dark:border-neutral-600"
                  @input="handleColorChange"
                />
              </div>
              <CDInput
                v-model="formData.primary_color"
                placeholder="#3b82f6"
                class="flex-1"
                maxlength="7"
                @input="handleColorChange"
              />
            </div>
            <p class="text-xs text-neutral-500">
              Used for buttons, links, and primary actions
            </p>
          </div>

          <!-- Secondary Color -->
          <div class="space-y-2">
            <label
              class="block text-sm font-medium text-neutral-700 dark:text-neutral-300"
            >
              Secondary Color <span class="text-red-500">*</span>
            </label>
            <div class="flex items-center gap-3">
              <div class="relative">
                <input
                  type="color"
                  v-model="formData.secondary_color"
                  class="w-12 h-10 rounded cursor-pointer border border-neutral-300 dark:border-neutral-600"
                  @input="handleColorChange"
                />
              </div>
              <CDInput
                v-model="formData.secondary_color"
                placeholder="#10b981"
                class="flex-1"
                maxlength="7"
                @input="handleColorChange"
              />
            </div>
            <p class="text-xs text-neutral-500">
              Used for secondary actions and accents
            </p>
          </div>

          <!-- Accent Color -->
          <div class="space-y-2">
            <label
              class="block text-sm font-medium text-neutral-700 dark:text-neutral-300"
            >
              Accent Color
            </label>
            <div class="flex items-center gap-3">
              <div class="relative">
                <input
                  type="color"
                  v-model="accentColorDisplay"
                  class="w-12 h-10 rounded cursor-pointer border border-neutral-300 dark:border-neutral-600"
                  @input="handleAccentColorInput"
                />
              </div>
              <CDInput
                v-model="formData.accent_color"
                placeholder="#f59e0b"
                class="flex-1"
                maxlength="7"
                @input="handleColorChange"
              />
            </div>
            <p class="text-xs text-neutral-500">
              Used for highlights and notifications
            </p>
          </div>

          <!-- Background Color -->
          <div class="space-y-2">
            <label
              class="block text-sm font-medium text-neutral-700 dark:text-neutral-300"
            >
              Background Color
            </label>
            <div class="flex items-center gap-3">
              <div class="relative">
                <input
                  type="color"
                  v-model="backgroundColorDisplay"
                  class="w-12 h-10 rounded cursor-pointer border border-neutral-300 dark:border-neutral-600"
                  @input="handleBackgroundColorInput"
                />
              </div>
              <CDInput
                v-model="formData.background_color"
                placeholder="#f8fafc"
                class="flex-1"
                maxlength="7"
                @input="handleColorChange"
              />
            </div>
            <p class="text-xs text-neutral-500">
              Main background color for pages
            </p>
          </div>

          <!-- Text Color -->
          <div class="space-y-2">
            <label
              class="block text-sm font-medium text-neutral-700 dark:text-neutral-300"
            >
              Text Color
            </label>
            <div class="flex items-center gap-3">
              <div class="relative">
                <input
                  type="color"
                  v-model="textColorDisplay"
                  class="w-12 h-10 rounded cursor-pointer border border-neutral-300 dark:border-neutral-600"
                  @input="handleTextColorInput"
                />
              </div>
              <CDInput
                v-model="formData.text_color"
                placeholder="#1e293b"
                class="flex-1"
                maxlength="7"
                @input="handleColorChange"
              />
            </div>
            <p class="text-xs text-neutral-500">Primary text color</p>
          </div>
        </div>
      </div>

      <!-- Typography Section -->
      <div
        class="bg-white dark:bg-neutral-800 rounded-lg shadow-lg p-6 space-y-6"
      >
        <div class="flex items-center gap-3 mb-4">
          <Icon
            name="i-heroicons-language-20-solid"
            class="w-5 h-5 text-neutral-500"
          />
          <h2 class="text-xl font-semibold text-neutral-900 dark:text-white">
            Typography
          </h2>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
          <!-- Body Font -->
          <div>
            <CDSelect
              v-model="formData.font_family"
              label="Body Font"
              :items="fontOptions"
              required
              @update:model-value="handleFontChange"
            />
            <p class="text-xs text-neutral-500 mt-1">
              Used for body text and paragraphs
            </p>
            <p
              class="mt-2 text-sm p-2 bg-neutral-100 dark:bg-neutral-700 rounded"
              :style="{ fontFamily: formData.font_family }"
            >
              The quick brown fox jumps over the lazy dog
            </p>
          </div>

          <!-- Heading Font -->
          <div>
            <CDSelect
              v-model="formData.heading_font_family"
              label="Heading Font"
              :items="headingFontOptions"
              @update:model-value="handleFontChange"
            />
            <p class="text-xs text-neutral-500 mt-1">
              Used for headings and titles (defaults to body font if not set)
            </p>
            <p
              class="mt-2 text-lg font-semibold p-2 bg-neutral-100 dark:bg-neutral-700 rounded"
              :style="{
                fontFamily:
                  formData.heading_font_family || formData.font_family,
              }"
            >
              Heading Preview
            </p>
          </div>
        </div>
      </div>

      <!-- Preview Section -->
      <div
        class="bg-white dark:bg-neutral-800 rounded-lg shadow-lg p-6 space-y-6"
      >
        <div class="flex items-center gap-3 mb-4">
          <Icon
            name="i-heroicons-eye-20-solid"
            class="w-5 h-5 text-neutral-500"
          />
          <h2 class="text-xl font-semibold text-neutral-900 dark:text-white">
            Live Preview
          </h2>
        </div>

        <div
          class="border border-neutral-200 dark:border-neutral-700 rounded-lg p-6 space-y-4"
          :style="previewStyles"
        >
          <div class="flex items-center gap-4 mb-4">
            <div
              v-if="currentLogoPreview"
              class="w-10 h-10 flex-shrink-0"
            >
              <img
                :src="currentLogoPreview"
                alt="Logo preview"
                class="w-full h-full object-contain"
              />
            </div>
            <h3
              class="text-xl font-bold"
              :style="{
                color: formData.primary_color,
                fontFamily:
                  formData.heading_font_family || formData.font_family,
              }"
            >
              Your Organization
            </h3>
          </div>

          <p
            :style="{
              color: formData.text_color || '#1e293b',
              fontFamily: formData.font_family,
            }"
          >
            This is how your body text will look with the selected font and
            colors.
          </p>

          <div class="flex flex-wrap gap-3">
            <button
              type="button"
              class="px-4 py-2 rounded-lg text-white transition-opacity hover:opacity-90"
              :style="{ backgroundColor: formData.primary_color }"
            >
              Primary Button
            </button>
            <button
              type="button"
              class="px-4 py-2 rounded-lg text-white transition-opacity hover:opacity-90"
              :style="{ backgroundColor: formData.secondary_color }"
            >
              Secondary Button
            </button>
            <button
              v-if="formData.accent_color"
              type="button"
              class="px-4 py-2 rounded-lg text-white transition-opacity hover:opacity-90"
              :style="{ backgroundColor: formData.accent_color }"
            >
              Accent Button
            </button>
          </div>

          <a
            href="#"
            @click.prevent
            :style="{ color: formData.primary_color }"
            class="hover:underline"
          >
            This is a sample link
          </a>
        </div>
      </div>

      <!-- Action Buttons -->
      <div
        class="flex flex-col sm:flex-row gap-4 justify-between items-center pt-4"
      >
        <div class="flex gap-3">
          <CDButton
            type="button"
            variant="outline"
            color="neutral"
            @click="handlePreview"
            :disabled="themeStore.isLoading"
          >
            <Icon name="i-heroicons-eye-20-solid" class="w-4 h-4 mr-2" />
            Preview Theme
          </CDButton>

          <CDButton
            v-if="themeStore.hasCustomTheme"
            type="button"
            variant="outline"
            color="error"
            @click="handleDelete"
            :disabled="themeStore.isLoading"
          >
            <Icon name="i-heroicons-trash-20-solid" class="w-4 h-4 mr-2" />
            Reset to Default
          </CDButton>
        </div>

        <div class="flex gap-3">
          <CDButton
            v-if="themeStore.isPreviewMode"
            type="button"
            variant="ghost"
            color="neutral"
            @click="handleRevertPreview"
            :disabled="themeStore.isLoading"
          >
            Cancel
          </CDButton>

          <CDButton
            type="submit"
            color="primary"
            :disabled="themeStore.isLoading || !isFormValid"
          >
            <span v-if="!themeStore.isLoading" class="flex items-center">
              <Icon name="i-heroicons-check-20-solid" class="w-4 h-4 mr-2" />
              Save Theme
            </span>
            <span v-else class="flex items-center">
              <Icon
                name="i-heroicons-arrow-path-20-solid"
                class="w-4 h-4 mr-2 animate-spin"
              />
              Saving...
            </span>
          </CDButton>
        </div>
      </div>
    </form>
  </div>
</template>

<script setup lang="ts">
/**
 * Theme Admin Page
 *
 * Allows organization admins to customize branding with:
 * - Custom logo upload
 * - Color scheme customization
 * - Font family selection
 * - Live preview before saving
 */

definePageMeta({
  title: "Theme Settings",
  description: "Customize your organization's branding",
  middleware: ["auth"],
});

const themeStore = useThemeStore();
const toast = useCustomToast();

// Font options for selectors
const fontOptions = [
  { label: "Inter", value: "Inter" },
  { label: "Roboto", value: "Roboto" },
  { label: "Open Sans", value: "Open Sans" },
  { label: "Lato", value: "Lato" },
  { label: "Montserrat", value: "Montserrat" },
  { label: "Poppins", value: "Poppins" },
  { label: "Source Sans Pro", value: "Source Sans Pro" },
  { label: "Nunito", value: "Nunito" },
  { label: "Playfair Display", value: "Playfair Display" },
  { label: "Merriweather", value: "Merriweather" },
];

const headingFontOptions = [
  { label: "Same as body font", value: "" },
  ...fontOptions,
];

// Form state
const formData = reactive({
  primary_color: "#3b82f6",
  secondary_color: "#10b981",
  accent_color: "" as string | null,
  background_color: "" as string | null,
  text_color: "" as string | null,
  font_family: "Inter",
  heading_font_family: "" as string | null,
});

// Logo state
const logoFile = ref<File | null>(null);
const logoPreviewUrl = ref<string | null>(null);
const logoError = ref<string | null>(null);
const removeLogo = ref(false);

// Display values for color inputs (handle null values)
const accentColorDisplay = computed({
  get: () => formData.accent_color || "#f59e0b",
  set: (val: string) => {
    formData.accent_color = val;
  },
});

const backgroundColorDisplay = computed({
  get: () => formData.background_color || "#f8fafc",
  set: (val: string) => {
    formData.background_color = val;
  },
});

const textColorDisplay = computed({
  get: () => formData.text_color || "#1e293b",
  set: (val: string) => {
    formData.text_color = val;
  },
});

// Current logo preview (uploaded file or existing theme logo)
const currentLogoPreview = computed(() => {
  if (removeLogo.value) return null;
  if (logoPreviewUrl.value) return logoPreviewUrl.value;
  return themeStore.logoUrl;
});

// Form validation
const isFormValid = computed(() => {
  const hexColorRegex = /^#[0-9A-Fa-f]{6}$/;
  if (!hexColorRegex.test(formData.primary_color)) return false;
  if (!hexColorRegex.test(formData.secondary_color)) return false;
  if (
    formData.accent_color &&
    formData.accent_color.length > 0 &&
    !hexColorRegex.test(formData.accent_color)
  )
    return false;
  if (
    formData.background_color &&
    formData.background_color.length > 0 &&
    !hexColorRegex.test(formData.background_color)
  )
    return false;
  if (
    formData.text_color &&
    formData.text_color.length > 0 &&
    !hexColorRegex.test(formData.text_color)
  )
    return false;
  if (!formData.font_family) return false;
  return true;
});

// Preview styles for the live preview section
const previewStyles = computed(() => ({
  backgroundColor: formData.background_color || "#f8fafc",
  fontFamily: formData.font_family,
}));

// Initialize form from current theme
const initializeForm = () => {
  const theme = themeStore.currentTheme;
  const defaults = themeStore.defaultThemeValues;

  if (theme) {
    formData.primary_color = theme.primary_color;
    formData.secondary_color = theme.secondary_color;
    formData.accent_color = theme.accent_color || "";
    formData.background_color = theme.background_color || "";
    formData.text_color = theme.text_color || "";
    formData.font_family = theme.font_family;
    formData.heading_font_family = theme.heading_font_family || "";
  } else {
    formData.primary_color = defaults.primary_color;
    formData.secondary_color = defaults.secondary_color;
    formData.accent_color = "";
    formData.background_color = "";
    formData.text_color = "";
    formData.font_family = defaults.font_family;
    formData.heading_font_family = "";
  }
};

// Handle logo upload
const handleLogoUpload = (event: Event) => {
  const input = event.target as HTMLInputElement;
  const file = input.files?.[0];

  if (!file) return;

  // Validate file type
  const validTypes = ["image/png", "image/jpeg", "image/svg+xml"];
  if (!validTypes.includes(file.type)) {
    logoError.value = "Please upload a PNG, JPG, or SVG file";
    return;
  }

  // Validate file size (5MB max)
  const maxSize = 5 * 1024 * 1024;
  if (file.size > maxSize) {
    logoError.value = "File size must be less than 5MB";
    return;
  }

  logoError.value = null;
  logoFile.value = file;
  removeLogo.value = false;

  // Create preview URL
  if (logoPreviewUrl.value) {
    URL.revokeObjectURL(logoPreviewUrl.value);
  }
  logoPreviewUrl.value = URL.createObjectURL(file);
};

// Handle logo removal
const handleRemoveLogo = () => {
  if (logoPreviewUrl.value) {
    URL.revokeObjectURL(logoPreviewUrl.value);
    logoPreviewUrl.value = null;
  }
  logoFile.value = null;
  removeLogo.value = true;
  logoError.value = null;
};

// Handle color picker inputs
const handleColorChange = () => {
  // Normalize color values
  if (formData.primary_color && !formData.primary_color.startsWith("#")) {
    formData.primary_color = "#" + formData.primary_color;
  }
  if (formData.secondary_color && !formData.secondary_color.startsWith("#")) {
    formData.secondary_color = "#" + formData.secondary_color;
  }
};

const handleAccentColorInput = (event: Event) => {
  const input = event.target as HTMLInputElement;
  formData.accent_color = input.value;
};

const handleBackgroundColorInput = (event: Event) => {
  const input = event.target as HTMLInputElement;
  formData.background_color = input.value;
};

const handleTextColorInput = (event: Event) => {
  const input = event.target as HTMLInputElement;
  formData.text_color = input.value;
};

// Handle font change
const handleFontChange = () => {
  // Font changed, preview if in preview mode
  if (themeStore.isPreviewMode) {
    handlePreview();
  }
};

// Preview theme changes
const handlePreview = () => {
  themeStore.previewTheme({
    primary_color: formData.primary_color,
    secondary_color: formData.secondary_color,
    accent_color: formData.accent_color || null,
    background_color: formData.background_color || null,
    text_color: formData.text_color || null,
    font_family: formData.font_family,
    heading_font_family: formData.heading_font_family || null,
    logo_url: currentLogoPreview.value,
  });

  toast.add({
    title: "Preview Active",
    description: "Theme preview is now active. Save to apply changes.",
    color: "blue",
  });
};

// Revert preview changes
const handleRevertPreview = () => {
  themeStore.revertPreview();
  initializeForm();

  // Reset logo state
  if (logoPreviewUrl.value) {
    URL.revokeObjectURL(logoPreviewUrl.value);
    logoPreviewUrl.value = null;
  }
  logoFile.value = null;
  removeLogo.value = false;

  toast.add({
    title: "Preview Reverted",
    description: "Theme changes have been reverted.",
    color: "blue",
  });
};

// Save theme changes
const handleSave = async () => {
  if (!isFormValid.value) {
    toast.add({
      title: "Validation Error",
      description: "Please check the form for errors",
      color: "red",
    });
    return;
  }

  const formDataPayload = new FormData();

  // Add color fields
  formDataPayload.append("primary_color", formData.primary_color);
  formDataPayload.append("secondary_color", formData.secondary_color);
  formDataPayload.append("font_family", formData.font_family);

  // Add optional fields
  if (formData.accent_color) {
    formDataPayload.append("accent_color", formData.accent_color);
  }
  if (formData.background_color) {
    formDataPayload.append("background_color", formData.background_color);
  }
  if (formData.text_color) {
    formDataPayload.append("text_color", formData.text_color);
  }
  if (formData.heading_font_family) {
    formDataPayload.append("heading_font_family", formData.heading_font_family);
  }

  // Add logo file if uploaded
  if (logoFile.value) {
    formDataPayload.append("logo", logoFile.value);
  }

  const success = await themeStore.saveTheme(formDataPayload);

  if (success) {
    toast.add({
      title: "Theme Saved",
      description: "Your theme has been saved successfully.",
      color: "green",
    });

    // Clear local logo state
    logoFile.value = null;
    if (logoPreviewUrl.value) {
      URL.revokeObjectURL(logoPreviewUrl.value);
      logoPreviewUrl.value = null;
    }
    removeLogo.value = false;

    // Reinitialize form with saved values
    initializeForm();
  } else {
    toast.add({
      title: "Save Failed",
      description: themeStore.error || "Failed to save theme",
      color: "red",
    });
  }
};

// Delete theme (reset to default)
const handleDelete = async () => {
  if (!confirm("Are you sure you want to reset to the default theme?")) {
    return;
  }

  const success = await themeStore.deleteTheme();

  if (success) {
    toast.add({
      title: "Theme Reset",
      description: "Theme has been reset to default values.",
      color: "green",
    });

    // Reset form to defaults
    initializeForm();

    // Clear logo state
    if (logoPreviewUrl.value) {
      URL.revokeObjectURL(logoPreviewUrl.value);
      logoPreviewUrl.value = null;
    }
    logoFile.value = null;
    removeLogo.value = false;
  } else {
    toast.add({
      title: "Reset Failed",
      description: themeStore.error || "Failed to reset theme",
      color: "red",
    });
  }
};

// Lifecycle
onMounted(async () => {
  // Fetch the current theme if not already loaded
  if (!themeStore.currentTheme && !themeStore.isLoading) {
    await themeStore.fetchTheme();
  }

  // Initialize form with current theme values
  initializeForm();
});

// Cleanup on unmount
onUnmounted(() => {
  // Exit preview mode if active
  if (themeStore.isPreviewMode) {
    themeStore.revertPreview();
  }

  // Clean up any object URLs
  if (logoPreviewUrl.value) {
    URL.revokeObjectURL(logoPreviewUrl.value);
  }
});
</script>
