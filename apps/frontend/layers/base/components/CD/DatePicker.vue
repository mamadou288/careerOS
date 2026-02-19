<script setup lang="ts">
import Vue3DatePicker from "./Vue3DatePicker.vue";

interface Props {
  id?: string;
  modelValue: string | undefined | null;
  label?: string;
  error?: string;
  requiredShow?: boolean;
  color?: "primary" | "neutral";
  size?: "sm" | "md" | "lg";
  mode?: "date" | "datetime";
  disabled?: boolean;
  clearable?: boolean;
  placeholder?: string;
  minDate?: Date;
  maxDate?: Date;
}

const props = withDefaults(defineProps<Props>(), {
  id: () => `date-picker-${Math.random().toString(36).substr(2, 9)}`,
  label: "",
  error: "",
  requiredShow: false,
  color: "primary",
  size: "lg",
  disabled: false,
  clearable: true,
  placeholder: "Select a date",
  minDate: undefined,
  maxDate: undefined,
  mode: "date",
});

const emit = defineEmits([
  "update:modelValue",
  "change",
  "blur",
  "focus",
  "cleared",
]);

const handleUpdate = (value: any) => {
  emit("update:modelValue", value);
};

const handleChange = (value: any) => {
  emit("change", value);
};

const handleBlur = () => {
  emit("blur");
};

const handleFocus = () => {
  emit("focus");
};

const handleCleared = () => {
  emit("cleared");
};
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
    :mode="mode"
    :enable-time-picker="mode === 'datetime'"
    @update:model-value="handleUpdate"
    @change="handleChange"
    @blur="handleBlur"
    @focus="handleFocus"
    @cleared="handleCleared"
  />
</template>
