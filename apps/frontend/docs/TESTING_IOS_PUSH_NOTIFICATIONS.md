# iOS Push Notification Testing Guide

This guide provides step-by-step instructions for testing push notification registration and delivery on iOS devices.

> **Important**: iOS push notifications can ONLY be tested on real iOS devices. The iOS Simulator does not support push notifications via APNs.

## Prerequisites

Before testing, ensure you have:

1. **Hardware**:
   - Real iOS device (iPhone or iPad) with iOS 15.0+
   - Mac with Xcode 15+ installed
   - USB cable to connect device

2. **Apple Developer Account**:
   - Apple Developer Program membership ($99/year)
   - APNs key created in Apple Developer Portal

3. **Firebase Project**:
   - Firebase project created
   - iOS app registered in Firebase
   - APNs key uploaded to Firebase Cloud Messaging settings
   - `GoogleService-Info.plist` downloaded and added to project

4. **Backend Running**:
   - Django backend running locally or on staging server
   - Database migrations applied (`python manage.py migrate`)
   - Superuser created for Django admin access

## Setup Checklist

### 1. Apple Developer Portal Setup

- [ ] Log in to [Apple Developer Portal](https://developer.apple.com)
- [ ] Go to **Certificates, Identifiers & Profiles**
- [ ] Go to **Keys** section
- [ ] Click **+** to create new key
- [ ] Enable **Apple Push Notifications service (APNs)**
- [ ] Download the `.p8` key file (keep it secure!)
- [ ] Note the **Key ID** and **Team ID**

### 2. Firebase Console Setup

- [ ] Log in to [Firebase Console](https://console.firebase.google.com)
- [ ] Select your project
- [ ] Go to **Project Settings** > **Cloud Messaging**
- [ ] Under **Apple app configuration**, click **Upload** for APNs Authentication Key
- [ ] Upload your `.p8` key file
- [ ] Enter the **Key ID** and **Team ID**
- [ ] Go to **Project Settings** > **General** > **Your apps**
- [ ] Select iOS app
- [ ] Download `GoogleService-Info.plist`

### 3. Xcode Project Setup

- [ ] Replace `ios/App/App/GoogleService-Info.plist` with your downloaded file
- [ ] Open `ios/App/App.xcworkspace` in Xcode
- [ ] Select the **App** target
- [ ] Go to **Signing & Capabilities**
- [ ] Select your Development Team
- [ ] Ensure **Push Notifications** capability is enabled
- [ ] Connect your iOS device via USB
- [ ] Select your device as the build target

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

## Testing Procedure

### Step 1: Build and Install iOS App

```bash
# From apps/frontend directory
cd apps/frontend

# 1. Install dependencies
npm install

# 2. Generate static build
npm run generate

# 3. Sync to iOS project
npm run mobile:sync

# 4. Install CocoaPods (if not done)
cd ios/App && pod install && cd ../..

# 5. Open in Xcode
npm run mobile:ios
```

In Xcode:
1. Select your connected iOS device
2. Click **Run** (⌘R)
3. Wait for app to install on device
4. Trust the developer certificate on device if prompted:
   - Settings > General > VPN & Device Management > [Your Developer Certificate] > Trust

### Step 2: Login to the App

1. Open the app on your iOS device
2. Navigate to the login page
3. Enter valid credentials for a user account
4. Tap **Login**

### Step 3: Grant Notification Permissions

When prompted with the notification permission dialog:

1. A system alert will appear: "App Would Like to Send You Notifications"
2. Tap **Allow**
3. Verify no error toast appears

> **Note**: If you previously denied permissions, go to Settings > [App Name] > Notifications > Allow Notifications

### Step 4: Verify Device Token Registration

**What happens automatically:**
1. After login success, the app requests notification permissions
2. Once granted, iOS generates a device token (APNs token)
3. The app sends this token to the backend via `POST /api/mobile/register-device/`
4. The backend stores the token in the `MobileDevice` model

**How to verify in Django Admin:**
1. Open `http://localhost:8000/admin/` in your browser
2. Log in with your superuser credentials
3. Click on **App Users** > **Mobile Devices**
4. Verify a new record exists with:
   - User email matching your login
   - Platform: `ios`
   - Is Active: checked (True)
   - Device Token: a long alphanumeric string
   - Created At: recent timestamp

### Step 5: Verify Token in Database (Alternative)

Using Django shell:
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

# Check for iOS devices
ios_devices = MobileDevice.objects.filter(platform='ios', is_active=True)
print(f"Active iOS devices: {ios_devices.count()}")

# Get device token for specific user
device = MobileDevice.objects.filter(user__email='your@email.com').first()
if device:
    print(f"Token: {device.device_token}")
```

### Step 6: Send Test Notification from Firebase Console

1. Go to [Firebase Console](https://console.firebase.google.com)
2. Select your project
3. Go to **Cloud Messaging** in the left menu
4. Click **Create your first campaign** or **New notification**
5. Fill in notification details:
   - Notification title: `Test from Firebase`
   - Notification text: `Hello from iOS push test!`
6. Click **Send test message**
7. Paste the device token from Django Admin
8. Click **Test**

### Step 7: Verify Notification Received

**If app is in FOREGROUND:**
- A toast notification should appear at the top of the screen
- The notification content should match what you sent

**If app is in BACKGROUND or device is LOCKED:**
- Notification banner appears on lock screen
- Notification appears in notification center
- Tapping the notification opens the app

### Step 8: Send Test Notification from Django Admin

1. Go to `http://localhost:8000/admin/app_users/mobiledevice/`
2. Select the checkbox next to your iOS device
3. From the **Action** dropdown, select **Send test notification**
4. Click **Go**
5. Verify the notification is received on your device

> **Note**: This requires Firebase Admin SDK to be properly configured in the backend.

## Troubleshooting

### Permission Dialog Not Appearing

**Symptom**: No permission dialog appears after login

**Solution**:
1. Check if permissions were previously denied
2. Go to Settings > [App Name] > Notifications
3. Toggle "Allow Notifications" on
4. Delete and reinstall the app to reset permissions

### Device Token Not Registered

**Symptom**: No MobileDevice record appears in Django Admin

**Possible causes & solutions**:

1. **Network connectivity issue**:
   - Ensure device can reach the backend server
   - Check if using local IP (not `localhost`) when running backend locally
   - Update `apps/frontend/.env` with correct `BASE_URL`

2. **Authentication issue**:
   - Verify JWT tokens are being sent correctly
   - Check browser console for 401 errors

3. **Permission not granted**:
   - Check that notification permission was granted
   - Use Safari Web Inspector to check console logs

### Notification Not Received

**Symptom**: Firebase shows success but notification doesn't appear

**Possible causes & solutions**:

1. **APNs key misconfiguration**:
   - Verify APNs key is uploaded to Firebase
   - Check Key ID and Team ID are correct
   - Re-upload the key if necessary

2. **Bundle ID mismatch**:
   - Firebase app bundle ID must match Xcode project
   - Check `capacitor.config.ts` appId matches Firebase iOS app

3. **Device token expired**:
   - Tokens can expire; try logging out and back in
   - Delete the device record and re-register

4. **Foreground handling not working**:
   - Check push notification plugin is properly configured
   - Verify `pushNotificationReceived` listener is set up

5. **Background notifications blocked**:
   - Check Settings > [App Name] > Notifications
   - Ensure "Allow Notifications" and all alert styles are enabled

### Using Safari Web Inspector to Debug

1. On your Mac: Safari > Preferences > Advanced > Enable "Show Develop menu"
2. On your iOS device: Settings > Safari > Advanced > Web Inspector (enable)
3. Connect device via USB
4. Open the app on device
5. In Safari on Mac: Develop > [Device Name] > [App Page]
6. Check Console for errors related to push notifications

### Common Console Errors

**"PushNotifications plugin not available"**
- App not running on native iOS (running in web)
- Capacitor plugins not properly synced

**"Failed to register for push notifications"**
- Notification permissions denied
- APNs communication issue

**"Failed to register device with server"**
- Backend API unreachable
- Authentication token missing or expired

## Testing Checklist

Use this checklist to verify all aspects of iOS push notifications:

### Registration Flow
- [ ] App prompts for notification permission after login
- [ ] Permission granted creates device token
- [ ] Token is sent to `/api/mobile/register-device/` endpoint
- [ ] MobileDevice record created in database with:
  - [ ] Correct user association
  - [ ] Platform: `ios`
  - [ ] Is Active: `True`
  - [ ] Valid device token

### Notification Delivery
- [ ] Firebase test notification delivers when app is in foreground
- [ ] Firebase test notification delivers when app is in background
- [ ] Firebase test notification delivers when device is locked
- [ ] Django Admin "Send test notification" action works
- [ ] Tapping notification opens the app

### Logout/Re-login Flow
- [ ] Logging out unregisters the device (`is_active` becomes `False`)
- [ ] Logging back in re-registers the device (`is_active` becomes `True`)
- [ ] Same device token is used after re-login (or new token updates record)

### Multiple Device Support
- [ ] Same user can register multiple iOS devices
- [ ] Each device has its own MobileDevice record
- [ ] Notification sent to one device doesn't affect others

## API Reference

### Register Device
```
POST /api/mobile/register-device/
Authorization: Bearer {jwt_token}
Content-Type: application/json

{
  "device_token": "APNs token string",
  "platform": "ios",
  "device_name": "iPhone 15 Pro",
  "app_version": "1.0.0"
}
```

### Unregister Device
```
POST /api/mobile/unregister-device/
Authorization: Bearer {jwt_token}
Content-Type: application/json

{
  "device_token": "APNs token string"
}
```

### List User's Devices
```
GET /api/mobile/devices/
Authorization: Bearer {jwt_token}
```

## Related Documentation

- [iOS Deployment Guide](./MOBILE_DEPLOYMENT_IOS.md)
- [Mobile Development Guide](./MOBILE_DEVELOPMENT.md)
- [Android Push Notification Testing](./TESTING_ANDROID_PUSH_NOTIFICATIONS.md)
- [Firebase Cloud Messaging Documentation](https://firebase.google.com/docs/cloud-messaging)
- [Apple Push Notification Service](https://developer.apple.com/documentation/usernotifications)
