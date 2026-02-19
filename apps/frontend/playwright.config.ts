import { defineConfig, devices } from '@playwright/test'

/**
 * Playwright Configuration for Nuxt E2E Testing
 *
 * This configuration enables end-to-end testing for the Nuxt application,
 * validating critical user workflows including authentication, profile
 * management, and navigation flows.
 *
 * Resources:
 * - https://playwright.dev/docs/test-configuration
 * - https://playwright.dev/docs/api/class-testconfig
 */

export default defineConfig({
  // Directory containing E2E test files
  testDir: './e2e',

  // Match test files with .spec.ts suffix
  testMatch: '**/*.spec.ts',

  // Run tests in parallel for faster execution
  fullyParallel: true,

  // Fail the build on CI if test.only is accidentally left in source code
  forbidOnly: !!process.env.CI,

  // Retry failed tests on CI to handle flaky network conditions
  retries: process.env.CI ? 2 : 0,

  // Limit parallel workers on CI for stability
  workers: process.env.CI ? 1 : undefined,

  // Reporter configuration: HTML for local debugging, list for CI
  reporter: process.env.CI ? 'list' : 'html',

  // Shared settings for all projects below
  use: {
    // Base URL for test navigation (Nuxt dev server)
    baseURL: 'http://localhost:3000',

    // Collect trace on first retry for debugging failed tests
    trace: 'on-first-retry',

    // Capture screenshot on test failure for debugging
    screenshot: 'only-on-failure',

    // Record video on first retry to diagnose flaky tests
    video: 'on-first-retry',

    // Run in headless mode on CI, headed locally for debugging
    headless: !!process.env.CI,

    // Default timeout for actions (click, fill, etc.)
    actionTimeout: 10000,

    // Default timeout for navigation
    navigationTimeout: 30000,
  },

  // Global test timeout: 30 seconds as per spec recommendations
  timeout: 30000,

  // Expect timeout for assertions
  expect: {
    timeout: 5000,
  },

  // Configure browser projects
  projects: [
    {
      name: 'chromium',
      use: { ...devices['Desktop Chrome'] },
    },
    // Uncomment to enable cross-browser testing
    // {
    //   name: 'firefox',
    //   use: { ...devices['Desktop Firefox'] },
    // },
    // {
    //   name: 'webkit',
    //   use: { ...devices['Desktop Safari'] },
    // },
  ],

  // Configure local dev server for tests
  webServer: {
    // Use start-server-and-test pattern: start Nuxt dev server
    command: 'npm run dev',
    url: 'http://localhost:3000',
    // Reuse existing server if already running (faster iteration)
    reuseExistingServer: !process.env.CI,
    // Increase timeout for Nuxt cold start
    timeout: 120000,
  },

  // Output directory for test artifacts (screenshots, videos, traces)
  outputDir: 'test-results',
})
