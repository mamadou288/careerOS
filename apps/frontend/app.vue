<script setup lang="ts">
/**
 * App-level theme initialization
 *
 * This component handles theme initialization on app startup to ensure
 * CSS custom properties are applied before the app renders.
 *
 * Strategy:
 * 1. Default theme values are defined in :root CSS to prevent FOUC
 * 2. On mount, we apply any persisted theme from localStorage immediately
 * 3. Then fetch the latest theme from the API for authenticated users
 */
const { initializeTheme, applyCurrentTheme, themeStore } = useTheme();

// Apply persisted theme immediately on mount to prevent FOUC
onMounted(() => {
  // If there's a persisted theme from localStorage (via Pinia persist),
  // apply it immediately to prevent flash of default theme
  if (themeStore.currentTheme || themeStore.hasCustomTheme) {
    applyCurrentTheme();
  }

  // Then fetch the latest theme from the API for authenticated users
  // This will update the theme if there are any server-side changes
  initializeTheme();
});

// Watch for auth changes to re-fetch theme when user logs in/out
const authStore = useAuthStore();
watch(
  () => authStore.isAuthenticated,
  (isAuthenticated) => {
    if (isAuthenticated) {
      // User just logged in, fetch their organization's theme
      initializeTheme();
    } else {
      // User logged out, reset to default theme
      themeStore.resetToDefault();
    }
  }
);
</script>

<template>
  <UApp :toaster="null">
    <div class="app-safe-area">
      <NuxtLayout>
        <NuxtPage />
        <CDToast />
      </NuxtLayout>
    </div>
  </UApp>
</template>

<style>
/* 📱 Mobile Safe Area Support for Capacitor/Native Apps */

/* Root CSS variables for safe area insets and theme defaults */
:root {
  /* Safe area insets for mobile */
  --safe-area-inset-top: env(safe-area-inset-top, 0px);
  --safe-area-inset-right: env(safe-area-inset-right, 0px);
  --safe-area-inset-bottom: env(safe-area-inset-bottom, 0px);
  --safe-area-inset-left: env(safe-area-inset-left, 0px);

  /* Default theme CSS custom properties
   * These values match DEFAULT_THEME_VALUES in stores/theme.ts
   * Defining them here prevents FOUC before JavaScript loads
   */
  --color-primary: #3b82f6;
  --color-secondary: #10b981;
  --font-family: "Inter", system-ui, -apple-system, sans-serif;
  --font-family-heading: "Inter", system-ui, -apple-system, sans-serif;
}

/* Apply safe area padding to the main app container */
.app-safe-area {
  min-height: 100vh;
  min-height: 100dvh; /* Dynamic viewport height for mobile browsers */
  padding-top: env(safe-area-inset-top, 0px);
  padding-right: env(safe-area-inset-right, 0px);
  padding-bottom: env(safe-area-inset-bottom, 0px);
  padding-left: env(safe-area-inset-left, 0px);
}

/* Fixed bottom navigation support */
.fixed-bottom-nav {
  padding-bottom: env(safe-area-inset-bottom, 0px);
}

/* Fixed top header support */
.fixed-top-header {
  padding-top: env(safe-area-inset-top, 0px);
}

/* Prevent text selection on mobile (native app feel) */
.no-select {
  -webkit-user-select: none;
  user-select: none;
  -webkit-touch-callout: none;
}

/* Smooth touch scrolling */
.smooth-scroll {
  -webkit-overflow-scrolling: touch;
  overflow-y: auto;
}

/* Prevent pull-to-refresh on mobile (optional, use on specific containers) */
.no-pull-refresh {
  overscroll-behavior-y: contain;
}

/* Mobile tap highlight removal for native feel */
* {
  -webkit-tap-highlight-color: transparent;
}
</style>
