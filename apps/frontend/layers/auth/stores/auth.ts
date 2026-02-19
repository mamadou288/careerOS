import { defineStore } from "pinia";
import type { ILoginResponse, IUser, IHospital } from "../types/IUsers";
import type { TokenExpirationInfo } from "../utils/jwt";
import {
  getTokenExpirationInfo,
  shouldRefreshToken,
  getTokenExpirationTime,
  isTokenExpired,
} from "../utils/jwt";

/**
 * Helper function to register device for push notifications on native platforms
 * Called after successful login when user is set
 */
async function registerPushNotificationsOnLogin() {
  const { isNative } = usePlatform();

  if (!isNative.value) {
    return;
  }

  const pushNotifications = usePushNotifications();

  // Initialize push notifications (requests permission and registers)
  const deviceToken = await pushNotifications.initialize();

  if (deviceToken) {
    // Register device token with the backend
    await pushNotifications.registerDeviceWithBackend(deviceToken);
  }
}

/**
 * Helper function to unregister device from push notifications on native platforms
 * Called before logout to clean up device registration
 */
async function unregisterPushNotificationsOnLogout() {
  const { isNative } = usePlatform();

  if (!isNative.value) {
    return;
  }

  const pushNotifications = usePushNotifications();

  // Unregister device from backend
  await pushNotifications.unregisterDevice();

  // Remove all listeners to clean up
  await pushNotifications.removeAllListeners();
}

export const useAuthStore = defineStore("auth", {
  state: () => {
    return {
      access: null as string | null,
      refresh: null as string | null,
      user: null as IUser | null,
      currentHospital: null as IHospital | null,
    };
  },
  getters: {
    isAuthenticated: (state) => !!state.access,

    /**
     * Get comprehensive token expiration information for the access token
     * Returns null if no access token is present
     *
     * Used by apiData plugin for proactive token refresh decisions
     *
     * @returns TokenExpirationInfo object with expiration details, or null
     */
    accessTokenExpirationInfo: (state): TokenExpirationInfo | null => {
      if (!state.access) {
        return null;
      }
      return getTokenExpirationInfo(state.access);
    },

    /**
     * Check if the access token needs to be refreshed
     * Returns true if:
     * - Token is expired
     * - Token is past 80% of its lifetime (proactive refresh threshold)
     * - Token cannot be decoded (safety fallback)
     *
     * Returns false if no access token is present (not authenticated)
     *
     * @returns boolean indicating if token should be refreshed
     */
    accessTokenNeedsRefresh: (state): boolean => {
      if (!state.access) {
        return false;
      }
      return shouldRefreshToken(state.access);
    },

    /**
     * Get the expiration timestamp of the access token in milliseconds
     * Returns null if no access token or token cannot be decoded
     *
     * @returns Expiration timestamp in milliseconds, or null
     */
    accessTokenExpiresAt: (state): number | null => {
      if (!state.access) {
        return null;
      }
      return getTokenExpirationTime(state.access);
    },

    /**
     * Check if the access token is expired
     * Returns true if:
     * - Token is past its expiration time
     * - Token cannot be decoded (safety fallback)
     *
     * Returns false if no access token is present
     *
     * @returns boolean indicating if token is expired
     */
    accessTokenIsExpired: (state): boolean => {
      if (!state.access) {
        return false;
      }
      return isTokenExpired(state.access);
    },
  },
  actions: {
    setTokenPairs(tokenPairs: ILoginResponse) {
      this.access = tokenPairs.access;
      this.refresh = tokenPairs.refresh;
    },
    setUser(currentUser: IUser) {
      this.user = currentUser;
      this.currentHospital = this.user!.hospitals.filter((hospital) => {
        return hospital.id == this.currentHospital?.id;
      })[0];
      if (this.currentHospital == null && currentUser.hospitals.length > 0) {
        this.currentHospital = currentUser.hospitals[0];
      }
    },
    /**
     * Initialize push notifications after successful login
     * Should be called after setTokenPairs and setUser are complete
     * Only registers on native platforms (iOS/Android)
     */
    async initializePushNotifications() {
      await registerPushNotificationsOnLogin();
    },
    setCurrentHospital(idCurrentHospital: string) {
      this.currentHospital = this.user!.hospitals.filter((hospital) => {
        return hospital.id == idCurrentHospital;
      })[0];
    },
    getUser() {
      return this.user;
    },
    getCurrentHospital() {
      return this.currentHospital;
    },
    async refreshUser() {
      const auth = useAuth();

      try {
        const userInfo = await auth.getUserInfo(this.access!);
        if (!userInfo) {
          await this.logout();
          return;
        }

        this.setUser(userInfo);

        this.setCurrentHospital(this.currentHospital!.id);
      } catch (error) {
        await this.logout();
        return;
      }
    },
    async logout() {
      // Unregister push notifications before clearing auth state
      // Must be done first while access token is still available
      await unregisterPushNotificationsOnLogout();

      this.access = null;
      this.refresh = null;
      this.user = null;

      const router = useRouter();
      router.push("/login");
    },
    async refreshAccessToken(): Promise<boolean> {
      // Handle missing refresh token - cannot refresh, logout
      if (!this.refresh) {
        await this.logout();
        return false;
      }

      try {
        const response = await fetch("/api/token/refresh/", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({ refresh: this.refresh }),
        });

        // Handle 401/403 - refresh token is invalid/expired, logout
        if (response.status === 401 || response.status === 403) {
          await this.logout();
          return false;
        }

        if (!response.ok) {
          // Other HTTP errors - logout as well
          await this.logout();
          return false;
        }

        const data = await response.json();

        // Update the access token
        if (data.access) {
          this.access = data.access;
          return true;
        }

        // Malformed response - logout
        await this.logout();
        return false;
      } catch (error) {
        // Network error - logout user
        await this.logout();
        return false;
      }
    },
  },
  persist: true,
});
