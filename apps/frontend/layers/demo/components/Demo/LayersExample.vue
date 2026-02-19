<template>
  <div class="p-6 bg-white dark:bg-gray-800 rounded-lg shadow-lg">
    <h2 class="text-2xl font-bold mb-4">🎯 Demo Layer Example</h2>

    <div class="space-y-4">
      <p class="text-gray-600 dark:text-gray-300">
        This component is part of the <strong>demo layer</strong> and
        demonstrates the layers architecture.
      </p>

      <div class="bg-blue-50 dark:bg-blue-900/20 p-4 rounded-lg">
        <h3 class="font-semibold text-blue-900 dark:text-blue-100 mb-2">
          📦 Layer: demo
        </h3>
        <p class="text-sm text-blue-800 dark:text-blue-200">
          Location:
          <code class="bg-blue-100 dark:bg-blue-800 px-2 py-1 rounded">
            layers/demo/components/Demo/LayersExample.vue
          </code>
        </p>
      </div>

      <div class="bg-green-50 dark:bg-green-900/20 p-4 rounded-lg">
        <h3 class="font-semibold text-green-900 dark:text-green-100 mb-2">
          ✅ Uses CD components (base layer)
        </h3>
        <div class="space-x-2">
          <CDButton
            label="Primary Button"
            color="primary"
            @click="handleClick('primary')"
          />
          <CDButton
            label="Secondary Button"
            color="secondary"
            @click="handleClick('secondary')"
          />
        </div>
      </div>

      <div class="bg-purple-50 dark:bg-purple-900/20 p-4 rounded-lg">
        <h3 class="font-semibold text-purple-900 dark:text-purple-100 mb-2">
          🔧 Uses composables (base layer)
        </h3>
        <CDButton
          label="Show a toast"
          color="success"
          @click="showToast"
        />
      </div>

      <div class="mt-6 p-4 bg-gray-100 dark:bg-gray-700 rounded-lg">
        <h4 class="font-semibold mb-2">📚 Benefits of Layers</h4>
        <ul class="text-sm space-y-1 list-disc list-inside">
          <li>Organization by business domain</li>
          <li>Modular and reusable code</li>
          <li>Easy to enable/disable</li>
          <li>Better separation of concerns</li>
        </ul>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
/**
 * LayersExample - Demo component for the layers architecture
 *
 * This component demonstrates:
 * - How to create a component in a business layer (demo)
 * - How to use CD components from the base layer
 * - How to use composables from the base layer
 *
 * Location: layers/demo/components/Demo/LayersExample.vue
 * Layer: demo
 * Dependencies: base (CDButton, useCustomToast)
 */

// Composable from base layer (auto-imported)
const toast = useCustomToast();

const handleClick = (type: string) => {
  toast.add({
    title: "Layer Demo",
    description: `You clicked the ${type} button`,
    color: "blue",
  });
};

const showToast = () => {
  toast.add({
    title: "Toast from demo layer",
    description: "This toast uses useCustomToast() from the base layer",
    color: "green",
  });
};
</script>


