<template>
  <div>
    <div class="mb-8">
      <h1 class="text-4xl font-bold mb-2">Demo Components</h1>
      <p class="text-neutral-600 dark:text-neutral-400">
        Examples of custom components from the demo layer
      </p>
    </div>

    <h2 class="text-2xl font-bold mb-6">Demo components</h2>

    <!-- First row: Input and Button -->
    <div class="flex gap-8 mb-8">
      <DemoInput />
      <DemoButton />
    </div>

    <!-- Second row: Time and Select -->
    <div class="flex gap-8 mb-8">
      <DemoTime />
      <DemoSelect />
    </div>

    <!-- Third row: Feature Flags -->
    <div class="flex gap-8">
      <DemoFeatureFlagDemo />
    </div>
  </div>
</template>

<script lang="ts" setup>
useHead({
  title: "Demo Components",
  meta: [
    {
      name: "description",
      content: "Demonstration of custom components",
    },
  ],
});
</script>

