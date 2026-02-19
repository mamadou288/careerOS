<template>
  <div>
    <div class="mb-8">
      <h1 class="text-4xl font-bold mb-2">Architecture Layers</h1>
      <p class="text-neutral-600 dark:text-neutral-400">
        Demonstration of modular organization by business domain
      </p>
    </div>

    <div class="space-y-6">
      <!-- Example component from demo layer -->
      <DemoLayersExample />

      <!-- Documentation -->
      <div class="bg-white dark:bg-gray-800 rounded-lg shadow-lg p-6">
        <h2 class="text-2xl font-bold mb-4">📖 Documentation</h2>

        <div class="prose dark:prose-invert max-w-none">
          <h3>Layer Structure</h3>
          <pre
            class="bg-gray-100 dark:bg-gray-900 p-4 rounded-lg overflow-x-auto"
          ><code>template-frontend-nuxt/
├── layers/
│   ├── base/          ← CD components, composables, utils
│   │   ├── components/CD/
│   │   ├── composables/
│   │   └── nuxt.config.ts
│   │
│   ├── site/          ← Layout, navbar, sidebar
│   │   ├── layouts/
│   │   ├── components/Site/
│   │   └── nuxt.config.ts
│   │
│   └── demo/          ← Example business layer
│       ├── components/Demo/
│       ├── pages/
│       └── nuxt.config.ts
│
├── nuxt.config.ts     ← extends: ['./layers/base', './layers/site', './layers/demo']
└── ...</code></pre>

          <h3 class="mt-6">Create a new layer</h3>
          <ol class="space-y-2">
            <li>
              <strong>Create the structure</strong>
              <pre
                class="bg-gray-100 dark:bg-gray-900 p-2 rounded mt-1"
              ><code>npx nuxi layer "layer-name"</code></pre>
            </li>
            <li>
              <strong>Add nuxt.config.ts</strong>
              <pre
                class="bg-gray-100 dark:bg-gray-900 p-2 rounded mt-1"
              ><code>export default defineNuxtConfig({ /* config */ })</code></pre>
            </li>
            <li>
              <strong>Extend in root nuxt.config.ts</strong>
              <pre
                class="bg-gray-100 dark:bg-gray-900 p-2 rounded mt-1"
              ><code>extends: ['./layers/base', './layers/site', './layers/my-layer']</code></pre>
            </li>
          </ol>

          <h3 class="mt-6">Resources</h3>
          <ul>
            <li>
              <a
                href="https://nuxt.com/docs/getting-started/layers"
                target="_blank"
                class="text-blue-600 hover:underline"
              >
                Nuxt Layers Documentation
              </a>
            </li>
            <li>
              <a
                href="https://davestewart.co.uk/blog/nuxt-layers/"
                target="_blank"
                class="text-blue-600 hover:underline"
              >
                Complete article on Layers
              </a>
            </li>
            <li>
              See
              <code class="bg-gray-100 dark:bg-gray-900 px-2 py-1 rounded"
                >LAYERS_GUIDE.md</code
              >
              for the detailed guide
            </li>
            <li>
              See
              <code class="bg-gray-100 dark:bg-gray-900 px-2 py-1 rounded"
                >.cursorrules</code
              >
              for the complete rules
            </li>
          </ul>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
/**
 * Home page - Architecture Layers
 *
 * This page presents the modular layer architecture of the project.
 */

definePageMeta({
  title: "Architecture Layers",
  description: "Demonstration of modular organization by layers",
  middleware: ["auth"],
});
</script>