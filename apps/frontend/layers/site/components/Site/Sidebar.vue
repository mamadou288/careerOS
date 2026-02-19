<template>
  <aside
    class="fixed top-16 left-0 bottom-0 w-64 bg-white dark:bg-neutral-800 border-r border-neutral-200 dark:border-neutral-700 overflow-y-auto"
  >
    <nav class="p-4 space-y-2">
      <NuxtLink
        to="/"
        class="flex items-center gap-3 px-4 py-2 rounded-lg text-neutral-700 dark:text-neutral-300 hover:bg-neutral-100 dark:hover:bg-neutral-700 transition-colors"
        active-class="bg-primary-50 dark:bg-primary-900/20 text-primary-600 dark:text-primary-400"
      >
        <span class="i-heroicons-home text-xl"></span>
        <span>Home</span>
      </NuxtLink>

      <NuxtLink
        to="/demo-components"
        class="flex items-center gap-3 px-4 py-2 rounded-lg text-neutral-700 dark:text-neutral-300 hover:bg-neutral-100 dark:hover:bg-neutral-700 transition-colors"
        active-class="bg-primary-50 dark:bg-primary-900/20 text-primary-600 dark:text-primary-400"
      >
        <span class="i-heroicons-cube text-xl"></span>
        <span>Demo Components</span>
      </NuxtLink>

      <NuxtLink
        to="/demo-dates"
        class="flex items-center gap-3 px-4 py-2 rounded-lg text-neutral-700 dark:text-neutral-300 hover:bg-neutral-100 dark:hover:bg-neutral-700 transition-colors"
        active-class="bg-primary-50 dark:bg-primary-900/20 text-primary-600 dark:text-primary-400"
      >
        <span class="i-heroicons-calendar text-xl"></span>
        <span>Date & Time Pickers</span>
      </NuxtLink>
    </nav>
  </aside>
</template>

<script setup lang="ts">
// Sidebar navigation
</script>
