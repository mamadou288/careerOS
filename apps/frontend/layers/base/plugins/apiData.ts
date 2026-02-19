export default defineNuxtPlugin((nuxtApp) => {
  const authStore = useAuthStore();

  // Track if a token refresh is in progress to prevent concurrent refreshes
  let isRefreshing = false;
  let refreshPromise: Promise<boolean> | null = null;

  /**
   * Helper to perform token refresh with concurrent request handling
   * Reuses existing refresh promise to prevent multiple simultaneous refresh calls
   *
   * @returns Promise resolving to true if refresh succeeded, false otherwise
   */
  const performTokenRefresh = async (): Promise<boolean> => {
    if (!isRefreshing) {
      isRefreshing = true;
      refreshPromise = authStore.refreshAccessToken();
    }

    try {
      return await (refreshPromise ?? authStore.refreshAccessToken());
    } finally {
      isRefreshing = false;
      refreshPromise = null;
    }
  };

  // Base fetch instance with auth headers
  const baseFetch = $fetch.create({
    baseURL: "/api/",
    onRequest({ options }) {
      if (authStore.access) {
        const headers = new Headers(options.headers as HeadersInit);
        headers.set("Authorization", `Bearer ${authStore.access}`);
        if (authStore.currentHospital?.id) {
          headers.set("Hospital-ID", authStore.currentHospital.id);
        }
        options.headers = headers;
      }
    },
  });

  // Wrapper function that handles 401 responses with token refresh
  const apiData = async <T>(
    url: string,
    options?: Parameters<typeof baseFetch>[1] & { _isRetry?: boolean; _skipProactiveRefresh?: boolean }
  ): Promise<T> => {
    // Proactive token refresh: Check if token needs refresh before making the request
    // Skip if this is already a retry or if proactive refresh is explicitly disabled
    // Only refresh if we have a token and it needs refreshing (past 80% of lifetime)
    if (
      !options?._isRetry &&
      !options?._skipProactiveRefresh &&
      authStore.access &&
      authStore.accessTokenNeedsRefresh
    ) {
      await performTokenRefresh();
    }

    try {
      return await baseFetch<T>(url, options);
    } catch (error: unknown) {
      // Check if it's a 401 error
      const fetchError = error as { response?: { status?: number }; statusCode?: number };
      const is401 = fetchError?.response?.status === 401 || fetchError?.statusCode === 401;

      if (is401) {
        // Check if this is already a retry to prevent infinite loops
        if (options?._isRetry) {
          authStore.logout();
          throw error;
        }

        // Attempt to refresh the token (queue concurrent requests)
        const refreshSuccess = await performTokenRefresh();

        if (refreshSuccess) {
          // Retry the original request with the new token
          return await apiData<T>(url, { ...options, _isRetry: true });
        }

        // Refresh failed - user is already logged out by refreshAccessToken
        throw error;
      }

      throw error;
    }
  };

  return {
    provide: {
      apiData,
    },
  };
});