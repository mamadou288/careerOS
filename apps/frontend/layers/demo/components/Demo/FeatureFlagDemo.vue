<template>
  <div class="p-6 border rounded-lg shadow-sm w-1/2">
    <h2 class="text-2xl font-bold mb-6">Feature Flags</h2>

    <div class="space-y-6">
      <!-- Status -->
      <div>
        <h3 class="text-lg font-semibold mb-3">Status</h3>
        <div class="flex flex-wrap gap-2">
          <CDButton
            v-if="loading"
            label="Loading..."
            loading
            variant="soft"
            color="neutral"
          />
          <CDButton
            v-else-if="error"
            :label="`Error: ${error.message}`"
            variant="soft"
            color="error"
            icon="i-heroicons-exclamation-triangle-20-solid"
          />
          <CDButton
            v-else
            label="Flags Loaded"
            variant="soft"
            color="success"
            icon="i-heroicons-check-circle-20-solid"
          />
          <CDButton
            label="Refresh Flags"
            variant="outline"
            icon="i-heroicons-arrow-path-20-solid"
            @click="handleRefresh"
          />
        </div>
      </div>

      <!-- Active Flags -->
      <div>
        <h3 class="text-lg font-semibold mb-3">Active Flags</h3>
        <div v-if="Object.keys(flags).length > 0" class="space-y-2">
          <div
            v-for="(isActive, flagName) in flags"
            :key="flagName"
            class="flex items-center gap-2"
          >
            <span
              :class="[
                'inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium',
                isActive
                  ? 'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200'
                  : 'bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-200',
              ]"
            >
              {{ isActive ? 'ON' : 'OFF' }}
            </span>
            <span class="font-mono text-sm">{{ flagName }}</span>
          </div>
        </div>
        <p v-else class="text-neutral-500 dark:text-neutral-400 text-sm">
          No feature flags available. Create flags in Django admin at
          <code class="bg-neutral-100 dark:bg-neutral-800 px-1 rounded">/admin/waffle/flag/</code>
        </p>
      </div>

      <!-- Conditional Rendering Demo -->
      <div>
        <h3 class="text-lg font-semibold mb-3">Conditional Rendering</h3>
        <div class="space-y-3">
          <!-- Demo: new_dashboard flag -->
          <div class="p-3 rounded-lg bg-neutral-50 dark:bg-neutral-900">
            <p class="text-sm text-neutral-600 dark:text-neutral-400 mb-2">
              <code class="bg-neutral-100 dark:bg-neutral-800 px-1 rounded">new_dashboard</code> flag:
            </p>
            <div v-if="isEnabled('new_dashboard')" class="flex items-center gap-2">
              <span class="text-green-600 dark:text-green-400">
                <span class="i-heroicons-sparkles-20-solid inline-block w-5 h-5"></span>
              </span>
              <span class="font-medium">New Dashboard is enabled!</span>
            </div>
            <div v-else class="flex items-center gap-2">
              <span class="text-neutral-400">
                <span class="i-heroicons-eye-slash-20-solid inline-block w-5 h-5"></span>
              </span>
              <span class="text-neutral-500">New Dashboard is disabled</span>
            </div>
          </div>

          <!-- Demo: beta_feature flag -->
          <div class="p-3 rounded-lg bg-neutral-50 dark:bg-neutral-900">
            <p class="text-sm text-neutral-600 dark:text-neutral-400 mb-2">
              <code class="bg-neutral-100 dark:bg-neutral-800 px-1 rounded">beta_feature</code> flag:
            </p>
            <div v-if="isEnabled('beta_feature')" class="flex items-center gap-2">
              <span class="text-purple-600 dark:text-purple-400">
                <span class="i-heroicons-beaker-20-solid inline-block w-5 h-5"></span>
              </span>
              <span class="font-medium">Beta Feature is enabled!</span>
            </div>
            <div v-else class="flex items-center gap-2">
              <span class="text-neutral-400">
                <span class="i-heroicons-eye-slash-20-solid inline-block w-5 h-5"></span>
              </span>
              <span class="text-neutral-500">Beta Feature is disabled</span>
            </div>
          </div>
        </div>
      </div>

      <!-- Usage Example -->
      <div>
        <h3 class="text-lg font-semibold mb-3">Usage Example</h3>
        <div class="bg-neutral-900 text-neutral-100 p-4 rounded-lg overflow-x-auto">
          <pre class="text-xs font-mono"><code>&lt;script setup&gt;
const { isEnabled, fetchFlags } = useFeatureFlags();

onMounted(() =&gt; {
  fetchFlags();
});
&lt;/script&gt;

&lt;template&gt;
  &lt;div v-if="isEnabled('new_dashboard')"&gt;
    New Dashboard Content
  &lt;/div&gt;
&lt;/template&gt;</code></pre>
        </div>
      </div>
    </div>
  </div>
</template>

<script lang="ts" setup>
const { flags, loading, error, fetchFlags, isEnabled } = useFeatureFlags();

// Fetch flags on component mount
onMounted(() => {
  fetchFlags();
});

// Handler for manual refresh
const handleRefresh = () => {
  fetchFlags(true);
};
</script>

<style></style>
