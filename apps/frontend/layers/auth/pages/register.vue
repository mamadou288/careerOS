<template>
  <div
    class="min-h-screen flex items-center justify-center bg-neutral-50 dark:bg-neutral-900 py-12 px-4"
  >
    <div
      class="w-full max-w-md p-8 bg-white dark:bg-neutral-800 rounded-lg shadow-lg"
    >
      <!-- Logo/Title -->
      <div class="text-center mb-8">
        <h1 class="text-3xl font-bold text-neutral-900 dark:text-white">
          Register
        </h1>
        <p class="mt-2 text-neutral-600 dark:text-neutral-400">
          Create your account for free
        </p>
      </div>

      <!-- Form -->
      <form @submit.prevent="handleRegister" class="space-y-6" data-testid="register-form">
        <!-- First name -->
        <CDInput
          id="firstName"
          v-model="firstName"
          label="First name"
          type="text"
          placeholder="John"
          required
          leading-icon="i-heroicons-user-20-solid"
          data-testid="first-name-input"
        />

        <!-- Last name -->
        <CDInput
          id="lastName"
          v-model="lastName"
          label="Last name"
          type="text"
          placeholder="Doe"
          required
          leading-icon="i-heroicons-user-20-solid"
          data-testid="last-name-input"
        />

        <!-- Phone (optional) -->
        <CDInput
          id="phone"
          v-model="phoneNumber"
          label="Phone (optional)"
          type="tel"
          placeholder="+1 555 123 4567"
          leading-icon="i-heroicons-phone-20-solid"
          data-testid="phone-input"
        />

        <!-- Email -->
        <CDInput
          id="email"
          v-model="email"
          label="Email"
          type="email"
          placeholder="your@email.com"
          required
          leading-icon="i-heroicons-envelope-20-solid"
          data-testid="email-input"
        />

        <!-- Password with strength indicator -->
        <AuthPasswordInput
          id="password"
          v-model="password"
          label="Password"
          placeholder="Create a password"
          :required="true"
          :show-strength-indicator="true"
          @strength-change="onPasswordStrengthChange"
          data-testid="password-input"
        />

        <!-- Confirm password -->
        <AuthPasswordInput
          id="confirmPassword"
          v-model="confirmPassword"
          label="Confirm password"
          placeholder="Confirm your password"
          :required="true"
          data-testid="confirm-password-input"
        />

        <!-- Register button -->
        <CDButton type="submit" :disabled="isLoading" class="w-full" size="lg" data-testid="register-submit-button">
          <span v-if="!isLoading">Create my account</span>
          <span v-else class="flex items-center justify-center gap-2">
            <Icon name="i-heroicons-arrow-path-20-solid" class="animate-spin" />
            Registering...
          </span>
        </CDButton>
      </form>

      <!-- Social Login Buttons -->
      <AuthSocialLoginButtons :show-divider="true" />

      <!-- Login link -->
      <div class="mt-6 text-center">
        <p class="text-sm text-neutral-600 dark:text-neutral-400">
          Already have an account?
          <NuxtLink
            to="/login"
            class="font-medium text-primary-600 hover:text-primary-500 dark:text-primary-400"
            data-testid="login-link"
          >
            Sign in
          </NuxtLink>
        </p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import type { IUserRegister } from "../types/IUsers";

/**
 * Registration page
 *
 * Allows new users to create an account with email and password,
 * or authenticate via social providers (Google, GitHub, Microsoft)
 */

definePageMeta({
  layout: false, // No layout for the registration page
  title: "Register",
});

const firstName = ref("");
const lastName = ref("");
const phoneNumber = ref("");
const email = ref("");
const password = ref("");
const confirmPassword = ref("");
const isLoading = ref(false);
const passwordScore = ref(0);

const onPasswordStrengthChange = (score: number) => {
  passwordScore.value = score;
};

const auth = useAuth();
const toast = useCustomToast();
const router = useRouter();

const handleRegister = async () => {
  // Validation
  if (!firstName.value || !lastName.value || !email.value || !password.value) {
    toast.add({
      title: "Error",
      description: "Please fill in all required fields",
      color: "red",
    });
    return;
  }

  if (password.value.length < 8) {
    toast.add({
      title: "Error",
      description: "Password must be at least 8 characters",
      color: "red",
    });
    return;
  }

  if (password.value !== confirmPassword.value) {
    toast.add({
      title: "Error",
      description: "Passwords do not match",
      color: "red",
    });
    return;
  }

  isLoading.value = true;

  try {
    const userRegister: IUserRegister = {
      email: email.value,
      password: password.value,
      profile: {
        first_name: firstName.value,
        last_name: lastName.value,
        phone_number: phoneNumber.value || undefined,
      },
    };

    const response = await auth.register(userRegister);

    if (response?.ok) {
      toast.add({
        title: "Success",
        description:
          "Account created successfully! You can now sign in.",
        color: "green",
      });

      // Redirect to login page
      router.push("/login");
    }
  } catch (error) {
    // Error is already handled in useAuth
  } finally {
    isLoading.value = false;
  }
};
</script>
