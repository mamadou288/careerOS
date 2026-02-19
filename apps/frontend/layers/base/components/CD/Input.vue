<template>
  <div class="w-full">
    <UFormField :label="label" :required="required" class="w-full">
      <UInput
        v-model="inputValue"
        :type="type"
        :placeholder="placeholder"
        :disabled="disabled"
        :required="required"
        :size="size"
        :color="color"
        :variant="variant"
        :class="['w-full', inputClass]"
        :leading-icon="leadingIcon"
        :trailing-icon="trailingIcon"
        :min="min"
        :max="max"
        :step="step"
        :maxlength="maxlength"
        :autocomplete="autocomplete"
        @update:model-value="handleInput"
        :ui="{
          base: 'h-10',
        }"
      />
    </UFormField>
  </div>
</template>

<script lang="ts" setup>
interface Props {
  modelValue?: string | number;
  label?: string;
  type?: string;
  placeholder?: string;
  disabled?: boolean;
  required?: boolean;
  inputClass?: string;
  size?: "xs" | "sm" | "md" | "lg" | "xl";
  color?:
    | "primary"
    | "neutral"
    | "secondary"
    | "success"
    | "info"
    | "warning"
    | "error";
  variant?: "outline" | "none";
  leadingIcon?: string;
  trailingIcon?: string;
  // Props for number input
  min?: number | string;
  max?: number | string;
  step?: number | string;
  // Other HTML props
  maxlength?: number;
  autocomplete?: string;
}

const props = withDefaults(defineProps<Props>(), {
  modelValue: "",
  label: "",
  type: "text",
  placeholder: "",
  disabled: false,
  required: false,
  inputClass: "",
  size: "md",
  color: "primary",
  variant: "outline",
  leadingIcon: undefined,
  trailingIcon: undefined,
  min: undefined,
  max: undefined,
  step: undefined,
  maxlength: undefined,
  autocomplete: undefined,
});

const emit = defineEmits(["update:modelValue"]);

const inputValue = computed({
  get: () => props.modelValue,
  set: (value) => emit("update:modelValue", value),
});

const handleInput = (value: string | number) => {
  emit("update:modelValue", value);
};
</script>
