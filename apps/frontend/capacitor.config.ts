import type { CapacitorConfig } from '@capacitor/cli'

const config: CapacitorConfig = {
  appId: 'com.yourcompany.nuxtapp',
  appName: 'Nuxt App',
  webDir: 'dist',
  server: {
    // Use this for development to connect to your local dev server
    // Comment out for production builds
    // url: 'http://localhost:3000',
    // cleartext: true,
  },
  plugins: {
    // Plugin configurations will be added here as needed
  },
}

export default config
