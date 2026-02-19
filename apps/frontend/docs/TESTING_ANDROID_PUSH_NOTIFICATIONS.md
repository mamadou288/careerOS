# Android Push Notification Testing Guide

This guide provides step-by-step instructions for testing push notification registration and delivery on Android devices and emulators.

> **Note**: Unlike iOS, Android push notifications CAN be tested on emulators with Google Play Services. This makes development and testing significantly easier.

## Prerequisites

Before testing, ensure you have:

1. **Hardware/Software**:
   - Android device OR Android Emulator with Google Play Services
   - Android Studio installed (Arctic Fox or later)
   - JDK 17+ installed

2. **Firebase Project**:
   - Firebase project created
   - Android app registered in Firebase
   - `google-services.json` downloaded and added to project
   - Firebase Cloud Messaging API (V1) enabled

3. **Backend Running**:
   - Django backend running locally or on staging server
   - Database migrations applied (`python manage.py migrate`)
   - Superuser created for Django admin access
   - Firebase Admin SDK credentials configured

## Setup Checklist

### 1. Firebase Console Setup

- [ ] Log in to [Firebase Console](https://console.firebase.google.com)
- [ ] Create new project or select existing project
- [ ] Click **Add app** > **Android**
- [ ] Enter package name: `com.yourcompany.nuxtapp`
- [ ] Enter app nickname (optional): `My Nuxt App (Android)`
- [ ] Get SHA-1 fingerprint (see below)
- [ ] Download `google-services.json`
- [ ] Go to **Project Settings** > **Cloud Messaging**
- [ ] Verify **Firebase Cloud Messaging API (V1)** is enabled

### 2. Get SHA-1 Certificate Fingerprint

```bash
cd apps/frontend/android

# Using Gradle (recommended)
./gradlew signingReport

# Look for output like:
# Variant: debug
# Config: debug
# Store: /Users/you/.android/debug.keystore
# Alias: AndroidDebugKey
# MD5: XX:XX:XX:XX:XX:XX:XX:XX:XX:XX:XX:XX:XX:XX:XX:XX
# SHA1: XX:XX:XX:XX:XX:XX:XX:XX:XX:XX:XX:XX:XX:XX:XX:XX:XX:XX:XX:XX
# SHA-256: XX:XX:XX:XX:...
```

Add this SHA-1 to your Firebase Android app configuration.

### 3. Android Project Setup

- [ ] Replace `android/app/google-services.json` with downloaded file
- [ ] Open Android Studio: `npm run mobile:android`
- [ ] Wait for Gradle sync to complete (check bottom status bar)
- [ ] Verify no build errors in "Build" panel

### 4. Backend Setup

- [ ] Ensure Firebase Admin SDK credentials are configured:
  ```bash
  # In apps/backend/.env
  FIREBASE_CREDENTIALS_PATH=/path/to/firebase-service-account.json
  FIREBASE_PROJECT_ID=your-project-id
  ```
- [ ] Apply migrations:
  ```bash
  cd apps/backend
  python manage.py migrate
  ```
- [ ] Create superuser (if not exists):
  ```bash
  python manage.py createsuperuser
  ```
- [ ] Start the backend server:
  ```bash
  python manage.py runserver 0.0.0.0:8000
  ```

### 5. Create Emulator with Google Play Services

For emulator testing, you need an AVD with Google Play Services:

1. Open Android Studio > **Tools** > **Device Manager**
2. Click **Create device**
3. Select a device (e.g., Pixel 6)
4. Select a system image with **Google APIs** or **Google Play**:
   - Look for "Google APIs" in the Target column
   - API 33 or 34 recommended
5. Finish the wizard and start the emulator

> **Important**: Images with "Google Play" include the Play Store app. Images with "Google APIs" include Google Play Services but not the Play Store. Both support FCM push notifications.

## Testing Procedure

### Step 1: Build and Install Android App

```bash
# From apps/frontend directory
cd apps/frontend

# 1. Install dependencies
npm install

# 2. Generate static build
npm run generate

# 3. Initialize Android platform (if not already done)
npm run cap:add:android

# 4. Sync web assets
npm run mobile:sync

# 5. Open in Android Studio
npm run mobile:android
```

In Android Studio:
1. Wait for Gradle sync to complete
2. Select your emulator or connected device in the toolbar
3. Click **Run** (green play button) or press **Shift+F10**
4. Wait for app to build and install

### Step 2: Login to the App

1. Launch the app on your Android device/emulator
2. Navigate to the login page
3. Enter valid credentials for a user account
4. Tap **Login**

### Step 3: Grant Notification Permissions

On **Android 13+ (API 33+)**, a runtime permission dialog appears:

1. A system dialog appears: "Allow [App] to send you notifications?"
2. Tap **Allow**
3. Verify no error toast appears

On **Android 12 and below**:
- No permission dialog appears (notifications enabled by default)
- Push registration happens automatically after login

> **Note**: If you previously denied permissions, go to Settings > Apps > [App Name] > Notifications > Enable notifications

### Step 4: Verify Device Token Registration

**What happens automatically:**
1. After login success, the app requests notification permissions (Android 13+)
2. The app registers with Firebase Cloud Messaging to get an FCM token
3. The app sends this token to the backend via `POST /api/mobile/register-device/`
4. The backend stores the token in the `MobileDevice` model

**How to verify in Django Admin:**
1. Open `http://localhost:8000/admin/` in your browser
2. Log in with your superuser credentials
3. Click on **App Users** > **Mobile Devices**
4. Verify a new record exists with:
   - User email matching your login
   - Platform: `android`
   - Is Active: checked (True)
   - Device Token: a long alphanumeric string (FCM token)
   - Created At: recent timestamp

### Step 5: Verify Token via Management Command

Using the verification management command:

```bash
cd apps/backend

# List all registered devices
python manage.py verify_push_notifications --list

# List only Android devices
python manage.py verify_push_notifications --list --platform android

# List devices for specific user
python manage.py verify_push_notifications --list --email user@example.com

# Verify Firebase configuration
python manage.py verify_push_notifications --verify-firebase
```

Expected output:
```
Found 1 device(s):
----------------------------------------------------------------------------------------------------
ACTIVE | ANDROID | user@example.com
  Token: cXr7kM2JT_S...
  Device: Android Emulator | Version: 1.0.0
  Created: 2026-01-03 15:30:00 | Last Used: Never
----------------------------------------------------------------------------------------------------

Summary:
  Total: 1 | Active: 1
  iOS: 0 | Android: 1
```

### Step 6: Verify Token in Django Shell (Alternative)

```bash
cd apps/backend
python manage.py shell
```

```python
from app_users.models import MobileDevice

# List all devices
devices = MobileDevice.objects.all()
for d in devices:
    print(f"{d.user.email} - {d.platform} - {d.is_active}")

# Check for Android devices
android_devices = MobileDevice.objects.filter(platform='android', is_active=True)
print(f"Active Android devices: {android_devices.count()}")

# Get device token for specific user
device = MobileDevice.objects.filter(
    user__email='your@email.com',
    platform='android'
).first()
if device:
    print(f"FCM Token: {device.device_token}")
```

### Step 7: Send Test Notification from Firebase Console

1. Go to [Firebase Console](https://console.firebase.google.com)
2. Select your project
3. Go to **Engage** > **Messaging** in the left menu
4. Click **Create your first campaign** or **New campaign**
5. Select **Firebase Notification messages**
6. Fill in notification details:
   - Notification title: `Test from Firebase`
   - Notification text: `Hello from Android push test!`
7. Click **Send test message**
8. Paste the FCM device token from Django Admin
9. Click **Test**

### Step 8: Verify Notification Received

**If app is in FOREGROUND:**
- A toast notification should appear at the top of the screen
- The notification content should match what you sent
- Check Logcat for push notification logs

**If app is in BACKGROUND or device screen is OFF:**
- Notification appears in the notification shade (pull down from top)
- Notification icon appears in status bar
- Tapping the notification opens the app

### Step 9: Send Test Notification from Django Admin

1. Go to `http://localhost:8000/admin/app_users/mobiledevice/`
2. Select the checkbox next to your Android device
3. From the **Action** dropdown, select **Send test notification**
4. Click **Go**
5. Verify the notification is received on your device/emulator

### Step 10: Send Test via Management Command

```bash
cd apps/backend

# Send test notification to specific device token
python manage.py verify_push_notifications --send --token "<device_token>"

# Send test notification to all devices for a user
python manage.py verify_push_notifications --send --email user@example.com

# Custom title and body
python manage.py verify_push_notifications --send --email user@example.com \
  --title "Custom Title" \
  --body "This is a custom notification body"
```

## Viewing Logs in Android Studio (Logcat)

To debug push notification issues, monitor Logcat in Android Studio:

1. Open Android Studio with your project
2. Click **Logcat** panel at the bottom
3. Select your device/emulator from the dropdown
4. Filter by package name: `com.yourcompany.nuxtapp`
5. Search for relevant tags:
   - `PushNotifications` - Capacitor push notification events
   - `FirebaseMessaging` - FCM registration and messages
   - `CapacitorPlugin` - Capacitor plugin logs

### Useful Logcat Filters

```bash
# Using ADB from terminal
adb logcat | grep -E "(PushNotifications|FirebaseMessaging|FCM)"

# Filter by package
adb logcat --pid=$(adb shell pidof -s com.yourcompany.nuxtapp)
```

### What to Look For

```
# Successful FCM registration
D/PushNotifications: Push registration success, token: cXr7kM2JT_S...

# Permission granted
D/PushNotifications: Permission status: granted

# Notification received
D/PushNotifications: Notification received in foreground

# Token sent to backend
D/PushNotifications: Device registered with backend successfully
```

## Troubleshooting

### Permission Dialog Not Appearing (Android 13+)

**Symptom**: No permission dialog appears after login

**Solution**:
1. Check if permissions were previously denied
2. Go to Settings > Apps > [App Name] > Notifications
3. Toggle notifications on
4. Uninstall and reinstall the app to reset permissions

### Device Token Not Registered

**Symptom**: No MobileDevice record appears in Django Admin

**Possible causes & solutions**:

1. **Emulator missing Google Play Services**:
   - Create a new AVD with "Google APIs" or "Google Play" image
   - Check: Settings > Apps > Google Play Services should exist

2. **Network connectivity issue**:
   - Ensure emulator/device can reach the backend server
   - For local development: use your machine's IP (not `localhost`)
   - Update `apps/frontend/.env` with correct `BASE_URL`:
     ```
     BASE_URL=http://10.0.2.2:8000  # Emulator's alias for host machine
     # or
     BASE_URL=http://192.168.1.100:8000  # Your machine's local IP
     ```

3. **Authentication issue**:
   - Verify JWT tokens are being sent correctly
   - Check Chrome DevTools (Remote Debugging) for 401 errors

4. **Permission not granted**:
   - Check notification permission status
   - Use Logcat to see any permission errors

### Notification Not Received

**Symptom**: Firebase shows success but notification doesn't appear

**Possible causes & solutions**:

1. **google-services.json misconfiguration**:
   - Verify package name matches `applicationId` in build.gradle
   - Re-download google-services.json from Firebase
   - Ensure SHA-1 fingerprint is added in Firebase

2. **Notification channel not created**:
   - Check Logcat for channel creation errors
   - Verify AndroidManifest.xml has notification meta-data

3. **FCM token expired or invalid**:
   - Tokens can change; try logging out and back in
   - Delete the device record and re-register

4. **Battery optimization killing the app**:
   - Settings > Apps > [App Name] > Battery > Unrestricted
   - Disable battery optimization for the app

5. **Do Not Disturb enabled**:
   - Check if DND mode is enabled on device
   - Disable or add app exception

6. **Foreground notification not showing**:
   - Check that `pushNotificationReceived` listener is configured
   - Verify the toast/alert is being displayed in app

### Emulator Not Receiving Notifications

1. **Check Google Play Services**:
   - Open Settings > Apps > Google Play Services
   - If not present, use an emulator image with Google APIs

2. **Check network**:
   - FCM requires internet connection
   - Verify emulator has network access: open Chrome, browse

3. **Cold boot the emulator**:
   - In Device Manager, click dropdown > Cold Boot
   - Sometimes FCM connection gets stale

### Chrome DevTools Remote Debugging

For web-layer debugging:

1. Connect device via USB or use emulator
2. Open Chrome on your desktop
3. Navigate to `chrome://inspect`
4. Find your app under "Remote Target"
5. Click "inspect" to open DevTools
6. Check Console for errors related to push notifications

### Common Console Errors

**"PushNotifications plugin not available"**
- App running in web mode, not native Android
- Capacitor plugins not synced: run `npm run mobile:sync`

**"Failed to register for push notifications"**
- Google Play Services not available
- Network connectivity issue with FCM servers

**"Failed to register device with server"**
- Backend API unreachable from device/emulator
- Check BASE_URL configuration
- Authentication token missing or expired

**"FirebaseApp is not initialized"**
- google-services.json missing or incorrect
- Gradle sync not completed properly

## Testing Checklist

Use this checklist to verify all aspects of Android push notifications:

### Registration Flow
- [ ] App runs on emulator/device without crashes
- [ ] Login succeeds with valid credentials
- [ ] Permission dialog appears on Android 13+ after login
- [ ] Permission granted creates FCM device token
- [ ] Token is sent to `/api/mobile/register-device/` endpoint
- [ ] MobileDevice record created in database with:
  - [ ] Correct user association
  - [ ] Platform: `android`
  - [ ] Is Active: `True`
  - [ ] Valid FCM device token

### Notification Delivery
- [ ] Firebase Console test notification delivers when app is in foreground
- [ ] Firebase Console test notification delivers when app is in background
- [ ] Firebase Console test notification delivers when device screen is off
- [ ] Django Admin "Send test notification" action works
- [ ] Management command `--send` delivers notification
- [ ] Tapping notification opens the app

### Logout/Re-login Flow
- [ ] Logging out unregisters the device (`is_active` becomes `False`)
- [ ] Logging back in re-registers the device (`is_active` becomes `True`)
- [ ] Same FCM token is used after re-login (or new token updates record)

### Multiple Device Support
- [ ] Same user can register multiple Android devices
- [ ] Each device has its own MobileDevice record
- [ ] Notification sent to one device doesn't affect others

### Cross-Platform Support
- [ ] Same user can have both iOS and Android devices registered
- [ ] Backend correctly tracks devices by platform
- [ ] Notifications sent to correct platform

## API Reference

### Register Device
```
POST /api/mobile/register-device/
Authorization: Bearer {jwt_token}
Content-Type: application/json

{
  "device_token": "FCM token string",
  "platform": "android",
  "device_name": "Pixel 6 Pro",
  "app_version": "1.0.0"
}

Response (201):
{
  "id": "uuid",
  "device_token": "FCM token...",
  "platform": "android",
  "device_name": "Pixel 6 Pro",
  "app_version": "1.0.0",
  "is_active": true,
  "created_at": "2026-01-03T15:30:00Z"
}
```

### Unregister Device
```
POST /api/mobile/unregister-device/
Authorization: Bearer {jwt_token}
Content-Type: application/json

{
  "device_token": "FCM token string"
}

Response (200):
{
  "message": "Device unregistered successfully"
}
```

### List User's Devices
```
GET /api/mobile/devices/
Authorization: Bearer {jwt_token}

Response (200):
[
  {
    "id": "uuid",
    "device_token": "FCM token...",
    "platform": "android",
    "device_name": "Pixel 6 Pro",
    "app_version": "1.0.0",
    "is_active": true,
    "last_used": "2026-01-03T15:30:00Z",
    "created_at": "2026-01-03T15:00:00Z"
  }
]
```

## Android-Specific Notes

### Notification Channels (Android 8.0+)

Android 8.0+ requires notification channels. The app should create channels on startup:

```kotlin
// This is handled automatically by Capacitor Push Notifications plugin
// Default channel: "default" with "Default Notifications" name
```

To customize channels, modify the AndroidManifest.xml:

```xml
<meta-data
    android:name="com.google.firebase.messaging.default_notification_channel_id"
    android:value="your_custom_channel_id" />
```

### Background Restrictions

Some Android manufacturers (Samsung, Xiaomi, Huawei, etc.) have aggressive battery optimization that can prevent background notifications:

1. **Samsung**: Settings > Apps > [App] > Battery > Unrestricted
2. **Xiaomi**: Settings > Apps > [App] > Autostart: Enable
3. **Huawei**: Settings > Battery > App launch > [App] > Manage manually > Enable all

### Foreground Service Notification

For long-running operations that need to keep running in background, consider implementing a foreground service (not covered in this guide).

## Related Documentation

- [Android Deployment Guide](./MOBILE_DEPLOYMENT_ANDROID.md)
- [Mobile Development Guide](./MOBILE_DEVELOPMENT.md)
- [iOS Push Notification Testing](./TESTING_IOS_PUSH_NOTIFICATIONS.md)
- [Firebase Cloud Messaging Documentation](https://firebase.google.com/docs/cloud-messaging)
- [Android Notification Guide](https://developer.android.com/develop/ui/views/notifications)
