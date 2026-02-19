<script setup lang="ts">
/**
 * AuthPasswordInput component
 *
 * Password input with:
 * - Show/hide password toggle
 * - Strength indicator (optional)
 * - Real-time validation with criteria
 * - Dark mode support
 * - Uses UInput with #trailing slot
 */

interface Props {
  id?: string;
  label?: string;
  modelValue?: string;
  placeholder?: string;
  autocomplete?: string;
  required?: boolean;
  icon?: string;
  showStrengthIndicator?: boolean;
}

const props = withDefaults(defineProps<Props>(), {
  id: "password",
  label: "Password",
  modelValue: "",
  placeholder: "••••••••",
  autocomplete: "current-password",
  required: false,
  icon: "i-lucide-lock",
  showStrengthIndicator: false,
});

const emit = defineEmits<{
  "update:modelValue": [value: string];
  "strength-change": [score: number];
}>();

const showPassword = ref(false);
const isFocused = ref(false);

const inputType = computed(() => (showPassword.value ? "text" : "password"));
const trailingIcon = computed(() =>
  showPassword.value ? "i-lucide-eye-off" : "i-lucide-eye"
);

const togglePassword = () => {
  showPassword.value = !showPassword.value;
};

const handleFocus = () => {
  isFocused.value = true;
};

const handleBlur = () => {
  // Delay hiding to allow interaction with tooltip
  setTimeout(() => {
    isFocused.value = false;
  }, 150);
};

// Password strength calculation
type StrengthLevel = {
  score: number;
  label: string;
  color: string;
};

const strengthLevels: StrengthLevel[] = [
  { score: 0, label: "Very weak", color: "bg-red-500" },
  { score: 1, label: "Weak", color: "bg-orange-500" },
  { score: 2, label: "Fair", color: "bg-yellow-500" },
  { score: 3, label: "Good", color: "bg-blue-500" },
  { score: 4, label: "Strong", color: "bg-green-500" },
  { score: 5, label: "Very strong", color: "bg-green-600" },
];

const passwordStrength = computed(() => {
  const password = props.modelValue;

  if (!password) return strengthLevels[0]!;

  let score = 0;
  const checks = {
    length: password.length >= 8,
    lowercase: /[a-z]/.test(password),
    uppercase: /[A-Z]/.test(password),
    numbers: /\d/.test(password),
    special: /[@$!%*?&]/.test(password),
  };

  // Calculate score based on criteria
  score += checks.length ? 1 : 0;
  score += checks.lowercase ? 1 : 0;
  score += checks.uppercase ? 1 : 0;
  score += checks.numbers ? 1 : 0;
  score += checks.special ? 1 : 0;

  // Ensure score is between 0 and 5
  const validScore = Math.max(0, Math.min(5, score));
  return strengthLevels[validScore]!;
});

// Password validation criteria
const passwordCriteria = computed(() => {
  const password = props.modelValue;
  return [
    {
      id: "length",
      label: "At least 8 characters",
      valid: password.length >= 8,
    },
    {
      id: "lowercase",
      label: "One lowercase letter",
      valid: /[a-z]/.test(password),
    },
    {
      id: "uppercase",
      label: "One uppercase letter",
      valid: /[A-Z]/.test(password),
    },
    {
      id: "numbers",
      label: "One number",
      valid: /\d/.test(password),
    },
    {
      id: "special",
      label: "One special character",
      valid: /[@$!%*?&]/.test(password),
    },
  ];
});

// Calculate progress width
const strengthProgress = computed(() => {
  const strength = passwordStrength.value;
  if (!strength) return "0%";
  return `${(strength.score / 5) * 100}%`;
});

// Watch password strength changes and emit to parent
watch(
  passwordStrength,
  (newStrength) => {
    if (newStrength) {
      emit("strength-change", newStrength.score);
    }
  },
  { immediate: true }
);
</script>

<template>
  <div class="relative w-full">
    <!-- FormField wrapper for the label -->
    <UFormField :label="label" :required="required" class="w-full">
      <UInput
        :id="id"
        :model-value="modelValue"
        :type="inputType"
        :placeholder="placeholder"
        :autocomplete="autocomplete"
        :icon="icon"
        class="w-full"
        :ui="{ trailing: 'pe-1', base: 'h-10' }"
        @update:model-value="(value) => emit('update:modelValue', value)"
        @focus="handleFocus"
        @blur="handleBlur"
      >
        <template v-if="modelValue" #trailing>
          <UButton
            color="neutral"
            variant="link"
            size="sm"
            :icon="trailingIcon"
            :aria-label="
              showPassword
                ? 'Hide password'
                : 'Show password'
            "
            :aria-pressed="showPassword"
            :aria-controls="id"
            @click="togglePassword"
          />
        </template>
      </UInput>
    </UFormField>

    <!-- Tooltip for password requirements -->
    <div
      v-if="showStrengthIndicator && isFocused"
      class="absolute top-full left-0 mt-2 w-80 bg-white dark:bg-neutral-800 border border-neutral-200 dark:border-neutral-700 rounded-lg shadow-lg p-4 z-50"
    >
      <!-- Password strength indicator (shown only when field has content) -->
      <div v-if="modelValue" class="mb-3">
        <div class="flex items-center justify-between mb-2">
          <span class="text-xs text-neutral-500 dark:text-neutral-400">
            Password strength
          </span>
          <span
            class="text-xs font-medium"
            :class="{
              'text-red-500': passwordStrength.score <= 1,
              'text-orange-500': passwordStrength.score === 2,
              'text-yellow-500': passwordStrength.score === 3,
              'text-blue-500': passwordStrength.score === 4,
              'text-green-500': passwordStrength.score === 5,
            }"
          >
            {{ passwordStrength.label }}
          </span>
        </div>
        <div
          class="w-full h-1 bg-neutral-200 rounded-full overflow-hidden dark:bg-neutral-700"
        >
          <div
            class="h-full transition-all duration-300"
            :class="passwordStrength.color"
            :style="{ width: strengthProgress }"
          />
        </div>
      </div>

      <!-- Password criteria -->
      <div class="space-y-2">
        <p
          class="text-xs font-medium text-neutral-600 dark:text-neutral-300 mb-2"
        >
          Password requirements:
        </p>
        <div class="grid grid-cols-1 gap-1">
          <div
            v-for="criteria in passwordCriteria"
            :key="criteria.id"
            class="flex items-center gap-2 text-xs transition-colors duration-200"
          >
            <Icon
              :name="
                criteria.valid
                  ? 'i-heroicons-check-circle-20-solid'
                  : 'i-heroicons-x-circle-20-solid'
              "
              :class="[
                'w-4 h-4 transition-colors duration-200',
                criteria.valid
                  ? 'text-green-500 dark:text-green-400'
                  : 'text-neutral-400 dark:text-neutral-500',
              ]"
            />
            <span
              :class="[
                'transition-colors duration-200',
                criteria.valid
                  ? 'text-green-700 dark:text-green-300 line-through'
                  : 'text-neutral-600 dark:text-neutral-400',
              ]"
            >
              {{ criteria.label
              }}{{ criteria.id === "special" ? " (@$!%*?&)" : "" }}
            </span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
/* Hide the password reveal button in Edge */
::-ms-reveal {
  display: none;
}
</style>
