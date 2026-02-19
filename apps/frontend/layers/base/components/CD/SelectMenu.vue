<template>
  <div class="w-full">
    <UFormField :label="label" :required="required">
      <USelectMenu
        v-model="selectValue"
        :items="options"
        :placeholder="placeholder"
        :disabled="disabled"
        :size="size"
        :color="color"
        :variant="variant"
        :class="selectClass"
        :searchable="searchable"
        :clearable="clearable"
        :multiple="multiple"
        :trailing-icon="trailingIcon"
        :loading="loading"
        value-key="value"
        @update:model-value="handleSelect"
      />
    </UFormField>
  </div>
</template>

<script lang="ts" setup>
interface Props {
  modelValue?: any;
  label?: string;
  placeholder?: string;
  options: Array<any>;
  disabled?: boolean;
  required?: boolean;
  selectClass?: string;
  size?: "xs" | "sm" | "md" | "lg" | "xl";
  color?:
    | "primary"
    | "neutral"
    | "secondary"
    | "success"
    | "info"
    | "warning"
    | "error";
  variant?: "outline" | "soft" | "subtle" | "ghost" | "none";
  searchable?: boolean;
  clearable?: boolean;
  multiple?: boolean;
  trailingIcon?: string;
  loading?: boolean;
}

const props = withDefaults(defineProps<Props>(), {
  modelValue: undefined,
  label: "",
  placeholder: "Select an option",
  disabled: false,
  required: false,
  selectClass: "",
  size: "md",
  color: "primary",
  variant: "outline",
  searchable: false,
  clearable: false,
  multiple: false,
  trailingIcon: undefined,
  loading: false,
});

const emit = defineEmits(["update:modelValue"]);

const selectValue = computed({
  get: () => props.modelValue,
  set: (value) => emit("update:modelValue", value),
});

const handleSelect = (value: any) => {
  emit("update:modelValue", value);
};
</script>

<style></style>
