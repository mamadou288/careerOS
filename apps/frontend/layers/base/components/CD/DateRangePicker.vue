<script setup lang="ts">
import { ref, computed } from "vue";
import { CalendarDate } from "@internationalized/date";
import { format } from "date-fns";
import { enUS } from "date-fns/locale";

interface DateRange {
  start: string;
  end: string;
}

interface Props {
  id: string;
  modelValue?: DateRange | null;
  label?: string;
  error?: string;
  requiredShow?: boolean;
  color?: "primary" | "neutral";
  size?: "sm" | "md" | "lg";
  disabled?: boolean;
  clearable?: boolean;
  placeholder?: string;
  minDate?: Date;
  maxDate?: Date;
  shortcuts?: boolean;
}

const props = withDefaults(defineProps<Props>(), {
  label: "",
  error: "",
  requiredShow: false,
  color: "primary",
  size: "lg",
  disabled: false,
  clearable: false,
  placeholder: "Select a date range",
  minDate: undefined,
  maxDate: undefined,
  shortcuts: true,
  modelValue: null,
});

const emit = defineEmits(["update:modelValue"]);

// Popover state
const isOpen = ref(false);

// Convert model value to CalendarDate range object
const selectedRange = computed({
  get: () => {
    if (!props.modelValue?.start || !props.modelValue?.end) return undefined;
    try {
      const startDate = new Date(props.modelValue.start);
      const endDate = new Date(props.modelValue.end);

      return {
        start: new CalendarDate(
          startDate.getFullYear(),
          startDate.getMonth() + 1,
          startDate.getDate()
        ),
        end: new CalendarDate(
          endDate.getFullYear(),
          endDate.getMonth() + 1,
          endDate.getDate()
        ),
      };
    } catch {
      return undefined;
    }
  },
  set: (value: { start: CalendarDate; end: CalendarDate } | undefined) => {
    if (!value) {
      emit("update:modelValue", null);
      return;
    }

    // Verify that start and end exist (to avoid errors during partial selection)
    if (!value.start || !value.end) {
      return;
    }

    // Convert CalendarDate to ISO strings
    const startDate = new Date(
      value.start.year,
      value.start.month - 1,
      value.start.day
    );
    const endDate = new Date(
      value.end.year,
      value.end.month - 1,
      value.end.day
    );

    emit("update:modelValue", {
      start: format(startDate, "yyyy-MM-dd"),
      end: format(endDate, "yyyy-MM-dd"),
    });
  },
});

// Convert min/max dates to CalendarDate
const minCalendarDate = computed(() => {
  if (!props.minDate) return undefined;
  return new CalendarDate(
    props.minDate.getFullYear(),
    props.minDate.getMonth() + 1,
    props.minDate.getDate()
  );
});

const maxCalendarDate = computed(() => {
  if (!props.maxDate) return undefined;
  return new CalendarDate(
    props.maxDate.getFullYear(),
    props.maxDate.getMonth() + 1,
    props.maxDate.getDate()
  );
});

// Format the date range for display
const displayValue = computed(() => {
  if (
    !selectedRange.value ||
    !selectedRange.value.start ||
    !selectedRange.value.end
  )
    return "";
  try {
    const startDate = new Date(
      selectedRange.value.start.year,
      selectedRange.value.start.month - 1,
      selectedRange.value.start.day
    );
    const endDate = new Date(
      selectedRange.value.end.year,
      selectedRange.value.end.month - 1,
      selectedRange.value.end.day
    );

    const startStr = format(startDate, "dd/MM/yyyy", { locale: enUS });
    const endStr = format(endDate, "dd/MM/yyyy", { locale: enUS });

    return `${startStr} - ${endStr}`;
  } catch {
    return "";
  }
});

// Function to clear the range
const clearRange = () => {
  selectedRange.value = undefined;
  isOpen.value = false;
};

// Function called when updating the range
const handleRangeUpdate = (range: any) => {
  // Close popover only if we have a complete range (start and end)
  if (range && range.start && range.end) {
    isOpen.value = false;
  }
};

// Function to handle click on input
const handleInputClick = () => {
  if (props.disabled) {
    return;
  }

  // Simple toggle, spurious events are blocked
  isOpen.value = !isOpen.value;
};

