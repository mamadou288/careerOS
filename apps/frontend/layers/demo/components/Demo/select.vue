<template>
  <div class="p-6 border rounded-lg shadow-sm w-1/2">
    <h2 class="text-2xl font-bold mb-6">Selects</h2>

    <div class="space-y-6">
      <!-- Native Select (USelect) -->
      <div>
        <h3 class="text-lg font-semibold mb-3">Native HTML Select (CDSelect)</h3>
        <div class="grid grid-cols-2 gap-4">
          <CDSelect
            v-model="selectValues.basic"
            label="Basic select"
            :items="selectItems"
          />
          <CDSelect
            v-model="selectValues.multiple"
            label="Multiple selection"
            :items="selectItems"
            multiple
          />
        </div>
      </div>

      <!-- Advanced SelectMenu (USelectMenu) -->
      <div>
        <h3 class="text-lg font-semibold mb-3">
          Advanced SelectMenu (CDSelectMenu)
        </h3>

        <!-- Variants -->
        <div class="mb-4">
          <h4 class="text-md font-semibold mb-2">Variants</h4>
          <div class="grid grid-cols-2 gap-4">
            <CDSelectMenu
              v-model="menuValues.outline"
              label="Outline variant"
              :options="selectOptions"
              variant="outline"
            />
            <CDSelectMenu
              v-model="menuValues.soft"
              label="Soft variant"
              :options="selectOptions"
              variant="soft"
            />
          </div>
        </div>

        <!-- Features -->
        <div class="mb-4">
          <h4 class="text-md font-semibold mb-2">Advanced features</h4>
          <div class="grid grid-cols-2 gap-4">
            <CDSelectMenu
              v-model="menuValues.searchable"
              label="With search"
              :options="selectOptions"
              searchable
            />
            <CDSelectMenu
              v-model="menuValues.clearable"
              label="Clearable"
              :options="selectOptions"
              clearable
            />
            <CDSelectMenu
              v-model="menuValues.multiple"
              label="Multiple"
              :options="selectOptions"
              multiple
            />
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script lang="ts" setup>
// Items for native Select (USelect)
const selectItems = [
  { label: "Option 1", value: 1 },
  { label: "Option 2", value: 2 },
  { label: "Option 3", value: 3 },
  { label: "Option 4", value: 4 },
];

// Options for SelectMenu (USelectMenu)
const selectOptions = [
  { label: "Option 1", value: 1 },
  { label: "Option 2", value: 2 },
  { label: "Option 3", value: 3 },
  { label: "Option 4", value: 4 },
  { label: "Option 5", value: 5 },
  { label: "Option 6", value: 6 },
];

const selectValues = reactive({
  basic: null,
  multiple: [],
});

const menuValues = reactive({
  outline: null,
  soft: null,
  searchable: null,
  clearable: null,
  multiple: [],
});
</script>

<style></style>
