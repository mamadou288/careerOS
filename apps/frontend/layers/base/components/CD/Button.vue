<template>
  <UButton
    :label="label"
    :type="type"
    :size="size"
    :color="color"
    :variant="variant"
    :icon="icon"
    :trailing-icon="trailingIcon"
    :disabled="disabled"
    :loading="loading"
    :block="block"
    :class="[buttonClass, 'cursor-pointer']"
    @click="$emit('click')"
  >
    <slot />
  </UButton>
</template>

<script lang="ts" setup>
interface Props {
  label?: string;
  type?: "button" | "submit" | "reset";
  size?: "xs" | "sm" | "md" | "lg" | "xl";
  color?:
    | "primary"
    | "neutral"
    | "secondary"
    | "success"
    | "info"
    | "warning"
    | "error";
  variant?: "link" | "solid" | "outline" | "soft" | "ghost";
  icon?: string;
  trailingIcon?: string;
  disabled?: boolean;
  loading?: boolean;
  block?: boolean;
  buttonClass?: string;
}

defineProps<Props>();
defineEmits(["click"]);
</script>
