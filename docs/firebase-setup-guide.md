# Firebase Setup Guide

A comprehensive guide for setting up Firebase for your mobile app, including push notifications via Firebase Cloud Messaging (FCM), configuration files for iOS and Android, and backend integration.

## Table of Contents

- [Overview](#overview)
- [Creating a Firebase Project](#creating-a-firebase-project)
- [Adding Apps to Firebase](#adding-apps-to-firebase)
  - [Adding an iOS App](#adding-an-ios-app)
  - [Adding an Android App](#adding-an-android-app)
  - [Adding a Web App (Optional)](#adding-a-web-app-optional)
- [Configuring Push Notifications](#configuring-push-notifications)
  - [iOS APNs Configuration](#ios-apns-configuration)
  - [Android FCM Configuration](#android-fcm-configuration)
- [Backend Integration](#backend-integration)
  - [Generating Service Account Key](#generating-service-account-key)
  - [Configuring the Backend](#configuring-the-backend)
- [Frontend Integration](#frontend-integration)
  - [Environment Variables](#environment-variables)
  - [Configuration Files](#configuration-files)
- [Testing Push Notifications](#testing-push-notifications)
- [Security Best Practices](#security-best-practices)
- [Troubleshooting](#troubleshooting)
- [Related Documentation](#related-documentation)

---

## Overview

Firebase provides the infrastructure for push notifications across iOS and Android platforms. This setup involves:

1. **Firebase Console**: Creating and configuring your Firebase project
2. **iOS Configuration**: APNs authentication and GoogleService-Info.plist
3. **Android Configuration**: google-services.json
4. **Backend Service Account**: For sending notifications from your server
5. **Frontend Integration**: Environment variables and config files

### Architecture Diagram

```
┌─────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   Backend   │────▶│  Firebase FCM   │────▶│  Mobile Device  │
│   (Django)  │     │    Servers      │     │  (iOS/Android)  │
└─────────────┘     └─────────────────┘     └─────────────────┘
      │                                              │
      │           Service Account JSON               │
      └──────────────────────────────────────────────┘
                  Device Token Registration
```

---

## Creating a Firebase Project

### Step 1: Access Firebase Console

1. Go to [Firebase Console](https://console.firebase.google.com/)
2. Sign in with your Google account
3. Click **Add project** (or **Create a project**)

### Step 2: Project Configuration

1. **Project name**: Enter a descriptive name (e.g., "My Nuxt Mobile App")
   - Firebase will generate a unique project ID
   - You can customize the project ID (cannot be changed later)

2. **Google Analytics** (Optional):
   - Enable or disable Google Analytics integration
   - If enabled, select or create a Google Analytics account
   - Can be enabled later if needed

3. Click **Create project**
4. Wait for project creation to complete
5. Click **Continue** to access your project dashboard

### Step 3: Upgrade to Blaze Plan (Optional but Recommended)

For production apps with significant push notification volume:

1. Click the **Upgrade** button in the console
2. Select **Blaze (pay as you go)** plan
3. Link a billing account
4. The Blaze plan includes free tier limits plus pay-as-you-go for additional usage

> **Note**: The free Spark plan is sufficient for development and small apps (up to 1.5M push notifications per month).

---

## Adding Apps to Firebase

You need to add each platform (iOS, Android, Web) as a separate app in your Firebase project.

### Adding an iOS App

#### Step 1: Register iOS App

1. In Firebase Console, click the **iOS+** button on the Project Overview page
2. Enter the following information:

| Field | Value | Example |
|-------|-------|---------|
| **Apple bundle ID** | Your app's bundle identifier | `com.yourcompany.nuxtapp` |
| **App nickname** (optional) | Display name in console | `Nuxt App iOS` |
| **App Store ID** (optional) | Your App Store app ID | `123456789` |

3. Click **Register app**

> **Important**: The bundle ID must match exactly with your Capacitor configuration in `capacitor.config.ts` (`appId` field).

#### Step 2: Download GoogleService-Info.plist

1. Click **Download GoogleService-Info.plist**
2. Save this file - you'll need it for your iOS project
3. Click **Next** to continue

#### Step 3: Add Configuration File to Project

1. Copy `GoogleService-Info.plist` to your iOS project:

```bash
# From the frontend directory
cp /path/to/GoogleService-Info.plist ios/App/App/GoogleService-Info.plist
```

2. Open your project in Xcode:

```bash
npm run mobile:ios
```

3. In Xcode:
   - Right-click on the **App** folder in the navigator
   - Select **Add Files to "App"...**
   - Select `GoogleService-Info.plist`
   - Ensure **Copy items if needed** is checked
   - Ensure your app target is selected
   - Click **Add**

4. Verify the file appears in your Xcode project navigator

#### Step 4: Skip SDK Installation Steps

Firebase will show steps for adding the Firebase SDK via CocoaPods or Swift Package Manager. **Skip these steps** - Capacitor handles this via the `@capacitor/push-notifications` plugin.

Click **Next** through these steps, then **Continue to console**.

### Adding an Android App

#### Step 1: Register Android App

1. In Firebase Console, click the **Android** button on the Project Overview page
2. Enter the following information:

| Field | Value | Example |
|-------|-------|---------|
| **Android package name** | Your app's package name | `com.yourcompany.nuxtapp` |
| **App nickname** (optional) | Display name in console | `Nuxt App Android` |
| **Debug signing certificate SHA-1** (optional) | For certain Firebase features | See below |

3. Click **Register app**

> **Important**: The package name must match exactly with your Capacitor configuration in `capacitor.config.ts` (`appId` field).

#### Step 2: Getting SHA-1 Certificate (Optional)

For development, you can get the debug certificate SHA-1:

```bash
# macOS/Linux
keytool -list -v -keystore ~/.android/debug.keystore -alias androiddebugkey -storepass android -keypass android

# Windows
keytool -list -v -keystore %USERPROFILE%\.android\debug.keystore -alias androiddebugkey -storepass android -keypass android
```

Look for the `SHA1:` line in the output.

#### Step 3: Download google-services.json

1. Click **Download google-services.json**
2. Save this file - you'll need it for your Android project
3. Click **Next** to continue

#### Step 4: Add Configuration File to Project

1. Copy `google-services.json` to your Android project:

```bash
# From the frontend directory
cp /path/to/google-services.json android/app/google-services.json
```

2. Verify the file is in the correct location:

```bash
ls -la android/app/google-services.json
```

#### Step 5: Skip SDK Installation Steps

Firebase will show steps for adding dependencies to build.gradle files. **Skip these steps** - Capacitor handles this via the `@capacitor/push-notifications` plugin.

Click **Next** through these steps, then **Continue to console**.

### Adding a Web App (Optional)

If you want push notifications on the web version:

1. Click the **Web** button (`</>`) on the Project Overview page
2. Enter an app nickname (e.g., "Nuxt App Web")
3. Click **Register app**
4. Copy the Firebase configuration object for your frontend `.env` file
5. Click **Continue to console**

---

## Configuring Push Notifications

### iOS APNs Configuration

For iOS push notifications to work, you must configure Apple Push Notification service (APNs) authentication in Firebase.

#### Option A: APNs Authentication Key (Recommended)

This method is simpler and the key never expires.

##### Step 1: Create APNs Authentication Key

1. Go to [Apple Developer > Keys](https://developer.apple.com/account/resources/authkeys/list)
2. Click **+** to create a new key
3. Enter a **Key Name** (e.g., "Firebase Push Key")
4. Check **Apple Push Notifications service (APNs)**
5. Click **Continue**, then **Register**
6. **Download the key file** (`.p8` file) - you can only download this once!
7. Note your **Key ID** (displayed on the key details page)
8. Note your **Team ID** (found in the top-right of the developer portal or in Membership)

##### Step 2: Upload to Firebase

1. In Firebase Console, go to **Project Settings** (gear icon)
2. Select the **Cloud Messaging** tab
3. Scroll to **Apple app configuration**
4. Click **Upload** under **APNs Authentication Key**
5. Upload your `.p8` file
6. Enter your **Key ID**
7. Enter your **Team ID**
8. Click **Upload**

#### Option B: APNs Certificates (Legacy)

This method uses certificates that expire yearly.

##### Step 1: Create APNs Certificate

1. Go to [Apple Developer > Certificates](https://developer.apple.com/account/resources/certificates/list)
2. Click **+** to create a new certificate
3. Select **Apple Push Notification service SSL (Sandbox & Production)**
4. Select your App ID
5. Follow the instructions to create and download the certificate

##### Step 2: Export as .p12 File

1. Open the certificate in Keychain Access
2. Right-click and select **Export**
3. Choose .p12 format
4. Set a password

##### Step 3: Upload to Firebase

1. In Firebase Console, go to **Project Settings** > **Cloud Messaging**
2. Click **Upload** under **APNs Certificates**
3. Upload the .p12 file
4. Enter the password you set

### Android FCM Configuration

Android FCM is automatically configured when you add the `google-services.json` file. No additional steps required!

#### Verify FCM Configuration

1. In Firebase Console, go to **Project Settings** > **Cloud Messaging**
2. Under **Android configuration**, verify your app appears
3. Note your **Server key** and **Sender ID** (visible in Project Settings)

---

## Backend Integration

### Generating Service Account Key

The backend needs a service account key to send push notifications via the Firebase Admin SDK.

#### Step 1: Create Service Account

1. In Firebase Console, go to **Project Settings** (gear icon)
2. Select the **Service accounts** tab
3. Click **Generate new private key**
4. A JSON file will be downloaded automatically

#### Step 2: Secure the Key File

**Never commit the service account JSON to version control!**

1. Store the file outside your repository:

```bash
# Example: Store in a secure location
mkdir -p ~/.secrets/firebase
mv ~/Downloads/your-project-firebase-adminsdk-xxxxx.json ~/.secrets/firebase/service-account.json
chmod 600 ~/.secrets/firebase/service-account.json
```

2. Add the path to your environment variables:

```bash
# In your shell profile (.bashrc, .zshrc, etc.)
export FIREBASE_CREDENTIALS_PATH=~/.secrets/firebase/service-account.json
```

### Configuring the Backend

#### Step 1: Update Environment Variables

Add to `apps/backend/.env`:

```bash
# Firebase Configuration
FIREBASE_CREDENTIALS_PATH=/path/to/your/service-account.json
FIREBASE_PROJECT_ID=your-project-id
```

#### Step 2: Verify Installation

The Firebase Admin SDK should already be installed. Verify:

```bash
cd apps/backend
pip freeze | grep firebase-admin
```

If not installed:

```bash
pip install firebase-admin
```

#### Step 3: Test Firebase Connection

Create a simple test script:

```python
# test_firebase.py
import os
import firebase_admin
from firebase_admin import credentials, messaging

# Initialize Firebase
cred_path = os.getenv('FIREBASE_CREDENTIALS_PATH')
cred = credentials.Certificate(cred_path)
firebase_admin.initialize_app(cred)

# Test by getting messaging instance
print("Firebase Admin SDK initialized successfully!")
print(f"Project ID: {firebase_admin.get_app().project_id}")
```

Run the test:

```bash
python test_firebase.py
```

---

## Frontend Integration

### Environment Variables

Add Firebase configuration to your frontend environment:

#### Step 1: Get Firebase Config

1. In Firebase Console, go to **Project Settings** > **General**
2. Scroll to **Your apps** section
3. Select your web app (or add one if not created)
4. Copy the configuration values from the Firebase SDK snippet

#### Step 2: Update .env File

Add to `apps/frontend/.env`:

```bash
# Firebase Configuration
FIREBASE_API_KEY=AIzaSy...your-api-key
FIREBASE_AUTH_DOMAIN=your-project-id.firebaseapp.com
FIREBASE_PROJECT_ID=your-project-id
FIREBASE_MESSAGING_SENDER_ID=123456789012
FIREBASE_APP_ID=1:123456789012:web:abcdef123456
FIREBASE_VAPID_KEY=your-vapid-key

# Note: Get VAPID key from Firebase Console > Project Settings > Cloud Messaging > Web configuration
```

#### Getting the VAPID Key

1. In Firebase Console, go to **Project Settings** > **Cloud Messaging**
2. Scroll to **Web configuration**
3. If no key exists, click **Generate key pair**
4. Copy the **Key pair** value

### Configuration Files

Ensure configuration files are in the correct locations:

```
apps/frontend/
├── ios/
│   └── App/
│       └── App/
│           └── GoogleService-Info.plist  ← iOS Firebase config
├── android/
│   └── app/
│       └── google-services.json          ← Android Firebase config
└── .env                                   ← Frontend environment variables
```

Verify files are present:

```bash
cd apps/frontend

# Check iOS config
test -f ios/App/App/GoogleService-Info.plist && echo "iOS config: OK" || echo "iOS config: MISSING"

# Check Android config
test -f android/app/google-services.json && echo "Android config: OK" || echo "Android config: MISSING"

# Check environment variables
grep -q "FIREBASE_API_KEY" .env && echo "Frontend env: OK" || echo "Frontend env: MISSING"
```

---

## Testing Push Notifications

### Testing with Firebase Console

1. In Firebase Console, go to **Engage** > **Messaging**
2. Click **Create your first campaign** or **New campaign**
3. Select **Firebase Notification messages**
4. Configure the notification:

| Field | Value |
|-------|-------|
| **Notification title** | Test Notification |
| **Notification text** | This is a test message |

5. Click **Send test message**
6. Enter a device FCM token (from your app's registration)
7. Click **Test**

### Testing from Backend

Use Django management command or API endpoint:

```python
# Example: Sending a test notification
from app.services.push_notification_service import PushNotificationService

service = PushNotificationService()

# Get a device token from your database
# token = MobileDevice.objects.first().fcm_token

response = service.send_notification(
    token="device-token-here",
    title="Test from Backend",
    body="This is a test notification from Django"
)
print(f"Notification sent: {response}")
```

### Getting Device Token for Testing

1. Run your app on a device
2. Grant notification permissions when prompted
3. The device token is logged or can be retrieved:

```typescript
// In your app
import { usePushNotifications } from '#imports'

const { token } = usePushNotifications()
console.log('Device Token:', token.value)
```

---

## Security Best Practices

### Protecting Service Account Keys

- [ ] **Never commit** service account JSON to version control
- [ ] Add to `.gitignore`:
  ```
  **/service-account*.json
  **/firebase-adminsdk*.json
  ```
- [ ] Store in environment-specific secure storage (e.g., AWS Secrets Manager, HashiCorp Vault)
- [ ] Use minimal permissions - only enable required Firebase services

### Protecting Frontend Configuration

- [ ] Use environment variables, not hardcoded values
- [ ] Don't expose sensitive keys in client-side code
- [ ] VAPID key is safe to include in frontend (it's public)
- [ ] API key restrictions in Google Cloud Console (optional but recommended)

### API Key Restrictions (Optional)

1. Go to [Google Cloud Console > APIs & Services > Credentials](https://console.cloud.google.com/apis/credentials)
2. Find your Firebase API key
3. Click to edit
4. Under **Application restrictions**:
   - For web: Add HTTP referrer restrictions
   - For mobile: Add iOS bundle ID / Android package name
5. Under **API restrictions**: Select only required APIs

### Device Token Security

- [ ] Validate tokens server-side before storing
- [ ] Implement rate limiting on device registration endpoint
- [ ] Clean up stale tokens (implement token refresh logic)
- [ ] Associate tokens with authenticated users only

---

## Troubleshooting

### Common Issues

#### iOS: Push notifications not received

1. **Check APNs configuration**
   ```
   Firebase Console > Project Settings > Cloud Messaging > Apple app configuration
   ```
   Verify APNs key or certificate is uploaded.

2. **Check bundle ID matches**
   Compare `capacitor.config.ts` appId with Firebase registered app.

3. **Using simulator?**
   Push notifications only work on physical iOS devices.

4. **Check notification permissions**
   ```typescript
   const { requestPermission } = usePushNotifications()
   const granted = await requestPermission()
   console.log('Permission granted:', granted)
   ```

5. **Check Xcode configuration**
   - Target > Signing & Capabilities
   - Ensure "Push Notifications" capability is added

#### Android: Push notifications not received

1. **Check google-services.json location**
   Must be at `android/app/google-services.json`

2. **Check package name matches**
   Compare `capacitor.config.ts` appId with Firebase registered app.

3. **Using emulator without Google Play Services?**
   Push notifications require Google Play Services. Use a device or emulator with Play Services.

4. **Check notification channel (Android 8.0+)**
   Ensure default notification channel is created.

#### Backend: Firebase initialization fails

1. **Check service account path**
   ```bash
   echo $FIREBASE_CREDENTIALS_PATH
   ls -la $FIREBASE_CREDENTIALS_PATH
   ```

2. **Check file permissions**
   ```bash
   chmod 600 $FIREBASE_CREDENTIALS_PATH
   ```

3. **Verify JSON structure**
   ```bash
   python -c "import json; json.load(open('$FIREBASE_CREDENTIALS_PATH'))"
   ```

4. **Check for multiple initializations**
   Firebase Admin SDK should only be initialized once. Check for duplicate `initialize_app()` calls.

#### "Invalid registration token" Error

- Token may be expired - request new token
- Token may be from different Firebase project - verify project ID
- Token format corrupted - re-register device

#### "MismatchSenderId" Error

- Sender ID in app doesn't match Firebase project
- Check `FIREBASE_MESSAGING_SENDER_ID` in frontend `.env`
- Verify `google-services.json` / `GoogleService-Info.plist` are from correct project

### Debugging Tips

#### Enable Verbose Logging (iOS)

In Xcode, add launch argument:
```
-FIRAnalyticsDebugEnabled
-FIRDebugEnabled
```

#### Enable Verbose Logging (Android)

In Android Studio, run:
```bash
adb shell setprop log.tag.FirebaseMessaging VERBOSE
adb logcat | grep Firebase
```

#### Check Network Requests

Use browser DevTools or network proxy (Charles, Proxyman) to inspect FCM requests.

---

## Related Documentation

- [Mobile App Development Guide](../apps/frontend/mobile/README.md) - Complete mobile development setup
- [Mobile Deployment Guide](./mobile-deployment.md) - App store submission process
- [Push Notifications Feature](./features/notifications.md) - Notification system overview
- [Environment Variables](./configuration/environment-variables.md) - All configuration options

### External Resources

- [Firebase Console](https://console.firebase.google.com/)
- [Firebase Cloud Messaging Documentation](https://firebase.google.com/docs/cloud-messaging)
- [Capacitor Push Notifications Plugin](https://capacitorjs.com/docs/apis/push-notifications)
- [Apple Push Notification Service (APNs)](https://developer.apple.com/documentation/usernotifications)
- [Firebase Admin SDK for Python](https://firebase.google.com/docs/admin/setup)

---

## Quick Reference Checklist

### Initial Setup

- [ ] Firebase project created
- [ ] iOS app registered with correct bundle ID
- [ ] Android app registered with correct package name
- [ ] `GoogleService-Info.plist` added to iOS project
- [ ] `google-services.json` added to Android project

### Push Notification Configuration

- [ ] APNs authentication key uploaded to Firebase
- [ ] Service account JSON generated
- [ ] Service account path configured in backend `.env`
- [ ] Frontend environment variables configured

### Verification

- [ ] Backend can initialize Firebase Admin SDK
- [ ] iOS device can register for notifications
- [ ] Android device can register for notifications
- [ ] Test notification received on both platforms

### Security

- [ ] Service account JSON not committed to git
- [ ] Configuration files in `.gitignore`
- [ ] API key restrictions configured (optional)
