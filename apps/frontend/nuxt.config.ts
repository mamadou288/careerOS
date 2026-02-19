// https://nuxt.com/docs/api/configuration/nuxt-config

/**
 * Nuxt Configuration with Layers Architecture
 *
 * Layers allow organizing code by business domain rather than by file type.
 *
 * Resources:
 * - https://nuxt.com/docs/getting-started/layers
 * - https://davestewart.co.uk/blog/nuxt-layers/
 */

// Variable to enable/disable layers based on environment
// const isDev = process.env.NODE_ENV === 'development';

export default defineNuxtConfig({
  compatibilityDate: "2024-11-01",
  devtools: { enabled: true },

  // 📱 Static generation for Capacitor mobile app
  ssr: false,

  // 📱 Mobile viewport and meta configuration
  app: {
    head: {
      viewport: 'width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no, viewport-fit=cover',
      meta: [
        // Enable safe area support on iOS
        { name: 'apple-mobile-web-app-capable', content: 'yes' },
        { name: 'apple-mobile-web-app-status-bar-style', content: 'default' },
        // Prevent phone number detection on iOS
        { name: 'format-detection', content: 'telephone=no' },
        // Theme color for mobile browsers
        { name: 'theme-color', content: '#ffffff' },
      ],
    },
  },

  modules: [
    "@nuxt/ui",
    "@pinia/nuxt",
    "@pinia-plugin-persistedstate/nuxt",
  ],

  css: ["~/assets/css/main.css"],

  // 🎯 Layers configuration (order matters: base first)
  extends: [
    "./layers/base", // Base layer: CD components, composables, plugins, Pinia
    "./layers/site", // Site layer: layout, navbar, sidebar
    "./layers/auth", // Auth layer: authentication, stores, user types
    "./layers/demo", // Demo layer: examples (can be disabled: isDev && './layers/demo')
  ],
  // 🎨 Global styles

  // 🔧 Build configuration
  build: {
    transpile: [
      "@vuepic/vue-datepicker", // Required to avoid SSR hydration errors with VueDatePicker
    ],
  },

  runtimeConfig: {
    baseUrl: "",
    public: {
      baseUrl: process.env.BASE_URL,
    },
  },
});
