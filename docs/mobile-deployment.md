# Mobile App Deployment Guide

A comprehensive guide for deploying your Capacitor-based mobile app to the Apple App Store (iOS) and Google Play Store (Android).

## Table of Contents

- [Overview](#overview)
- [Prerequisites](#prerequisites)
- [iOS App Store Deployment](#ios-app-store-deployment)
  - [Apple Developer Account Setup](#apple-developer-account-setup)
  - [App Signing and Certificates](#app-signing-and-certificates)
  - [App Store Connect Configuration](#app-store-connect-configuration)
  - [TestFlight Beta Testing](#testflight-beta-testing)
  - [App Store Submission](#app-store-submission)
- [Android Play Store Deployment](#android-play-store-deployment)
  - [Google Play Developer Account](#google-play-developer-account)
  - [Android App Signing](#android-app-signing)
  - [Google Play Console Setup](#google-play-console-setup)
  - [Internal and Closed Testing](#internal-and-closed-testing)
  - [Production Release](#production-release)
- [App Store Assets](#app-store-assets)
  - [App Icons](#app-icons)
  - [Screenshots](#screenshots)
  - [App Store Listing](#app-store-listing)
- [Privacy and Legal Requirements](#privacy-and-legal-requirements)
- [Pre-Submission Checklist](#pre-submission-checklist)
- [Post-Release Monitoring](#post-release-monitoring)
- [Troubleshooting](#troubleshooting)
- [Related Documentation](#related-documentation)

---

## Overview

This guide covers the complete process for deploying your mobile app to both major app stores. The deployment process involves:

1. **Build Preparation**: Creating production-ready builds
2. **Code Signing**: Configuring certificates and keystores
3. **Store Setup**: Creating app listings and metadata
4. **Testing**: Beta testing with TestFlight and internal testing tracks
5. **Submission**: Uploading and submitting for review
6. **Release**: Publishing to users

### Estimated Timeline

| Phase | iOS | Android |
|-------|-----|---------|
| Account Setup | 1-2 days | 1 day |
| Certificate/Keystore Setup | 1-2 hours | 30 minutes |
| App Store Listing | 2-4 hours | 2-4 hours |
| Beta Testing | 1-7 days | 1-7 days |
| Review Process | 1-7 days | 1-3 days |

---

## Prerequisites

Before starting the deployment process, ensure you have:

### General Requirements

- [ ] Production-ready app build (`npm run mobile:build`)
- [ ] All app assets (icons, screenshots, marketing materials)
- [ ] Privacy policy URL (required for both stores)
- [ ] Terms of service URL (recommended)
- [ ] App description and metadata
- [ ] Support email and website

### iOS-Specific

- [ ] macOS computer with Xcode 15+
- [ ] Apple Developer Program membership ($99/year)
- [ ] Apple ID with two-factor authentication enabled
- [ ] Physical iOS device for testing

### Android-Specific

- [ ] Android Studio installed
- [ ] Google Play Developer account ($25 one-time fee)
- [ ] Java keystore for app signing (or use Play App Signing)

---

## iOS App Store Deployment

### Apple Developer Account Setup

#### 1. Enroll in Apple Developer Program

1. Go to [developer.apple.com](https://developer.apple.com)
2. Click **Account** and sign in with your Apple ID
3. Click **Join the Apple Developer Program**
4. Choose enrollment type:
   - **Individual**: For solo developers
   - **Organization**: For companies (requires D-U-N-S number)
5. Complete payment ($99 USD/year)
6. Wait for enrollment approval (typically 24-48 hours)

#### 2. Accept Agreements

1. Log in to [App Store Connect](https://appstoreconnect.apple.com)
2. Navigate to **Agreements, Tax, and Banking**
3. Accept the **Paid Applications** agreement
4. Complete banking and tax information

### App Signing and Certificates

#### Understanding iOS Code Signing

iOS code signing requires three components:

| Component | Purpose | Validity |
|-----------|---------|----------|
| **Signing Certificate** | Identifies the developer | 1 year |
| **App ID** | Unique identifier for your app | Permanent |
| **Provisioning Profile** | Links certificate, App ID, and devices | 1 year |

#### 1. Create Signing Certificate

**Option A: Automatic Signing (Recommended)**

1. Open your project in Xcode (`npm run mobile:ios`)
2. Select your project in the navigator
3. Select your target under **TARGETS**
4. Go to **Signing & Capabilities** tab
5. Check **Automatically manage signing**
6. Select your Team from the dropdown
7. Xcode will automatically create certificates and profiles

**Option B: Manual Signing**

1. Open Keychain Access on macOS
2. Go to **Keychain Access > Certificate Assistant > Request a Certificate from a Certificate Authority**
3. Enter your email and common name
4. Select **Saved to disk** and **Let me specify key pair information**
5. Save the Certificate Signing Request (CSR) file

6. Go to [Apple Developer > Certificates](https://developer.apple.com/account/resources/certificates/list)
7. Click **+** to create new certificate
8. Select **Apple Distribution** (for App Store)
9. Upload your CSR file
10. Download and install the certificate

#### 2. Create App ID

1. Go to [Apple Developer > Identifiers](https://developer.apple.com/account/resources/identifiers/list)
2. Click **+** to create new identifier
3. Select **App IDs** and click **Continue**
4. Select **App** and click **Continue**
5. Enter:
   - **Description**: Your app name
   - **Bundle ID**: Match `appId` in `capacitor.config.ts` (e.g., `com.yourcompany.nuxtapp`)
6. Enable capabilities your app uses:
   - [ ] Push Notifications (required for FCM)
   - [ ] Associated Domains (for deep linking)
   - [ ] Sign in with Apple (if using)
7. Click **Continue** and **Register**

#### 3. Create Provisioning Profile

1. Go to [Apple Developer > Profiles](https://developer.apple.com/account/resources/profiles/list)
2. Click **+** to create new profile
3. Select **App Store Connect** under Distribution
4. Select your App ID
5. Select your Distribution Certificate
6. Enter a profile name
7. Download and install the profile

#### 4. Configure Push Notifications (Required for FCM)

1. Go to [Apple Developer > Keys](https://developer.apple.com/account/resources/authkeys/list)
2. Click **+** to create new key
3. Enter key name and enable **Apple Push Notifications service (APNs)**
4. Click **Continue** and **Register**
5. Download the `.p8` key file (save securely - you can only download once!)
6. Note the **Key ID** and your **Team ID**
7. Upload to Firebase Console:
   - Go to Firebase Console > Project Settings > Cloud Messaging
   - Under iOS app configuration, upload the APNs key
   - Enter Key ID and Team ID

### App Store Connect Configuration

#### 1. Create App Listing

1. Log in to [App Store Connect](https://appstoreconnect.apple.com)
2. Click **My Apps**
3. Click **+** and select **New App**
4. Fill in app information:

| Field | Description | Example |
|-------|-------------|---------|
| **Platforms** | iOS | iOS |
| **Name** | Display name on App Store | My App |
| **Primary Language** | App listing language | English (U.S.) |
| **Bundle ID** | Select from list | com.yourcompany.nuxtapp |
| **SKU** | Unique identifier | myapp-ios-001 |
| **User Access** | Full access or limited | Full Access |

5. Click **Create**

#### 2. Configure App Information

Navigate to **App Information** and complete:

**General Information:**
- App name and subtitle
- Category and subcategory
- Content Rights (confirm you own or have rights)
- Age Rating (complete questionnaire)

**Privacy Policy:**
- Privacy Policy URL (required)
- User Data Collection details

#### 3. Configure Pricing

1. Navigate to **Pricing and Availability**
2. Select price tier (Free or Paid)
3. Configure availability by country
4. Set pre-order if desired

### TestFlight Beta Testing

TestFlight allows you to distribute beta builds to testers before App Store release.

#### 1. Archive and Upload Build

1. In Xcode, select target device as **Any iOS Device**
2. Go to **Product > Archive**
3. When complete, Organizer window opens
4. Select your archive and click **Distribute App**
5. Select **App Store Connect** and click **Next**
6. Select **Upload** and click **Next**
7. Keep default options and click **Next**
8. Select your signing certificate and profile
9. Click **Upload**

**Alternative: Using Transporter App**

1. Export the archive as `.ipa` file
2. Download [Transporter](https://apps.apple.com/app/transporter/id1450874784) from Mac App Store
3. Sign in with Apple ID
4. Drag `.ipa` file to upload

#### 2. Configure TestFlight

1. In App Store Connect, go to **TestFlight** tab
2. Wait for build processing (5-30 minutes)
3. Click on the build when ready
4. Complete **Export Compliance** information:
   - Does your app use encryption? (HTTPS = Yes)
   - Is it exempt? (Standard HTTPS = Yes, exempt)
5. Complete **Test Information**:
   - Beta App Description
   - Feedback email
   - Test notes for this version

#### 3. Add Testers

**Internal Testers** (up to 100):
- Must be App Store Connect users
- Automatic access to all builds
- Go to **Internal Testing** and add users

**External Testers** (up to 10,000):
- Create **External Testing** group
- Add testers by email or public link
- Requires Beta App Review (24-48 hours)

### App Store Submission

#### 1. Prepare App Version

1. Go to App Store Connect > **App Store** tab
2. Click **+ Version or Platform** if needed
3. Complete all required fields:

**Version Information:**
- What's New (release notes)
- Promotional text (optional, can change anytime)
- Description (detailed app description)
- Keywords (comma-separated, 100 character limit)
- Support URL
- Marketing URL (optional)

**Screenshots:**
- See [Screenshots](#screenshots) section for specifications

**App Preview Videos:**
- Optional but recommended
- 15-30 seconds
- Show app in action

#### 2. Select Build

1. In the **Build** section, click **+**
2. Select the build you want to submit
3. Build must have completed processing

#### 3. Submit for Review

1. Complete all required information
2. Add contact information for App Review team
3. Answer App Review questions:
   - Sign-in required? Provide demo account
   - Uses IDFA? Explain usage
4. Click **Submit for Review**

#### 4. App Review Process

| Status | Meaning | Duration |
|--------|---------|----------|
| Waiting for Review | In queue | 24-48 hours |
| In Review | Being reviewed | 1-7 days |
| Pending Developer Release | Approved, waiting for you | - |
| Ready for Sale | Live on App Store | - |
| Rejected | Issues to fix | - |

**If Rejected:**
1. Read rejection notes carefully
2. Fix all issues mentioned
3. Reply via Resolution Center
4. Submit new build or same build with changes

---

## Android Play Store Deployment

### Google Play Developer Account

#### 1. Create Developer Account

1. Go to [Google Play Console](https://play.google.com/console)
2. Sign in with Google account
3. Click **Create account**
4. Pay one-time registration fee ($25 USD)
5. Complete developer profile:
   - Developer name (public)
   - Contact email
   - Website URL
   - Phone number
6. Accept Developer Distribution Agreement

#### 2. Verify Identity (Required for New Accounts)

Google requires identity verification for new developer accounts:

1. Complete personal identity verification
2. For organizations, verify business identity
3. Provide required documentation
4. Wait for verification (can take several days)

### Android App Signing

#### Understanding Android Signing

| Type | Purpose | When to Use |
|------|---------|-------------|
| **Upload Key** | Signs app for upload to Play Console | Every upload |
| **App Signing Key** | Signs final APK delivered to users | Managed by Google |

#### Option 1: Play App Signing (Recommended)

Google manages your app signing key securely:

1. When creating app in Play Console, opt into Play App Signing
2. Generate upload keystore (see below)
3. Upload will be re-signed by Google with app signing key
4. Benefits:
   - Key never lost if you lose upload key
   - Smaller APK downloads
   - Required for Android App Bundle format

#### Option 2: Self-Managed Signing

You manage your own signing key:

1. Generate and securely store keystore
2. Sign apps locally before upload
3. **Warning**: If you lose this key, you cannot update your app

#### Generate Upload Keystore

```bash
# Navigate to android app directory
cd apps/frontend/android/app

# Generate keystore
keytool -genkey -v \
  -keystore upload-keystore.jks \
  -keyalg RSA \
  -keysize 2048 \
  -validity 10000 \
  -alias upload-key
```

You will be prompted for:
- Keystore password (save securely!)
- Key password (can match keystore password)
- Your name, organization, location

**CRITICAL**: Store this keystore and passwords securely. If lost, you cannot update your app.

#### Configure Signing in Gradle

1. Create `apps/frontend/android/key.properties`:

```properties
storeFile=upload-keystore.jks
storePassword=your_store_password
keyAlias=upload-key
keyPassword=your_key_password
```

2. Add to `.gitignore`:

```
# Android keystore
key.properties
*.jks
*.keystore
```

3. Update `apps/frontend/android/app/build.gradle`:

```gradle
// Add at the top
def keystorePropertiesFile = rootProject.file("key.properties")
def keystoreProperties = new Properties()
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
            proguardFiles getDefaultProguardFile('proguard-android.txt'), 'proguard-rules.pro'
        }
    }
}
```

### Google Play Console Setup

#### 1. Create App

1. Log in to [Google Play Console](https://play.google.com/console)
2. Click **Create app**
3. Fill in app details:

| Field | Description |
|-------|-------------|
| **App name** | Display name on Play Store |
| **Default language** | Primary language |
| **App or game** | Select App |
| **Free or paid** | Cannot change later |

4. Accept declarations and click **Create app**

#### 2. Set Up Your App

Complete the **Dashboard** setup tasks:

**App Access:**
- Is your app restricted? (requires login, etc.)
- If restricted, provide test account credentials

**Ads:**
- Does your app contain ads?

**Content Rating:**
1. Go to **Policy > App content > Content rating**
2. Complete IARC questionnaire
3. Answer questions about app content
4. Receive age ratings for all regions

**Target Audience:**
- Select target age groups
- If targeting children, additional requirements apply

**News App Declaration:**
- Is this a news app?

**COVID-19 Contact Tracing:**
- Does app perform contact tracing?

**Data Safety:**
1. Go to **Policy > App content > Data safety**
2. Declare all data collection:
   - Data types collected
   - How data is used
   - Data sharing practices
   - Security practices
3. This is displayed to users on Play Store

**Government Apps:**
- Is this an official government app?

#### 3. Configure Store Listing

Navigate to **Grow > Store presence > Main store listing**:

**App Details:**
- Short description (80 characters)
- Full description (4000 characters)

**Graphics:**
- App icon (512x512 PNG)
- Feature graphic (1024x500)
- Screenshots (see [Screenshots](#screenshots))
- Video URL (optional, YouTube)

**Categorization:**
- Application type
- Category
- Tags (up to 5)

**Contact Details:**
- Email (required)
- Phone (optional)
- Website (optional)

### Internal and Closed Testing

#### 1. Build Release Bundle

```bash
# Navigate to frontend
cd apps/frontend

# Build web assets
npm run mobile:build

# Open Android Studio
npm run mobile:android
```

In Android Studio:
1. Go to **Build > Generate Signed Bundle / APK**
2. Select **Android App Bundle**
3. Select your keystore and enter passwords
4. Select **release** build variant
5. Click **Finish**

Find the bundle at: `android/app/release/app-release.aab`

#### 2. Create Internal Testing Track

1. Go to **Testing > Internal testing**
2. Click **Create new release**
3. Upload your `.aab` file
4. Enter release name and notes
5. Click **Review release**
6. Click **Start rollout**

#### 3. Add Testers

1. Go to **Testers** tab
2. Create email list or use Google Group
3. Add tester emails
4. Share opt-in link with testers:
   - Copy link from **How testers join** section
   - Testers must accept invitation before downloading

#### 4. Closed Testing

For larger beta tests:

1. Go to **Testing > Closed testing**
2. Create track (Alpha, Beta, or custom)
3. Upload build and configure
4. Add more testers via email list or Google Groups
5. Can have multiple closed tracks

### Production Release

#### 1. Prepare Production Release

1. Complete all setup checklist items
2. Resolve any policy issues
3. Ensure app has been tested in internal/closed testing

#### 2. Create Production Release

1. Go to **Production** in left menu
2. Click **Create new release**
3. Upload your `.aab` file (can promote from testing track)
4. Enter release name
5. Add release notes (What's New)
6. Click **Review release**

#### 3. Rollout Options

| Option | Description | Best For |
|--------|-------------|----------|
| **Full rollout** | 100% of users immediately | Small user base, confident release |
| **Staged rollout** | Percentage of users | Larger apps, monitoring for issues |

For staged rollout:
1. Start with 5-10%
2. Monitor crash rates and feedback
3. Gradually increase to 100%

#### 4. Submit for Review

1. Click **Start rollout to Production**
2. App enters review queue
3. Review typically takes 1-3 days

**Review Status:**

| Status | Meaning |
|--------|---------|
| Pending publication | In review queue |
| In review | Being reviewed |
| Published | Live on Play Store |
| Rejected | Issues to fix |

---

## App Store Assets

### App Icons

#### iOS Icon Requirements

| Size | Usage | File |
|------|-------|------|
| 1024x1024 | App Store | Required |
| 180x180 | iPhone @3x | Generated by Xcode |
| 120x120 | iPhone @2x | Generated by Xcode |
| 167x167 | iPad Pro @2x | Generated by Xcode |
| 152x152 | iPad @2x | Generated by Xcode |
| 76x76 | iPad @1x | Generated by Xcode |

**Specifications:**
- Format: PNG (no alpha/transparency)
- Color space: sRGB or P3
- No rounded corners (iOS adds automatically)

**Location**: `apps/frontend/ios/App/App/Assets.xcassets/AppIcon.appiconset/`

#### Android Icon Requirements

| Type | Size | Usage |
|------|------|-------|
| App Icon | 512x512 | Play Store listing |
| Adaptive Icon | 108x108 | Device launcher |

**Adaptive Icon Structure:**
- Foreground layer: 108x108 (content in 66x66 safe zone)
- Background layer: 108x108 (solid color or pattern)

**Location**: `apps/frontend/android/app/src/main/res/mipmap-*/`

### Screenshots

#### iOS Screenshot Specifications

| Device | Size (pixels) | Required |
|--------|---------------|----------|
| 6.7" iPhone | 1290 x 2796 | Yes (if supporting) |
| 6.5" iPhone | 1284 x 2778 | Yes |
| 5.5" iPhone | 1242 x 2208 | Yes |
| 12.9" iPad Pro | 2048 x 2732 | If iPad app |

**Requirements:**
- 2-10 screenshots per device size
- PNG or JPEG
- No alpha transparency
- Can include device frames and text overlays

#### Android Screenshot Specifications

| Type | Size | Requirements |
|------|------|--------------|
| Phone | Min 320px, Max 3840px | 2-8 screenshots |
| 7" Tablet | 1024 x 500+ | If tablet optimized |
| 10" Tablet | 1024 x 500+ | If tablet optimized |

**Requirements:**
- PNG or JPEG
- Minimum 2 screenshots
- 16:9 or 9:16 aspect ratio recommended

#### Screenshot Best Practices

1. **Show key features** in first 2-3 screenshots
2. **Add text overlays** explaining features
3. **Use consistent style** across all screenshots
4. **Localize** for different markets
5. **Update regularly** with new features

### App Store Listing

#### Compelling App Description

**Structure:**
```
[Opening hook - 1-2 sentences about main benefit]

KEY FEATURES:
- Feature 1 with benefit
- Feature 2 with benefit
- Feature 3 with benefit

[More detailed description of app value]

[Social proof: awards, reviews, press mentions]

[Call to action: "Download now and..."]

CONTACT US:
Email: support@yourapp.com
Website: https://yourapp.com
```

#### Keywords (iOS Only)

- 100 character limit total
- Comma-separated, no spaces after commas
- Don't repeat words from title
- Include common misspellings
- Use singular, not plural

Example: `productivity,task,todo,organize,planner,reminder`

---

## Privacy and Legal Requirements

### Privacy Policy

**Required by both App Store and Play Store.**

Must include:
- What data is collected
- How data is used
- Data sharing practices
- Data retention periods
- User rights (access, deletion)
- Contact information
- Date of last update

**Hosting options:**
- Your website
- GitHub Pages
- Notion (public page)
- Firebase Hosting

### Data Safety (Android)

Complete data safety form in Play Console:

1. **Data collection**: What data types are collected?
2. **Data sharing**: Is data shared with third parties?
3. **Security practices**: Is data encrypted? Can users delete?
4. **Data types**: Account info, location, contacts, etc.

### App Tracking Transparency (iOS)

If your app tracks users across apps/websites:

1. Add `NSUserTrackingUsageDescription` to Info.plist
2. Request permission using ATT framework
3. Respect user's choice

For apps using Firebase Analytics:
- Typically exempt if only for analytics
- Document in App Privacy section

### Age Ratings

**iOS (App Store):**
- Complete age rating questionnaire
- Receive rating: 4+, 9+, 12+, 17+

**Android (Play Store):**
- Complete IARC questionnaire
- Receive ratings for all regions automatically

---

## Pre-Submission Checklist

### iOS App Store Submission Checklist

```
BEFORE BUILDING:
[ ] App version number updated
[ ] Build number incremented
[ ] Debug flags disabled
[ ] Development server URL removed from capacitor.config.ts
[ ] All TODOs and test code removed
[ ] Production API endpoints configured

SIGNING & CERTIFICATES:
[ ] Distribution certificate valid
[ ] Provisioning profile up to date
[ ] Push notification certificate uploaded to Firebase

APP STORE CONNECT:
[ ] App listing complete
[ ] All required screenshots uploaded
[ ] Privacy policy URL valid
[ ] Contact information current
[ ] Demo account provided (if login required)

BUILD & TEST:
[ ] Production build tested on device
[ ] Push notifications working
[ ] Offline functionality verified
[ ] No crashes or errors
[ ] All links working

SUBMISSION:
[ ] Export compliance answered
[ ] Content rights confirmed
[ ] Age rating complete
[ ] Advertising identifier usage declared
```

### Android Play Store Submission Checklist

```
BEFORE BUILDING:
[ ] Version code incremented
[ ] Version name updated
[ ] Debug signing removed
[ ] ProGuard/R8 enabled
[ ] Production API endpoints configured

SIGNING:
[ ] Release keystore created and backed up
[ ] Keystore passwords saved securely
[ ] build.gradle configured for release signing

PLAY CONSOLE:
[ ] All setup tasks complete
[ ] Store listing finalized
[ ] All screenshots uploaded
[ ] Privacy policy URL valid
[ ] Data safety form complete

BUILD & TEST:
[ ] Signed release bundle tested
[ ] Internal testing successful
[ ] Push notifications working
[ ] Offline functionality verified
[ ] No crashes in testing

SUBMISSION:
[ ] Content rating complete
[ ] Target audience defined
[ ] Ads declaration complete
[ ] Release notes added
```

---

## Post-Release Monitoring

### Crash Monitoring

**Firebase Crashlytics:**
1. Already integrated if using Firebase
2. Monitor crashes in Firebase Console
3. Set up alerts for crash spikes

**App Store Connect:**
1. Go to **App Analytics > Metrics > Crashes**
2. View crash reports and stack traces

**Play Console:**
1. Go to **Quality > Android Vitals > Crashes**
2. View crash clusters and ANRs

### User Feedback

**Reviews:**
- Respond to reviews promptly
- Address negative feedback constructively
- Thank users for positive reviews

**Ratings:**
- Monitor average rating
- Investigate rating drops
- Consider in-app review prompts (use sparingly)

### Analytics

**Monitor key metrics:**
- Daily/Monthly Active Users
- Session duration
- Screen views
- Conversion funnels
- Retention rates

---

## Troubleshooting

### iOS Issues

#### "No suitable application records were found"

**Cause**: Bundle ID mismatch

**Solution**:
1. Verify bundle ID in Xcode matches App Store Connect
2. Check `capacitor.config.ts` appId

#### "Missing Compliance" warning

**Cause**: Export compliance not answered

**Solution**:
1. Go to TestFlight or App Store version
2. Complete Export Compliance questions
3. Standard HTTPS is typically exempt

#### "Invalid Binary" rejection

**Cause**: Build issues or missing requirements

**Solution**:
1. Check rejection email for details
2. Common issues:
   - Missing required device capabilities
   - Invalid provisioning profile
   - Missing privacy descriptions in Info.plist

### Android Issues

#### "App not authorized" during internal testing

**Cause**: Tester not on authorized list

**Solution**:
1. Verify tester email is in testers list
2. Ensure tester accepted opt-in link
3. Check tester is using correct Google account

#### "Your app is not compliant with Google Play policies"

**Cause**: Policy violation

**Solution**:
1. Read policy notification carefully
2. Common issues:
   - Missing privacy policy
   - Data safety incomplete
   - Deceptive behavior
3. Fix issues and resubmit

#### Signing key mismatch

**Cause**: Different key used for update

**Solution**:
1. If using Play App Signing, upload new key
2. If self-signed, you cannot recover - must use same keystore

---

## Related Documentation

| Document | Description |
|----------|-------------|
| [Mobile App README](../apps/frontend/mobile/README.md) | Development setup and build process |
| [Firebase Setup Guide](./firebase-setup-guide.md) | Firebase project configuration |
| [Production Checklist](./deployment/production-checklist.md) | General production readiness |
| [Environment Variables](./configuration/environment-variables.md) | Configuration reference |

### External Resources

- [App Store Review Guidelines](https://developer.apple.com/app-store/review/guidelines/)
- [Google Play Developer Policy](https://play.google.com/about/developer-content-policy/)
- [Capacitor Deployment](https://capacitorjs.com/docs/guides/deploying-updates)
- [Firebase Cloud Messaging](https://firebase.google.com/docs/cloud-messaging)
- [TestFlight Documentation](https://developer.apple.com/testflight/)
- [Google Play Console Help](https://support.google.com/googleplay/android-developer/)

---

## Quick Reference

### Version Numbering

**iOS (CFBundleShortVersionString + CFBundleVersion):**
```
Version: 1.2.3 (marketing version)
Build: 45 (increment each upload)
```

**Android (versionName + versionCode):**
```
versionName: "1.2.3" (display version)
versionCode: 45 (integer, must increment)
```

### Common Commands

```bash
# Build for production
npm run mobile:build

# Open in Xcode
npm run mobile:ios

# Open in Android Studio
npm run mobile:android

# Check Capacitor configuration
npx cap doctor

# Sync web assets to native
npx cap sync

# Update Capacitor plugins
npx cap update
```

### Support Contacts

| Store | Support |
|-------|---------|
| Apple App Store | [App Store Connect Help](https://developer.apple.com/contact/) |
| Google Play Store | [Play Console Help](https://support.google.com/googleplay/android-developer/gethelp) |
| Firebase | [Firebase Support](https://firebase.google.com/support) |
