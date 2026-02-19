<template>
  <div class="space-y-3">
    <!-- Mode Selection -->
    <div class="flex items-center gap-4">
      <label
        class="block text-sm font-medium text-neutral-700 dark:text-neutral-200"
      >
        {{ label }}
        <span v-if="requiredShow" class="text-red-500 ml-1">*</span>
      </label>
      <div
        class="flex rounded-lg border border-neutral-300 dark:border-neutral-600 p-1"
      >
        <button
          type="button"
          @click="mode = 'date'"
          :class="[
            'px-3 py-1 text-xs font-medium rounded transition-colors',
            mode === 'date'
              ? 'bg-primary-500 text-white'
              : 'text-neutral-600 dark:text-neutral-400 hover:text-neutral-900 dark:hover:text-white cursor-pointer',
          ]"
        >
          Date
        </button>
        <button
          type="button"
          @click="mode = 'age'"
          :class="[
            'px-3 py-1 text-xs font-medium rounded transition-colors',
            mode === 'age'
              ? 'bg-primary-500 text-white'
              : 'text-neutral-600 dark:text-neutral-400 hover:text-neutral-900 dark:hover:text-white cursor-pointer',
          ]"
        >
          Age
        </button>
      </div>
    </div>

    <!-- Date Input -->
    <div v-if="mode === 'date'">
      <CDDatePicker
        :id="id + '_date'"
        v-model="dateValue"
        :placeholder="datePlaceholder"
        :error="error"
        :max-date="maxDate"
        :clearable="clearable"
      />
      <p
        v-if="computedAge !== undefined"
        class="mt-1 text-xs text-neutral-500 dark:text-neutral-400"
      >
        Calculated age: {{ computedAge }} years
      </p>
    </div>

    <!-- Age Input -->
    <div v-else>
      <div class="relative">
        <UIcon
          name="i-heroicons-calendar"
          class="absolute left-3 top-1/2 -translate-y-1/2 h-5 w-5 text-neutral-400 dark:text-neutral-500 pointer-events-none"
        />
        <input
          :id="id + '_age'"
          v-model.number="ageValue"
          type="number"
          :placeholder="agePlaceholder"
          min="0"
          max="150"
          step="1"
          class="w-full pl-10 pr-4 py-2 text-sm bg-white dark:bg-neutral-900 text-neutral-900 dark:text-white border border-neutral-300 dark:border-neutral-700 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500 transition-colors"
          :class="{
            'border-red-500 focus:ring-red-500': error,
          }"
        />
      </div>
      <p v-if="error" class="mt-1 text-sm text-red-500">{{ error }}</p>
      <p
        v-if="ageValue && ageValue > 0"
        class="mt-1 text-xs text-neutral-500 dark:text-neutral-400"
      >
        Calculated date: {{ computedDateDisplay }}
      </p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch } from "vue";

interface Props {
  id: string;
  modelValue: Date | string | null | undefined;
  label?: string;
  datePlaceholder?: string;
  agePlaceholder?: string;
  error?: string;
  requiredShow?: boolean;
  maxDate?: Date;
  clearable?: boolean;
}

const props = withDefaults(defineProps<Props>(), {
  label: "Date of birth",
  datePlaceholder: "Select a date",
  agePlaceholder: "Enter age in years",
  error: "",
  requiredShow: false,
  maxDate: () => new Date(),
  clearable: true,
});

const emit = defineEmits<{
  "update:modelValue": [value: string | null];
}>();

// Internal state
const mode = ref<"date" | "age">("date");
const ageValue = ref<number | undefined>(undefined);

// Computed for date value handling
const dateValue = computed({
  get: () => {
    if (props.modelValue instanceof Date) {
      return props.modelValue.toISOString().split("T")[0];
    }
    if (typeof props.modelValue === "string" && props.modelValue) {
      return props.modelValue;
    }
    return null;
  },
  set: (value: string | null) => {
    if (value) {
      // Format date to YYYY-MM-DD for backend compatibility
      const date = new Date(value);
      const year = date.getFullYear();
      const month = String(date.getMonth() + 1).padStart(2, "0");
      const day = String(date.getDate()).padStart(2, "0");
      const formattedDate = `${year}-${month}-${day}`;
      emit("update:modelValue", formattedDate);
    } else {
      emit("update:modelValue", null);
    }
  },
});

// Computed age from current date
const computedAge = computed(() => {
  if (!props.modelValue) return undefined;

  let birthDate: Date;
  if (props.modelValue instanceof Date) {
    birthDate = props.modelValue;
  } else if (typeof props.modelValue === "string") {
    birthDate = new Date(props.modelValue);
  } else {
    return undefined;
  }

  if (isNaN(birthDate.getTime())) return undefined;

  const today = new Date();
  const age = today.getFullYear() - birthDate.getFullYear();
  const monthDiff = today.getMonth() - birthDate.getMonth();

  if (
    monthDiff < 0 ||
    (monthDiff === 0 && today.getDate() < birthDate.getDate())
  ) {
    return age - 1;
  }

  return age;
});

// Computed date from age (January 1st of the corresponding year)
const computedDateFromAge = computed(() => {
  if (!ageValue.value || ageValue.value <= 0) return undefined;

  const currentYear = new Date().getFullYear();
  const birthYear = currentYear - ageValue.value;
  return new Date(birthYear, 0, 1); // January 1st of birth year
});

// Display format for computed date
const computedDateDisplay = computed(() => {
  if (!computedDateFromAge.value) return "";

  return computedDateFromAge.value.toLocaleDateString("en-US", {
    year: "numeric",
    month: "long",
    day: "numeric",
  });
});

// Watch age changes and update modelValue
watch(ageValue, (newAge) => {
  if (mode.value === "age" && newAge && newAge > 0) {
    // Convert to YYYY-MM-DD format for backend compatibility
    const date = computedDateFromAge.value;
    if (date) {
      const year = date.getFullYear();
      const month = String(date.getMonth() + 1).padStart(2, "0");
      const day = String(date.getDate()).padStart(2, "0");
      const formattedDate = `${year}-${month}-${day}`;
      emit("update:modelValue", formattedDate);
    }
  }
});

// Watch mode changes
watch(mode, (newMode) => {
  if (newMode === "age" && props.modelValue) {
    // When switching to age mode, calculate age from current date
    ageValue.value = computedAge.value;
  } else if (newMode === "date" && ageValue.value) {
    // When switching to date mode with an age value, convert to formatted date
    const date = computedDateFromAge.value;
    if (date) {
      const year = date.getFullYear();
      const month = String(date.getMonth() + 1).padStart(2, "0");
      const day = String(date.getDate()).padStart(2, "0");
      const formattedDate = `${year}-${month}-${day}`;
      emit("update:modelValue", formattedDate);
    }
  }
});

// Initialize age if we have a date value
watch(
  () => props.modelValue,
  (newValue) => {
    if (newValue && mode.value === "age") {
      ageValue.value = computedAge.value;
    }
  },
  { immediate: true }
);
</script>
