# Android Platform

This directory contains the Android native project for the Capacitor mobile app.

## Quick Start

```bash
# From apps/frontend directory:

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

## Prerequisites

Before building the Android app, ensure you have:

### Required Software

- **Android Studio** (Arctic Fox or later)
  - Download: https://developer.android.com/studio
- **JDK 17+**
  - Android Studio includes JDK, or install OpenJDK 17
  - Verify: `java -version`
- **Android SDK** (API level 34 recommended)
  - Install via Android Studio SDK Manager
- **Android Emulator** or physical device

### Android SDK Components

Open Android Studio > Settings > Languages & Frameworks > Android SDK:

1. **SDK Platforms tab:**
   - Android 14 (API 34) - recommended
   - Android 13 (API 33)

2. **SDK Tools tab:**
   - Android SDK Build-Tools 34
   - Android SDK Command-line Tools
   - Android Emulator
   - Android SDK Platform-Tools

### Environment Variables (Optional)

Add to your shell profile (~/.bashrc, ~/.zshrc):

```bash
export ANDROID_HOME=$HOME/Library/Android/sdk  # macOS
# export ANDROID_HOME=$HOME/Android/Sdk       # Linux
export PATH=$PATH:$ANDROID_HOME/tools:$ANDROID_HOME/platform-tools
```

## Project Structure

```
android/
├── app/
│   ├── build.gradle              # App build config with Firebase
│   ├── capacitor.build.gradle    # Capacitor plugin dependencies
│   ├── google-services.json      # Firebase config (placeholder)
│   ├── proguard-rules.pro        # ProGuard/R8 rules
│   └── src/main/
│       ├── AndroidManifest.xml   # App manifest with permissions
│       ├── java/com/yourcompany/nuxtapp/
│       │   └── MainActivity.java # Main activity
│       └── res/
│           ├── values/           # Strings, colors, styles
│           └── xml/              # File provider paths
├── build.gradle                  # Project build config
├── gradle.properties             # Build properties
├── settings.gradle               # Project settings
├── capacitor.settings.gradle     # Capacitor plugin settings
├── gradle/wrapper/               # Gradle wrapper
├── verify-setup.sh               # Setup verification script
└── README.md                     # This file
```

## Verification

Run the verification script to check your setup:

```bash
cd apps/frontend/android
./verify-setup.sh
```

## Firebase Cloud Messaging Setup

Push notifications require Firebase configuration.

### Step 1: Create Firebase Project

1. Go to [Firebase Console](https://console.firebase.google.com)
2. Click "Add project" and follow the wizard
3. Enable Google Analytics (optional but recommended)

### Step 2: Register Android App

1. In Firebase Console, click "Add app" > Android
2. Enter package name: `com.yourcompany.nuxtapp`
   - Must match `applicationId` in `android/app/build.gradle`
3. Enter app nickname (optional)
4. Get SHA-1 certificate fingerprint:
   ```bash
   cd apps/frontend/android
   ./gradlew signingReport
   ```
   Look for "SHA1" under "Variant: debug"
5. Click "Register app"

### Step 3: Download Configuration

1. Download `google-services.json` from Firebase
2. Replace the placeholder file:
   ```bash
   cp ~/Downloads/google-services.json apps/frontend/android/app/google-services.json
   ```
3. **Security Note:** Add to `.gitignore` for production apps

### Step 4: Enable Cloud Messaging API

1. In Firebase Console > Project Settings > Cloud Messaging
2. Ensure "Firebase Cloud Messaging API (V1)" is enabled
3. For backend notifications:
   - Go to Project Settings > Service accounts
   - Click "Generate new private key"
   - Save the JSON file securely

## Building the App

### Development Build

```bash
# From apps/frontend:
npm run generate
npm run mobile:sync
npm run mobile:android