// Predefined shortcuts
const shortcuts = computed(() => [
  {
    label: "Today",
    range: () => {
      const today = new Date();
      return {
        start: format(today, "yyyy-MM-dd"),
        end: format(today, "yyyy-MM-dd"),
      };
    },
  },
  {
    label: "Last 7 days",
    range: () => {
      const end = new Date();
      const start = new Date();
      start.setDate(start.getDate() - 6);
      return {
        start: format(start, "yyyy-MM-dd"),
        end: format(end, "yyyy-MM-dd"),
      };
    },
  },
  {
    label: "Last 30 days",
    range: () => {
      const end = new Date();
      const start = new Date();
      start.setDate(start.getDate() - 29);
      return {
        start: format(start, "yyyy-MM-dd"),
        end: format(end, "yyyy-MM-dd"),
      };
    },
  },
  {
    label: "This month",
    range: () => {
      const now = new Date();
      const start = new Date(now.getFullYear(), now.getMonth(), 1);
      const end = new Date(now.getFullYear(), now.getMonth() + 1, 0);
      return {
        start: format(start, "yyyy-MM-dd"),
        end: format(end, "yyyy-MM-dd"),
      };
    },
  },
]);

const applyShortcut = (shortcut: any) => {
  emit("update:modelValue", shortcut.range());
  isOpen.value = false;
};
</script>

<template>
  <div class="space-y-1">
    <label
      v-if="label"
      :for="id"
      class="block text-sm font-medium text-neutral-700 dark:text-neutral-200"
    >
      {{ label }}
      <span v-if="requiredShow" class="text-red-500">*</span>
    </label>

    <UPopover
      v-model:open="isOpen"
      :content="{ side: 'bottom', align: 'start', sideOffset: 4 }"
    >
      <template #anchor>
        <!-- Custom input that looks like FormInput -->
        <div
          :id="id"
          class="relative w-full flex items-center gap-2 px-3 py-2 text-left bg-white dark:bg-neutral-900 text-neutral-900 dark:text-white ring-1 ring-inset ring-neutral-300 dark:ring-neutral-700 rounded-md cursor-pointer focus:outline-none focus:ring-2 focus:ring-primary-500 focus:ring-offset-0 focus:border-primary-500 dark:focus:ring-primary-400 dark:focus:border-primary-400 transition-colors h-9"
          :class="{
            'opacity-50 cursor-not-allowed': disabled,
            'ring-2 ring-primary-500 border-primary-500': isOpen,
          }"
          :tabindex="disabled ? -1 : 0"
          @click="handleInputClick"
          @keydown.enter="handleInputClick"
          @keydown.space.prevent="handleInputClick"
        >
          <!-- Calendar icon (unchanged) -->
          <UIcon
            name="i-heroicons-calendar-days"
            class="h-4 w-4 text-neutral-400 dark:text-neutral-500 flex-shrink-0"
          />

          <!-- Date range text or placeholder -->
          <span
            class="flex-1 text-sm"
            :class="{
              'text-neutral-900 dark:text-white': displayValue,
              'text-neutral-500': !displayValue,
            }"
          >
            {{ displayValue || placeholder }}
          </span>

          <!-- Clear button in trailing position -->
          <UButton
            v-if="clearable && selectedRange"
            color="neutral"
            variant="link"
            size="sm"
            icon="i-heroicons-x-mark"
            aria-label="Clear range"
            :padded="false"
            @click.stop="clearRange"
            class="h-4 w-4 flex items-center justify-center text-neutral-400 hover:text-neutral-600 cursor-pointer"
          />
        </div>
      </template>

      <template #content>
        <div class="flex">
          <!-- Shortcuts on the left (if enabled) -->
          <div
            v-if="shortcuts && props.shortcuts"
            class="border-r border-neutral-200 dark:border-neutral-700 p-3 w-36"
          >
            <h4
              class="text-sm font-medium text-neutral-900 dark:text-white mb-3"
            >
              Shortcuts
            </h4>
            <div class="space-y-1">
              <UButton
                v-for="shortcut in shortcuts"
                :key="shortcut.label"
                color="neutral"
                variant="ghost"
                size="sm"
                :label="shortcut.label"
                class="w-full justify-start"
                @click="applyShortcut(shortcut)"
              />
            </div>
          </div>

          <!-- Calendar on the right -->
          <div class="p-4">
            <UCalendar
              v-model="selectedRange"
              range
              :color="color"
              :size="size"
              :min-value="minCalendarDate"
              :max-value="maxCalendarDate"
              :number-of-months="2"
              @update:model-value="handleRangeUpdate"
              class="cursor-pointer"
            />
          </div>
        </div>
      </template>
    </UPopover>

    <p v-if="error" class="text-sm text-red-500">
      {{ error }}
    </p>
  </div>
</template>
