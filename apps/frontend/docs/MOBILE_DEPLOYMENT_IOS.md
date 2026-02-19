# iOS Deployment Guide

This guide covers the complete iOS deployment process, from development setup through App Store submission.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Apple Developer Account Setup](#apple-developer-account-setup)
3. [Xcode Project Setup](#xcode-project-setup)
4. [Code Signing](#code-signing)
5. [APNs Configuration for Push Notifications](#apns-configuration-for-push-notifications)
6. [Building the App](#building-the-app)
7. [TestFlight Beta Testing](#testflight-beta-testing)
8. [App Store Submission](#app-store-submission)
9. [Common Issues & Troubleshooting](#common-issues--troubleshooting)

---

## Prerequisites

### Development Environment

- **macOS**: Sonoma 14.0+ (or latest stable)
- **Xcode**: 15.0+ (download from Mac App Store)
- **Node.js**: 18.x or higher
- **CocoaPods**: Install with `sudo gem install cocoapods`

### Accounts Required

- **Apple Developer Program** ($99/year) - Required for App Store distribution
- **Firebase Account** - Required for push notifications

### Verify Installation

```bash
# Check Xcode version
xcodebuild -version

# Check CocoaPods
pod --version

# Check Node.js
node --version
```

---

## Apple Developer Account Setup

### 1. Enroll in Apple Developer Program

1. Visit [developer.apple.com/programs/enroll](https://developer.apple.com/programs/enroll)
2. Sign in with your Apple ID (or create one)
3. Choose enrollment type:
   - **Individual**: Personal apps ($99/year)
   - **Organization**: Company/team apps ($99/year, requires D-U-N-S number)
4. Complete payment and wait for approval (usually 24-48 hours)

### 2. Accept Agreements

1. Go to [App Store Connect](https://appstoreconnect.apple.com)
2. Navigate to **Agreements, Tax, and Banking**
3. Accept the **Paid Applications** agreement (required for in-app purchases)
4. Complete tax and banking information

### 3. Create App ID

1. Go to [Apple Developer Portal](https://developer.apple.com/account/resources/identifiers/list)
2. Click **Identifiers** > **+** (Add)
3. Select **App IDs** > **App**
4. Configure:
   - **Description**: Your App Name
   - **Bundle ID**: `com.yourcompany.nuxtapp` (must match `capacitor.config.ts`)
   - **Capabilities**: Enable **Push Notifications**
5. Click **Continue** > **Register**

---

## Xcode Project Setup

### 1. Initialize iOS Platform

From the `apps/frontend` directory:

```bash
# Install dependencies
npm install

# Generate static build
npm run generate

# Add iOS platform (if not already added)
npm run cap:add:ios

# Sync web assets
npm run mobile:sync

# Open in Xcode
npm run mobile:ios
```

### 2. Configure Xcode Project

1. Open `ios/App/App.xcworkspace` in Xcode (not `.xcodeproj`)
2. Select the **App** project in the navigator
3. Select the **App** target

#### General Tab

| Setting | Value |
|---------|-------|
| Display Name | Your App Name |
| Bundle Identifier | `com.yourcompany.nuxtapp` |
| Version | 1.0.0 |
| Build | 1 |
| Deployment Target | iOS 14.0+ |

#### Signing & Capabilities Tab

1. Enable **Automatically manage signing**
2. Select your **Team** (from Apple Developer account)
3. Verify the **Bundle Identifier** matches your App ID
4. Click **+ Capability** and add:
   - **Push Notifications**
   - **Background Modes** > check **Remote notifications**

### 3. Configure App Icons

1. Prepare app icon in 1024x1024 PNG format (no transparency, no alpha)
2. Use a tool like [App Icon Generator](https://appicon.co) to generate all sizes
3. In Xcode, open **Assets.xcassets** > **AppIcon**
4. Drag and drop the generated icons

### 4. Configure Launch Screen

1. Open `ios/App/App/LaunchScreen.storyboard`
2. Customize the launch screen with your branding
3. Alternatively, use a launch image:
   - Add image to **Assets.xcassets**
   - Update storyboard to use the image

---

## Code Signing

### Understanding Certificates and Profiles

| Type | Purpose | Where Used |
|------|---------|------------|
| **Development Certificate** | Sign apps for testing on devices | Local development |
| **Distribution Certificate** | Sign apps for App Store/TestFlight | Release builds |
| **Development Profile** | Links app ID, certificate, and devices | Debug builds |
| **Distribution Profile** | Links app ID and distribution certificate | App Store builds |

### 1. Create Certificates

#### Option A: Automatic (Recommended)

1. In Xcode, go to **Settings** > **Accounts**
2. Select your Apple ID
3. Select your team
4. Click **Manage Certificates**
5. Click **+** to create certificates automatically

#### Option B: Manual

1. Go to [Apple Developer Portal](https://developer.apple.com/account/resources/certificates/list)
2. Click **Certificates** > **+** (Add)
3. Select certificate type:
   - **Apple Development** (for testing)
   - **Apple Distribution** (for App Store)
4. Follow the instructions to create a CSR and upload it
5. Download and double-click to install in Keychain

### 2. Create Provisioning Profiles

#### Development Profile

1. Go to [Provisioning Profiles](https://developer.apple.com/account/resources/profiles/list)
2. Click **+** > **iOS App Development**
3. Select your App ID
4. Select your development certificate(s)
5. Select devices to include
6. Name the profile (e.g., "My App Development")
7. Download and double-click to install

#### Distribution Profile

1. Click **+** > **App Store Connect**
2. Select your App ID
3. Select your distribution certificate
4. Name the profile (e.g., "My App Distribution")
5. Download and double-click to install

### 3. Register Test Devices

For development testing on physical devices:

1. Connect your iPhone/iPad to your Mac
2. Open Xcode and go to **Window** > **Devices and Simulators**
3. Note the device **Identifier** (UDID)
4. Go to [Apple Developer Portal](https://developer.apple.com/account/resources/devices/list)
5. Click **Devices** > **+** (Add)
6. Enter a name and the device UDID
7. Regenerate your development provisioning profile to include the device

---

## APNs Configuration for Push Notifications

Push notifications require Apple Push Notification service (APNs) configuration with Firebase.

### 1. Generate APNs Key (Recommended)

APNs keys are preferred over certificates because they don't expire.

1. Go to [Apple Developer Portal](https://developer.apple.com/account/resources/authkeys/list)
2. Click **Keys** > **+** (Add)
3. Enter a key name (e.g., "Push Notifications Key")
4. Enable **Apple Push Notifications service (APNs)**
5. Click **Continue** > **Register**
6. **IMPORTANT**: Download the key file (`.p8`) - you can only download it once!
7. Note the **Key ID** (displayed on the page)

### 2. Configure Firebase

1. Go to [Firebase Console](https://console.firebase.google.com)
2. Select your project (or create one)
3. Go to **Project Settings** (gear icon)
4. Select **Cloud Messaging** tab
5. Under **Apple app configuration**, click **Upload** next to APNs Authentication Key
6. Upload your `.p8` key file
7. Enter the **Key ID** from step 6 above
8. Enter your **Team ID** (found in Apple Developer Portal > Membership)

### 3. Download Firebase Config

1. In Firebase Console, go to **Project Settings** > **General**
2. Under **Your apps**, select or add your iOS app
3. Enter Bundle ID: `com.yourcompany.nuxtapp`
4. Download `GoogleService-Info.plist`
5. **Replace** the placeholder file at `ios/App/App/GoogleService-Info.plist`

> **Security Warning**: Never commit real `GoogleService-Info.plist` with API keys to public repositories.

### 4. Verify Push Notification Setup

1. Build and run the app on a real device (simulators don't support push)
2. Grant notification permissions when prompted
3. Log in to the app to register the device token
4. Check backend that the device token was saved
5. Send a test notification from Firebase Console > Cloud Messaging

---

## Building the App

### Development Build

```bash
# From apps/frontend directory
npm run generate
npm run mobile:sync
npm run mobile:ios  # Opens Xcode
```

In Xcode:
1. Select your target device/simulator
2. Press **Cmd+R** or click **Run**

### Release Build (Archive)

1. Ensure web assets are up to date:
   ```bash
   npm run generate
   npm run mobile:sync
   ```

2. In Xcode:
   - Select **Any iOS Device (arm64)** as the destination
   - Go to **Product** > **Archive**
   - Wait for the build to complete

3. The Organizer window will open automatically with your archive

### Build Configuration Tips

| Setting | Development | Release |
|---------|-------------|---------|
| Scheme | Debug | Release |
| Optimization | None | Fastest, Smallest |
| Strip Debug Symbols | No | Yes |
| Enable Bitcode | Yes | Yes |

---

## TestFlight Beta Testing

TestFlight allows you to distribute beta builds to testers.

### 1. Create App in App Store Connect

1. Go to [App Store Connect](https://appstoreconnect.apple.com)
2. Click **Apps** > **+** (New App)
3. Configure:
   - **Platform**: iOS
   - **Name**: Your App Name
   - **Primary Language**: English (or your language)
   - **Bundle ID**: Select your registered App ID
   - **SKU**: Unique identifier (e.g., `com.yourcompany.nuxtapp`)
   - **User Access**: Full Access
4. Click **Create**

### 2. Upload Build to TestFlight

#### Option A: Xcode (Recommended)

1. After archiving, click **Distribute App** in Organizer
2. Select **App Store Connect** > **Upload**
3. Choose:
   - **Strip Swift symbols**: Yes
   - **Upload symbols**: Yes
   - **Manage version and build number**: Automatic
4. Click **Upload**

#### Option B: Command Line (Transporter)

1. Install Transporter from Mac App Store
2. Export archive as `.ipa`:
   - In Organizer, select archive
   - Click **Distribute App** > **App Store Connect** > **Export**
3. Open Transporter and upload the `.ipa`

### 3. Configure TestFlight

1. In App Store Connect, go to your app > **TestFlight**
2. Wait for build processing (5-30 minutes)
3. Click on the build once processing completes

#### Test Information (Required)

| Field | Description |
|-------|-------------|
| Beta App Description | What to test |
| Feedback Email | Where testers send feedback |
| Marketing URL | Optional |
| Privacy Policy URL | Required if app collects data |

#### Export Compliance

Answer questions about encryption:
- If using HTTPS only: Select "No" for export compliance
- If using custom encryption: Consult Apple's documentation

### 4. Add Testers

#### Internal Testing (up to 100 testers)

1. Go to **TestFlight** > **Internal Testing** > **App Store Connect Users**
2. Click **+** to add testers
3. Testers must be App Store Connect users with the Tester role

#### External Testing (up to 10,000 testers)

1. Go to **TestFlight** > **External Testing**
2. Click **+** to create a test group
3. Add testers by email or share a public link
4. Submit for **Beta App Review** (required for external testing)
5. Wait for approval (usually 24-48 hours)

### 5. Distribute to Testers

1. Select the build in TestFlight
2. Click **Add to Group** (internal) or submit for review (external)
3. Testers receive an email invitation to install via TestFlight app

---

## App Store Submission

### 1. Prepare App Store Listing

In App Store Connect, go to your app > **App Information**:

#### Required Information

| Field | Requirements |
|-------|--------------|
| **Name** | 30 characters max, unique on App Store |
| **Subtitle** | 30 characters max |
| **Category** | Primary and optional secondary |
| **Content Rating** | Complete questionnaire |
| **Privacy Policy URL** | Required for all apps |

#### Screenshots (Required)

| Device | Size | Quantity |
|--------|------|----------|
| iPhone 6.7" | 1290 x 2796 | 1-10 |
| iPhone 6.5" | 1284 x 2778 | 1-10 |
| iPhone 5.5" | 1242 x 2208 | 1-10 (optional) |
| iPad Pro 12.9" | 2048 x 2732 | 1-10 (if iPad supported) |

**Tips**:
- Capture screenshots on simulator or real device
- Use tools like [Fastlane Frameit](https://fastlane.tools/screenshorts) for device frames
- Localize screenshots for each language

#### App Preview Videos (Optional)

- 15-30 seconds
- Same resolutions as screenshots
- No prices or promotional content

#### Description

- Up to 4,000 characters
- First 1-3 sentences are most important (shown before "More")
- Include keywords naturally
- Highlight key features

#### Keywords

- 100 characters max, comma-separated
- Don't repeat words from app name
- Research competitor keywords

### 2. Prepare for Review

#### App Review Guidelines

Review [Apple's App Review Guidelines](https://developer.apple.com/app-store/review/guidelines/) for:
- Content restrictions
- Privacy requirements
- In-app purchase rules
- UI/UX standards

#### Common Review Requirements

| Requirement | Action |
|-------------|--------|
| Privacy Policy | Provide accessible URL |
| Login Credentials | Provide demo account if app requires login |
| Push Notification Justification | Explain why notifications are needed |
| Permissions | Justify each permission request in code |

#### App Review Notes

Provide information to help reviewers:
- Demo account credentials
- How to access all features
- Explanation of non-obvious functionality
- Test credit card info (if applicable)

### 3. Submit for Review

1. Ensure all required fields are complete:
   - App Information
   - Pricing and Availability
   - App Privacy
   - Age Rating
   - Version Information

2. Select your build under **Build**

3. Click **Add for Review**

4. Answer submission questions:
   - Content Rights
   - Advertising Identifier
   - Export Compliance

5. Click **Submit to App Review**

### 4. Review Process

| Stage | Timeline |
|-------|----------|
| **Waiting for Review** | 0-24 hours |
| **In Review** | 24-48 hours (average) |
| **Pending Developer Release** | After approval, if you chose manual release |
| **Ready for Distribution** | Live on App Store |

#### If Rejected

1. Read rejection reason carefully
2. Make necessary changes
3. Reply to review notes or resubmit
4. Consider using Resolution Center for appeals

---

## Common Issues & Troubleshooting

### Build Errors

#### "No signing certificate found"

```
Error: No signing certificate "iOS Development" found
```

**Solution**:
1. Go to Xcode > Settings > Accounts
2. Select your team
3. Click **Manage Certificates** > **+** > **Apple Development**

#### "Provisioning profile doesn't include device"

**Solution**:
1. Register device UDID in Apple Developer Portal
2. Regenerate provisioning profile
3. Download and install new profile
4. In Xcode: Product > Clean Build Folder
5. Rebuild

#### CocoaPods Issues

```bash
# Update CocoaPods
sudo gem install cocoapods

# Reinstall pods
cd ios/App
pod deintegrate
pod install
```

### Push Notification Issues

#### Notifications not received

1. Verify using real device (simulators don't support APNs)
2. Check device token is registered in backend
3. Verify APNs key is uploaded to Firebase
4. Check notification permissions are granted
5. Review Firebase Cloud Messaging logs

#### Device token not generated

1. Ensure Push Notification capability is enabled in Xcode
2. Check entitlements file includes `aps-environment`
3. Verify provisioning profile has Push Notifications enabled
4. Clean build and reinstall app

### App Store Connect Issues

#### Build not appearing in TestFlight

1. Wait 15-30 minutes for processing
2. Check Activity log in App Store Connect for errors
3. Verify bundle identifier matches App ID
4. Check for email from Apple about issues

#### "Invalid Binary" error

Common causes:
- Missing app icons
- Invalid Info.plist values
- Unsupported architecture
- Missing required device capabilities

### Performance Issues

#### App launch time slow

1. Optimize web assets (Nuxt generate with optimizations)
2. Use lazy loading for routes
3. Minimize JavaScript bundle size
4. Enable Capacitor server caching

#### WebView performance

1. Enable WKWebView hardware acceleration
2. Optimize images and assets
3. Use native UI for performance-critical elements
4. Profile with Instruments in Xcode

---

## Automation with Fastlane (Optional)

For frequent releases, consider automating with [Fastlane](https://fastlane.tools):

### Install Fastlane

```bash
# Using Homebrew
brew install fastlane

# Or using RubyGems
sudo gem install fastlane
```

### Initialize Fastlane

```bash
cd ios/App
fastlane init
```

### Example Fastfile

```ruby
default_platform(:ios)

platform :ios do
  desc "Build and upload to TestFlight"
  lane :beta do
    # Increment build number
    increment_build_number(xcodeproj: "App.xcodeproj")

    # Build
    build_app(
      workspace: "App.xcworkspace",
      scheme: "App",
      export_method: "app-store"
    )

    # Upload to TestFlight
    upload_to_testflight
  end

  desc "Submit to App Store"
  lane :release do
    # Build
    build_app(
      workspace: "App.xcworkspace",
      scheme: "App",
      export_method: "app-store"
    )

    # Upload and submit
    upload_to_app_store(
      skip_screenshots: true,
      skip_metadata: true
    )
  end
end
```

### Run Fastlane

```bash
# Deploy to TestFlight
fastlane beta

# Submit to App Store
fastlane release
```

---

## Quick Reference Checklist

### Before First TestFlight Release

- [ ] Apple Developer Program enrollment complete
- [ ] App ID created with Push Notifications enabled
- [ ] Development and Distribution certificates installed
- [ ] Provisioning profiles created and installed
- [ ] APNs key generated and uploaded to Firebase
- [ ] `GoogleService-Info.plist` added to project
- [ ] App created in App Store Connect
- [ ] App icons added to Xcode project
- [ ] Push notification capability added in Xcode

### Before App Store Submission

- [ ] TestFlight testing completed
- [ ] All screenshots uploaded (all required sizes)
- [ ] App description and keywords optimized
- [ ] Privacy policy URL provided
- [ ] Age rating questionnaire completed
- [ ] Pricing and availability configured
- [ ] Demo account credentials provided (if needed)
- [ ] Export compliance answered
- [ ] App Review Guidelines compliance verified

---

## Resources

- [Apple Developer Documentation](https://developer.apple.com/documentation/)
- [App Store Connect Help](https://help.apple.com/app-store-connect/)
- [Human Interface Guidelines](https://developer.apple.com/design/human-interface-guidelines/ios)
- [App Store Review Guidelines](https://developer.apple.com/app-store/review/guidelines/)
- [Capacitor iOS Documentation](https://capacitorjs.com/docs/ios)
- [Firebase iOS Setup](https://firebase.google.com/docs/cloud-messaging/ios/client)
- [Fastlane Documentation](https://docs.fastlane.tools/)
