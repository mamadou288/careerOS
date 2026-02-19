<template>
  <div class="p-6 border rounded-lg shadow-sm w-1/2">
    <h2 class="text-2xl font-bold mb-6">Inputs</h2>

    <div class="space-y-6">
      <!-- Sizes -->
      <div>
        <h3 class="text-lg font-semibold mb-3">Sizes</h3>
        <div class="grid grid-cols-2 gap-4">
          <CDInput v-model="values.xs" size="xs" placeholder="Size XS" />
          <CDInput v-model="values.sm" size="sm" placeholder="Size SM" />
          <CDInput v-model="values.md" size="md" placeholder="Size MD" />
          <CDInput v-model="values.lg" size="lg" placeholder="Size LG" />
          <CDInput v-model="values.xl" size="xl" placeholder="Size XL" />
        </div>
      </div>

      <!-- Colors -->
      <div>
        <h3 class="text-lg font-semibold mb-3">Colors</h3>
        <div class="grid grid-cols-2 gap-4">
          <CDInput v-model="values.gray" color="neutral" placeholder="Gray" />
          <CDInput v-model="values.red" color="error" placeholder="Red" />
          <CDInput v-model="values.green" color="success" placeholder="Green" />
          <CDInput v-model="values.blue" color="info" placeholder="Blue" />
          <CDInput
            v-model="values.yellow"
            color="warning"
            placeholder="Yellow"
          />
        </div>
      </div>

      <!-- Variants -->
      <div>
        <h3 class="text-lg font-semibold mb-3">Variants</h3>
        <div class="grid grid-cols-2 gap-4">
          <CDInput
            v-model="values.outline"
            variant="outline"
            placeholder="Outline"
          />
          <CDInput v-model="values.none" variant="none" placeholder="None" />
        </div>
      </div>

      <!-- Icons -->
      <div>
        <h3 class="text-lg font-semibold mb-3">With Icons</h3>
        <div class="grid grid-cols-2 gap-4">
          <CDInput
            v-model="values.searchLeading"
            placeholder="Search..."
            leading-icon="i-heroicons-magnifying-glass-20-solid"
          />
          <CDInput
            v-model="values.passwordTrailing"
            type="password"
            placeholder="Password"
            trailing-icon="i-heroicons-eye-20-solid"
          />
        </div>
      </div>
    </div>
  </div>
</template>

<script lang="ts" setup>
const values = reactive({
  xs: "",
  sm: "",
  md: "",
  lg: "",
  xl: "",
  gray: "",
  white: "",
  red: "",
  green: "",
  blue: "",
  yellow: "",
  outline: "",
  none: "",
  searchLeading: "",
  passwordTrailing: "",
});
</script>

<style></style>
