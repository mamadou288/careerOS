<script setup lang="ts">
/**
 * SocialLoginButtons component
 *
 * Displays OAuth social login buttons for Google, GitHub, and Microsoft.
 * Uses backend-initiated OAuth flow with simple anchor links that redirect
 * to the backend OAuth endpoints.
 */

interface Props {
  /**
   * Whether to show a divider above the buttons with "Or continue with" text
   */
  showDivider?: boolean;
}

withDefaults(defineProps<Props>(), {
  showDivider: true,
});

const config = useRuntimeConfig();

/**
 * Compute the backend URL for OAuth endpoints.
 * The runtime config baseUrl includes /api suffix, but OAuth endpoints
 * are at the root level (e.g., /dj-rest-auth/google/).
 */
const backendUrl = computed(() => {
  const baseUrl = config.public.baseUrl as string || 'http://localhost:8000/api';
  // Remove /api suffix if present to get the root backend URL
  return baseUrl.replace(/\/api\/?$/, '');
});

/**
 * OAuth provider configuration
 */
const providers = [
  {
    id: 'google',
    name: 'Google',
    icon: 'i-logos-google-icon',
    bgColor: 'bg-white dark:bg-neutral-700',
    hoverBgColor: 'hover:bg-neutral-50 dark:hover:bg-neutral-600',
    textColor: 'text-neutral-700 dark:text-neutral-200',
    borderColor: 'border-neutral-300 dark:border-neutral-600',
  },
  {
    id: 'github',
    name: 'GitHub',
    icon: 'i-mdi-github',
    bgColor: 'bg-neutral-900 dark:bg-neutral-800',
    hoverBgColor: 'hover:bg-neutral-800 dark:hover:bg-neutral-700',
    textColor: 'text-white',
    borderColor: 'border-neutral-900 dark:border-neutral-700',
  },
  {
    id: 'microsoft',
    name: 'Microsoft',
    icon: 'i-logos-microsoft-icon',
    bgColor: 'bg-white dark:bg-neutral-700',
    hoverBgColor: 'hover:bg-neutral-50 dark:hover:bg-neutral-600',
    textColor: 'text-neutral-700 dark:text-neutral-200',
    borderColor: 'border-neutral-300 dark:border-neutral-600',
  },
] as const;

/**
 * Get the OAuth URL for a provider
 */
const getOAuthUrl = (providerId: string): string => {
  return `${backendUrl.value}/dj-rest-auth/${providerId}/`;
};
</script>

<template>
  <div class="w-full">
    <!-- Divider -->
    <div v-if="showDivider" class="relative my-6">
      <div class="absolute inset-0 flex items-center">
        <div class="w-full border-t border-neutral-300 dark:border-neutral-600" />
      </div>
      <div class="relative flex justify-center text-sm">
        <span class="px-4 bg-white dark:bg-neutral-800 text-neutral-500 dark:text-neutral-400">
          Or continue with
        </span>
      </div>
    </div>

    <!-- Social Login Buttons -->
    <div class="space-y-3">
      <a
        v-for="provider in providers"
        :key="provider.id"
        :href="getOAuthUrl(provider.id)"
        class="flex items-center justify-center gap-3 w-full px-4 py-3 border rounded-lg font-medium transition-colors duration-200"
        :class="[
          provider.bgColor,
          provider.hoverBgColor,
          provider.textColor,
          provider.borderColor,
        ]"
      >
        <Icon :name="provider.icon" class="w-5 h-5" />
        <span>Continue with {{ provider.name }}</span>
      </a>
    </div>
  </div>
</template>
