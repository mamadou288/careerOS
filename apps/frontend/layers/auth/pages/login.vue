<template>
  <div
    class="min-h-screen flex items-center justify-center bg-neutral-50 dark:bg-neutral-900"
  >
    <div
      class="w-full max-w-md p-8 bg-white dark:bg-neutral-800 rounded-lg shadow-lg"
    >
      <!-- Logo/Title -->
      <div class="text-center mb-8">
        <h1 class="text-3xl font-bold text-neutral-900 dark:text-white">
          Login
        </h1>
        <p class="mt-2 text-neutral-600 dark:text-neutral-400">
          Sign in to your account
        </p>
      </div>

      <!-- Form -->
      <form @submit.prevent="handleLogin" class="space-y-6" data-testid="login-form">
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

        <!-- Password -->
        <CDInput
          id="password"
          v-model="password"
          label="Password"
          type="password"
          placeholder="••••••••"
          required
          leading-icon="i-heroicons-lock-closed-20-solid"
          data-testid="password-input"
        />

        <!-- Forgot password link -->
        <div class="flex items-center justify-end">
          <NuxtLink
            to="/forgot-password"
            class="text-sm text-primary-600 hover:text-primary-500 dark:text-primary-400"
            data-testid="forgot-password-link"
          >
            Forgot password?
          </NuxtLink>
        </div>

        <!-- Login button -->
        <CDButton
          type="submit"
          :disabled="isLoading"
          class="w-full"
          size="lg"
          data-testid="login-submit-button"
        >
          <span v-if="!isLoading">Sign in</span>
          <span v-else class="flex items-center justify-center gap-2">
            <Icon name="i-heroicons-arrow-path-20-solid" class="animate-spin" />
            Signing in...
          </span>
        </CDButton>
      </form>

      <!-- Social Login Buttons -->
      <AuthSocialLoginButtons :show-divider="true" />

      <!-- Register link -->
      <div class="mt-6 text-center">
        <p class="text-sm text-neutral-600 dark:text-neutral-400">
          Don't have an account?
          <NuxtLink
            to="/register"
            class="font-medium text-primary-600 hover:text-primary-500 dark:text-primary-400"
            data-testid="register-link"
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
 * Login page
 *
 * Allows users to sign in with their email and password,
 * or authenticate via social providers (Google, GitHub, Microsoft)
 */

definePageMeta({
  layout: false, // No layout for the login page
  title: "Login",
});

const email = ref("");
const password = ref("");
const isLoading = ref(false);

const authStore = useAuthStore();
const auth = useAuth();
const toast = useCustomToast();
const router = useRouter();

const handleLogin = async () => {
  if (!email.value || !password.value) {
    toast.add({
      title: "Error",
      description: "Please fill in all fields",
      color: "red",
    });
    return;
  }

  isLoading.value = true;

  try {
    const result = await auth.login(email.value, password.value);

    if (result) {
      authStore.setTokenPairs(result.tokenPair);
      authStore.setUser(result.user);

      toast.add({
        title: "Success",
        description: "Successfully logged in!",
        color: "green",
      });

      // Redirect to home page
      router.push("/");
    } else {
      toast.add({
        title: "Error",
        description: "Invalid email or password",
        color: "red",
      });
    }
  } catch (error) {
    toast.add({
      title: "Error",
      description: "An error occurred during login",
      color: "red",
    });
  } finally {
    isLoading.value = false;
  }
};
</script>
