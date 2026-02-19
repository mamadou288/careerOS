import { defineConfig } from 'vitest/config'
import vue from '@vitejs/plugin-vue'
import { fileURLToPath } from 'node:url'

/**
 * Vitest Configuration for Nuxt/Vue Testing
 *
 * This configuration enables unit testing for Vue components and Pinia stores
 * with Nuxt-compatible settings including path aliases and jsdom environment.
 *
 * Resources:
 * - https://vitest.dev/config/
 * - https://vue-test-utils.vuejs.org/
 */
export default defineConfig({
  plugins: [vue()],
  test: {
    // Use jsdom for DOM testing (simulates browser environment)
    environment: 'jsdom',
    // Enable global test APIs (describe, it, expect) without imports
    globals: true,
    // Setup file for global mocks and test environment configuration
    setupFiles: ['./test/setup.ts'],
    // Include test files matching these patterns
    include: ['**/*.{test,spec}.{js,mjs,cjs,ts,mts,cts,jsx,tsx}'],
    // Exclude node_modules and build outputs
    exclude: ['node_modules', '.nuxt', 'dist'],
    // Coverage configuration for test quality metrics
    coverage: {
      // Use v8 provider for fast native coverage collection
      provider: 'v8',
      // Generate multiple report formats for CI and local development
      reporter: ['text', 'json', 'html'],
      // Exclude non-source files from coverage calculation
      exclude: [
        'node_modules/',
        'test/',
        '*.config.ts',
        '*.config.js',
        '.nuxt/',
        'dist/',
        '**/*.d.ts',
        '**/*.spec.ts',
        '**/*.test.ts',
      ],
      // Enforce minimum coverage thresholds (70% target)
      thresholds: {
        lines: 70,
        functions: 70,
        branches: 70,
        statements: 70,
      },
    },
  },
  resolve: {
    alias: {
      // Mirror Nuxt's path aliases for import resolution in tests
      '~': fileURLToPath(new URL('./', import.meta.url)),
      '@': fileURLToPath(new URL('./', import.meta.url)),
    },
  },
})
