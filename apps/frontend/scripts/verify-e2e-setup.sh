#!/bin/bash
# End-to-End Mobile User Flow Setup Verification Script
#
# This script verifies that all components required for E2E mobile testing are configured.
# Run from apps/frontend directory.
#
# Usage: ./scripts/verify-e2e-setup.sh [--ios] [--android] [--all]

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Counters
PASS_COUNT=0
FAIL_COUNT=0
WARN_COUNT=0

# Print functions
print_header() {
    echo ""
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${BLUE} $1${NC}"
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
}

print_pass() {
    echo -e "${GREEN}✓${NC} $1"
    ((PASS_COUNT++))
}

print_fail() {
    echo -e "${RED}✗${NC} $1"
    ((FAIL_COUNT++))
}

print_warn() {
    echo -e "${YELLOW}!${NC} $1"
    ((WARN_COUNT++))
}

print_info() {
    echo -e "${BLUE}ℹ${NC} $1"
}

# Parse arguments
CHECK_IOS=false
CHECK_ANDROID=false

if [ $# -eq 0 ] || [ "$1" == "--all" ]; then
    CHECK_IOS=true
    CHECK_ANDROID=true
elif [ "$1" == "--ios" ]; then
    CHECK_IOS=true
elif [ "$1" == "--android" ]; then
    CHECK_ANDROID=true
fi

# Ensure we're in the right directory
if [ ! -f "package.json" ]; then
    echo -e "${RED}Error: Must run from apps/frontend directory${NC}"
    exit 1
fi

echo ""
echo "=============================================================="
echo " E2E Mobile Setup Verification"
echo " Running from: $(pwd)"
echo "=============================================================="

# ===== FRONTEND CONFIGURATION =====
print_header "Frontend Configuration"

# Check Capacitor config
if [ -f "capacitor.config.ts" ]; then
    if grep -q "webDir.*dist" capacitor.config.ts; then
        print_pass "capacitor.config.ts: webDir points to 'dist'"
    else
        print_fail "capacitor.config.ts: webDir not configured correctly"
    fi
else
    print_fail "capacitor.config.ts not found"
fi

# Check Nuxt config for SSR disabled
if [ -f "nuxt.config.ts" ]; then
    if grep -q "ssr.*false" nuxt.config.ts; then
        print_pass "nuxt.config.ts: SSR disabled (ssr: false)"
    else
        print_fail "nuxt.config.ts: SSR not disabled"
    fi
else
    print_fail "nuxt.config.ts not found"
fi

# Check package.json for Capacitor dependencies
if grep -q "@capacitor/core" package.json; then
    print_pass "package.json: @capacitor/core present"
else
    print_fail "package.json: @capacitor/core missing"
fi

if grep -q "@capacitor/push-notifications" package.json; then
    print_pass "package.json: @capacitor/push-notifications present"
else
    print_fail "package.json: @capacitor/push-notifications missing"
fi

# Check usePlatform composable
if [ -f "layers/base/composables/usePlatform.ts" ]; then
    print_pass "usePlatform composable exists"
else
    print_fail "usePlatform composable missing"
fi

# Check usePushNotifications composable
if [ -f "layers/base/composables/usePushNotifications.ts" ]; then
    print_pass "usePushNotifications composable exists"
else
    print_fail "usePushNotifications composable missing"
fi

# Check MobileNav component
if [ -f "layers/site/components/Site/MobileNav.vue" ]; then
    print_pass "MobileNav component exists"
else
    print_fail "MobileNav component missing"
fi

# Check push notification plugin
if [ -f "layers/base/plugins/pushNotifications.ts" ]; then
    print_pass "Push notification plugin exists"
else
    print_fail "Push notification plugin missing"
fi

# Check auth store integration
if [ -f "layers/auth/stores/auth.ts" ]; then
    if grep -q "initializePushNotifications" layers/auth/stores/auth.ts; then
        print_pass "Auth store: Push notification integration present"
    else
        print_fail "Auth store: Push notification integration missing"
    fi
else
    print_fail "Auth store not found"
fi

# ===== IOS CONFIGURATION =====
if [ "$CHECK_IOS" = true ]; then
    print_header "iOS Configuration"

    # Check iOS project structure
    if [ -d "ios/App" ]; then
        print_pass "ios/App directory exists"
    else
        print_fail "ios/App directory missing - run 'npm run cap:add:ios'"
    fi

    # Check Info.plist
    if [ -f "ios/App/App/Info.plist" ]; then
        if grep -q "NSUserNotificationsUsageDescription" ios/App/App/Info.plist; then
            print_pass "Info.plist: Notification permission description present"
        else
            print_fail "Info.plist: Notification permission description missing"
        fi
    else
        print_warn "Info.plist not found - iOS project may need initialization"
    fi

    # Check App.entitlements
    if [ -f "ios/App/App/App.entitlements" ]; then
        if grep -q "aps-environment" ios/App/App/App.entitlements; then
            print_pass "App.entitlements: APNs entitlement configured"
        else
            print_fail "App.entitlements: APNs entitlement missing"
        fi
    else
        print_warn "App.entitlements not found"
    fi

    # Check AppDelegate.swift
    if [ -f "ios/App/App/AppDelegate.swift" ]; then
        if grep -q "didRegisterForRemoteNotificationsWithDeviceToken" ios/App/App/AppDelegate.swift; then
            print_pass "AppDelegate.swift: Push notification handlers present"
        else
            print_warn "AppDelegate.swift: Push notification handlers may be missing"
        fi
    else
        print_warn "AppDelegate.swift not found"
    fi

    # Check Xcode project
    if [ -f "ios/App/App.xcodeproj/project.pbxproj" ]; then
        if grep -q "com.apple.Push" ios/App/App.xcodeproj/project.pbxproj; then
            print_pass "Xcode project: Push Notifications capability enabled"
        else
            print_warn "Xcode project: Push Notifications capability may not be enabled"
        fi
    else
        print_warn "Xcode project file not found"
    fi

    # Check GoogleService-Info.plist
    if [ -f "ios/App/App/GoogleService-Info.plist" ]; then
        if grep -q "YOUR_" ios/App/App/GoogleService-Info.plist; then
            print_warn "GoogleService-Info.plist: Contains placeholder values - replace with real Firebase config"
        else
            print_pass "GoogleService-Info.plist: Firebase config present"
        fi
    else
        print_fail "GoogleService-Info.plist missing - download from Firebase Console"
    fi

    # Check Podfile
    if [ -f "ios/App/Podfile" ]; then
        print_pass "Podfile exists"
    else
        print_warn "Podfile missing - may need 'pod init' in ios/App"
    fi
fi

# ===== ANDROID CONFIGURATION =====
if [ "$CHECK_ANDROID" = true ]; then
    print_header "Android Configuration"

    # Check Android project structure
    if [ -d "android/app" ]; then
        print_pass "android/app directory exists"
    else
        print_fail "android/app directory missing - run 'npm run cap:add:android'"
    fi

    # Check AndroidManifest.xml
    if [ -f "android/app/src/main/AndroidManifest.xml" ]; then
        if grep -q "POST_NOTIFICATIONS" android/app/src/main/AndroidManifest.xml; then
            print_pass "AndroidManifest.xml: POST_NOTIFICATIONS permission present"
        else
            print_fail "AndroidManifest.xml: POST_NOTIFICATIONS permission missing"
        fi

        if grep -q "FirebaseMessagingService" android/app/src/main/AndroidManifest.xml; then
            print_pass "AndroidManifest.xml: Firebase Messaging service configured"
        else
            print_warn "AndroidManifest.xml: Firebase Messaging service may be missing"
        fi
    else
        print_warn "AndroidManifest.xml not found - Android project may need initialization"
    fi

    # Check build.gradle
    if [ -f "android/app/build.gradle" ]; then
        if grep -q "google-services" android/app/build.gradle; then
            print_pass "build.gradle: Google Services plugin applied"
        else
            print_fail "build.gradle: Google Services plugin missing"
        fi

        if grep -q "firebase-messaging" android/app/build.gradle; then
            print_pass "build.gradle: Firebase Messaging dependency present"
        else
            print_fail "build.gradle: Firebase Messaging dependency missing"
        fi
    else
        print_warn "android/app/build.gradle not found"
    fi

    # Check google-services.json
    if [ -f "android/app/google-services.json" ]; then
        if grep -q "YOUR_" android/app/google-services.json || grep -q "your-project" android/app/google-services.json; then
            print_warn "google-services.json: Contains placeholder values - replace with real Firebase config"
        else
            print_pass "google-services.json: Firebase config present"
        fi
    else
        print_fail "google-services.json missing - download from Firebase Console"
    fi

    # Check MainActivity
    if [ -f "android/app/src/main/java/com/yourcompany/nuxtapp/MainActivity.java" ]; then
        if grep -q "BridgeActivity" android/app/src/main/java/com/yourcompany/nuxtapp/MainActivity.java; then
            print_pass "MainActivity.java: Extends BridgeActivity"
        else
            print_warn "MainActivity.java: May not extend BridgeActivity"
        fi
    else
        print_warn "MainActivity.java not found at expected location"
    fi

    # Check gradle.properties
    if [ -f "android/gradle.properties" ]; then
        if grep -q "android.useAndroidX=true" android/gradle.properties; then
            print_pass "gradle.properties: AndroidX enabled"
        else
            print_warn "gradle.properties: AndroidX may not be enabled"
        fi
    else
        print_warn "gradle.properties not found"
    fi
fi

# ===== DOCUMENTATION =====
print_header "Documentation"

DOCS_DIR="docs"

if [ -f "$DOCS_DIR/E2E_MOBILE_USER_FLOW_TESTING.md" ]; then
    print_pass "E2E testing guide exists"
else
    print_fail "E2E testing guide missing"
fi

if [ -f "$DOCS_DIR/MOBILE_DEVELOPMENT.md" ]; then
    print_pass "Mobile development guide exists"
else
    print_warn "Mobile development guide missing"
fi

if [ -f "$DOCS_DIR/MOBILE_DEPLOYMENT_IOS.md" ]; then
    print_pass "iOS deployment guide exists"
else
    print_warn "iOS deployment guide missing"
fi

if [ -f "$DOCS_DIR/MOBILE_DEPLOYMENT_ANDROID.md" ]; then
    print_pass "Android deployment guide exists"
else
    print_warn "Android deployment guide missing"
fi

if [ -f "$DOCS_DIR/TESTING_IOS_PUSH_NOTIFICATIONS.md" ]; then
    print_pass "iOS push testing guide exists"
else
    print_warn "iOS push testing guide missing"
fi

if [ -f "$DOCS_DIR/TESTING_ANDROID_PUSH_NOTIFICATIONS.md" ]; then
    print_pass "Android push testing guide exists"
else
    print_warn "Android push testing guide missing"
fi

# ===== SUMMARY =====
print_header "Summary"

echo ""
echo -e "  ${GREEN}Passed:${NC}  $PASS_COUNT"
echo -e "  ${RED}Failed:${NC}  $FAIL_COUNT"
echo -e "  ${YELLOW}Warnings:${NC} $WARN_COUNT"
echo ""

if [ $FAIL_COUNT -eq 0 ]; then
    echo -e "${GREEN}All critical checks passed!${NC}"
    echo ""
    echo "Next steps for E2E testing:"
    echo "  1. Replace Firebase placeholder configs with real credentials"
    echo "  2. Run: npm install"
    echo "  3. Run: npm run generate"
    echo "  4. Run: npm run mobile:sync"
    echo "  5. For iOS: cd ios/App && pod install"
    echo "  6. Open in Xcode/Android Studio and build"
    echo ""
    exit 0
else
    echo -e "${RED}Some critical checks failed. Please fix before E2E testing.${NC}"
    echo ""
    exit 1
fi
