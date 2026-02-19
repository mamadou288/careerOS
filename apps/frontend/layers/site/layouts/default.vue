<template>
  <div
    class="layout-wrapper min-h-screen bg-neutral-50 dark:bg-neutral-900"
    :class="layoutClasses"
  >
    <SiteNavbar />

    <div class="flex">
      <!-- Sidebar hidden on mobile, visible on md+ -->
      <SiteSidebar class="hidden md:block" />

      <!-- Main content: full width on mobile, offset for sidebar on md+ -->
      <main
        class="flex-1 transition-all duration-300"
        :class="mainContentClasses"
      >
        <div
          class="content-container p-4 md:p-6"
          :class="{ 'smooth-scroll': isNative }"
        >
          <slot />
        </div>
      </main>
    </div>

    <!-- Mobile navigation -->
    <SiteMobileNav />
  </div>
</template>

<script setup lang="ts">
/**
 * Default layout with navbar and sidebar
 *
 * This layout provides a mobile-optimized base structure for all pages:
 * - Fixed navbar at the top with safe area support
 * - Fixed sidebar on the left (hidden on mobile)
 * - Mobile bottom navigation on mobile viewport and native apps
 * - Main content area with responsive padding
 * - Safe area insets for notched devices (iPhone X+, Android cutouts)
 * - Touch-optimized scrolling for native apps
 */
const { isNative, isIOS, isAndroid } = usePlatform();

/**
 * Dynamic layout classes based on platform
 * - Native apps get touch-optimized styles
 * - iOS/Android get platform-specific adjustments
 */
const layoutClasses = computed(() => ({
  'native-layout': isNative.value,
  'ios-layout': isIOS.value,
  'android-layout': isAndroid.value,
  'no-select': isNative.value,
  'no-pull-refresh': isNative.value,
}));

/**
 * Main content area classes
 * - Native apps: bottom padding for bottom nav + safe area
 * - Desktop: left margin for sidebar
 * - Proper top padding for fixed navbar
 */
const mainContentClasses = computed(() => [
  // Top padding for fixed navbar
  'pt-16',
  // Native apps: bottom padding for bottom nav + safe area
  isNative.value ? 'pb-24' : '',
  // Desktop: offset for sidebar (not on native where sidebar is hidden)
  isNative.value ? '' : 'md:ml-64',
]);
</script>

<style scoped>
/* Native app layout optimizations */
.native-layout {
  /* Prevent overscroll bounce on native */
  overscroll-behavior: none;
  /* Full viewport height accounting for notches */
  min-height: 100dvh;
}

/* iOS-specific optimizations */
.ios-layout {
  /* Smooth momentum scrolling */
  -webkit-overflow-scrolling: touch;
}

/* Android-specific optimizations */
.android-layout {
  /* Prevent highlight on tap */
  -webkit-tap-highlight-color: transparent;
}

/* Content container scrolling */
.content-container {
  /* Minimum touch target sizing consideration */
  min-height: calc(100vh - 4rem);
}

/* Native smooth scrolling */
.smooth-scroll {
  -webkit-overflow-scrolling: touch;
  scroll-behavior: smooth;
}

/* Mobile viewport adjustments */
@media (max-width: 767px) {
  .layout-wrapper {
    /* Use dynamic viewport units for mobile browsers */
    min-height: 100dvh;
  }

  .content-container {
    /* Account for mobile nav height on mobile viewport */
    min-height: calc(100dvh - 4rem);
  }
}

/* Handle notched devices - landscape orientation */
@media (orientation: landscape) and (max-height: 500px) {
  .native-layout .content-container {
    /* Reduce vertical padding in landscape on small screens */
    padding-top: 0.5rem;
    padding-bottom: 0.5rem;
  }
}
</style>
