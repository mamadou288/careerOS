<template>
  <div class="p-6 space-y-8">
    <h2 class="text-3xl font-bold mb-6">Date & Time Pickers</h2>

    <!-- Simple DatePicker -->
    <div class="border rounded-lg p-6 shadow-sm">
      <h3 class="text-xl font-semibold mb-4">📅 DatePicker (Simple)</h3>
      <p class="text-sm text-neutral-600 dark:text-neutral-400 mb-4">
        Simple date picker based on Vue3DatePicker
      </p>

      <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
        <CDDatePicker
          id="date-simple"
          v-model="dates.simple"
          label="Simple date"
          placeholder="Select a date"
        />

        <CDDatePicker
          id="date-with-time"
          v-model="dates.withTime"
          label="Date with time"
          mode="datetime"
          placeholder="Select date and time"
        />

        <CDDatePicker
          id="date-clearable"
          v-model="dates.clearable"
          label="Clearable date"
          :clearable="true"
          placeholder="With clear button"
        />

        <CDDatePicker
          id="date-disabled"
          v-model="dates.disabled"
          label="Disabled date"
          :disabled="true"
          placeholder="Not editable"
        />

        <CDDatePicker
          id="date-min-max"
          v-model="dates.minMax"
          label="Date with limits"
          :min-date="minDate"
          :max-date="maxDate"
          placeholder="Between min and max"
        />
      </div>

      <div class="mt-4 p-3 bg-neutral-100 dark:bg-neutral-800 rounded">
        <p class="text-sm font-mono">
          Values: {{ JSON.stringify(dates, null, 2) }}
        </p>
      </div>
    </div>

    <!-- DateTimePicker -->
    <div class="border rounded-lg p-6 shadow-sm">
      <h3 class="text-xl font-semibold mb-4">🕐 DateTimePicker</h3>
      <p class="text-sm text-neutral-600 dark:text-neutral-400 mb-4">
        Combined date and time picker
      </p>

      <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
        <CDDateTimePicker
          id="datetime-simple"
          v-model="dateTimes.simple"
          label="Date and time"
          placeholder="Select date and time"
        />

        <CDDateTimePicker
          id="datetime-inline"
          v-model="dateTimes.inline"
          label="Inline time picker"
          :time-picker-inline="true"
          placeholder="With inline time picker"
        />
      </div>

      <div class="mt-4 p-3 bg-neutral-100 dark:bg-neutral-800 rounded">
        <p class="text-sm font-mono">
          Values: {{ JSON.stringify(dateTimes, null, 2) }}
        </p>
      </div>
    </div>

    <!-- DateRangePicker -->
    <div class="border rounded-lg p-6 shadow-sm">
      <h3 class="text-xl font-semibold mb-4">📆 DateRangePicker</h3>
      <p class="text-sm text-neutral-600 dark:text-neutral-400 mb-4">
        Date range picker with shortcuts
      </p>

      <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
        <CDDateRangePicker
          id="range-simple"
          v-model="dateRanges.simple"
          label="Date range"
          placeholder="Select a period"
        />

        <CDDateRangePicker
          id="range-shortcuts"
          v-model="dateRanges.withShortcuts"
          label="With shortcuts"
          :shortcuts="true"
          placeholder="With predefined shortcuts"
        />

        <CDDateRangePicker
          id="range-clearable"
          v-model="dateRanges.clearable"
          label="Clearable range"
          :clearable="true"
          placeholder="With clear button"
        />
      </div>

      <div class="mt-4 p-3 bg-neutral-100 dark:bg-neutral-800 rounded">
        <p class="text-sm font-mono">
          Values: {{ JSON.stringify(dateRanges, null, 2) }}
        </p>
      </div>
    </div>

    <!-- DateOrAgeInput -->
    <div class="border rounded-lg p-6 shadow-sm">
      <h3 class="text-xl font-semibold mb-4">🎂 DateOrAgeInput</h3>
      <p class="text-sm text-neutral-600 dark:text-neutral-400 mb-4">
        Smart picker: date of birth or age with automatic conversion
      </p>

      <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
        <CDDateOrAgeInput
          id="dob-simple"
          v-model="dateOfBirth.simple"
          label="Date of birth"
        />

        <CDDateOrAgeInput
          id="dob-required"
          v-model="dateOfBirth.required"
          label="Required date of birth"
          :required-show="true"
        />
      </div>

      <div class="mt-4 p-3 bg-neutral-100 dark:bg-neutral-800 rounded">
        <p class="text-sm font-mono">
          Values: {{ JSON.stringify(dateOfBirth, null, 2) }}
        </p>
      </div>
    </div>

    <!-- TimePicker -->
    <div class="border rounded-lg p-6 shadow-sm">
      <h3 class="text-xl font-semibold mb-4">⏰ TimePicker</h3>
      <p class="text-sm text-neutral-600 dark:text-neutral-400 mb-4">
        Time only picker
      </p>

      <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
        <CDTimePicker v-model="times.simple" />

        <CDTimePicker v-model="times.compact" :compact="true" />

        <CDTimePicker v-model="times.another" />
      </div>

      <div class="mt-4 p-3 bg-neutral-100 dark:bg-neutral-800 rounded">
        <p class="text-sm font-mono">
          Values: {{ JSON.stringify(times, null, 2) }}
        </p>
      </div>
    </div>
  </div>
</template>

<script lang="ts" setup>
const today = new Date();
const minDate = new Date(
  today.getFullYear() - 1,
  today.getMonth(),
  today.getDate()
);
const maxDate = new Date(
  today.getFullYear() + 1,
  today.getMonth(),
  today.getDate()
);

// DatePicker values
const dates = reactive({
  simple: null,
  withTime: null,
  clearable: null,
  disabled: "2024-01-15",
  minMax: null,
});

// DateTimePicker values
const dateTimes = reactive({
  simple: null,
  inline: null,
});

// DateRangePicker values
const dateRanges = reactive({
  simple: null,
  withShortcuts: null,
  clearable: null,
});

// DateOrAgeInput values
const dateOfBirth = reactive({
  simple: null,
  required: null,
});

// TimePicker values
const times = reactive({
  simple: "09:00",
  compact: "14:30",
  another: "18:00",
});
</script>

<style scoped>
/* Styles to ensure proper presentation */
:deep(.dp__theme_light),
:deep(.dp__theme_dark) {
  --dp-font-family: inherit;
}
</style>
