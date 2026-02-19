# ProGuard/R8 Rules for Capacitor Mobile App
#
# These rules are applied during release builds to optimize and obfuscate code.
# Add custom rules here to preserve classes used by reflection, JNI, etc.
#
# For more details, see:
# http://developer.android.com/guide/developing/tools/proguard.html

# ==================== Capacitor ====================
# Keep Capacitor bridge classes
-keep class com.getcapacitor.** { *; }
-keepclassmembers class com.getcapacitor.** { *; }

# Keep plugin classes
-keep @com.getcapacitor.annotation.CapacitorPlugin class * { *; }

# ==================== Firebase ====================
# Keep Firebase classes
-keep class com.google.firebase.** { *; }
-keep class com.google.android.gms.** { *; }

# Firebase Messaging
-keepclassmembers class com.google.firebase.messaging.FirebaseMessagingService {
    public void onMessageReceived(com.google.firebase.messaging.RemoteMessage);
    public void onNewToken(java.lang.String);
}

# ==================== WebView / JavaScript Interface ====================
# Keep classes that are accessed from JavaScript
-keepclassmembers class * {
    @android.webkit.JavascriptInterface <methods>;
}

# ==================== Reflection ====================
# Keep Gson type tokens (if used)
-keep class com.google.gson.reflect.TypeToken { *; }
-keep class * extends com.google.gson.reflect.TypeToken { *; }

# ==================== Debugging ====================
# Uncomment to keep line numbers in stack traces
-keepattributes SourceFile,LineNumberTable

# Uncomment to hide original source file name
# -renamesourcefileattribute SourceFile

# ==================== Custom Rules ====================
# Add project-specific rules below this line
