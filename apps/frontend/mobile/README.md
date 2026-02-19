# Mobile App Development Guide

This guide covers the setup, building, and running of the mobile app using **Capacitor** with the Nuxt frontend.

## Overview

The mobile app is built using **Capacitor**, which wraps the Nuxt web application in a native container for iOS and Android. This approach maximizes code reuse while providing access to native device features like push notifications, offline storage, and network detection.

### Key Features

- **Cross-platform**: Single codebase for iOS, Android, and web
- **Push Notifications**: Firebase Cloud Messaging integration
- **Offline Support**: Data caching with background sync
- **Network Detection**: Real-time connectivity monitoring
- **Code Sharing**: Shared components and composables with web

## Prerequisites

### General Requirements

- **Node.js**: v18+ (LTS recommended)
- **npm**: v9+
- **Git**: For version control

### iOS Development

- **macOS**: Required for iOS development
- **Xcode**: v15+ (download from Mac App Store)
- **CocoaPods**: Install via `sudo gem install cocoapods`
- **Apple Developer Account**: Required for device testing and App Store submission
- **Physical iOS Device**: Required for push notification testing (simulator doesn't support APNs)

### Android Development

- **Android Studio**: Latest stable version
- **Android SDK**: API Level 24+ (Android 7.0+)
- **Java JDK**: Version 17 (bundled with Android Studio)
- **Physical Device or Emulator**: Push notifications work on emulators with Google Play Services

## Quick Start

### 1. Install Dependencies

```bash
# Navigate to frontend directory
cd apps/frontend

# Install npm dependencies
npm install
```

### 2. Build and Sync

```bash
# Build web assets and sync to native projects
npm run mobile:build
```

### 3. Open in IDE

```bash
# Open in Xcode (iOS)
npm run mobile:ios

# Open in Android Studio (Android)
npm run mobile:android
```

## Available Scripts

| Script | Description |
|--------|-------------|
| `npm run mobile:build` | Build web assets and sync to native projects |
| `npm run mobile:sync` | Sync web assets without rebuilding |
| `npm run mobile:ios` | Open project in Xcode |
| `npm run mobile:android` | Open project in Android Studio |
| `npm run cap:add:ios` | Add iOS platform (first-time setup) |
| `npm run cap:add:android` | Add Android platform (first-time setup) |

## Project Structure

```
apps/frontend/
├── capacitor.config.ts      # Capacitor configuration
├── ios/                     # iOS native project
│   └── App/
│       ├── App.xcodeproj/   # Xcode project
│       ├── App/
│       │   ├── Info.plist   # iOS app configuration
│       │   └── GoogleService-Info.plist  # Firebase iOS config
│       └── Podfile          # iOS dependencies
├── android/                 # Android native project
│   ├── app/
│   │   ├── build.gradle     # Android app config
│   │   └── google-services.json  # Firebase Android config
│   └── settings.gradle
├── layers/base/
│   ├── composables/
│   │   ├── usePlatform.ts          # Platform detection
│   │   ├── usePushNotifications.ts # Push notification handling
│   │   ├── useNetwork.ts           # Network status detection
│   │   └── useOfflineSync.ts       # Offline data sync
│   └── stores/
│       └── offline.ts              # Offline state store
└── mobile/
    └── README.md            # This file
```

## Configuration

### Capacitor Configuration

The main configuration is in `capacitor.config.ts`:

```typescript
import type { CapacitorConfig } from '@capacitor/cli'

const config: CapacitorConfig = {
  appId: 'com.yourcompany.nuxtapp',  // Change to your app ID
  appName: 'Nuxt App',                // Change to your app name
  webDir: 'dist',                     // Build output directory
  server: {
    // For development: uncomment to use local dev server
    // url: 'http://localhost:3000',
    // cleartext: true,
  },
}

export default config
```

### Environment Variables

Required environment variables for Firebase integration:

```bash
# apps/frontend/.env

# Firebase Configuration (from Firebase Console)
FIREBASE_API_KEY=your-api-key
FIREBASE_AUTH_DOMAIN=your-project.firebaseapp.com
FIREBASE_PROJECT_ID=your-project-id
FIREBASE_MESSAGING_SENDER_ID=123456789
FIREBASE_APP_ID=1:123456789:web:abcdef
FIREBASE_VAPID_KEY=your-vapid-key
```

See `.env.example` for all available options.

## Building for Development

### Development Workflow

1. **Make changes** to your Nuxt code
2. **Build and sync**:
   ```bash
   npm run mobile:build
   ```
3. **Run in IDE**:
   ```bash
   npm run mobile:ios    # or
   npm run mobile:android
   ```
4. **Build and run** from Xcode or Android Studio

### Live Reload (Development)

For faster development iteration, enable live reload by uncommenting the server URL in `capacitor.config.ts`:

```typescript
server: {
  url: 'http://YOUR_LOCAL_IP:3000',  // Use your machine's local IP
  cleartext: true,
}
```

Then run the dev server:
```bash
npm run dev
```

**Note**: Remember to comment this out before building for production!

## Building for Production

### iOS Production Build

1. Build web assets:
   ```bash
   npm run mobile:build
   ```

2. Open in Xcode:
   ```bash
   npm run mobile:ios
   ```

3. In Xcode:
   - Select your target device or "Any iOS Device"
   - Set the scheme to "Release"
   - Go to **Product > Archive**
   - Distribute the archive to App Store Connect

### Android Production Build

1. Build web assets:
   ```bash
   npm run mobile:build
   ```

2. Open in Android Studio:
   ```bash
   npm run mobile:android
   ```

3. In Android Studio:
   - Go to **Build > Generate Signed Bundle/APK**
   - Select "Android App Bundle" for Play Store
   - Follow the signing wizard
   - Build the release bundle

## Mobile Composables

### Platform Detection

```typescript
<script setup lang="ts">
const { isNative, isIOS, isAndroid, isWeb, platform } = usePlatform()

// Conditionally show native features
if (isNative) {
  // Initialize push notifications, etc.
}
</script>
```

### Push Notifications

```typescript
<script setup lang="ts">
const {
  requestPermission,
  registerDevice,
  isSupported
} = usePushNotifications()

const setupPush = async () => {
  if (!isSupported.value) return

  const granted = await requestPermission()
  if (granted) {
    await registerDevice()
  }
}
</script>
```

### Network Status

```typescript
<script setup lang="ts">
const { isOnline, connectionType, isWifi, isCellular } = useNetwork()

// React to network changes
watch(isOnline, (online) => {
  if (online) {
    // Sync pending changes
  }
})
</script>
```

### Offline Sync

```typescript
<script setup lang="ts">
const {
  queueChange,
  syncPendingChanges,
  hasPendingChanges
} = useOfflineSync()

// Queue a change when offline
const saveData = async (data: any) => {
  try {
    await api.post('/endpoint', data)
  } catch (error) {
    if (!isOnline.value) {
      queueChange({
        type: 'UPDATE',
        endpoint: '/endpoint',
        method: 'POST',
        payload: data,
      })
    }
  }
}
</script>
```

## Debugging

### iOS Debugging (Safari)

1. Enable Web Inspector on your device:
   - Go to **Settings > Safari > Advanced**
   - Enable **Web Inspector**

2. Connect your device via USB

3. In Safari on Mac:
   - Go to **Develop > [Your Device] > [Your App]**
   - Debug using Safari Developer Tools

### Android Debugging (Chrome)

1. Enable USB debugging on your device:
   - Go to **Settings > Developer Options**
   - Enable **USB Debugging**

2. Connect your device via USB

3. In Chrome on your computer:
   - Navigate to `chrome://inspect`
   - Find your device and click **Inspect**

### Common Debug Commands

```bash
# Check Capacitor doctor for issues
npx cap doctor

# View iOS logs
npx cap run ios --log

# View Android logs
npx cap run android --log

# Update native dependencies
npx cap update
```

## Troubleshooting

### Build Issues

#### "Command PhaseScriptExecution failed" (iOS)

**Cause**: CocoaPods dependencies out of sync

**Solution**:
```bash
cd apps/frontend/ios/App
pod install --repo-update
```

#### "Could not find com.android.tools.build:gradle" (Android)

**Cause**: Gradle sync failed

**Solution**:
1. Open Android Studio
2. Go to **File > Sync Project with Gradle Files**
3. If still failing, try **File > Invalidate Caches / Restart**

#### "Module not found" after npm install

**Cause**: Native projects need resync

**Solution**:
```bash
npm run mobile:sync
```

### Runtime Issues

#### Push notifications not working on iOS Simulator

**Cause**: iOS Simulator doesn't support Apple Push Notification service (APNs)

**Solution**: Test push notifications on a physical iOS device only

#### App shows blank white screen

**Possible causes**:
1. Web build failed - check `npm run mobile:build` output
2. JavaScript errors - debug using Safari/Chrome DevTools
3. API URL misconfigured - verify `BASE_URL` in `.env`

**Solution**:
```bash
# Rebuild from scratch
rm -rf dist
npm run mobile:build
```

#### Network requests failing on Android

**Cause**: Cleartext traffic blocked on Android 9+

**Solution**: For development, add to `capacitor.config.ts`:
```typescript
server: {
  cleartext: true,  // Only for development!
}
```

For production, ensure your API uses HTTPS.

#### Offline sync not working

**Possible causes**:
1. Network listener not initialized
2. Store persistence not configured

**Solution**:
```typescript
// Ensure network monitoring is started
const { startMonitoring } = useNetwork()
onMounted(() => {
  startMonitoring()
})
```

### Firebase Issues

#### Push notification token not registered

**Cause**: Firebase not properly configured

**Solution**:
1. Verify `google-services.json` (Android) and `GoogleService-Info.plist` (iOS) are in correct locations
2. Check Firebase environment variables in `.env`
3. Ensure Firebase project has FCM enabled

#### "The default Firebase app has not been configured yet"

**Cause**: Firebase SDK not initialized

**Solution**: The Firebase configuration files must be:
- iOS: `ios/App/App/GoogleService-Info.plist`
- Android: `android/app/google-services.json`

## Documentation Links

| Document | Description |
|----------|-------------|
| [Mobile Development Guide](../docs/MOBILE_DEVELOPMENT.md) | Detailed local setup and emulator configuration |
| [iOS Deployment Guide](../docs/MOBILE_DEPLOYMENT_IOS.md) | App Store submission and TestFlight |
| [Android Deployment Guide](../docs/MOBILE_DEPLOYMENT_ANDROID.md) | Play Store submission and signing |
| [iOS Push Testing](../docs/TESTING_IOS_PUSH_NOTIFICATIONS.md) | Testing push notifications on iOS |
| [Android Push Testing](../docs/TESTING_ANDROID_PUSH_NOTIFICATIONS.md) | Testing push notifications on Android |
| [E2E Mobile Testing](../docs/E2E_MOBILE_USER_FLOW_TESTING.md) | End-to-end testing strategies |

## Additional Resources

- [Capacitor Documentation](https://capacitorjs.com/docs)
- [Firebase Cloud Messaging](https://firebase.google.com/docs/cloud-messaging)
- [Apple Push Notification Service](https://developer.apple.com/documentation/usernotifications)
- [Android Push Notifications](https://developer.android.com/develop/ui/views/notifications)
- [Nuxt Documentation](https://nuxt.com/docs)

---

## Quick Reference

### First-Time Setup Checklist

- [ ] Install Node.js 18+
- [ ] Install Xcode (iOS) or Android Studio (Android)
- [ ] Run `npm install`
- [ ] Configure Firebase and add config files
- [ ] Set environment variables in `.env`
- [ ] Run `npm run mobile:build`
- [ ] Open in IDE: `npm run mobile:ios` or `npm run mobile:android`

### Daily Development Workflow

1. Make code changes in `apps/frontend/`
2. Run `npm run mobile:build`
3. Open in IDE and run on device/simulator
4. Debug using Safari/Chrome DevTools
5. Commit changes when ready

### Before Release Checklist

- [ ] Update app version in native projects
- [ ] Disable development server URL in `capacitor.config.ts`
- [ ] Test on physical devices
- [ ] Run full test suite
- [ ] Build release version
- [ ] Test push notifications
- [ ] Verify offline functionality
