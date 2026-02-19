#!/bin/bash
#
# Android Setup Verification Script
#
# This script verifies that the Android project is correctly configured
# for Capacitor mobile development with push notifications.
#
# Usage: ./verify-setup.sh
#

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
FRONTEND_DIR="$(dirname "$SCRIPT_DIR")"

echo "=============================================="
echo "  Android Setup Verification"
echo "=============================================="
echo ""

PASSED=0
FAILED=0
WARNINGS=0

check_pass() {
    echo -e "${GREEN}[PASS]${NC} $1"
    ((PASSED++))
}

check_fail() {
    echo -e "${RED}[FAIL]${NC} $1"
    ((FAILED++))
}

check_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
    ((WARNINGS++))
}

# 1. Check Android directory exists
echo "Checking Android project structure..."
if [ -d "$SCRIPT_DIR/app" ]; then
    check_pass "Android app directory exists"
else
    check_fail "Android app directory not found"
fi

# 2. Check AndroidManifest.xml
if [ -f "$SCRIPT_DIR/app/src/main/AndroidManifest.xml" ]; then
    check_pass "AndroidManifest.xml exists"

    # Check for POST_NOTIFICATIONS permission
    if grep -q "POST_NOTIFICATIONS" "$SCRIPT_DIR/app/src/main/AndroidManifest.xml"; then
        check_pass "POST_NOTIFICATIONS permission configured"
    else
        check_fail "POST_NOTIFICATIONS permission missing"
    fi

    # Check for INTERNET permission
    if grep -q "android.permission.INTERNET" "$SCRIPT_DIR/app/src/main/AndroidManifest.xml"; then
        check_pass "INTERNET permission configured"
    else
        check_fail "INTERNET permission missing"
    fi
else
    check_fail "AndroidManifest.xml not found"
fi

# 3. Check build.gradle files
if [ -f "$SCRIPT_DIR/build.gradle" ]; then
    check_pass "Project build.gradle exists"

    if grep -q "google-services" "$SCRIPT_DIR/build.gradle"; then
        check_pass "Google Services plugin classpath configured"
    else
        check_fail "Google Services plugin classpath missing in project build.gradle"
    fi
else
    check_fail "Project build.gradle not found"
fi

if [ -f "$SCRIPT_DIR/app/build.gradle" ]; then
    check_pass "App build.gradle exists"

    if grep -q "com.google.gms.google-services" "$SCRIPT_DIR/app/build.gradle"; then
        check_pass "Google Services plugin applied"
    else
        check_fail "Google Services plugin not applied in app build.gradle"
    fi

    if grep -q "firebase-messaging" "$SCRIPT_DIR/app/build.gradle"; then
        check_pass "Firebase Messaging dependency configured"
    else
        check_fail "Firebase Messaging dependency missing"
    fi
else
    check_fail "App build.gradle not found"
fi

# 4. Check google-services.json
if [ -f "$SCRIPT_DIR/app/google-services.json" ]; then
    if grep -q "your-firebase-project-id" "$SCRIPT_DIR/app/google-services.json"; then
        check_warn "google-services.json is placeholder - replace with real Firebase config"
    else
        check_pass "google-services.json exists (verify it's your real config)"
    fi
else
    check_fail "google-services.json not found"
fi

# 5. Check settings.gradle
if [ -f "$SCRIPT_DIR/settings.gradle" ]; then
    check_pass "settings.gradle exists"

    if grep -q "capacitor-android" "$SCRIPT_DIR/settings.gradle"; then
        check_pass "Capacitor Android module configured"
    else
        check_fail "Capacitor Android module not configured in settings.gradle"
    fi
else
    check_fail "settings.gradle not found"
fi

# 6. Check gradle.properties
if [ -f "$SCRIPT_DIR/gradle.properties" ]; then
    check_pass "gradle.properties exists"

    if grep -q "android.useAndroidX=true" "$SCRIPT_DIR/gradle.properties"; then
        check_pass "AndroidX enabled"
    else
        check_fail "AndroidX not enabled in gradle.properties"
    fi
else
    check_fail "gradle.properties not found"
fi

