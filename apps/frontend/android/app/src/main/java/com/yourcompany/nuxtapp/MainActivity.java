package com.yourcompany.nuxtapp;

import android.os.Bundle;

import com.getcapacitor.BridgeActivity;

/**
 * MainActivity - Main entry point for the Capacitor Android app
 *
 * This activity extends BridgeActivity to integrate with Capacitor's
 * WebView bridge. The Capacitor bridge handles all communication between
 * the web app and native Android functionality.
 *
 * IMPORTANT: If you run 'npx cap add android', Capacitor may regenerate
 * this file. Merge any customizations carefully.
 *
 * For push notifications, no additional code is needed here as the
 * @capacitor/push-notifications plugin handles registration automatically.
 */
public class MainActivity extends BridgeActivity {

    @Override
    public void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        // Register any custom Capacitor plugins here if needed
        // Example:
        // registerPlugin(CustomPlugin.class);
    }

    // Override lifecycle methods if needed for custom behavior
    // Note: Most functionality is handled by Capacitor plugins automatically

    @Override
    public void onResume() {
        super.onResume();
        // Called when the activity becomes visible to the user
    }

    @Override
    public void onPause() {
        super.onPause();
        // Called when the activity is about to go into the background
    }
}
