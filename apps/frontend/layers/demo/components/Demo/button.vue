<template>
  <div class="p-6 border rounded-lg shadow-sm w-1/2">
    <h2 class="text-2xl font-bold mb-6">Buttons</h2>

    <div class="space-y-6">
      <!-- Colors -->
      <div>
        <h3 class="text-lg font-semibold mb-3">Colors</h3>
        <div class="flex flex-wrap gap-2">
          <CDButton color="primary" label="Primary" />
          <CDButton color="neutral" label="Neutral" />
          <CDButton color="success" label="Success" />
          <CDButton color="error" label="Error" />
          <CDButton color="warning" label="Warning" />
        </div>
      </div>

      <!-- Variants -->
      <div>
        <h3 class="text-lg font-semibold mb-3">Variants</h3>
        <div class="flex flex-wrap gap-2">
          <CDButton variant="solid" label="Solid" />
          <CDButton variant="outline" label="Outline" />
          <CDButton variant="soft" label="Soft" />
          <CDButton variant="ghost" label="Ghost" />
          <CDButton variant="link" label="Link" />
        </div>
      </div>

      <!-- Sizes -->
      <div>
        <h3 class="text-lg font-semibold mb-3">Sizes</h3>
        <div class="flex flex-wrap items-center gap-2">
          <CDButton size="xs" label="XS" />
          <CDButton size="sm" label="SM" />
          <CDButton size="md" label="MD" />
          <CDButton size="lg" label="LG" />
          <CDButton size="xl" label="XL" />
        </div>
      </div>

      <!-- Icons -->
      <div>
        <h3 class="text-lg font-semibold mb-3">With Icons</h3>
        <div class="flex flex-wrap gap-2">
          <CDButton label="Add" icon="i-heroicons-plus-20-solid" />
          <CDButton
            label="Settings"
            trailing-icon="i-heroicons-cog-6-tooth-20-solid"
          />
          <CDButton
            icon="i-heroicons-heart-20-solid"
            variant="soft"
            color="primary"
          />
        </div>
      </div>

      <!-- States -->
      <div>
        <h3 class="text-lg font-semibold mb-3">States</h3>
        <div class="flex flex-wrap gap-2">
          <CDButton label="Disabled" disabled />
          <CDButton label="Loading" loading />
          <CDButton label="Block" block class="max-w-[200px]" />
        </div>
      </div>
    </div>
  </div>
</template>

<script lang="ts" setup></script>

<style></style>
