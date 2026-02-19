# iOS Platform

This directory contains the iOS native project for the Capacitor mobile app.

## Verification

Run the verification script to check your iOS project setup:

```bash
# From apps/frontend directory
./ios/verify-setup.sh
```

## Initial Setup

To initialize the iOS platform, run these commands from the `apps/frontend` directory:

```bash
# 1. Install dependencies
npm install

# 2. Generate the static build (required before adding platforms)
npm run generate

# 3. Add iOS platform (creates Capacitor iOS structure)
npm run cap:add:ios

# 4. Install CocoaPods dependencies
cd ios/App && pod install && cd ../..

# 5. Sync web assets to iOS
npm run mobile:sync
```

## Opening in Xcode

After initialization, open the iOS project in Xcode:

```bash
npm run mobile:ios
```

Or manually open `ios/App/App.xcworkspace` in Xcode.

> **Note**: Always open the `.xcworkspace` file, not the `.xcodeproj` file, to ensure CocoaPods dependencies are included.

## Requirements

- macOS with Xcode 15+ installed
- CocoaPods (`sudo gem install cocoapods`)
- Apple Developer account for device testing and App Store deployment
- Node.js 18+ and npm

## Project Structure

```
ios/
├── App/
│   ├── App/                    # Main app source
│   │   ├── AppDelegate.swift   # App lifecycle & push notification handlers
│   │   ├── ViewController.swift
│   │   ├── Info.plist          # App configuration & permissions
│   │   ├── App.entitlements    # APNs capability
│   │   ├── GoogleService-Info.plist  # Firebase config (placeholder)
│   │   ├── Assets.xcassets/    # App icons & images
│   │   ├── Base.lproj/         # Storyboards
│   │   └── public/             # Web assets (synced from dist/)
│   ├── App.xcodeproj/          # Xcode project file
│   ├── App.xcworkspace/        # Xcode workspace (after pod install)
│   ├── Podfile                 # CocoaPods dependencies
│   └── Pods/                   # CocoaPods packages (after pod install)
├── README.md                   # This file
└── verify-setup.sh             # Verification script
```

## Push Notifications Setup

The project is pre-configured for push notifications. To complete the setup:

1. **Firebase Configuration**:
   - Create an iOS app in Firebase Console
   - Download `GoogleService-Info.plist`
   - Replace the placeholder file at `ios/App/App/GoogleService-Info.plist`

2. **APNs Configuration**:
   - In Apple Developer Portal, go to Certificates, Identifiers & Profiles
   - Create an APNs Key (Keys > + > Apple Push Notifications service)
   - Download the `.p8` key file
   - Upload the APNs key to Firebase Console (Project Settings > Cloud Messaging > APNs)

3. **Xcode Signing**:
   - Open `ios/App/App.xcworkspace` in Xcode
   - Select the App target > Signing & Capabilities
   - Enable "Automatically manage signing"
   - Select your development team

> **Note**: Push notifications require a real iOS device. They do not work in the iOS Simulator.

## Building and Running

### Development Build

```bash
# Build and sync web assets
npm run mobile:build

# Open in Xcode
npm run mobile:ios

# In Xcode: Select simulator/device and click Run (⌘R)
```

### Testing on Device

1. Connect your iOS device via USB
2. In Xcode, select your device from the device dropdown
3. Click Run (⌘R)
4. Trust the developer certificate on your device if prompted

## Building for Release

See `docs/MOBILE_DEPLOYMENT_IOS.md` for complete App Store submission instructions.

## Troubleshooting

### "No such module 'Capacitor'"
Run `cd ios/App && pod install` to install CocoaPods dependencies.

### Push notifications not working
- Ensure you're testing on a real device (not simulator)
- Verify `GoogleService-Info.plist` has real Firebase credentials
- Check that APNs key is uploaded to Firebase
- Ensure notification permissions are granted in device settings

### Build fails with signing errors
- Open Xcode and select your development team in Signing & Capabilities
- Ensure your Apple Developer account is added to Xcode preferences

### Web assets not updating
Run `npm run mobile:sync` to re-sync the web assets from `dist/` to the iOS project.
