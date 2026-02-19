<template>
  <div class="p-6 border rounded-lg shadow-sm w-1/2 mt-8">
    <h2 class="text-2xl font-bold mb-6">Date & Time</h2>

    <div class="space-y-6">
      <!-- DatePicker Section -->
      <div>
        <h3 class="text-lg font-semibold mb-3">DatePicker</h3>
        <div class="space-y-3">
          <div class="bg-gray-50 dark:bg-gray-900 p-3 rounded-lg">
            <h4 class="text-sm font-medium mb-2">Simple date</h4>
            <CDDatePicker
              id="date-simple"
              v-model="dates.simple"
              label="Date of birth"
              placeholder="Select a date"
              class="w-full"
            />
            <p
              v-if="dates.simple"
              class="mt-2 text-sm text-gray-600 dark:text-gray-400"
            >
              Value: {{ dates.simple }}
            </p>
          </div>

          <div class="bg-gray-50 dark:bg-gray-900 p-3 rounded-lg">
            <h4 class="text-sm font-medium mb-2">Date with time</h4>
            <CDDatePicker
              id="date-time"
              v-model="dates.datetime"
              label="Appointment date and time"
              mode="datetime"
              placeholder="Select a date and time"
              class="w-full"
            />
            <p
              v-if="dates.datetime"
              class="mt-2 text-sm text-gray-600 dark:text-gray-400"
            >
              Value: {{ dates.datetime }}
            </p>
          </div>

          <div class="bg-gray-50 dark:bg-gray-900 p-3 rounded-lg">
            <h4 class="text-sm font-medium mb-2">Date with constraints</h4>
            <CDDatePicker
              id="date-constrained"
              v-model="dates.constrained"
              label="Future date only"
              :min-date="minDate"
              :max-date="maxDate"
              placeholder="Select a date"
              class="w-full"
            />
            <p class="mt-2 text-xs text-gray-500 dark:text-gray-500">
              Min: Today | Max: In 30 days
            </p>
          </div>

          <div class="bg-gray-50 dark:bg-gray-900 p-3 rounded-lg">
            <h4 class="text-sm font-medium mb-2">Date with error</h4>
            <CDDatePicker
              id="date-error"
              v-model="dates.error"
              label="Required date"
              :required-show="true"
              error="This field is required"
              placeholder="Select a date"
              class="w-full"
            />
          </div>

          <div class="bg-gray-50 dark:bg-gray-900 p-3 rounded-lg">
            <h4 class="text-sm font-medium mb-2">Disabled date</h4>
            <CDDatePicker
              id="date-disabled"
              v-model="dates.disabled"
              label="Non-editable date"
              disabled
              placeholder="Select a date"
              class="w-full"
            />
          </div>
        </div>
      </div>

      <!-- TimePicker Section -->
      <div>
        <h3 class="text-lg font-semibold mb-3">TimePicker</h3>
        <div class="grid grid-cols-2 gap-3">
          <div class="bg-gray-50 dark:bg-gray-900 p-3 rounded-lg">
            <h4 class="text-sm font-medium mb-2">Standard format</h4>
            <CDTimePicker v-model="times.standard" />
          </div>
          <div class="bg-gray-50 dark:bg-gray-900 p-3 rounded-lg">
            <h4 class="text-sm font-medium mb-2">Compact format</h4>
            <CDTimePicker v-model="times.compact" compact />
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script lang="ts" setup>
// Dates for demonstrations
const dates = reactive({
  simple: null as string | null,
  datetime: null as string | null,
  constrained: null as string | null,
  error: null as string | null,
  disabled: null as string | null,
});

// Date constraints (today to +30 days)
const minDate = ref<Date | undefined>(undefined);
const maxDate = ref<Date | undefined>(undefined);

const times = reactive({
  standard: "09:00",
  compact: "14:30",
});

// Initialize dates only on client side to avoid SSR hydration errors
onMounted(() => {
  const now = new Date();
  dates.simple = now.toISOString();
  dates.datetime = now.toISOString();
  dates.disabled = now.toISOString();

  // Initialize date constraints
  minDate.value = new Date();
  maxDate.value = new Date();
  maxDate.value.setDate(maxDate.value.getDate() + 30);
});
</script>

<style></style>
