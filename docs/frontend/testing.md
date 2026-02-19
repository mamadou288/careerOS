# Frontend Testing Guide

This document provides comprehensive documentation for the Vitest testing setup, patterns, and best practices used in the frontend application.

## Table of Contents

- [Overview](#overview)
- [Test Stack](#test-stack)
- [Project Setup](#project-setup)
- [Running Tests](#running-tests)
- [Test File Organization](#test-file-organization)
- [Configuration](#configuration)
- [Global Test Setup](#global-test-setup)
- [Writing Component Tests](#writing-component-tests)
- [Writing Store Tests](#writing-store-tests)
- [Writing Composable Tests](#writing-composable-tests)
- [Mocking Patterns](#mocking-patterns)
- [Test Utilities](#test-utilities)
- [Testing Layers](#testing-layers)
- [Best Practices](#best-practices)
- [Troubleshooting](#troubleshooting)
- [CI/CD Integration](#cicd-integration)
- [Related Documentation](#related-documentation)

---

## Overview

The frontend uses **Vitest** as the primary testing framework, combined with **Vue Test Utils** for Vue component testing. The testing setup is designed to work seamlessly with the Nuxt layers architecture and provides comprehensive mocking for Nuxt-specific features.

### Key Features

- **Fast Execution** - Vitest's native ESM support and parallel execution
- **Vue Integration** - First-class Vue component testing support
- **Nuxt Compatibility** - Pre-configured mocks for Nuxt composables and utilities
- **TypeScript Support** - Full type checking in tests
- **Coverage Reports** - Built-in code coverage generation
- **Interactive UI** - Visual test runner for debugging

---

## Test Stack

| Tool | Purpose | Version |
|------|---------|---------|
| **Vitest** | Test framework with native Vue support | Latest |
| **Vue Test Utils** | Official Vue component testing utilities | v2.x |
| **jsdom** | Simulated DOM environment for tests | Latest |
| **@vitest/ui** | Interactive UI for visualizing tests | Latest |
| **@vitest/coverage-v8** | Code coverage report generation | Latest |

### Why Vitest?

- **Native ESM** - No transpilation needed for modern JavaScript
- **Vite-Powered** - Uses Vite's transformation pipeline
- **Jest Compatible** - Familiar API for Jest users
- **Watch Mode** - Intelligent re-running of affected tests
- **Vue Plugin** - Built-in support for Vue single-file components

---

## Project Setup

The testing setup is already configured in the frontend application. If you need to set it up from scratch:

### Install Dependencies

```bash
cd apps/frontend
npm install -D vitest @vitejs/plugin-vue @vue/test-utils jsdom @vitest/ui @vitest/coverage-v8
```

### Configuration Files

The testing configuration consists of two files:

```
apps/frontend/
├── vitest.config.ts    # Main Vitest configuration
└── test/
    └── setup.ts        # Global test setup with mocks
```

---

## Running Tests

### Basic Commands

```bash
# Run all tests once
npm test

# Run tests in watch mode (auto-rerun on changes)
npm run test -- --watch

# Open interactive Vitest UI
npm run test:ui

# Generate coverage report
npm run test:coverage

# Run specific test file
npm run test -- login.spec.ts

# Run tests matching pattern
npm run test -- --filter "Auth"
```

### Watch Mode

Watch mode is recommended during development:

```bash
npm run test -- --watch
```

Features:
- Automatically re-runs affected tests when files change
- Press `f` to filter by failed tests
- Press `p` to filter by filename pattern
- Press `a` to run all tests

### Coverage Reports

Generate coverage reports to identify untested code:

```bash
npm run test:coverage
```

Coverage reports are generated in the `coverage/` directory with:
- HTML report for browser viewing
- LCOV format for CI tools
- Summary in terminal output

---

## Test File Organization

### Co-Location Pattern

Test files are **co-located** with the source code they test, using the `.spec.ts` suffix:

```
layers/
├── auth/
│   ├── pages/
│   │   ├── login.vue
│   │   └── login.spec.ts        # Tests for login page
│   ├── stores/
│   │   ├── auth.ts
│   │   └── auth.spec.ts         # Tests for auth store
│   └── composables/
│       ├── useAuth.ts
│       └── useAuth.spec.ts      # Tests for useAuth composable
├── base/
│   ├── components/
│   │   └── CD/
│   │       ├── Button.vue
│   │       └── Button.spec.ts   # Tests for CDButton
│   └── composables/
│       ├── useCustomToast.ts
│       └── useCustomToast.spec.ts
└── site/
    └── components/
        └── Site/
            ├── Navbar.vue
            └── Navbar.spec.ts
```

### Naming Conventions

| Type | File Pattern | Example |
|------|--------------|---------|
| Component test | `ComponentName.spec.ts` | `Button.spec.ts` |
| Store test | `storeName.spec.ts` | `auth.spec.ts` |
| Composable test | `useComposable.spec.ts` | `useAuth.spec.ts` |
| Page test | `pageName.spec.ts` | `login.spec.ts` |
| Utility test | `utilityName.spec.ts` | `formatDate.spec.ts` |

---

## Configuration

### Vitest Configuration

The main configuration in `vitest.config.ts`:

```typescript
import { defineConfig } from 'vitest/config'
import vue from '@vitejs/plugin-vue'
import { fileURLToPath } from 'node:url'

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
  },
  resolve: {
    alias: {
      // Mirror Nuxt's path aliases for import resolution in tests
      '~': fileURLToPath(new URL('./', import.meta.url)),
      '@': fileURLToPath(new URL('./', import.meta.url)),
    },
  },
})
```

### Key Configuration Options

| Option | Description |
|--------|-------------|
| `environment: 'jsdom'` | Simulates browser DOM in Node.js |
| `globals: true` | Makes `describe`, `it`, `expect` available globally |
| `setupFiles` | Runs before each test file for global setup |
| `include` | Glob patterns for test file discovery |
| `exclude` | Patterns to skip during test discovery |

---

## Global Test Setup

The `test/setup.ts` file provides comprehensive mocking for Nuxt features.

### Auto-Mocked Composables

These Nuxt composables are automatically mocked:

| Composable | Mock Behavior |
|------------|---------------|
| `useRouter()` | Returns mock router with navigation methods |
| `useRoute()` | Returns mock route object |
| `useNuxtApp()` | Returns mock Nuxt app context |
| `useRuntimeConfig()` | Returns mock runtime configuration |
| `useFetch()` | Returns mock fetch result |
| `$fetch` | Mock fetch wrapper |
| `navigateTo()` | Mock navigation function |
| `definePageMeta()` | Mock page metadata function |
| `useCustomToast()` | Returns mock toast methods |
| `useToast()` | Returns mock Nuxt UI toast |

### Browser API Mocks

| API | Mock Purpose |
|-----|--------------|
| `localStorage` | In-memory storage for Pinia persistence |
| `sessionStorage` | In-memory storage for session data |
| `fetch` | Default successful response |
| `ResizeObserver` | For UI components observing size |
| `IntersectionObserver` | For lazy loading components |
| `matchMedia` | For responsive design queries |
| `scrollTo` | For scroll operations |

---

## Writing Component Tests

### Basic Component Test

```typescript
import { mount } from '@vue/test-utils'
import { describe, it, expect, beforeEach, vi } from 'vitest'
import MyComponent from '~/layers/feature/components/MyComponent.vue'

describe('MyComponent', () => {
  let wrapper

  beforeEach(() => {
    wrapper = mount(MyComponent, {
      global: {
        stubs: {
          // Stub Nuxt and CD components
          NuxtLink: true,
          CDButton: true,
          CDInput: true,
        },
      },
      props: {
        title: 'Test Title',
      },
    })
  })

  it('displays the title', () => {
    expect(wrapper.text()).toContain('Test Title')
  })

  it('emits an event on click', async () => {
    await wrapper.find('button').trigger('click')
    expect(wrapper.emitted('save')).toBeTruthy()
  })
})
```

### Testing with Slots

```typescript
import { mount } from '@vue/test-utils'
import { describe, it, expect } from 'vitest'
import Card from '~/layers/base/components/CD/Card.vue'

describe('Card', () => {
  it('renders slot content', () => {
    const wrapper = mount(Card, {
      slots: {
        default: '<p>Card content</p>',
        header: '<h2>Card Header</h2>',
        footer: '<button>Action</button>',
      },
    })

    expect(wrapper.html()).toContain('Card content')
    expect(wrapper.html()).toContain('Card Header')
    expect(wrapper.html()).toContain('Action')
  })
})
```

### Testing with Props and Events

```typescript
import { mount } from '@vue/test-utils'
import { describe, it, expect, vi } from 'vitest'
import Button from '~/layers/base/components/CD/Button.vue'

describe('CDButton', () => {
  it('renders label prop', () => {
    const wrapper = mount(Button, {
      props: { label: 'Click Me' },
    })
    expect(wrapper.text()).toContain('Click Me')
  })

  it('applies disabled state', () => {
    const wrapper = mount(Button, {
      props: { label: 'Save', disabled: true },
    })
    expect(wrapper.find('button').attributes('disabled')).toBeDefined()
  })

  it('emits click event', async () => {
    const wrapper = mount(Button, {
      props: { label: 'Save' },
    })

    await wrapper.find('button').trigger('click')

    expect(wrapper.emitted()).toHaveProperty('click')
    expect(wrapper.emitted('click')).toHaveLength(1)
  })

  it('does not emit when disabled', async () => {
    const wrapper = mount(Button, {
      props: { label: 'Save', disabled: true },
    })

    await wrapper.find('button').trigger('click')

    expect(wrapper.emitted('click')).toBeFalsy()
  })
})
```

### Testing v-model

```typescript
import { mount } from '@vue/test-utils'
import { describe, it, expect } from 'vitest'
import Input from '~/layers/base/components/CD/Input.vue'

describe('CDInput', () => {
  it('supports v-model', async () => {
    const wrapper = mount(Input, {
      props: {
        modelValue: 'initial',
        'onUpdate:modelValue': (e) => wrapper.setProps({ modelValue: e }),
      },
    })

    // Check initial value
    const input = wrapper.find('input')
    expect(input.element.value).toBe('initial')

    // Update value
    await input.setValue('updated')
    expect(wrapper.emitted('update:modelValue')?.[0]).toEqual(['updated'])
  })
})
```

---

## Writing Store Tests

### Basic Pinia Store Test

```typescript
import { setActivePinia, createPinia } from 'pinia'
import { describe, it, expect, beforeEach, vi } from 'vitest'
import { useMyStore } from '~/layers/feature/stores/myStore'

describe('MyStore', () => {
  beforeEach(() => {
    // Create a fresh Pinia instance for each test
    setActivePinia(createPinia())
  })

  it('initializes with default state', () => {
    const store = useMyStore()
    expect(store.data).toBeNull()
    expect(store.isLoading).toBe(false)
  })

  it('updates state after an action', async () => {
    const store = useMyStore()

    // Mock fetch for API calls
    vi.stubGlobal('fetch', vi.fn(() =>
      Promise.resolve({
        ok: true,
        json: () => Promise.resolve({ result: 'success' }),
      } as Response)
    ))

    await store.fetchData()

    expect(store.data).toEqual({ result: 'success' })
  })
})
```

### Testing Store with Mocked API

```typescript
import { setActivePinia, createPinia } from 'pinia'
import { describe, it, expect, beforeEach, vi, afterEach } from 'vitest'
import { useAuthStore } from '~/layers/auth/stores/auth'
import { createMockResponse, createMockErrorResponse } from '~/test/setup'

describe('AuthStore', () => {
  let store: ReturnType<typeof useAuthStore>
  let fetchMock: ReturnType<typeof vi.fn>

  beforeEach(() => {
    setActivePinia(createPinia())
    store = useAuthStore()
    fetchMock = vi.fn()
    vi.stubGlobal('fetch', fetchMock)
  })

  afterEach(() => {
    vi.restoreAllMocks()
  })

  describe('login', () => {
    it('sets user on successful login', async () => {
      const mockUser = { id: '1', email: 'test@example.com' }
      fetchMock.mockResolvedValueOnce(
        createMockResponse({ user: mockUser, token: 'abc123' })
      )

      await store.login('test@example.com', 'password')

      expect(store.user).toEqual(mockUser)
      expect(store.isAuthenticated).toBe(true)
    })

    it('handles login error', async () => {
      fetchMock.mockResolvedValueOnce(
        createMockErrorResponse(401, 'Invalid credentials')
      )

      await expect(store.login('test@example.com', 'wrong'))
        .rejects.toThrow('Invalid credentials')

      expect(store.user).toBeNull()
      expect(store.isAuthenticated).toBe(false)
    })
  })

  describe('logout', () => {
    it('clears user state', () => {
      // Set up authenticated state
      store.$patch({
        user: { id: '1', email: 'test@example.com' },
        token: 'abc123',
      })

      store.logout()

      expect(store.user).toBeNull()
      expect(store.token).toBeNull()
      expect(store.isAuthenticated).toBe(false)
    })
  })
})
```

### Testing Store Getters

```typescript
import { setActivePinia, createPinia } from 'pinia'
import { describe, it, expect, beforeEach } from 'vitest'
import { useCartStore } from '~/layers/shop/stores/cart'

describe('CartStore Getters', () => {
  let store: ReturnType<typeof useCartStore>

  beforeEach(() => {
    setActivePinia(createPinia())
    store = useCartStore()
  })

  it('calculates total price', () => {
    store.$patch({
      items: [
        { id: '1', name: 'Item 1', price: 10, quantity: 2 },
        { id: '2', name: 'Item 2', price: 15, quantity: 1 },
      ],
    })

    expect(store.totalPrice).toBe(35) // (10 * 2) + (15 * 1)
  })

  it('counts total items', () => {
    store.$patch({
      items: [
        { id: '1', name: 'Item 1', price: 10, quantity: 2 },
        { id: '2', name: 'Item 2', price: 15, quantity: 3 },
      ],
    })

    expect(store.totalItems).toBe(5)
  })

  it('returns empty cart state', () => {
    expect(store.isEmpty).toBe(true)

    store.addItem({ id: '1', name: 'Item', price: 10 })

    expect(store.isEmpty).toBe(false)
  })
})
```

---

## Writing Composable Tests

### Basic Composable Test

```typescript
import { describe, it, expect, beforeEach, vi, afterEach } from 'vitest'
import { useMyComposable } from '~/layers/feature/composables/useMyComposable'
import { mockToast, createMockResponse } from '~/test/setup'

describe('useMyComposable', () => {
  let fetchMock: ReturnType<typeof vi.fn>

  beforeEach(() => {
    fetchMock = vi.fn()
    vi.stubGlobal('fetch', fetchMock)
    vi.clearAllMocks()
  })

  afterEach(() => {
    vi.restoreAllMocks()
  })

  it('returns expected functions', () => {
    const composable = useMyComposable()
    expect(composable.doSomething).toBeDefined()
    expect(typeof composable.doSomething).toBe('function')
  })

  it('handles API success', async () => {
    fetchMock.mockResolvedValueOnce(
      createMockResponse({ data: 'test' })
    )

    const { doSomething } = useMyComposable()
    const result = await doSomething()

    expect(result).toEqual({ data: 'test' })
    expect(mockToast.add).toHaveBeenCalledWith(
      expect.objectContaining({ color: 'success' })
    )
  })

  it('handles API error', async () => {
    fetchMock.mockRejectedValueOnce(new Error('Network error'))

    const { doSomething } = useMyComposable()

    await expect(doSomething()).rejects.toThrow('Network error')
    expect(mockToast.add).toHaveBeenCalledWith(
      expect.objectContaining({ color: 'red' })
    )
  })
})
```

### Testing Composable with Reactive State

```typescript
import { describe, it, expect, beforeEach } from 'vitest'
import { useCounter } from '~/composables/useCounter'

describe('useCounter', () => {
  it('initializes with default value', () => {
    const { count } = useCounter()
    expect(count.value).toBe(0)
  })

  it('initializes with custom value', () => {
    const { count } = useCounter(10)
    expect(count.value).toBe(10)
  })

  it('increments count', () => {
    const { count, increment } = useCounter()

    increment()
    expect(count.value).toBe(1)

    increment()
    expect(count.value).toBe(2)
  })

  it('decrements count', () => {
    const { count, decrement } = useCounter(5)

    decrement()
    expect(count.value).toBe(4)
  })

  it('resets count', () => {
    const { count, increment, reset } = useCounter()

    increment()
    increment()
    expect(count.value).toBe(2)

    reset()
    expect(count.value).toBe(0)
  })
})
```

---

## Mocking Patterns

### Mocking Fetch Requests

```typescript
import { vi } from 'vitest'
import { createMockResponse, createMockErrorResponse } from '~/test/setup'

// Mock successful response
vi.stubGlobal('fetch', vi.fn(() =>
  Promise.resolve(createMockResponse({ data: 'test' }))
))

// Mock error response
vi.stubGlobal('fetch', vi.fn(() =>
  Promise.resolve(createMockErrorResponse(404, 'Not found'))
))

// Mock network failure
vi.stubGlobal('fetch', vi.fn(() =>
  Promise.reject(new Error('Network error'))
))

// Mock multiple sequential responses
const fetchMock = vi.fn()
  .mockResolvedValueOnce(createMockResponse({ step: 1 }))
  .mockResolvedValueOnce(createMockResponse({ step: 2 }))
  .mockRejectedValueOnce(new Error('Failed'))

vi.stubGlobal('fetch', fetchMock)
```

### Mocking Router Navigation

```typescript
import { mockRouter } from '~/test/setup'

describe('Navigation', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('navigates to dashboard after login', async () => {
    // ... perform login action

    expect(mockRouter.push).toHaveBeenCalledWith('/dashboard')
  })

  it('navigates with params', async () => {
    // ... perform action

    expect(mockRouter.push).toHaveBeenCalledWith({
      name: 'user-profile',
      params: { id: '123' },
    })
  })
})
```

### Mocking Toast Notifications

```typescript
import { mockToast } from '~/test/setup'

describe('Notifications', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('shows success toast', async () => {
    // ... perform successful action

    expect(mockToast.add).toHaveBeenCalledWith(
      expect.objectContaining({
        title: 'Success',
        color: 'green',
      })
    )
  })

  it('shows error toast', async () => {
    // ... perform failing action

    expect(mockToast.add).toHaveBeenCalledWith(
      expect.objectContaining({
        title: expect.stringContaining('Error'),
        color: 'red',
      })
    )
  })
})
```

### Mocking External Dependencies

```typescript
import { vi } from 'vitest'

// Mock an entire module
vi.mock('~/utils/analytics', () => ({
  trackEvent: vi.fn(),
  trackPageView: vi.fn(),
}))

// Mock specific exports
vi.mock('~/utils/date', async (importOriginal) => {
  const actual = await importOriginal()
  return {
    ...actual,
    formatDate: vi.fn(() => '2024-01-01'),
  }
})
```

---

## Test Utilities

### Available Mock Objects

The test setup exports these utilities:

```typescript
import {
  mockRouter,           // Mock Vue Router instance
  mockRoute,            // Mock current route object
  mockToast,            // Mock toast notification methods
  resetAllMocks,        // Reset all mocks to initial state
  createMockResponse,   // Create successful fetch response
  createMockErrorResponse, // Create error fetch response
} from '~/test/setup'
```

### Mock Router

```typescript
export const mockRouter = {
  push: vi.fn(),
  replace: vi.fn(),
  go: vi.fn(),
  back: vi.fn(),
  forward: vi.fn(),
  currentRoute: { value: { path: '/', ... } },
  resolve: vi.fn(() => ({ href: '/' })),
  beforeEach: vi.fn(),
  afterEach: vi.fn(),
}
```

### Mock Route

```typescript
export const mockRoute = {
  path: '/',
  name: 'index',
  params: {},
  query: {},
  hash: '',
  fullPath: '/',
  matched: [],
  meta: {},
}
```

### Mock Toast

```typescript
export const mockToast = {
  add: vi.fn(),
  remove: vi.fn(),
  clear: vi.fn(),
}
```

### Response Creators

```typescript
// Create successful response
createMockResponse({ user: { id: '1' } })
// Returns: Response with ok: true, status: 200

// Create error response
createMockErrorResponse(404, 'Not found')
// Returns: Response with ok: false, status: 404
```

### Reset Function

```typescript
// Reset all mocks between tests
beforeEach(() => {
  resetAllMocks()
})
```

---

## Testing Layers

### Layer-Specific Test Patterns

Each layer should have tests co-located with its source code:

```
layers/auth/
├── composables/
│   ├── useAuth.ts
│   └── useAuth.spec.ts
├── pages/
│   ├── login.vue
│   └── login.spec.ts
└── stores/
    ├── auth.ts
    └── auth.spec.ts
```

### Running Layer-Specific Tests

```bash
# Run tests for auth layer
npm run test -- --filter layers/auth

# Run tests for base layer components
npm run test -- --filter layers/base/components

# Run specific store tests
npm run test -- auth.spec.ts
```

### Testing Cross-Layer Dependencies

```typescript
import { mount } from '@vue/test-utils'
import { setActivePinia, createPinia } from 'pinia'
import LoginPage from '~/layers/auth/pages/login.vue'
import { useAuthStore } from '~/layers/auth/stores/auth'

describe('Login Page with Auth Store', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
  })

  it('redirects on successful login', async () => {
    const wrapper = mount(LoginPage, {
      global: {
        stubs: { CDInput: true, CDButton: true },
      },
    })

    // Fill form and submit
    // ... test implementation

    // Verify store was updated
    const authStore = useAuthStore()
    expect(authStore.isAuthenticated).toBe(true)
  })
})
```

---

## Best Practices

### DO

| Practice | Description |
|----------|-------------|
| **Test user behavior** | Focus on what users see and do, not implementation |
| **Use beforeEach** | Isolate tests with fresh setup |
| **Mock API calls** | Use `vi.fn()` and `vi.stubGlobal()` |
| **Co-locate tests** | Keep `.spec.ts` files next to source |
| **Verify emissions** | Check event emissions and state changes |
| **Use descriptive names** | Test names should explain the scenario |
| **Reset mocks** | Clear mocks between tests with `vi.clearAllMocks()` |

### DON'T

| Anti-Pattern | Why It's Problematic |
|--------------|---------------------|
| **Real API calls** | Makes tests slow, flaky, and environment-dependent |
| **Test CSS classes** | Implementation detail that can change |
| **Share state** | Tests should be independent |
| **Use `any` type** | Loses type safety benefits |
| **Ignore async** | Always await async operations |
| **Test frameworks** | Don't test Vue/Nuxt internals |

### Test Structure Template

```typescript
import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest'

describe('ComponentName', () => {
  // Setup shared between tests
  let wrapper

  beforeEach(() => {
    // Fresh setup for each test
    vi.clearAllMocks()
  })

  afterEach(() => {
    // Cleanup if needed
    wrapper?.unmount()
  })

  describe('initialization', () => {
    it('renders with default props', () => {
      // Test default state
    })

    it('renders with custom props', () => {
      // Test prop variations
    })
  })

  describe('user interactions', () => {
    it('handles click events', async () => {
      // Test interactions
    })

    it('handles form submission', async () => {
      // Test form behavior
    })
  })

  describe('edge cases', () => {
    it('handles empty state', () => {
      // Test edge cases
    })

    it('handles error state', () => {
      // Test error handling
    })
  })
})
```

---

## Troubleshooting

### Common Issues

**Test file not found:**

```
Error: No test files found
```

**Solution:** Check the file naming pattern (`.spec.ts` or `.test.ts`) and ensure it's not in an excluded directory.

**Import not found:**

```
Error: Cannot find module '~/layers/...'
```

**Solution:** Verify path aliases in `vitest.config.ts` match Nuxt's aliases:

```typescript
resolve: {
  alias: {
    '~': fileURLToPath(new URL('./', import.meta.url)),
    '@': fileURLToPath(new URL('./', import.meta.url)),
  },
},
```

**Component not mounting:**

```
[Vue warn]: Failed to resolve component
```

**Solution:** Stub child components that aren't under test:

```typescript
mount(Component, {
  global: {
    stubs: {
      CDButton: true,
      NuxtLink: true,
    },
  },
})
```

**Composable not defined:**

```
ReferenceError: useRouter is not defined
```

**Solution:** Ensure `test/setup.ts` is configured in `vitest.config.ts`:

```typescript
test: {
  setupFiles: ['./test/setup.ts'],
}
```

**Async test timing out:**

```
Error: Test timed out in 5000ms
```

**Solution:** Increase timeout or check for unresolved promises:

```typescript
it('handles slow operation', async () => {
  // Test implementation
}, 10000) // 10 second timeout
```

### Debug Tips

```bash
# Run single test with verbose output
npm run test -- --reporter=verbose login.spec.ts

# Run tests with debugging
npm run test -- --inspect-brk

# Check test coverage gaps
npm run test:coverage
```

---

## CI/CD Integration

### GitHub Actions Configuration

Tests are automatically run in the CI pipeline:

```yaml
# .github/workflows/ci.yml
name: CI

on: [push, pull_request]

jobs:
  test-frontend:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Setup Node.js
        uses: actions/setup-node@v4
        with:
          node-version: '20'
          cache: 'npm'
          cache-dependency-path: apps/frontend/package-lock.json

      - name: Install dependencies
        run: npm ci
        working-directory: apps/frontend

      - name: Run tests
        run: npm test
        working-directory: apps/frontend

      - name: Upload coverage
        uses: codecov/codecov-action@v3
        with:
          files: ./apps/frontend/coverage/lcov.info
          fail_ci_if_error: false
```

### CI Behavior

- Tests run on every push and pull request
- Pipeline fails if any test fails
- Coverage reports can be uploaded to Codecov
- Test results are visible in PR checks

---

## Related Documentation

### Frontend Guides

- [Layers Architecture](./layers-architecture.md) - Understanding the layers system
- [Components Guide](./components.md) - CD Components reference
- [State Management](./state-management.md) - Pinia stores and patterns
- [Internationalization](./internationalization.md) - i18n setup and usage

### Architecture

- [Frontend Architecture](../architecture/frontend.md) - Overall frontend design
- [System Architecture Overview](../architecture/overview.md) - High-level system design

### External Resources

- [Vitest Documentation](https://vitest.dev/)
- [Vue Test Utils](https://vue-test-utils.vuejs.org/)
- [Testing Pinia Stores](https://pinia.vuejs.org/cookbook/testing.html)
- [Vue Testing Handbook](https://lmiller1990.github.io/vue-testing-handbook/)
