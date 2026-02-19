# Mobile Development Guide

This guide covers local development setup, running on emulators/devices, debugging, and working with Capacitor plugins for mobile app development.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Project Structure](#project-structure)
3. [Local Setup](#local-setup)
4. [Running on Emulators & Devices](#running-on-emulators--devices)
5. [Development Workflow](#development-workflow)
6. [Debugging](#debugging)
7. [Mobile Composables](#mobile-composables)
8. [Capacitor Plugin Usage](#capacitor-plugin-usage)
9. [Platform-Specific Code](#platform-specific-code)
10. [Common Issues & Solutions](#common-issues--solutions)

---

## Prerequisites

### Required Software

| Tool | Version | Purpose |
|------|---------|---------|
| **Node.js** | 18.x+ | JavaScript runtime |
| **npm** | 9.x+ | Package manager |
| **Xcode** | 15.0+ | iOS development (macOS only) |
| **Android Studio** | Hedgehog+ | Android development |
| **CocoaPods** | Latest | iOS dependency management |

### Installation Verification

```bash
# Check Node.js
node --version   # Should be 18.x or higher

# Check npm
npm --version    # Should be 9.x or higher

# Check Xcode (macOS)
xcodebuild -version

# Check CocoaPods (macOS)
pod --version

# Check Android SDK
echo $ANDROID_HOME
```

### Environment Setup

#### macOS/Linux

Add to `~/.zshrc` or `~/.bashrc`:

```bash
# Android SDK
export ANDROID_HOME=$HOME/Android/Sdk
# or on macOS: export ANDROID_HOME=$HOME/Library/Android/sdk
export PATH=$PATH:$ANDROID_HOME/emulator
export PATH=$PATH:$ANDROID_HOME/platform-tools
export PATH=$PATH:$ANDROID_HOME/cmdline-tools/latest/bin
```

#### Windows

Set environment variables:
- `ANDROID_HOME`: `C:\Users\<username>\AppData\Local\Android\Sdk`
- Add to `PATH`: `%ANDROID_HOME%\platform-tools`

---

## Project Structure

```
apps/frontend/
├── capacitor.config.ts      # Capacitor configuration
├── ios/                      # iOS native project
│   ├── App/
│   │   ├── App.xcworkspace  # Open this in Xcode
│   │   ├── App/
│   │   │   ├── AppDelegate.swift
│   │   │   └── GoogleService-Info.plist
│   │   └── Podfile
│   └── README.md
├── android/                  # Android native project
│   ├── app/
│   │   ├── build.gradle
│   │   ├── google-services.json
│   │   └── src/
│   ├── build.gradle
│   └── README.md
├── layers/
│   └── base/
│       └── composables/
│           ├── usePlatform.ts         # Platform detection
│           └── usePushNotifications.ts # Push notification handling
└── docs/
    ├── MOBILE_DEVELOPMENT.md          # This file
    ├── MOBILE_DEPLOYMENT_IOS.md       # iOS deployment guide
    └── MOBILE_DEPLOYMENT_ANDROID.md   # Android deployment guide
```

---

## Local Setup

### 1. Install Dependencies

```bash
# Navigate to frontend directory
cd apps/frontend

# Install npm dependencies
npm install
```

### 2. Initialize Platforms (First Time Only)

```bash
# Add iOS platform (macOS only)
npm run cap:add:ios

# Add Android platform
npm run cap:add:android
```

### 3. Build and Sync

```bash
# Generate static site and sync to native projects
npm run mobile:build

# Or separately:
npm run generate       # Build Nuxt static site
npm run mobile:sync    # Sync to iOS/Android
```

### Available npm Scripts

| Command | Description |
|---------|-------------|
| `npm run generate` | Build Nuxt static site to `dist/` |
| `npm run mobile:build` | Generate + sync in one command |
| `npm run mobile:sync` | Sync web assets to native projects |
| `npm run mobile:ios` | Open iOS project in Xcode |
| `npm run mobile:android` | Open Android project in Android Studio |
| `npm run cap:add:ios` | Initialize iOS platform |
| `npm run cap:add:android` | Initialize Android platform |

---

## Running on Emulators & Devices

### iOS Simulator (macOS only)

#### Method 1: Xcode (Recommended)

```bash
# Build and sync
npm run generate
npm run mobile:sync

# Open in Xcode
npm run mobile:ios
```

In Xcode:
1. Select a simulator from the device dropdown (e.g., "iPhone 15 Pro")
2. Press **Cmd+R** or click the **Run** button
3. Wait for the build and simulator launch

#### Method 2: Command Line

```bash
# List available simulators
xcrun simctl list devices

# Run on simulator (after syncing)
npx cap run ios --target "iPhone 15 Pro"
```

### iOS Physical Device

1. Connect your iPhone/iPad via USB
2. In Xcode, select your device from the dropdown
3. You may need to trust the computer on your device
4. Sign in with your Apple Developer account in Xcode Preferences > Accounts
5. Press **Cmd+R** to build and run

> **Note**: First-time setup requires registering your device UDID with Apple Developer Portal.

### Android Emulator

#### Method 1: Android Studio (Recommended)

```bash
# Build and sync
npm run generate
npm run mobile:sync

# Open in Android Studio
npm run mobile:android
```

In Android Studio:
1. Wait for Gradle sync to complete
2. Select a virtual device from the device dropdown
3. Click the **Run** button (green play)

#### Method 2: Command Line

```bash
# List available emulators
emulator -list-avds

# Start an emulator
emulator -avd Pixel_7_API_34

# In another terminal, run the app
npx cap run android --target "Pixel_7_API_34"
```

### Android Physical Device

1. Enable **Developer Options** on your device:
   - Go to Settings > About Phone
   - Tap "Build Number" 7 times
2. Enable **USB Debugging** in Developer Options
3. Connect device via USB
4. Accept the debugging prompt on your device
5. In Android Studio, select your device and click Run

---

## Development Workflow

### Live Reload (Development Mode)

For faster development, you can use live reload to see changes instantly:

#### 1. Update capacitor.config.ts

```typescript
import type { CapacitorConfig } from '@capacitor/cli'

const config: CapacitorConfig = {
  appId: 'com.yourcompany.nuxtapp',
  appName: 'Nuxt App',
  webDir: 'dist',
  server: {
    // Enable for development
    url: 'http://YOUR_LOCAL_IP:3000',
    cleartext: true,
  },
}

export default config
```

#### 2. Start Development Server

```bash
# Start Nuxt dev server
npm run dev
```

#### 3. Find Your Local IP

```bash
# macOS/Linux
ifconfig | grep "inet " | grep -v 127.0.0.1

# Windows
ipconfig | findstr "IPv4"
```

#### 4. Sync and Run

```bash
npm run mobile:sync
npm run mobile:ios  # or mobile:android
```

Now changes to your Vue code will hot reload on the device/emulator.

> **Important**: Comment out the `server` config before production builds!

### Production Build Workflow

```bash
# 1. Build static site
npm run generate

# 2. Sync to native projects
npm run mobile:sync

# 3. Build in Xcode/Android Studio for release
```

---

## Debugging

### Web Inspector (iOS - Safari)

Debug the WebView in iOS Simulator or device:

1. **Enable Web Inspector on iOS**:
   - Go to Settings > Safari > Advanced
   - Enable "Web Inspector"

2. **Connect Safari Developer Tools**:
   - Open Safari on your Mac
   - Go to Safari > Settings > Advanced
   - Enable "Show Develop menu in menu bar"
   - Open Develop > [Your Device/Simulator] > [Your App]

3. **Debug**:
   - Use Console, Elements, Network tabs like Chrome DevTools
   - Set breakpoints in JavaScript
   - Inspect Vue components (with Vue DevTools browser extension)

### Chrome DevTools (Android)

Debug the WebView in Android:

1. **Enable USB Debugging** on your device (see above)

2. **Open Chrome DevTools**:
   - Open Chrome browser
   - Navigate to `chrome://inspect`
   - Find your app under "Remote Target"
   - Click "inspect"

3. **Debug**:
   - Full access to Console, Elements, Network, etc.
   - Set breakpoints and step through code

### Xcode Console (iOS Native)

View native logs and crashes:

1. Run your app from Xcode
2. Open **View > Debug Area > Activate Console** (Cmd+Shift+C)
3. Filter by your app name to see relevant logs

### Android Logcat

View native logs in Android Studio:

1. Run your app from Android Studio
2. Open **View > Tool Windows > Logcat**
3. Filter by package name: `package:com.yourcompany.nuxtapp`

Or from command line:

```bash
# All logs from your app
adb logcat | grep -i "yourcompany"

# Capacitor-specific logs
adb logcat -s Capacitor

# Firebase/Push notification logs
adb logcat -s FirebaseMessaging
```

### Vue DevTools

For Vue-specific debugging:

1. Install Vue DevTools browser extension
2. When using Safari Web Inspector or Chrome DevTools, the Vue tab will appear
3. Inspect component state, props, and events

---

## Mobile Composables

### usePlatform

Detect the current platform and adapt your UI accordingly:

```typescript
<script setup lang="ts">
const { platform, isNative, isWeb, isIOS, isAndroid } = usePlatform();
</script>

<template>
  <div>
    <p>Current platform: {{ platform }}</p>

    <!-- Show platform-specific content -->
    <div v-if="isNative">
      <p>Running as a native app!</p>
    </div>

    <div v-if="isIOS">
      <button @click="handleIOSAction">iOS-specific action</button>
    </div>

    <div v-if="isAndroid">
      <button @click="handleAndroidAction">Android-specific action</button>
    </div>
  </div>
</template>
```

#### Available Properties

| Property | Type | Description |
|----------|------|-------------|
| `platform` | `'web' \| 'ios' \| 'android'` | Current platform |
| `isNative` | `boolean` | True if running in Capacitor native shell |
| `isWeb` | `boolean` | True if running in browser |
| `isIOS` | `boolean` | True if running on iOS |
| `isAndroid` | `boolean` | True if running on Android |

### usePushNotifications

Handle push notifications with full lifecycle management:

```typescript
<script setup lang="ts">
const {
  state,
  initialize,
  requestPermission,
  addNotificationReceivedListener,
  addNotificationActionListener,
} = usePushNotifications();

onMounted(async () => {
  // Initialize push notifications after login
  const token = await initialize();

  if (token) {
    // Register device with backend
    await registerDeviceWithBackend(token, {
      platform: 'ios',
      appVersion: '1.0.0',
    });
  }

  // Handle notifications received while app is in foreground
  addNotificationReceivedListener((notification) => {
    console.log('Notification received:', notification);
    // Show in-app notification UI
  });

  // Handle notification taps
  addNotificationActionListener((action) => {
    console.log('Notification tapped:', action);
    // Navigate to relevant screen
  });
});
</script>
```

#### Available Methods

| Method | Description |
|--------|-------------|
| `initialize()` | Request permissions and register for push notifications |
| `requestPermission()` | Request notification permissions |
| `checkPermissions()` | Check current permission status |
| `register()` | Register with APNs/FCM |
| `registerDeviceWithBackend(token, options)` | Send token to your backend |
| `unregisterDevice()` | Unregister from backend (call on logout) |
| `addRegistrationListener(callback)` | Listen for successful registration |
| `addRegistrationErrorListener(callback)` | Listen for registration errors |
| `addNotificationReceivedListener(callback)` | Listen for foreground notifications |
| `addNotificationActionListener(callback)` | Listen for notification taps |
| `removeAllListeners()` | Clean up all listeners |
| `getDeliveredNotifications()` | Get notifications in notification center |
| `removeDeliveredNotifications(ids)` | Remove specific notifications |
| `removeAllDeliveredNotifications()` | Clear all notifications |

---

## Capacitor Plugin Usage

### Installing Plugins

```bash
# Install a Capacitor plugin
npm install @capacitor/camera

# Sync to native projects
npm run mobile:sync
```

### Example: Camera Plugin

```bash
npm install @capacitor/camera
npm run mobile:sync
```

```typescript
<script setup lang="ts">
import { Camera, CameraResultType } from '@capacitor/camera';

const takePhoto = async () => {
  const image = await Camera.getPhoto({
    quality: 90,
    allowEditing: true,
    resultType: CameraResultType.Uri
  });

  // Use image.webPath for display
  const imageUrl = image.webPath;
};
</script>
```

### Example: Geolocation Plugin

```bash
npm install @capacitor/geolocation
npm run mobile:sync
```

```typescript
<script setup lang="ts">
import { Geolocation } from '@capacitor/geolocation';

const getCurrentPosition = async () => {
  const coordinates = await Geolocation.getCurrentPosition();
  console.log('Position:', coordinates.coords);
};
</script>
```

### Example: Haptics Plugin

```bash
npm install @capacitor/haptics
npm run mobile:sync
```

```typescript
<script setup lang="ts">
import { Haptics, ImpactStyle } from '@capacitor/haptics';

const vibrate = async () => {
  await Haptics.impact({ style: ImpactStyle.Medium });
};
</script>
```

### Common Capacitor Plugins

| Plugin | Purpose |
|--------|---------|
| `@capacitor/camera` | Take photos, access gallery |
| `@capacitor/geolocation` | Get device location |
| `@capacitor/haptics` | Vibration feedback |
| `@capacitor/keyboard` | Keyboard events and control |
| `@capacitor/local-notifications` | Local (non-push) notifications |
| `@capacitor/network` | Network status monitoring |
| `@capacitor/share` | Native share sheet |
| `@capacitor/splash-screen` | Splash screen control |
| `@capacitor/status-bar` | Status bar styling |
| `@capacitor/storage` | Key-value storage |

> **Tip**: Always check [Capacitor Plugin Documentation](https://capacitorjs.com/docs/plugins) for platform-specific setup requirements.

---

## Platform-Specific Code

### Conditional Imports

```typescript
<script setup lang="ts">
import { usePlatform } from '~/layers/base/composables/usePlatform';

const { isNative, isIOS, isAndroid } = usePlatform();

// Only import on native
if (isNative) {
  const { SomeNativePlugin } = await import('@capacitor/some-plugin');
}
</script>
```

### Conditional Rendering

```vue
<template>
  <!-- Different UI for mobile vs web -->
  <MobileNav v-if="isNative" />
  <DesktopNav v-else />

  <!-- iOS-specific styling -->
  <div :class="{ 'ios-safe-area': isIOS }">
    <slot />
  </div>
</template>

<style scoped>
.ios-safe-area {
  padding-top: env(safe-area-inset-top);
  padding-bottom: env(safe-area-inset-bottom);
}
</style>
```

### Platform-Specific Styles

```css
/* Safe area insets for notched devices */
.app-container {
  padding-top: env(safe-area-inset-top);
  padding-bottom: env(safe-area-inset-bottom);
  padding-left: env(safe-area-inset-left);
  padding-right: env(safe-area-inset-right);
}

/* iOS-specific styles */
.ios-layout .button {
  border-radius: 10px;
}

/* Android-specific styles */
.android-layout .button {
  border-radius: 4px;
}
```

---

## Common Issues & Solutions

### Build Issues

#### "Command failed: npx cap sync"

**Problem**: Capacitor sync fails.

**Solution**:
```bash
# Clean and reinstall
rm -rf node_modules
npm install
npm run generate
npm run mobile:sync
```

#### iOS: "No such module 'Capacitor'"

**Problem**: Capacitor framework not found.

**Solution**:
```bash
cd ios/App
pod deintegrate
pod install
```

#### Android: "Could not resolve dependencies"

**Problem**: Gradle can't resolve dependencies.

**Solution**:
```bash
cd android
./gradlew clean
./gradlew build --refresh-dependencies
```

### Runtime Issues

#### WebView shows blank white screen

**Causes & Solutions**:

1. **Web assets not synced**:
   ```bash
   npm run generate
   npm run mobile:sync
   ```

2. **JavaScript error**: Check Safari Web Inspector or Chrome DevTools

3. **Wrong webDir in capacitor.config.ts**: Should be `dist`

#### "net::ERR_CLEARTEXT_NOT_PERMITTED" (Android)

**Problem**: Android blocks HTTP requests.

**Solution**: For development with live reload, add to `AndroidManifest.xml`:
```xml
<application android:usesCleartextTraffic="true">
```

> **Security**: Remove this for production builds!

#### Push notifications not received

**Checklist**:

1. Test on real device (simulators don't support push)
2. Verify Firebase configuration files:
   - iOS: `ios/App/App/GoogleService-Info.plist`
   - Android: `android/app/google-services.json`
3. Check notification permissions are granted
4. Verify device token is sent to backend
5. Check Firebase Console for delivery errors

#### "TypeError: Cannot read property 'addListener' of undefined"

**Problem**: Using Capacitor plugin on web platform.

**Solution**: Guard with platform check:
```typescript
const { isNative } = usePlatform();

if (isNative) {
  // Use Capacitor plugin
}
```

### Performance Issues

#### Slow app startup

**Solutions**:
1. Optimize bundle size with code splitting
2. Use lazy loading for routes
3. Minimize initial JavaScript payload
4. Pre-render critical pages with `nuxt generate`

#### Sluggish scrolling

**Solutions**:
1. Add `-webkit-overflow-scrolling: touch` to scroll containers
2. Avoid heavy computations during scroll
3. Use virtual scrolling for long lists
4. Reduce DOM complexity

#### High memory usage

**Solutions**:
1. Clean up event listeners in `onUnmounted`
2. Remove Capacitor listeners when not needed
3. Optimize images (use WebP format)
4. Profile with Safari/Chrome DevTools Memory tab

---

## Quick Reference

### Development Commands

```bash
# Full mobile development cycle
npm run generate && npm run mobile:sync

# Open in IDE
npm run mobile:ios      # Xcode
npm run mobile:android  # Android Studio

# Command-line run
npx cap run ios
npx cap run android
```

### Debugging Commands

```bash
# Android Logcat
adb logcat -s Capacitor
adb logcat | grep -i "yourcompany"

# iOS logs
# Use Xcode Console (Cmd+Shift+C)
```

### Common Capacitor Commands

```bash
npx cap sync              # Sync web assets + native dependencies
npx cap copy              # Copy web assets only
npx cap update            # Update native platforms
npx cap doctor            # Diagnose issues
```

---

## Related Documentation

- [Capacitor Official Docs](https://capacitorjs.com/docs)
- [iOS Deployment Guide](./MOBILE_DEPLOYMENT_IOS.md)
- [Android Deployment Guide](./MOBILE_DEPLOYMENT_ANDROID.md)
- [Nuxt Documentation](https://nuxt.com/docs)
- [Vue 3 Documentation](https://vuejs.org/)
