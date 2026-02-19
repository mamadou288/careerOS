<template>
  <div class="min-h-screen flex items-center justify-center bg-neutral-50 dark:bg-neutral-900">
    <div class="w-full max-w-md p-8 bg-white dark:bg-neutral-800 rounded-lg shadow-lg">
      <!-- Logo/Title -->
      <div class="text-center mb-8">
        <h1 class="text-3xl font-bold text-neutral-900 dark:text-white">
          Forgot password
        </h1>
        <p class="mt-2 text-neutral-600 dark:text-neutral-400">
          Enter your email to reset your password
        </p>
      </div>

      <!-- Success -->
      <div
        v-if="isSuccess"
        class="mb-6 p-4 bg-green-50 dark:bg-green-900/20 border border-green-200 dark:border-green-800 rounded-lg"
      >
        <div class="flex items-start gap-3">
          <Icon name="i-heroicons-check-circle-20-solid" class="w-5 h-5 text-green-600 dark:text-green-400 flex-shrink-0 mt-0.5" />
          <div>
            <p class="text-sm font-medium text-green-800 dark:text-green-200">
              Email sent!
            </p>
            <p class="mt-1 text-sm text-green-700 dark:text-green-300">
              Check your inbox to reset your password.
            </p>
          </div>
        </div>
      </div>

      <!-- Form -->
      <form v-if="!isSuccess" @submit.prevent="handleReset" class="space-y-6">
        <!-- Email -->
        <CDInput
          id="email"
          v-model="email"
          label="Email"
          type="email"
          placeholder="your@email.com"
          required
          leading-icon="i-heroicons-envelope-20-solid"
        />

        <!-- Reset button -->
        <CDButton
          type="submit"
          :disabled="isLoading"
          class="w-full"
          size="lg"
        >
          <span v-if="!isLoading">Send reset link</span>
          <span v-else class="flex items-center justify-center gap-2">
            <Icon name="i-heroicons-arrow-path-20-solid" class="animate-spin" />
            Sending...
          </span>
        </CDButton>
      </form>

      <!-- Back links -->
      <div class="mt-6 text-center space-y-2">
        <NuxtLink
          to="/login"
          class="block text-sm font-medium text-primary-600 hover:text-primary-500 dark:text-primary-400"
        >
          ← Back to login
        </NuxtLink>
        <p class="text-sm text-neutral-600 dark:text-neutral-400">
          Don't have an account?
          <NuxtLink
            to="/register"
            class="font-medium text-primary-600 hover:text-primary-500 dark:text-primary-400"
          >
            Create an account
          </NuxtLink>
        </p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
/**
 * Forgot password page
 *
 * Allows users to request a password reset link
 */

definePageMeta({
  layout: false, // No layout for the forgot password page
  title: "Forgot password",
});

const email = ref("");
const isLoading = ref(false);
const isSuccess = ref(false);

const auth = useAuth();
const toast = useCustomToast();

const handleReset = async () => {
  if (!email.value) {
    toast.add({
      title: "Error",
      description: "Please enter your email address",
      color: "red",
    });
    return;
  }

  isLoading.value = true;

  try {
    const response = await auth.reset(email.value);

    if (response?.ok) {
      isSuccess.value = true;
      toast.add({
        title: "Success",
        description: "A password reset email has been sent",
        color: "green",
      });
    } else {
      toast.add({
        title: "Error",
        description: "This email address does not exist",
        color: "red",
      });
    }
  } catch (error) {
    toast.add({
      title: "Error",
      description: "An error occurred while sending the email",
      color: "red",
    });
  } finally {
    isLoading.value = false;
  }
};
</script>

