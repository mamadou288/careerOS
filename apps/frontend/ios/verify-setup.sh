#!/bin/bash
# iOS Project Verification Script
# Run from apps/frontend directory: ./ios/verify-setup.sh

set -e

echo "=== iOS Project Verification ==="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
NC='\033[0m' # No Color

pass() {
    echo -e "${GREEN}✓${NC} $1"
}

fail() {
    echo -e "${RED}✗${NC} $1"
    exit 1
}

warn() {
    echo -e "${RED}!${NC} $1"
}

echo "1. Checking Capacitor Configuration..."
grep -q "webDir: 'dist'" capacitor.config.ts && pass "webDir: 'dist' configured" || fail "webDir not configured in capacitor.config.ts"
grep -q "ssr: false" nuxt.config.ts && pass "SSR disabled in nuxt.config.ts" || fail "SSR must be disabled for Capacitor"

echo ""
echo "2. Checking iOS Project Structure..."
test -d ios/App/App && pass "ios/App/App directory exists" || fail "ios/App/App directory missing"
test -f ios/App/App.xcodeproj/project.pbxproj && pass "Xcode project file exists" || fail "Xcode project file missing"
test -f ios/App/App/Info.plist && pass "Info.plist exists" || fail "Info.plist missing"
test -f ios/App/App/AppDelegate.swift && pass "AppDelegate.swift exists" || fail "AppDelegate.swift missing"
test -f ios/App/Podfile && pass "Podfile exists" || fail "Podfile missing"

echo ""
echo "3. Checking Push Notifications Configuration..."
test -f ios/App/App/App.entitlements && pass "App.entitlements exists" || fail "App.entitlements missing"
grep -q "aps-environment" ios/App/App/App.entitlements && pass "APNs entitlement configured" || fail "APNs entitlement missing"
grep -q "com.apple.Push" ios/App/App.xcodeproj/project.pbxproj && pass "Push capability in project.pbxproj" || fail "Push capability missing"
grep -q "NSUserNotificationsUsageDescription" ios/App/App/Info.plist && pass "Notification permission in Info.plist" || fail "Notification permission missing"
grep -q "didRegisterForRemoteNotifications" ios/App/App/AppDelegate.swift && pass "Push handlers in AppDelegate" || fail "Push handlers missing"

echo ""
echo "4. Checking Firebase Configuration..."
if test -f ios/App/App/GoogleService-Info.plist; then
    if grep -q "YOUR_API_KEY" ios/App/App/GoogleService-Info.plist 2>/dev/null; then
        warn "GoogleService-Info.plist is a placeholder - download from Firebase Console"
    else
        pass "GoogleService-Info.plist configured"
    fi
else
    fail "GoogleService-Info.plist missing"
fi

echo ""
echo "5. Checking Supporting Files..."
test -f ios/App/App/ViewController.swift && pass "ViewController.swift exists" || fail "ViewController.swift missing"
test -d ios/App/App/Base.lproj && pass "Base.lproj storyboards exist" || fail "Base.lproj storyboards missing"
test -d ios/App/App/Assets.xcassets && pass "Assets.xcassets exists" || fail "Assets.xcassets missing"
test -f ios/App/App/capacitor.config.json && pass "capacitor.config.json exists" || fail "capacitor.config.json missing"

echo ""
echo "6. Checking Package Dependencies..."
grep -q "@capacitor/ios" package.json && pass "@capacitor/ios in package.json" || fail "@capacitor/ios missing"
grep -q "@capacitor/push-notifications" package.json && pass "@capacitor/push-notifications in package.json" || fail "@capacitor/push-notifications missing"

echo ""
echo "7. Checking CocoaPods Setup..."
if test -d ios/App/App.xcworkspace; then
    pass "App.xcworkspace exists (pods installed)"
else
    warn "App.xcworkspace missing - run 'cd ios/App && pod install'"
fi

if test -d ios/App/Pods; then
    pass "Pods directory exists"
else
    warn "Pods directory missing - run 'cd ios/App && pod install'"
fi

echo ""
echo "=== Verification Complete ==="
echo ""
echo "To complete iOS setup:"
echo "  1. npm install                    # Install dependencies"
echo "  2. npm run generate               # Build static site"
echo "  3. npm run cap:add:ios            # Initialize Capacitor iOS (if not done)"
echo "  4. cd ios/App && pod install      # Install CocoaPods dependencies"
echo "  5. npm run mobile:ios             # Open Xcode"
echo ""
echo "For push notifications:"
echo "  - Download GoogleService-Info.plist from Firebase Console"
echo "  - Replace the placeholder file in ios/App/App/"
echo "  - Configure APNs key in Apple Developer Portal"
echo "  - Upload APNs key to Firebase Cloud Messaging settings"
