<script setup lang="ts">
import { ref, computed, watch, nextTick } from "vue";
import { onClickOutside } from "@vueuse/core";
import {
  parseDate,
  fromDate,
  toCalendarDate,
  getLocalTimeZone,
} from "@internationalized/date";
import type { DateValue } from "@internationalized/date";

interface Props {
  id: string;
  modelValue: string | undefined | null | Date;
  label?: string;
  error?: string;
  requiredShow?: boolean;
  disabled?: boolean;
  clearable?: boolean;
  placeholder?: string;
  icon?: string;
  size?: "xs" | "sm" | "md" | "lg" | "xl";
  locale?: string;
}

const props = withDefaults(defineProps<Props>(), {
  label: "",
  error: "",
  requiredShow: false,
  disabled: false,
  clearable: true,
  placeholder: "Select a date",
  icon: "i-heroicons-calendar-days",
  size: "lg",
  locale: "en-US",
});

const emit = defineEmits(["update:modelValue", "change", "blur", "cleared"]);

const date = ref<DateValue | null>(null);

// Helper function to convert native Date to CalendarDate for UCalendar
const dateToCalendarDate = (nativeDate: Date): DateValue => {
  try {
    const zonedDateTime = fromDate(nativeDate, getLocalTimeZone());
    return toCalendarDate(zonedDateTime);
  } catch (error) {
    // Fallback: use the date components directly
    const year = nativeDate.getFullYear();
    const month = nativeDate.getMonth() + 1;
    const day = nativeDate.getDate();
    return parseDate(
      `${year}-${String(month).padStart(2, "0")}-${String(day).padStart(
        2,
        "0"
      )}`
    );
  }
};

// Helper function to convert CalendarDate to native Date
const calendarDateToDate = (calendarDate: any): Date => {
  // Use the built-in toDate method from @internationalized/date
  // CalendarDate/CalendarDateTime has a toDate(timeZone) method
  if (typeof calendarDate.toDate === "function") {
    return calendarDate.toDate(getLocalTimeZone());
  }

  // Fallback: manually construct from date components
  const year = calendarDate.year;
  const month = calendarDate.month - 1; // JavaScript months are 0-indexed
  const day = calendarDate.day;
  return new Date(year, month, day, 12, 0, 0); // Set to noon to avoid timezone issues
};

// Helper function to parse date string (YYYY-MM-DD format) as local time
const parseLocalDateTime = (dateString: string): Date => {
  // Date format: YYYY-MM-DD - parse as local date at noon to avoid timezone issues
  const dateParts = dateString.split("-").map(Number);
  const year = dateParts[0] ?? 0;
  const month = dateParts[1] ?? 1;
  const day = dateParts[2] ?? 1;
  return new Date(year, month - 1, day, 12, 0, 0);
};

// Helper function to format Date to local date string (YYYY-MM-DD)
const formatLocalDate = (date: Date): string => {
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, "0");
  const day = String(date.getDate()).padStart(2, "0");
  return `${year}-${month}-${day}`;
};

const computedValue = computed({
  get: () => {
    if (props.modelValue === null || props.modelValue === undefined) {
      return null;
    }

    if (typeof props.modelValue === "string") {
      const date = parseLocalDateTime(props.modelValue);
      return isNaN(date.getTime()) ? null : date;
    }

    return props.modelValue;
  },
  set: (value) => {
    if (value === null) {
      emit("update:modelValue", null);
      emit("cleared");
      return;
    }

    if (value instanceof Date) {
      // Format date manually to avoid timezone issues (YYYY-MM-DD)
      const formattedDate = formatLocalDate(value);
      emit("update:modelValue", formattedDate);
    } else if (
      value &&
      typeof value === "object" &&
      typeof (value as any).toISOString === "function"
    ) {
      // Handle Date-like objects that have toISOString method
      const formattedDate = formatLocalDate(value as any);
      emit("update:modelValue", formattedDate);
    } else {
      emit("update:modelValue", value);
    }

    emit("change", value);
  },
});

const handleClear = () => {
  computedValue.value = null;
};
const inputValue = ref("");
const isUpdatingFromCalendar = ref(false);
const isUpdatingFromInput = ref(false);
const inputRef = ref<any>(null);
const componentRef = ref<HTMLElement | null>(null);
const calendarContentRef = ref<HTMLElement | null>(null);

// Format date for display in input (dd/MM/yyyy format)
const formatDateForDisplay = (value: any) => {
  if (!value) return "";

  try {
    const date = value instanceof Date ? value : new Date(value);
    if (isNaN(date.getTime())) return "";

    // Format: dd/MM/yyyy
    const day = String(date.getDate()).padStart(2, "0");
    const month = String(date.getMonth() + 1).padStart(2, "0");
    const year = date.getFullYear();
    return `${day}/${month}/${year}`;
  } catch {
    return "";
  }
};

