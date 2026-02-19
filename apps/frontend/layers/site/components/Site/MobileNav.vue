<template>
  <div>
    <!-- Mobile hamburger menu button (shown on mobile viewport) -->
    <button
      v-if="!isNative"
      class="md:hidden fixed bottom-4 right-4 z-50 p-3 rounded-full bg-primary-600 text-white shadow-lg hover:bg-primary-700 transition-colors"
      aria-label="Toggle navigation menu"
      @click="isOpen = !isOpen"
    >
      <span
        :class="isOpen ? 'i-heroicons-x-mark' : 'i-heroicons-bars-3'"
        class="text-2xl"
      ></span>
    </button>

    <!-- Overlay -->
    <Transition name="fade">
      <div
        v-if="isOpen && !isNative"
        class="md:hidden fixed inset-0 z-40 bg-black/50"
        @click="isOpen = false"
      ></div>
    </Transition>

    <!-- Slide-out drawer for mobile web -->
    <Transition name="slide">
      <aside
        v-if="isOpen && !isNative"
        class="md:hidden fixed bottom-0 left-0 right-0 z-50 bg-white dark:bg-neutral-800 border-t border-neutral-200 dark:border-neutral-700 rounded-t-2xl shadow-lg max-h-[70vh] overflow-y-auto"
      >
        <div class="p-2 flex justify-center">
          <div
            class="w-10 h-1 bg-neutral-300 dark:bg-neutral-600 rounded-full"
          ></div>
        </div>
        <nav class="p-4 space-y-2 pb-8">
          <NuxtLink
            to="/"
            class="flex items-center gap-3 px-4 py-3 rounded-lg text-neutral-700 dark:text-neutral-300 hover:bg-neutral-100 dark:hover:bg-neutral-700 transition-colors"
            active-class="bg-primary-50 dark:bg-primary-900/20 text-primary-600 dark:text-primary-400"
            @click="isOpen = false"
          >
            <span class="i-heroicons-home text-xl"></span>
            <span>Home</span>
          </NuxtLink>

          <NuxtLink
            to="/demo-components"
            class="flex items-center gap-3 px-4 py-3 rounded-lg text-neutral-700 dark:text-neutral-300 hover:bg-neutral-100 dark:hover:bg-neutral-700 transition-colors"
            active-class="bg-primary-50 dark:bg-primary-900/20 text-primary-600 dark:text-primary-400"
            @click="isOpen = false"
          >
            <span class="i-heroicons-cube text-xl"></span>
            <span>Demo Components</span>
          </NuxtLink>

          <NuxtLink
            to="/demo-dates"
            class="flex items-center gap-3 px-4 py-3 rounded-lg text-neutral-700 dark:text-neutral-300 hover:bg-neutral-100 dark:hover:bg-neutral-700 transition-colors"
            active-class="bg-primary-50 dark:bg-primary-900/20 text-primary-600 dark:text-primary-400"
            @click="isOpen = false"
          >
            <span class="i-heroicons-calendar text-xl"></span>
            <span>Date & Time Pickers</span>
          </NuxtLink>
        </nav>
      </aside>
    </Transition>

    <!-- Native mobile bottom navigation bar -->
    <nav
      v-if="isNative"
      class="fixed bottom-0 left-0 right-0 z-50 bg-white dark:bg-neutral-800 border-t border-neutral-200 dark:border-neutral-700 safe-area-bottom"
    >
      <div class="flex items-center justify-around h-16">
        <NuxtLink
          to="/"
          class="flex flex-col items-center justify-center flex-1 h-full text-neutral-500 dark:text-neutral-400 transition-colors"
          active-class="text-primary-600 dark:text-primary-400"
        >
          <span class="i-heroicons-home text-2xl"></span>
          <span class="text-xs mt-1">Home</span>
        </NuxtLink>

        <NuxtLink
          to="/demo-components"
          class="flex flex-col items-center justify-center flex-1 h-full text-neutral-500 dark:text-neutral-400 transition-colors"
          active-class="text-primary-600 dark:text-primary-400"
        >
          <span class="i-heroicons-cube text-2xl"></span>
          <span class="text-xs mt-1">Demo</span>
        </NuxtLink>

        <NuxtLink
          to="/demo-dates"
          class="flex flex-col items-center justify-center flex-1 h-full text-neutral-500 dark:text-neutral-400 transition-colors"
          active-class="text-primary-600 dark:text-primary-400"
        >
          <span class="i-heroicons-calendar text-2xl"></span>
          <span class="text-xs mt-1">Dates</span>
        </NuxtLink>
      </div>
    </nav>
  </div>
</template>

<script setup lang="ts">
// Mobile navigation component for mobile viewport and native apps
const { isNative } = usePlatform();

const isOpen = ref(false);

// Close menu on route change
const route = useRoute();
watch(
  () => route.path,
  () => {
    isOpen.value = false;
  }
);
</script>

<style scoped>
/* Safe area padding for iOS devices */
.safe-area-bottom {
  padding-bottom: env(safe-area-inset-bottom, 0px);
}

/* Fade transition for overlay */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

/* Slide transition for drawer */
.slide-enter-active,
.slide-leave-active {
  transition: transform 0.3s ease;
}

.slide-enter-from,
.slide-leave-to {
  transform: translateY(100%);
}
</style>
