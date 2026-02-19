<template>
  <div>
    <div class="mb-8">
      <h1 class="text-4xl font-bold mb-2">Date & Time Pickers Demo</h1>
      <p class="text-neutral-600 dark:text-neutral-400">
        All date and time picker components
      </p>
    </div>

    <DemoDatepickers />
  </div>
</template>

<script lang="ts" setup>
useHead({
  title: "Date & Time Pickers Demo",
  meta: [
    {
      name: "description",
      content: "Demonstration of date and time components",
    },
  ],
});
</script>