// Watch computedValue to update input display and sync with date ref
watch(
  computedValue,
  (newVal) => {
    // Skip if we're in the middle of a calendar update
    if (isUpdatingFromCalendar.value) return;

    isUpdatingFromCalendar.value = true;

    // Update input display only if not updating from input (to preserve user's typing format)
    if (!isUpdatingFromInput.value) {
      inputValue.value = formatDateForDisplay(newVal);
    }

    // Sync to date ref for calendar display (convert to DateValue for UCalendar)
    if (newVal === null) {
      date.value = null;
    } else if (newVal instanceof Date) {
      date.value = dateToCalendarDate(newVal);
    } else if (typeof newVal === "string") {
      const parsedDate = parseLocalDateTime(newVal);
      if (!isNaN(parsedDate.getTime())) {
        date.value = dateToCalendarDate(parsedDate);
      }
    }

    nextTick(() => {
      isUpdatingFromCalendar.value = false;
    });
  },
  { immediate: true }
);

// Watch inputValue to update computedValue (when user types)
watch(inputValue, (newVal) => {
  if (isUpdatingFromCalendar.value) return;

  if (!newVal || newVal.trim() === "") {
    isUpdatingFromInput.value = true;
    computedValue.value = null;
    nextTick(() => {
      isUpdatingFromInput.value = false;
    });
    return;
  }

  const parsedDate = parseManualDate(newVal);
  if (parsedDate && !isNaN(parsedDate.getTime())) {
    // Set flag to prevent input reformatting, but allow date sync
    isUpdatingFromInput.value = true;
    computedValue.value = parsedDate;
    nextTick(() => {
      isUpdatingFromInput.value = false;
    });
  }
});

// Watch date ref (calendar selection) to update computedValue and close popover
watch(date, (newVal, oldVal) => {
  // Only proceed if date actually changed and we're not already updating
  if (newVal && newVal !== oldVal && !isUpdatingFromCalendar.value) {
    // Convert CalendarDate to native Date before updating computedValue
    const nativeDate = calendarDateToDate(newVal);
    computedValue.value = nativeDate;
    // Close popover after date selection
    nextTick(() => {
      open.value = false;
    });
  }
});

// Parse manual date input (format: dd/MM/yyyy)
const parseManualDate = (dateString: string) => {
  if (!dateString) return null;

  const dateParts = dateString.split("/");
  if (dateParts.length !== 3) return null;

  const day = parseInt(dateParts[0] ?? "0", 10);
  const month = parseInt(dateParts[1] ?? "0", 10) - 1; // Month is 0-indexed
  const year = parseInt(dateParts[2] ?? "0", 10);

  if (isNaN(day) || isNaN(month) || isNaN(year)) return null;

  // Create date at noon to avoid timezone issues
  return new Date(year, month, day, 12, 0, 0);
};

const open = ref(false);

// Handle opening popover and maintaining input focus
const handleOpenPopover = async () => {
  open.value = true;
  // Refocus the input after the popover opens to keep it focused
  await nextTick();
  if (inputRef.value?.$el) {
    const input = inputRef.value.$el.querySelector("input");
    if (input) {
      input.focus();
    }
  }
};

// Watch popover open state to blur input when closed
watch(open, (isOpen) => {
  if (!isOpen && inputRef.value?.$el) {
    const input = inputRef.value.$el.querySelector("input");
    if (input) {
      input.blur();
    }
    emit("blur");
  }
});

// Handle clicks outside the component to close popover and blur input
onClickOutside(
  componentRef,
  () => {
    if (open.value) {
      open.value = false;
    }
  },
  {
    ignore: [calendarContentRef],
  }
);
</script>

<template>
  <div ref="componentRef" class="w-full space-y-1">
    <label
      v-if="label"
      :for="id"
      class="block text-sm font-medium text-neutral-700 dark:text-neutral-200"
    >
      {{ label }}
      <span v-if="requiredShow" class="text-red-500">*</span>
    </label>

    <UPopover
      v-model:open="open"
      :dismissible="false"
      :ui="{ content: 'w-(--reka-popper-anchor-width) p-4' }"
    >
      <template #anchor>
        <UInput
          :id="id"
          ref="inputRef"
          v-model="inputValue"
          :placeholder="placeholder"
          :disabled="disabled"
          :icon="icon"
          :size="size"
          color="primary"
          variant="outline"
          class="w-full"
          @focus="handleOpenPopover"
          @click="handleOpenPopover"
        >
          <template v-if="clearable && inputValue" #trailing>
            <UButton
              icon="i-heroicons-x-mark"
              color="neutral"
              variant="link"
              size="xs"
              :padded="false"
              @click.stop="
                () => {
                  inputValue = '';
                  computedValue = null;
                  handleClear();
                }
              "
            />
          </template>
        </UInput>
      </template>

      <template #content>
        <div ref="calendarContentRef">
          <UCalendar v-if="open" v-model="date as any" />
        </div>
      </template>
    </UPopover>

    <p v-if="error" class="text-xs text-red-500">
      {{ error }}
    </p>
  </div>
</template>

<style scoped></style>
