# Android Deployment Guide

This guide covers the complete Android deployment process, from development setup through Google Play Store submission.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Google Play Developer Account Setup](#google-play-developer-account-setup)
3. [Android Studio Project Setup](#android-studio-project-setup)
4. [App Signing](#app-signing)
5. [Firebase Configuration for Push Notifications](#firebase-configuration-for-push-notifications)
6. [Building the App](#building-the-app)
7. [Internal Testing](#internal-testing)
8. [Google Play Store Submission](#google-play-store-submission)
9. [Common Issues & Troubleshooting](#common-issues--troubleshooting)

---

## Prerequisites

### Development Environment

- **Operating System**: Windows 10+, macOS 10.14+, or Linux (Ubuntu 20.04+)
- **Android Studio**: Hedgehog (2023.1.1) or newer
- **Java Development Kit (JDK)**: Version 17 (bundled with Android Studio)
- **Android SDK**: API Level 34 (Android 14)
- **Node.js**: 18.x or higher

### System Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| RAM | 8 GB | 16 GB |
| Disk Space | 8 GB | 20 GB+ |
| Screen Resolution | 1280 x 800 | 1920 x 1080 |

### Accounts Required

- **Google Play Developer Account** ($25 one-time fee) - Required for Play Store distribution
- **Firebase Account** - Required for push notifications (free tier available)

### Install Android Studio

1. Download from [developer.android.com/studio](https://developer.android.com/studio)
2. Run the installer and follow the setup wizard
3. Install the recommended SDK components when prompted

### Verify Installation

```bash
# Check Android SDK location (set ANDROID_HOME if needed)
echo $ANDROID_HOME

# Check Android SDK tools
$ANDROID_HOME/cmdline-tools/latest/bin/sdkmanager --list

# Check Java version (should be 17+)
java -version

# Check Node.js
node --version
```

### Configure Environment Variables

Add to your shell profile (`~/.bashrc`, `~/.zshrc`, or Windows Environment Variables):

```bash
# macOS/Linux
export ANDROID_HOME=$HOME/Android/Sdk
export PATH=$PATH:$ANDROID_HOME/emulator
export PATH=$PATH:$ANDROID_HOME/platform-tools
export PATH=$PATH:$ANDROID_HOME/cmdline-tools/latest/bin

# Windows (add to System Environment Variables)
# ANDROID_HOME = C:\Users\<username>\AppData\Local\Android\Sdk
```

---

## Google Play Developer Account Setup

### 1. Create Developer Account

1. Visit [play.google.com/console/signup](https://play.google.com/console/signup)
2. Sign in with your Google account
3. Accept the Developer Distribution Agreement
4. Pay the one-time $25 registration fee
5. Complete identity verification:
   - **Individual**: Provide personal ID verification
   - **Organization**: Provide business documentation (D-U-N-S number recommended)
6. Wait for account approval (usually 48 hours for individuals, longer for organizations)

### 2. Set Up Merchant Account (Optional)

Required for paid apps or in-app purchases:

1. In Play Console, go to **Setup** > **Payments profile**
2. Link or create a Google Payments Merchant Center account
3. Complete tax and banking information
4. Verify your identity and business details

### 3. Configure Developer Profile

1. Go to **Setup** > **Developer account** > **Developer page**
2. Complete:
   - Developer name (shown on Play Store)
   - Physical address (required for Play Store)
   - Developer email (public contact)
   - Developer website (optional)

---

## Android Studio Project Setup

### 1. Initialize Android Platform

From the `apps/frontend` directory:

```bash
# Install dependencies
npm install

# Generate static build
npm run generate

# Add Android platform (if not already added)
npm run cap:add:android

# Sync web assets
npm run mobile:sync

# Open in Android Studio
npm run mobile:android
```

### 2. Configure Android Project

1. Open `android/` folder in Android Studio
2. Wait for Gradle sync to complete
3. Navigate to the project files

#### app/build.gradle Configuration

Key settings to verify:

```groovy
android {
    namespace 'com.yourcompany.nuxtapp'
    compileSdk 34

    defaultConfig {
        applicationId "com.yourcompany.nuxtapp"
        minSdk 23
        targetSdk 34
        versionCode 1
        versionName "1.0.0"
    }
}
```

| Setting | Description | Recommendation |
|---------|-------------|----------------|
| `applicationId` | Unique app identifier | Must match `capacitor.config.ts` appId |
| `versionCode` | Integer, increment for each release | Start at 1, increment by 1 |
| `versionName` | User-visible version | Semantic versioning (e.g., 1.0.0) |
| `minSdk` | Minimum Android version | 23 (Android 6.0) for widest compatibility |
| `targetSdk` | Target Android version | 34 (required by Play Store as of 2024) |

### 3. Configure App Icons

1. Right-click on `app/src/main/res` in Android Studio
2. Select **New** > **Image Asset**
3. Configure:
   - **Icon Type**: Launcher Icons (Adaptive and Legacy)
   - **Foreground Layer**: Your app icon (1024x1024 PNG recommended)
   - **Background Layer**: Solid color or image
4. Click **Next** > **Finish**

#### Adaptive Icons (Android 8.0+)

Android uses adaptive icons with separate foreground and background layers:

```
res/
├── mipmap-anydpi-v26/
│   ├── ic_launcher.xml
│   └── ic_launcher_round.xml
├── mipmap-hdpi/
│   ├── ic_launcher.png
│   └── ic_launcher_foreground.png
├── mipmap-mdpi/
├── mipmap-xhdpi/
├── mipmap-xxhdpi/
└── mipmap-xxxhdpi/
```

### 4. Configure Splash Screen

1. Open `android/app/src/main/res/values/styles.xml`
2. Configure the splash screen theme:

```xml
<style name="AppTheme.NoActionBarLaunch" parent="Theme.AppCompat.NoActionBar">
    <item name="android:background">@drawable/splash</item>
    <item name="android:windowNoTitle">true</item>
    <item name="android:windowActionBar">false</item>
    <item name="android:windowFullscreen">true</item>
    <item name="android:windowContentOverlay">@null</item>
</style>
```

3. Create `res/drawable/splash.xml` for the splash screen:

```xml
<?xml version="1.0" encoding="utf-8"?>
<layer-list xmlns:android="http://schemas.android.com/apk/res/android">
    <item android:drawable="@color/colorPrimary"/>
    <item android:gravity="center">
        <bitmap android:src="@drawable/splash_logo"/>
    </item>
</layer-list>
```

---

## App Signing

Android requires all apps to be cryptographically signed before installation.

### Understanding Signing Keys

| Key Type | Purpose | Storage |
|----------|---------|---------|
| **Debug Key** | Development and testing | Auto-generated by Android Studio |
| **Upload Key** | Sign apps for upload to Play Console | Keep secure, backed up |
| **App Signing Key** | Final signing by Google Play | Managed by Google (recommended) |

### 1. Generate Upload Keystore

```bash
# Navigate to android directory
cd apps/frontend/android

# Generate keystore
keytool -genkey -v -keystore release-key.jks -keyalg RSA -keysize 2048 -validity 10000 -alias my-key-alias
```

You'll be prompted for:
- Keystore password (remember this!)
- Key alias password
- Name, organization, location details

> **CRITICAL**: Back up your keystore file and passwords securely. If lost, you cannot update your app on Play Store.

### 2. Configure Signing in Gradle

Create `android/key.properties` (DO NOT commit to version control):

```properties
storePassword=your_keystore_password
keyPassword=your_key_password
keyAlias=my-key-alias
storeFile=../release-key.jks
```

Update `android/app/build.gradle`:

```groovy
// Add at the top of the file
def keystoreProperties = new Properties()
def keystorePropertiesFile = rootProject.file('key.properties')
if (keystorePropertiesFile.exists()) {
    keystoreProperties.load(new FileInputStream(keystorePropertiesFile))
}

android {
    // ... existing config

    signingConfigs {
        release {
            keyAlias keystoreProperties['keyAlias']
            keyPassword keystoreProperties['keyPassword']
            storeFile file(keystoreProperties['storeFile'])
            storePassword keystoreProperties['storePassword']
        }
    }

    buildTypes {
        release {
            signingConfig signingConfigs.release
            minifyEnabled true
            shrinkResources true
            proguardFiles getDefaultProguardFile('proguard-android-optimize.txt'), 'proguard-rules.pro'
        }
    }
}
```

### 3. Add to .gitignore

Ensure secrets are not committed:

```gitignore
# Android signing
android/key.properties
android/release-key.jks
android/*.keystore
```

### 4. Enable Play App Signing (Recommended)

Google Play App Signing provides additional security:

1. In Play Console, go to **Setup** > **App signing**
2. Choose **Use Google-generated key** (recommended for new apps)
3. Upload your upload key certificate:
   ```bash
   keytool -export -rfc -keystore release-key.jks -alias my-key-alias -file upload_certificate.pem
   ```
4. Upload `upload_certificate.pem` to Play Console

Benefits:
- Google securely manages your app signing key
- Key rotation if compromised
- Smaller APKs with App Bundle support

---

## Firebase Configuration for Push Notifications

### 1. Create Firebase Project

1. Go to [Firebase Console](https://console.firebase.google.com)
2. Click **Add project**
3. Enter project name
4. Enable/disable Google Analytics (optional)
5. Click **Create project**

### 2. Add Android App to Firebase

1. In Firebase Console, click **Add app** > **Android**
2. Enter package name: `com.yourcompany.nuxtapp` (must match `applicationId`)
3. Enter app nickname (optional)
4. Enter SHA-1 certificate fingerprint (required for some features):
   ```bash
   # For debug key
   keytool -list -v -keystore ~/.android/debug.keystore -alias androiddebugkey -storepass android -keypass android

   # For release key
   keytool -list -v -keystore release-key.jks -alias my-key-alias
   ```
5. Click **Register app**

### 3. Download and Add Configuration

1. Download `google-services.json`
2. Copy to `android/app/google-services.json`
3. Verify it's in the correct location:
   ```
   android/
   └── app/
       ├── build.gradle
       ├── google-services.json  ← Here
       └── src/
   ```

> **Security Warning**: Never commit real `google-services.json` to public repositories. Add it to `.gitignore` for public repos.

### 4. Verify Firebase Configuration

The project should already have Firebase dependencies configured. Verify in `android/app/build.gradle`:

```groovy
plugins {
    id 'com.android.application'
    id 'com.google.gms.google-services'  // Should be present
}

dependencies {
    // Firebase BOM for version management
    implementation platform('com.google.firebase:firebase-bom:32.7.0')
    implementation 'com.google.firebase:firebase-messaging'
    implementation 'com.google.firebase:firebase-analytics'
}
```

And in `android/build.gradle`:

```groovy
buildscript {
    dependencies {
        classpath 'com.google.gms:google-services:4.4.0'
    }
}
```

### 5. Configure Notification Channel

For Android 8.0+, create a notification channel in `android/app/src/main/res/values/strings.xml`:

```xml
<resources>
    <string name="app_name">Your App Name</string>
    <string name="default_notification_channel_id">default_channel</string>
    <string name="default_notification_channel_name">Default</string>
    <string name="default_notification_channel_description">Default notification channel</string>
</resources>
```

Update `AndroidManifest.xml` to use the default channel:

```xml
<application>
    <!-- Firebase Cloud Messaging default channel -->
    <meta-data
        android:name="com.google.firebase.messaging.default_notification_channel_id"
        android:value="@string/default_notification_channel_id" />

    <!-- Notification icon color -->
    <meta-data
        android:name="com.google.firebase.messaging.default_notification_icon"
        android:resource="@mipmap/ic_launcher" />

    <meta-data
        android:name="com.google.firebase.messaging.default_notification_color"
        android:resource="@color/colorPrimary" />
</application>
```

### 6. Test Push Notifications

1. Build and run the app on a device or emulator with Google Play Services
2. Log in to trigger device registration
3. In Firebase Console, go to **Engage** > **Messaging**
4. Click **Create your first campaign** > **Firebase Notification messages**
5. Create a test notification and send to your app

---

## Building the App

### Debug Build

For development and testing:

```bash
# From apps/frontend directory
npm run generate
npm run mobile:sync
npm run mobile:android  # Opens Android Studio
```

In Android Studio:
1. Select your target device/emulator
2. Click **Run** (green play button) or press **Shift+F10**

Or from command line:

```bash
cd android
./gradlew assembleDebug
# APK located at: app/build/outputs/apk/debug/app-debug.apk
```

### Release Build

#### Build APK

```bash
cd android
./gradlew assembleRelease
# APK located at: app/build/outputs/apk/release/app-release.apk
```

#### Build App Bundle (Recommended for Play Store)

```bash
cd android
./gradlew bundleRelease
# AAB located at: app/build/outputs/bundle/release/app-release.aab
```

> **Note**: App Bundles (AAB) are required for new apps on Google Play as of August 2021. They offer smaller downloads through Dynamic Delivery.

### Build Variants

| Variant | Use Case | Signing |
|---------|----------|---------|
| `debug` | Development, testing | Debug keystore |
| `release` | Production, Play Store | Release keystore |

### Build Configuration Tips

In `app/build.gradle`:

```groovy
buildTypes {
    release {
        minifyEnabled true        // Enable code shrinking
        shrinkResources true      // Remove unused resources
        proguardFiles getDefaultProguardFile('proguard-android-optimize.txt'), 'proguard-rules.pro'
    }
}
```

Enable R8 full mode for maximum optimization in `gradle.properties`:

```properties
android.enableR8.fullMode=true
```

---

## Internal Testing

Google Play offers multiple testing tracks for staged rollouts.

### Testing Tracks Overview

| Track | Audience | Review Required |
|-------|----------|-----------------|
| Internal Testing | Up to 100 testers | No |
| Closed Testing | Unlimited, by email/group | Yes |
| Open Testing | Anyone with link | Yes |
| Production | All users | Yes |

### 1. Create App in Play Console

1. Go to [Play Console](https://play.google.com/console)
2. Click **Create app**
3. Configure:
   - **App name**: Your App Name
   - **Default language**: English (or your primary language)
   - **App or game**: App
   - **Free or paid**: Free (or Paid with Merchant account)
4. Accept declarations and click **Create app**

### 2. Complete App Dashboard Requirements

Before uploading, complete these sections under **Grow** > **Store presence** > **Main store listing**:

#### Store Listing Requirements

| Field | Requirements |
|-------|--------------|
| **App name** | 30 characters max |
| **Short description** | 80 characters max |
| **Full description** | 4,000 characters max |
| **App icon** | 512 x 512 PNG, 32-bit with alpha |
| **Feature graphic** | 1024 x 500 PNG or JPEG |
| **Screenshots** | Min 2, max 8 per device type |
| **Phone screenshots** | 320-3840px, 16:9 or 9:16 ratio |
| **Tablet screenshots** | 7" and 10" tablets (if supported) |

### 3. Upload to Internal Testing

1. Go to **Testing** > **Internal testing**
2. Click **Create new release**
3. Upload your AAB file (app-release.aab)
4. Enter release name (e.g., "1.0.0 (1)")
5. Add release notes
6. Click **Save** > **Review release** > **Start rollout**

### 4. Add Internal Testers

1. Go to **Internal testing** > **Testers**
2. Create a new email list or use existing
3. Add tester email addresses (must be Google accounts)
4. Testers receive an email invitation to opt in

### 5. Testers Install the App

1. Testers click the opt-in link in their email
2. Accept the invitation on the Play Store page
3. Download the app from Play Store (may take a few hours to propagate)

### Testing Best Practices

- Start with Internal Testing (fastest, no review)
- Graduate to Closed Testing for wider beta
- Use Open Testing for public beta before production
- Monitor Android Vitals for crashes and ANRs
- Collect feedback via in-app feedback or form

---

## Google Play Store Submission

### 1. Complete Store Listing

#### Main Store Listing

Go to **Grow** > **Store presence** > **Main store listing**:

| Section | Details |
|---------|---------|
| **App name** | Unique, searchable name |
| **Short description** | Hook users with key value proposition |
| **Full description** | Features, benefits, keywords |
| **Graphics** | Icon, feature graphic, screenshots |
| **Video** | YouTube URL (optional, but recommended) |

#### Tips for Better Visibility

- Use keywords naturally in title and description
- First 167 characters of description are most visible
- Include social proof (awards, user count, ratings)
- Localize for target markets

### 2. Configure App Content

Go to **Policy** > **App content** and complete:

#### Privacy Policy

- Required for all apps that collect user data
- Must be accessible on a public URL
- Include in both Play Console and within the app

#### Ads Declaration

- Declare if your app contains ads
- Required even for non-obtrusive ads

#### Content Rating

1. Click **Content rating** > **Start questionnaire**
2. Select rating category (Utility, Game, Social, etc.)
3. Answer questions about content
4. Receive ratings for different regions (ESRB, PEGI, etc.)

#### Target Audience

- Declare intended age groups
- Apps targeting children have additional requirements

#### Data Safety

New requirement - declare all data collected:

1. Data types collected (personal info, financial, etc.)
2. How data is used
3. Whether data is shared with third parties
4. Security practices (encryption, deletion)

### 3. Configure App Signing

1. Go to **Setup** > **App signing**
2. Opt into Play App Signing (recommended)
3. Upload your upload key certificate

### 4. Set Up Pricing & Distribution

1. Go to **Monetization** > **Monetization setup**
2. Configure:
   - Free or paid
   - Countries/regions for distribution
   - Device compatibility (usually automatic)

### 5. Submit for Review

1. Complete all required sections (check dashboard for missing items)
2. Go to **Production** > **Create new release**
3. Upload signed AAB
4. Complete release details:
   - Release name
   - Release notes (localized)
5. Click **Save** > **Review release**
6. Fix any errors or warnings
7. Click **Start rollout to Production**

### 6. Review Process

| Stage | Timeline |
|-------|----------|
| **Pending publication** | Immediate |
| **In review** | 1-7 days (new apps may take longer) |
| **Published** | Live on Play Store |
| **Rejected** | See rejection reason |

#### If Rejected

1. Read rejection notice carefully (email and Play Console)
2. Address the specific policy violations
3. Re-submit the app
4. Use Policy status page for appeals

### 7. Post-Launch

#### Monitor Performance

- **Android Vitals**: Crashes, ANRs, battery, render time
- **Ratings & Reviews**: Respond to user feedback
- **Statistics**: Installs, uninstalls, user acquisition

#### Staged Rollouts

For production updates, use staged rollouts:

1. Start with 5-10% of users
2. Monitor crash rates and feedback
3. Gradually increase to 100%
4. Halt rollout if issues detected

---

## Common Issues & Troubleshooting

### Build Errors

#### "SDK location not found"

```
SDK location not found. Define location with sdk.dir in the local.properties file
```

**Solution**:
Create `android/local.properties`:
```properties
sdk.dir=/path/to/Android/Sdk
```

#### "Could not resolve dependencies"

**Solution**:
```bash
cd android
./gradlew clean
./gradlew build --refresh-dependencies
```

#### "Execution failed for task ':app:processReleaseResources'"

**Solution**:
1. Check for missing resources referenced in XML
2. Ensure all drawables exist in all density folders
3. Run **Build** > **Clean Project** in Android Studio

#### Gradle Sync Failed

```bash
# Clear Gradle cache
rm -rf ~/.gradle/caches/
cd android
./gradlew clean
./gradlew build
```

### Signing Issues

#### "Keystore was tampered with, or password was incorrect"

**Solution**:
- Verify keystore password is correct
- Ensure `key.properties` has correct file path
- Check file permissions on keystore

#### "No key with alias found in keystore"

**Solution**:
- Verify the alias name matches exactly (case-sensitive)
- List available aliases:
  ```bash
  keytool -list -keystore release-key.jks
  ```

### Push Notification Issues

#### FCM Token not received

1. Verify `google-services.json` is in `android/app/`
2. Check Firebase project package name matches `applicationId`
3. Verify internet permission in AndroidManifest.xml
4. Check for Firebase initialization errors in Logcat

#### Notifications not displayed

1. For Android 13+, verify `POST_NOTIFICATIONS` permission is requested
2. Check notification channel is created
3. Verify app is not battery-optimized (Settings > Apps > Battery)
4. Test with device not in Do Not Disturb mode

#### View FCM Logs

```bash
adb logcat -s FirebaseMessaging
```

### Play Store Issues

#### "Your app is not compliant with Google Play policies"

1. Review the specific policy cited
2. Common issues:
   - Missing privacy policy
   - Incorrect data safety declarations
   - Deceptive behavior
   - Intellectual property issues

#### App not visible on Play Store

1. Check country/region availability settings
2. Verify device compatibility
3. Wait 24-48 hours for propagation
4. Check for any policy warnings in Play Console

#### "App bundle contains native code" warning

This is usually informational for Capacitor apps. Ensure:
- Native code is from trusted sources (Capacitor plugins)
- No deprecated architectures (mips, armeabi)

### Performance Issues

#### Slow app startup

1. Enable R8 minification
2. Reduce initial bundle size
3. Lazy load non-critical components
4. Profile with Android Profiler in Android Studio

#### WebView rendering issues

1. Enable hardware acceleration:
   ```xml
   <application android:hardwareAccelerated="true">
   ```
2. Test on multiple Android versions
3. Check WebView logs:
   ```bash
   adb logcat -s chromium
   ```

#### High memory usage

1. Profile with Memory Profiler
2. Optimize images and assets
3. Implement proper lifecycle handling
4. Use RecyclerView for lists (if using native components)

---

## Automation with Gradle Play Publisher (Optional)

For CI/CD automation, use [Gradle Play Publisher](https://github.com/Triple-T/gradle-play-publisher):

### Setup

Add to `android/build.gradle`:

```groovy
plugins {
    id 'com.github.triplet.play' version '3.8.4' apply false
}
```

Add to `android/app/build.gradle`:

```groovy
plugins {
    id 'com.github.triplet.play'
}

play {
    serviceAccountCredentials.set(file("play-service-account.json"))
    track.set("internal")
    defaultToAppBundles.set(true)
}
```

### Create Service Account

1. Go to Play Console > **Setup** > **API access**
2. Link to Google Cloud project or create new
3. Create Service Account with Play Console permissions
4. Download JSON key file

### Publish Commands

```bash
# Publish to internal testing
./gradlew publishBundle

# Publish to production
./gradlew publishBundle -Ptrack=production

# Promote internal to production
./gradlew promoteArtifact --from-track internal --to-track production
```

---

## Quick Reference Checklist

### Before First Internal Test

- [ ] Google Play Developer Account created and verified
- [ ] Android Studio installed and configured
- [ ] Release keystore generated and backed up
- [ ] `key.properties` configured (not committed to git)
- [ ] Firebase project created with Android app
- [ ] `google-services.json` added to project
- [ ] App icons configured for all densities
- [ ] Splash screen configured
- [ ] App builds successfully with release signing
- [ ] Push notifications tested on device

### Before Play Store Submission

- [ ] Internal testing completed with no critical bugs
- [ ] All store listing assets uploaded (icon, screenshots, feature graphic)
- [ ] Short and full descriptions written
- [ ] Privacy policy URL provided
- [ ] Content rating questionnaire completed
- [ ] Data safety form completed
- [ ] Target audience declared
- [ ] App content declarations completed
- [ ] Play App Signing enabled
- [ ] Release notes written for each language
- [ ] Staged rollout percentage decided

### Release Day Checklist

- [ ] Final QA on production build
- [ ] Version code and name updated
- [ ] AAB uploaded and validated
- [ ] Release notes finalized
- [ ] Rollout percentage set (start small for first release)
- [ ] Team notified of release
- [ ] Monitor Android Vitals after launch
- [ ] Respond to initial reviews

---

## Resources

- [Android Developer Documentation](https://developer.android.com/docs)
- [Google Play Console Help](https://support.google.com/googleplay/android-developer)
- [Material Design Guidelines](https://m3.material.io/)
- [Google Play Policy Center](https://play.google.com/about/developer-content-policy/)
- [Capacitor Android Documentation](https://capacitorjs.com/docs/android)
- [Firebase Cloud Messaging Documentation](https://firebase.google.com/docs/cloud-messaging/android/client)
- [App Bundles Documentation](https://developer.android.com/guide/app-bundle)
- [Gradle Play Publisher](https://github.com/Triple-T/gradle-play-publisher)