# In Android Studio:
# 1. Wait for Gradle sync to complete
# 2. Select device/emulator in toolbar
# 3. Click Run (green play button) or press Shift+F10
```

### Release Build

1. **Generate signing keystore:**
   ```bash
   keytool -genkey -v -keystore release.keystore -alias my-alias \
     -keyalg RSA -keysize 2048 -validity 10000
   ```

2. **Configure signing in `app/build.gradle`:**
   Uncomment the `signingConfigs` section and configure:
   ```groovy
   signingConfigs {
       release {
           storeFile file("release.keystore")
           storePassword System.getenv("KEYSTORE_PASSWORD")
           keyAlias System.getenv("KEY_ALIAS")
           keyPassword System.getenv("KEY_PASSWORD")
       }
   }
   ```

3. **Build release APK/AAB:**
   - In Android Studio: Build > Generate Signed Bundle / APK
   - Or via command line:
     ```bash
     cd apps/frontend/android
     ./gradlew assembleRelease  # APK
     ./gradlew bundleRelease    # AAB for Play Store
     ```

See `docs/MOBILE_DEPLOYMENT_ANDROID.md` for complete Play Store submission guide.

## Testing Push Notifications

### On Emulator

1. Use an emulator with Google Play Services:
   - In Android Studio, create an AVD with "Google APIs" or "Google Play" image
2. Build and run the app
3. Log in to trigger device registration
4. Send test notification from Firebase Console:
   - Cloud Messaging > "Send your first message"
   - Enter title and body
   - Select your app
   - Click "Send test message"
   - Enter the FCM token from app logs

### On Physical Device

1. Connect device via USB and enable USB debugging
2. Run `adb devices` to verify connection
3. Build and run the app
4. Follow same notification testing steps as emulator

## Troubleshooting

### Gradle Sync Failed

**Error:** `Could not find com.android.tools.build:gradle`

**Solution:**
- Check internet connection
- File > Invalidate Caches / Restart
- Update Android Studio and Gradle plugin

### Capacitor Module Not Found

**Error:** `Project with path ':capacitor-android' could not be found`

**Solution:**
```bash
cd apps/frontend
npm install
npm run cap:add:android
npm run mobile:sync
```

### google-services.json Not Found

**Error:** `File google-services.json is missing`

**Solution:**
- Download google-services.json from Firebase Console
- Place in `android/app/` directory

### Build Tools Version Mismatch

**Error:** `Failed to find Build Tools revision X.X.X`

**Solution:**
- Open SDK Manager in Android Studio
- Install the required Build Tools version
- Or update `compileSdk` in `app/build.gradle`

### Push Notifications Not Received

1. **Check permissions:** Ensure POST_NOTIFICATIONS is granted (Android 13+)
2. **Check Firebase config:** Verify google-services.json is correct
3. **Check device token:** Look for FCM token in logcat
4. **Check notification channel:** Ensure channel is created
5. **Check backend:** Verify token was sent to backend API

### App Crashes on Launch

1. Check logcat for stack trace:
   ```bash
   adb logcat -s "AndroidRuntime"
   ```
2. Common causes:
   - Missing MainActivity
   - Wrong package name
   - Missing dependencies
   - Proguard stripping required classes

### Slow Build Times

Add to `gradle.properties`:
```properties
org.gradle.jvmargs=-Xmx4096m
org.gradle.parallel=true
org.gradle.caching=true
```

## Common Commands

```bash
# Gradle commands (run from android/ directory)
./gradlew clean              # Clean build
./gradlew assembleDebug      # Build debug APK
./gradlew assembleRelease    # Build release APK
./gradlew bundleRelease      # Build release AAB
./gradlew signingReport      # Show signing certificates
./gradlew dependencies       # Show dependency tree

# ADB commands
adb devices                  # List connected devices
adb install app.apk          # Install APK
adb logcat                   # View device logs
adb logcat -s "YourApp"      # Filter logs by tag
adb shell am start -n com.yourcompany.nuxtapp/.MainActivity  # Launch app
```

## Related Documentation

- [Mobile Development Guide](../docs/MOBILE_DEVELOPMENT.md)
- [Android Deployment Guide](../docs/MOBILE_DEPLOYMENT_ANDROID.md)
- [iOS Platform Setup](../ios/README.md)
- [Capacitor Documentation](https://capacitorjs.com/docs/android)
- [Firebase Cloud Messaging](https://firebase.google.com/docs/cloud-messaging/android/client)
