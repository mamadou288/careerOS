import { PushNotifications } from '@capacitor/push-notifications';
import type { PermissionStatus, Token, PushNotificationSchema, ActionPerformed } from '@capacitor/push-notifications';

export interface PushNotificationState {
  isRegistered: boolean;
  permissionStatus: PermissionStatus | null;
  deviceToken: string | null;
}

export interface RegisterDeviceOptions {
  platform: 'ios' | 'android';
  deviceName?: string;
  appVersion?: string;
}

export const usePushNotifications = () => {
  const toast = useCustomToast();
  const { isNative, platform } = usePlatform();

  // State management
  const state = useState<PushNotificationState>('pushNotificationState', () => ({
    isRegistered: false,
    permissionStatus: null,
    deviceToken: null,
  }));

  /**
   * Request push notification permissions from the user
   * @returns PermissionStatus or null if not on native platform
   */
  const requestPermission = async (): Promise<PermissionStatus | null> => {
    if (!isNative.value) {
      return null;
    }

    try {
      let permStatus = await PushNotifications.checkPermissions();

      if (permStatus.receive === 'prompt') {
        permStatus = await PushNotifications.requestPermissions();
      }

      state.value.permissionStatus = permStatus;
      return permStatus;
    } catch (error) {
      toast.add({
        title: 'Error',
        description: 'Failed to request notification permissions.',
        color: 'red',
      });
      return null;
    }
  };

  /**
   * Check current permission status without prompting
   * @returns Current PermissionStatus or null if not on native platform
   */
  const checkPermissions = async (): Promise<PermissionStatus | null> => {
    if (!isNative.value) {
      return null;
    }

    try {
      const permStatus = await PushNotifications.checkPermissions();
      state.value.permissionStatus = permStatus;
      return permStatus;
    } catch (error) {
      return null;
    }
  };

  /**
   * Register for push notifications and get device token
   * This should be called after permissions are granted
   */
  const register = async (): Promise<void> => {
    if (!isNative.value) {
      return;
    }

    try {
      await PushNotifications.register();
    } catch (error) {
      toast.add({
        title: 'Error',
        description: 'Failed to register for push notifications.',
        color: 'red',
      });
    }
  };

  /**
   * Register device token with the backend
   * @param token The device token received from Capacitor
   * @param options Additional device information
   * @returns Response from backend or null on error
   */
  const registerDeviceWithBackend = async (
    token: string,
    options?: Partial<RegisterDeviceOptions>
  ): Promise<Response | null> => {
    try {
      const authStore = useAuthStore();

      if (!authStore.access) {
        return null;
      }

      const response = await fetch('/api/mobile/register-device/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${authStore.access}`,
        },
        body: JSON.stringify({
          device_token: token,
          platform: options?.platform || platform.value,
          device_name: options?.deviceName,
          app_version: options?.appVersion,
        }),
      });

      if (!response.ok) {
        toast.add({
          title: 'Error',
          description: 'Failed to register device with server.',
          color: 'red',
        });
        return null;
      }

      state.value.isRegistered = true;
      state.value.deviceToken = token;
      return response;
    } catch (error) {
      toast.add({
        title: 'Error',
        description: 'Failed to register device with server.',
        color: 'red',
      });
      return null;
    }
  };

  /**
   * Unregister device from push notifications on the backend
   * Should be called on logout
   */
  const unregisterDevice = async (): Promise<Response | null> => {
    if (!state.value.deviceToken) {
      return null;
    }

    try {
      const authStore = useAuthStore();

      if (!authStore.access) {
        return null;
      }

      const response = await fetch('/api/mobile/unregister-device/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${authStore.access}`,
        },
        body: JSON.stringify({
          device_token: state.value.deviceToken,
        }),
      });

      if (response.ok) {
        state.value.isRegistered = false;
        state.value.deviceToken = null;
      }

      return response;
    } catch (error) {
      return null;
    }
  };

  /**
   * Add listener for registration success
   * @param callback Function to call when registration succeeds
   */
  const addRegistrationListener = (callback: (token: Token) => void) => {
    if (!isNative.value) {
      return;
    }

    PushNotifications.addListener('registration', callback);
  };

  /**
   * Add listener for registration errors
   * @param callback Function to call when registration fails
   */
  const addRegistrationErrorListener = (callback: (error: { error: string }) => void) => {
    if (!isNative.value) {
      return;
    }

    PushNotifications.addListener('registrationError', callback);
  };

  /**
   * Add listener for push notifications received while app is in foreground
   * @param callback Function to call when notification is received
   */
  const addNotificationReceivedListener = (callback: (notification: PushNotificationSchema) => void) => {
    if (!isNative.value) {
      return;
    }

    PushNotifications.addListener('pushNotificationReceived', callback);
  };

  /**
   * Add listener for push notification actions (when user taps notification)
   * @param callback Function to call when notification action is performed
   */
  const addNotificationActionListener = (callback: (action: ActionPerformed) => void) => {
    if (!isNative.value) {
      return;
    }

    PushNotifications.addListener('pushNotificationActionPerformed', callback);
  };

  /**
   * Remove all push notification listeners
   */
  const removeAllListeners = async () => {
    if (!isNative.value) {
      return;
    }

    await PushNotifications.removeAllListeners();
  };

  /**
   * Get delivered notifications (notifications still in notification center)
   */
  const getDeliveredNotifications = async () => {
    if (!isNative.value) {
      return { notifications: [] };
    }

    return await PushNotifications.getDeliveredNotifications();
  };

  /**
   * Remove specific delivered notifications
   * @param notifications Array of notification IDs to remove
   */
  const removeDeliveredNotifications = async (notifications: { id: string }[]) => {
    if (!isNative.value) {
      return;
    }

    await PushNotifications.removeDeliveredNotifications({ notifications });
  };

  /**
   * Remove all delivered notifications
   */
  const removeAllDeliveredNotifications = async () => {
    if (!isNative.value) {
      return;
    }

    await PushNotifications.removeAllDeliveredNotifications();
  };

  /**
   * Initialize push notifications - request permissions and register
   * This is the main entry point for setting up push notifications
   */
  const initialize = async (): Promise<string | null> => {
    if (!isNative.value) {
      return null;
    }

    const permStatus = await requestPermission();

    if (!permStatus || permStatus.receive !== 'granted') {
      return null;
    }

    // Set up registration listener before registering
    return new Promise((resolve) => {
      addRegistrationListener(async (token: Token) => {
        state.value.deviceToken = token.value;
        resolve(token.value);
      });

      addRegistrationErrorListener((error) => {
        toast.add({
          title: 'Error',
          description: 'Failed to register for push notifications.',
          color: 'red',
        });
        resolve(null);
      });

      register();
    });
  };

  return {
    // State
    state,

    // Permission methods
    requestPermission,
    checkPermissions,

    // Registration methods
    register,
    registerDeviceWithBackend,
    unregisterDevice,
    initialize,

    // Listener methods
    addRegistrationListener,
    addRegistrationErrorListener,
    addNotificationReceivedListener,
    addNotificationActionListener,
    removeAllListeners,

    // Notification management
    getDeliveredNotifications,
    removeDeliveredNotifications,
    removeAllDeliveredNotifications,
  };
};
