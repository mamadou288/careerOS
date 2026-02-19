import { Capacitor } from '@capacitor/core';
import { PushNotifications } from '@capacitor/push-notifications';
import type { PushNotificationSchema, ActionPerformed } from '@capacitor/push-notifications';

export default defineNuxtPlugin((nuxtApp) => {
  // Only initialize push notification listeners on native platforms
  if (!Capacitor.isNativePlatform()) {
    return;
  }

  const toast = useCustomToast();
  const router = useRouter();

  /**
   * Handle push notifications received while app is in foreground
   * Shows a toast notification to the user
   */
  const handleNotificationReceived = (notification: PushNotificationSchema) => {
    toast.add({
      title: notification.title || 'Notification',
      description: notification.body || '',
      color: 'primary',
    });
  };

  /**
   * Handle push notification action performed (when user taps notification)
   * Navigates to appropriate route based on notification data
   */
  const handleNotificationAction = (action: ActionPerformed) => {
    const { notification } = action;
    const data = notification.data as Record<string, unknown> | undefined;

    // Navigate to route if specified in notification data
    if (data?.route && typeof data.route === 'string') {
      router.push(data.route);
    }

    // Handle custom action types if specified
    if (data?.actionType && typeof data.actionType === 'string') {
      switch (data.actionType) {
        case 'open_url':
          if (data.url && typeof data.url === 'string') {
            window.open(data.url, '_blank');
          }
          break;
        case 'navigate':
          if (data.path && typeof data.path === 'string') {
            router.push(data.path);
          }
          break;
        default:
          break;
      }
    }
  };

  /**
   * Handle registration errors
   * Logs the error for debugging purposes
   */
  const handleRegistrationError = (error: { error: string }) => {
    if (import.meta.dev) {
      console.warn('[PushNotifications] Registration error:', error.error);
    }
  };

  // Set up push notification listeners
  nuxtApp.hook('app:mounted', async () => {
    try {
      // Add listener for foreground notifications
      await PushNotifications.addListener(
        'pushNotificationReceived',
        handleNotificationReceived
      );

      // Add listener for notification tap/action
      await PushNotifications.addListener(
        'pushNotificationActionPerformed',
        handleNotificationAction
      );

      // Add listener for registration errors
      await PushNotifications.addListener(
        'registrationError',
        handleRegistrationError
      );
    } catch (error) {
      if (import.meta.dev) {
        console.warn('[PushNotifications] Failed to add listeners:', error);
      }
    }
  });

  // Clean up listeners when app is being destroyed
  nuxtApp.hook('app:beforeMount', () => {
    // Listeners are set up after mount, cleanup is handled by Capacitor
  });
});
