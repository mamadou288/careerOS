/**
 * Auth Middleware
 *
 * Route middleware to protect authenticated routes.
 * Redirects unauthenticated users to the login page.
 *
 * Usage in pages:
 * definePageMeta({
 *   middleware: ['auth']
 * })
 */
export default defineNuxtRouteMiddleware((to, from) => {
  const authStore = useAuthStore();

  // If user is not authenticated, redirect to login
  if (!authStore.isAuthenticated) {
    return navigateTo("/login");
  }
});