# 7. Check gradle wrapper
if [ -f "$SCRIPT_DIR/gradle/wrapper/gradle-wrapper.properties" ]; then
    check_pass "Gradle wrapper configured"
else
    check_fail "Gradle wrapper not found"
fi

# 8. Check capacitor.config.ts in frontend
if [ -f "$FRONTEND_DIR/capacitor.config.ts" ]; then
    check_pass "Capacitor config exists"

    if grep -q "webDir.*dist" "$FRONTEND_DIR/capacitor.config.ts"; then
        check_pass "webDir configured to 'dist'"
    else
        check_fail "webDir not configured correctly in capacitor.config.ts"
    fi
else
    check_fail "capacitor.config.ts not found in frontend directory"
fi

# 9. Check nuxt.config.ts has SSR disabled
if [ -f "$FRONTEND_DIR/nuxt.config.ts" ]; then
    if grep -q "ssr.*false" "$FRONTEND_DIR/nuxt.config.ts"; then
        check_pass "SSR disabled in nuxt.config.ts"
    else
        check_fail "SSR not disabled in nuxt.config.ts (required for Capacitor)"
    fi
else
    check_fail "nuxt.config.ts not found"
fi

# 10. Check package.json has Capacitor dependencies
if [ -f "$FRONTEND_DIR/package.json" ]; then
    if grep -q "@capacitor/android" "$FRONTEND_DIR/package.json"; then
        check_pass "@capacitor/android dependency present"
    else
        check_fail "@capacitor/android dependency missing from package.json"
    fi

    if grep -q "@capacitor/push-notifications" "$FRONTEND_DIR/package.json"; then
        check_pass "@capacitor/push-notifications dependency present"
    else
        check_fail "@capacitor/push-notifications dependency missing from package.json"
    fi
else
    check_fail "package.json not found in frontend directory"
fi

# 11. Check MainActivity
if [ -f "$SCRIPT_DIR/app/src/main/java/com/yourcompany/nuxtapp/MainActivity.java" ]; then
    check_pass "MainActivity.java exists"
else
    check_warn "MainActivity.java not found - will be generated by 'npx cap add android'"
fi

# 12. Check resource files
if [ -f "$SCRIPT_DIR/app/src/main/res/values/strings.xml" ]; then
    check_pass "strings.xml exists"
else
    check_fail "strings.xml not found"
fi

if [ -f "$SCRIPT_DIR/app/src/main/res/values/colors.xml" ]; then
    check_pass "colors.xml exists"
else
    check_fail "colors.xml not found"
fi

if [ -f "$SCRIPT_DIR/app/src/main/res/values/styles.xml" ]; then
    check_pass "styles.xml exists"
else
    check_fail "styles.xml not found"
fi

# Summary
echo ""
echo "=============================================="
echo "  Verification Summary"
echo "=============================================="
echo -e "  ${GREEN}Passed:${NC}   $PASSED"
echo -e "  ${RED}Failed:${NC}   $FAILED"
echo -e "  ${YELLOW}Warnings:${NC} $WARNINGS"
echo "=============================================="
echo ""

if [ $FAILED -gt 0 ]; then
    echo -e "${RED}Some checks failed. Please fix the issues above.${NC}"
    echo ""
    echo "Common fixes:"
    echo "  1. Run 'npm install' in apps/frontend"
    echo "  2. Run 'npm run generate' to build static site"
    echo "  3. Run 'npm run cap:add:android' to initialize Android platform"
    echo "  4. Run 'npm run mobile:sync' to sync web assets"
    echo "  5. Replace google-services.json with your Firebase config"
    echo ""
    exit 1
elif [ $WARNINGS -gt 0 ]; then
    echo -e "${YELLOW}Setup looks good but has warnings. Review the warnings above.${NC}"
    exit 0
else
    echo -e "${GREEN}All checks passed! Android project is ready.${NC}"
    echo ""
    echo "Next steps:"
    echo "  1. Replace google-services.json with your Firebase config"
    echo "  2. Run 'npm run mobile:android' to open Android Studio"
    echo "  3. Build and run on emulator or device"
    echo ""
    exit 0
fi
