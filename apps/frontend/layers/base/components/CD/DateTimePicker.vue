<script setup lang="ts">
import Vue3DatePicker from "./Vue3DatePicker.vue";

interface Props {
  id: string;
  modelValue: string | undefined | null | Date;
  label?: string;
  error?: string;
  requiredShow?: boolean;
  disabled?: boolean;
  clearable?: boolean;
  placeholder?: string;
  minDate?: Date | string;
  maxDate?: Date | string;
  is24?: boolean;
  timePickerInline?: boolean;
  size?: "sm" | "md" | "lg";
}

const props = withDefaults(defineProps<Props>(), {
  label: "",
  error: "",
  requiredShow: false,
  disabled: false,
  clearable: true,
  placeholder: "Select a date and time",
  is24: true,
  timePickerInline: true,
  size: "lg",
});

const emit = defineEmits([
  "update:modelValue",
  "change",
  "blur",
  "focus",
  "cleared",
]);
</script>

<template>
  <Vue3DatePicker
    :id="id"
    :model-value="modelValue"
    :label="label"
    :error="error"
    :required-show="requiredShow"
    :disabled="disabled"
    :clearable="clearable"
    :placeholder="placeholder"
    :min-date="minDate"
    :max-date="maxDate"
    mode="datetime"
    :enable-time-picker="true"
    :time-picker-inline="timePickerInline"
    :is24="is24"
    format="dd/MM/yyyy HH:mm"
    :size="size"
    @update:model-value="$emit('update:modelValue', $event)"
    @change="$emit('change', $event)"
    @blur="$emit('blur')"
    @focus="$emit('focus')"
    @cleared="$emit('cleared')"
  />
</template>
