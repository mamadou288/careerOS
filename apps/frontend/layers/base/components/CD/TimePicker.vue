<template>
  <div :class="compact ? 'w-32' : 'w-full'">
    <VueDatePicker
      v-model="time"
      time-picker
      placeholder="Select time"
      :dark="isDark"
      :teleport="true"
      auto-apply
      :clearable="true"
      format="HH:mm"
    >
      <template #dp-input="{ value }">
        <UButton
          color="neutral"
          variant="outline"
          size="lg"
          :class="[
            'bg-secondary-50 dark:bg-secondary-900 border-0 text-secondary-900 dark:text-white hover:bg-secondary-100 dark:hover:bg-secondary-800 justify-start cursor-pointer',
            compact ? 'w-32' : 'w-full',
          ]"
        >
          <template #leading>
            <Icon
              icon="mdi:clock-outline"
              class="h-5 w-5 text-secondary-400 dark:text-secondary-500"
            />
          </template>
          <span class="text-secondary-900 dark:text-secondary-400">
            {{ formatDisplayValue(value) }}
          </span>
        </UButton>
      </template>
    </VueDatePicker>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch } from "vue";
import { Icon } from "@iconify/vue";
import VueDatePicker from "@vuepic/vue-datepicker";
import "@vuepic/vue-datepicker/dist/main.css";

interface Props {
  modelValue: string;
  compact?: boolean;
}

const props = withDefaults(defineProps<Props>(), {
  modelValue: "",
  compact: false,
});

const emit = defineEmits<{
  (e: "update:modelValue", value: string): void;
}>();

const colorMode = useColorMode();
const isDark = computed(() => colorMode.value === "dark");

// Convert "HH:mm" string to { hours, minutes } object for VueDatePicker
const parseTimeString = (
  timeString: string | null
): { hours: number; minutes: number } | null => {
  if (!timeString) return null;
  const [hours = "0", minutes = "0"] = timeString.split(":");
  return {
    hours: parseInt(hours) || 0,
    minutes: parseInt(minutes) || 0,
  };
};

// Convert { hours, minutes } object to "HH:mm" string
const formatTimeObject = (
  timeObj: { hours: number; minutes: number } | null
): string => {
  if (!timeObj) return "";
  const hours = timeObj.hours.toString().padStart(2, "0");
  const minutes = timeObj.minutes.toString().padStart(2, "0");
  return `${hours}:${minutes}`;
};

// Format the value for display in the slot
const formatDisplayValue = (value: unknown): string => {
  if (!value) return "--:--";
  if (
    typeof value === "object" &&
    value !== null &&
    "hours" in value &&
    "minutes" in value
  ) {
    const timeObj = value as { hours: number; minutes: number };
    return formatTimeObject(timeObj);
  }
  if (typeof value === "string") {
    return value;
  }
  return "--:--";
};

// Initialize with modelValue or current time if empty
const getInitialTime = (): { hours: number; minutes: number } => {
  const parsed = parseTimeString(props.modelValue);
  if (parsed) return parsed;

  // If modelValue is empty, use current time as default
  const now = new Date();
  return {
    hours: now.getHours(),
    minutes: now.getMinutes(),
  };
};

// Internal ref for VueDatePicker (must be a { hours, minutes } object)
const time = ref<{ hours: number; minutes: number }>(getInitialTime());

// Flag to prevent infinite loops
let isInternalUpdate = false;
// Flag to know if initial modelValue was empty
const wasInitialValueEmpty = !props.modelValue;

// Sync modelValue (string) to time (object)
watch(
  () => props.modelValue,
  (newValue) => {
    if (isInternalUpdate) {
      isInternalUpdate = false;
      return;
    }

    const parsed = parseTimeString(newValue);
    if (parsed) {
      // Update only if values are different
      if (
        parsed.hours !== time.value.hours ||
        parsed.minutes !== time.value.minutes
      ) {
        time.value = parsed;
      }
    }
  },
  { immediate: true }
);

// Sync time (object) to modelValue (string)
watch(
  time,
  (newValue) => {
    const formatted = formatTimeObject(newValue);
    const currentValue = props.modelValue || "";

    // If initial value was empty, don't emit an update
    // (we keep current time as default but don't force the parent)
    if (wasInitialValueEmpty && !currentValue) {
      return;
    }

    // Update only if the value has changed
    if (formatted !== currentValue) {
      isInternalUpdate = true;
      emit("update:modelValue", formatted);
    }
  },
  { deep: true }
);
</script>

<style>
/* Customize Vue Datepicker theme to match project design */
.dp__theme_dark {
  --dp-background-color: rgb(var(--color-secondary-800));
  --dp-text-color: rgb(var(--color-secondary-100));
  --dp-hover-color: rgb(var(--color-secondary-700));
  --dp-hover-text-color: rgb(var(--color-white));
  --dp-hover-icon-color: rgb(var(--color-white));
  --dp-primary-color: rgb(var(--color-primary-500));
  --dp-primary-text-color: rgb(var(--color-white));
  --dp-secondary-color: rgb(var(--color-secondary-700));
  --dp-border-color: rgb(var(--color-secondary-700));
  --dp-menu-border-color: rgb(var(--color-secondary-700));
  --dp-border-color-hover: rgb(var(--color-secondary-600));
  --dp-disabled-color: rgb(var(--color-secondary-600));
  --dp-scroll-bar-background: rgb(var(--color-secondary-700));
  --dp-scroll-bar-color: rgb(var(--color-secondary-500));
  --dp-success-color: rgb(var(--color-green-500));
  --dp-success-color-disabled: rgb(var(--color-green-800));
  --dp-icon-color: rgb(var(--color-secondary-400));
  --dp-danger-color: rgb(var(--color-red-500));
  --dp-highlight-color: rgb(var(--color-primary-500) / 0.2);
}

.dp__theme_light {
  --dp-background-color: rgb(var(--color-white));
  --dp-text-color: rgb(var(--color-secondary-900));
  --dp-hover-color: rgb(var(--color-secondary-100));
  --dp-hover-text-color: rgb(var(--color-secondary-900));
  --dp-hover-icon-color: rgb(var(--color-secondary-900));
  --dp-primary-color: rgb(var(--color-primary-500));
  --dp-primary-text-color: rgb(var(--color-white));
  --dp-secondary-color: rgb(var(--color-secondary-100));
  --dp-border-color: rgb(var(--color-secondary-200));
  --dp-menu-border-color: rgb(var(--color-secondary-200));
  --dp-border-color-hover: rgb(var(--color-secondary-300));
  --dp-disabled-color: rgb(var(--color-secondary-200));
  --dp-scroll-bar-background: rgb(var(--color-secondary-100));
  --dp-scroll-bar-color: rgb(var(--color-secondary-300));
  --dp-success-color: rgb(var(--color-green-500));
  --dp-success-color-disabled: rgb(var(--color-green-200));
  --dp-icon-color: rgb(var(--color-secondary-400));
  --dp-danger-color: rgb(var(--color-red-500));
  --dp-highlight-color: rgb(var(--color-primary-500) / 0.2);
}

/* Round menu corners */
.dp__menu {
  border-radius: 0.75rem;
}

/* Hide default input as we use our own button */
.dp__input_wrap input {
  display: none;
}
</style>
