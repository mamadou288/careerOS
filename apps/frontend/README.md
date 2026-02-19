# Nuxt Frontend Template - Setup Guide

## 📦 Tech Stack

- **Nuxt**: v4.0.0
- **Nuxt UI**: v4.1.0 (with Reka UI)
- **Tailwind CSS**: v4.0.0
- **Vue**: 3.x (Composition API)
- **TypeScript**: Full support
- **Pinia**: State management with persistence
- **i18n**: Multilingual support (EN/FR)
- **Capacitor**: Mobile app development (iOS/Android)

## 🚀 Installation

```bash
# Install dependencies
npm install

# Start development server
npm run dev

# Build for production
npm run build

# Preview the build
npm run preview
```

## 📁 Project Structure

This project uses a **modular layers architecture** to organize code by business domain.

> 💡 **New to layers?** Check out `LAYERS_SUMMARY.md` for a quick overview!

```
template-frontend-nuxt/
├── .cursorrules              # Project rules (IMPORTANT to read)
├── layers/                   # 🎯 Layers Architecture (organization by domain)
│   ├── base/                 # Base layer (infrastructure)
│   │   ├── components/CD/    # Custom Design components (CDButton, CDInput, etc.)
│   │   ├── composables/      # Reusable composables (useCustomToast, etc.)
│   │   ├── types/            # Common TypeScript types
│   │   ├── utils/            # Utility functions
│   │   ├── nuxt.config.ts    # Layer configuration
│   │   └── README.md         # Layer documentation
│   │
│   └── demo/                 # Demo layer (example business module)
│       ├── components/Demo/  # Demo components
│       ├── pages/            # Demo pages
│       ├── nuxt.config.ts    # Layer configuration
│       └── README.md         # Layer documentation
│
├── assets/
│   └── css/
│       └── main.css          # Global styles + Tailwind v4 configuration
├── components/               # Root components (non-layer globals)
│   └── DarkMode.vue
├── composables/              # Root composables (auth, etc.)
│   └── useAuth.ts
├── pages/                    # Root pages
│   └── index.vue
├── plugins/                  # Nuxt plugins
│   └── apiData.ts
├── public/                   # Static files
├── server/                   # Server-side API
│   └── api/
├── stores/                   # Global Pinia stores
│   └── auth.ts
├── types/                    # Root TypeScript types
│   └── IUsers.ts
├── utils/                    # Root utility functions
│   ├── const.ts
│   └── repository/
├── app.config.ts            # App configuration (Nuxt UI theme)
├── nuxt.config.ts           # Nuxt configuration (with extends)
└── README.md                # This documentation
```

### 🏗️ What is a Layer?

A **layer** is a self-contained module that groups all the logic of a business domain:

- Components
- Pages
- Composables
- Types
- Configuration

**Benefits**:

- ✅ Clear organization by business domain
- ✅ Self-contained and modular code
- ✅ Easy to enable/disable features
- ✅ Simplifies Git conflicts
- ✅ Improves maintainability

**For more information**, see `.cursorrules` (Layers Architecture section)

## 🎯 Layers Architecture

### Available Layers

#### 📦 Base Layer (`layers/base/`)

The **base** layer contains the common infrastructure for all domains:

**Available CD Components**:

- `<CDButton>` - Custom buttons
- `<CDInput>` - Text fields
- `<CDSelect>` - Dropdown lists
- `<CDDatePicker>` - Date picker
- `<CDTimePicker>` - Time picker
- `<CDToast>` - Notifications (with `useCustomToast()`)

**Composables**:

- `useCustomToast()` - Notification management

**IMPORTANT RULE**: Always prioritize using `CD/*` components!

#### 🎨 Demo Layer (`layers/demo/`)

The **demo** layer is an example business module that contains:

- Feature demonstration components
- Demo pages (`/demo-dates`)

This layer can be disabled in production if needed.

### Creating a New Layer

```bash
# 1. Create the structure
New-Item -ItemType Directory -Force -Path "layers\my-feature\components", "layers\my-feature\pages"

# 2. Create layers/my-feature/nuxt.config.ts
# 3. Add the layer to nuxt.config.ts (extends)
# 4. Document with a README.md
```

**See `.cursorrules` for the complete guide.**

### Example Usage of CD Components

```vue
<template>
  <div>
    <!-- CD components are available everywhere -->
    <CDInput v-model="email" label="Email" type="email" required />

    <CDButton label="Save" color="primary" @click="handleSave" />
  </div>
</template>

<script setup lang="ts">
// Base layer composables are auto-imported
const toast = useCustomToast();

const handleSave = () => {
  toast.add({
    title: "Success",
    description: "Data saved",
  });
};
</script>
```

## 🌍 Internationalization (i18n)

The project supports English and French by default.

### Quick Usage

```vue
<template>
  <!-- In the template -->
  <h1>{{ $t("common.buttons.save") }}</h1>

  <!-- With interpolation -->
  <p>{{ $t("demo.i18n.greeting", { name: userName }) }}</p>

  <!-- Language switcher -->
  <LanguageSwitcher />
</template>

<script setup lang="ts">
// In the script
const { t } = useI18n();
const message = computed(() => t("common.actions.loading"));
</script>
```

**See `EXAMPLES_I18N.md` for a complete guide.**

## 🎨 Tailwind CSS v4

### CSS-First Configuration

Configuration is done in `assets/css/main.css`:

```css
@import "tailwindcss";
@import "@nuxt/ui";

@theme {
  /* Define your custom colors */
  --color-redtest-50: #fdf3f3;
  --color-redtest-500: #e44f4f;
  --color-redtest-900: #792323;
}
```

### No tailwind.config.js

With Tailwind v4, **do not create a `tailwind.config.js` file**.
All configuration is done in CSS.

## 🔧 Nuxt UI v4

### Important Changes

Components have been renamed in v4:

- ❌ `UFormGroup` → ✅ `UFormField`
- ❌ `UButtonGroup` → ✅ `UFieldGroup`
- ❌ `UDivider` → ✅ `USeparator`
- ❌ `UDropdown` → ✅ `UDropdownMenu`

### App Wrapper Required

In `app.vue`, use `<UApp>`:

```vue
<template>
  <UApp>
    <NuxtPage />
    <CDToast />
  </UApp>
</template>
```

## 💾 State Management with Pinia

```typescript
// stores/myStore.ts
export const useMyStore = defineStore("myStore", {
  state: () => ({
    data: null,
  }),

  actions: {
    async fetchData() {
      // ...
    },
  },

  persist: true, // Automatic persistence
});
```

## 🧪 Testing

This project uses **Vitest** with **Vue Test Utils** for unit and integration tests.

### Test Stack

- **Vitest**: Fast test framework with native Vue support
- **Vue Test Utils**: Official utilities for testing Vue components
- **jsdom**: Simulated DOM test environment
- **@vitest/ui**: User interface for visualizing tests
- **@vitest/coverage-v8**: Coverage report generation

### Running Tests

```bash
# Run all tests
npm test

# Run tests in watch mode (auto-rerun)
npm run test -- --watch

# Open Vitest user interface
npm run test:ui

# Generate coverage report
npm run test:coverage
```

### Test File Structure

Test files are **co-located** with the source code they test:

```
layers/
└── auth/
    ├── pages/
    │   ├── login.vue
    │   └── login.spec.ts        # Tests for login component
    ├── stores/
    │   ├── auth.ts
    │   └── auth.spec.ts         # Tests for auth store
    └── composables/
        ├── useAuth.ts
        └── useAuth.spec.ts      # Tests for useAuth composable
```

**Naming convention**: `<FileName>.spec.ts`

### Configuration

Configuration files are located at the frontend root:

- `vitest.config.ts` - Main Vitest configuration
- `test/setup.ts` - Global setup with mocks for Nuxt, router, fetch, etc.

### Writing a Component Test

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
        // Initial props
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

### Writing a Pinia Store Test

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

### Writing a Composable Test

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
})
```

### Available Test Utilities

The `test/setup.ts` file provides global utilities:

| Utility | Description |
|------------|-------------|
| `mockRouter` | Mocked Vue router (push, replace, etc.) |
| `mockRoute` | Mocked current route |
| `mockToast` | Mocked toast notifications |
| `resetAllMocks()` | Reset all mocks |
| `createMockResponse(data)` | Create a successful fetch response |
| `createMockErrorResponse(status, message)` | Create a failed fetch response |

### Global Mocks

These Nuxt composables are automatically mocked:

- `useRouter()` / `useRoute()` - Navigation
- `useNuxtApp()` / `useRuntimeConfig()` - Nuxt config
- `useFetch()` / `$fetch` - API requests
- `navigateTo()` - Programmatic navigation
- `useCustomToast()` / `useToast()` - Notifications
- `localStorage` / `sessionStorage` - Storage (for Pinia)

### Testing Best Practices

✅ **DO**:

- Test user behavior, not implementation
- Use `beforeEach` to isolate tests
- Mock API calls with `vi.fn()` and `vi.stubGlobal()`
- Co-locate tests with source code (`.spec.ts`)
- Verify event emissions and state changes

❌ **DON'T**:

- Make real API calls in tests
- Test implementation details (CSS classes, etc.)
- Share state between tests
- Use `any` in test TypeScript

### CI/CD

Tests are automatically run in the CI pipeline (GitHub Actions):

- On every push and pull request
- Pipeline fails if any test fails
- Coverage reports can be generated

### Resources

- [Vitest Documentation](https://vitest.dev/)
- [Vue Test Utils](https://vue-test-utils.vuejs.org/)
- [Testing Pinia Stores](https://pinia.vuejs.org/cookbook/testing.html)

## 🎭 E2E Testing with Playwright

This project uses **Playwright** for end-to-end (E2E) testing, validating complete user workflows including authentication, profile management, and navigation flows.

### E2E Test Stack

- **Playwright**: v1.48.0+ - Modern E2E testing framework
- **Browser**: Chromium (default, cross-browser support available)
- **Test Runner**: @playwright/test
- **Language**: TypeScript

### Running E2E Tests

```bash
# Install Playwright browsers (first time only)
npx playwright install

# Run all E2E tests (headless)
npm run test:e2e

# Run tests with visible browser
npm run test:e2e:headed

# Run with interactive UI mode
npm run test:e2e:ui

# Debug tests step-by-step
npm run test:e2e:debug

# View test report
npm run test:e2e:report
```

### E2E Test Structure

E2E tests are organized in the `e2e/` directory by **user journey**:

```
e2e/
├── README.md                   # Detailed E2E testing documentation
├── fixtures/
│   └── test-users.ts           # Test data factories and fixtures
├── helpers/
│   └── auth-helpers.ts         # Authentication utilities and selectors
├── auth-registration.spec.ts   # Registration flow tests
├── auth-login.spec.ts          # Login/logout flow tests
└── profile.spec.ts             # Profile management tests
```

### Writing E2E Tests

```typescript
import { test, expect } from '@playwright/test'
import { generateTestUser } from './fixtures/test-users'
import { clearAuthState, AUTH_ROUTES } from './helpers/auth-helpers'

test.describe('Login Flow', () => {
  test.beforeEach(async ({ page }) => {
    await clearAuthState(page)
    await page.goto(AUTH_ROUTES.login)
  })

  test('should login with valid credentials', async ({ page }) => {
    const user = generateTestUser()

    await page.fill('[data-testid="login-email-input"]', user.email)
    await page.fill('[data-testid="login-password-input"]', user.password)
    await page.click('[data-testid="login-submit-button"]')

    await expect(page).toHaveURL('/')
  })
})
```

### E2E Best Practices

✅ **DO**:

- Use `data-testid` attributes for stable element selection
- Generate unique test data to avoid conflicts
- Clear authentication state in `beforeEach` hooks
- Use `waitForLoadState('networkidle')` after navigation
- Follow Arrange-Act-Assert pattern

❌ **DON'T**:

- Use fragile CSS class selectors
- Share test user accounts between tests
- Skip test isolation
- Commit `test.only` (CI will fail)

### CI/CD Integration

E2E tests run automatically in GitHub Actions:

- Executed on every PR and push to main
- Runs in headless mode with Chromium
- Uploads artifacts (reports, videos) on failure
- Retries failed tests up to 2 times for stability

**For detailed documentation**, see [`e2e/README.md`](./e2e/README.md).

### E2E Resources

- [Playwright Documentation](https://playwright.dev/docs/intro)
- [Playwright Best Practices](https://playwright.dev/docs/best-practices)
- [Playwright Test API](https://playwright.dev/docs/api/class-test)

## 🎯 Best Practices

### Composition API

✅ **DO**:

```vue
<script setup lang="ts">
const count = ref(0);
const doubled = computed(() => count.value * 2);
</script>
```

❌ **DON'T**:

```vue
<script>
export default {
  data() {
    return { count: 0 };
  },
};
</script>
```

### TypeScript

Always type your props:

```typescript
interface Props {
  modelValue?: string;
  label?: string;
  required?: boolean;
}

const props = withDefaults(defineProps<Props>(), {
  modelValue: "",
  label: "",
  required: false,
});
```

### i18n

All visible text should be translated:

```vue
<!-- ✅ GOOD -->
<h1>{{ $t('page.title') }}</h1>

<!-- ❌ BAD -->
<h1>My Title</h1>
```

## 📝 Creating a New Component

### Checklist

- [ ] Uses `<script setup lang="ts">`
- [ ] Props typed with interface
- [ ] All text uses i18n (EN + FR)
- [ ] Tailwind classes for styling
- [ ] Accessible (ARIA, keyboard navigation)
- [ ] Responsive (mobile-first)
- [ ] Tested in light and dark mode

### Base Template

```vue
<template>
  <div class="p-4">
    <h2>{{ $t("components.myComponent.title") }}</h2>
    <CDButton :label="$t('common.buttons.save')" @click="handleClick" />
  </div>
</template>

<script setup lang="ts">
interface Props {
  title?: string;
}

const props = withDefaults(defineProps<Props>(), {
  title: "",
});

const emit = defineEmits<{
  save: [value: string];
}>();

const { t } = useI18n();

const handleClick = () => {
  emit("save", props.title);
};
</script>
```

## 📱 Mobile Development

This project supports building native iOS and Android apps using **Capacitor**.

### Quick Start

```bash
# Build and sync web assets to native projects
npm run mobile:build

# Open in Xcode (iOS)
npm run mobile:ios

# Open in Android Studio
npm run mobile:android
```

### Mobile Composables

- `usePlatform()` - Detect platform (web, iOS, Android)
- `usePushNotifications()` - Handle push notification lifecycle

```typescript
<script setup lang="ts">
const { isNative, isIOS, isAndroid } = usePlatform();

// Show mobile-only features
if (isNative) {
  // Initialize push notifications, etc.
}
</script>
```

### Mobile Documentation

| Guide | Description |
|-------|-------------|
| [Mobile Development Guide](./docs/MOBILE_DEVELOPMENT.md) | Local setup, emulators, debugging, common issues |
| [iOS Deployment Guide](./docs/MOBILE_DEPLOYMENT_IOS.md) | App Store submission, TestFlight, code signing |
| [Android Deployment Guide](./docs/MOBILE_DEPLOYMENT_ANDROID.md) | Play Store submission, signing, Firebase setup |

---

## 🔍 Resources

### Official Documentation

- [Nuxt 4](https://nuxt.com/docs)
- [Nuxt UI v4](https://ui.nuxt.com/docs)
- [Tailwind CSS v4](https://tailwindcss.com/docs)
- [Vue 3](https://vuejs.org/)
- [Reka UI](https://reka-ui.com/)
- [@nuxtjs/i18n](https://i18n.nuxtjs.org/)
- [Capacitor](https://capacitorjs.com/docs)

### Important Project Files

- `.cursorrules` - Complete project rules (+ Layers Architecture section)
- `layers/base/README.md` - Base layer documentation
- `layers/demo/README.md` - Demo layer documentation (example)
- `components/Demo/` - Component examples

### Layers Guides and Resources

**📖 Documentation by level**:

1. **LAYERS_SUMMARY.md** - ⚡ Quick summary (5 min)
2. **README.md** - 📚 This file (overview)
3. **LAYERS_GUIDE.md** - 📘 Complete guide (30+ min)
4. **.cursorrules** - 📋 Project rules

**📦 Layer documentation**:

- `layers/base/README.md` - Base layer (infrastructure)
- `layers/demo/README.md` - Demo layer (example)

**📝 History**:

- `MIGRATION_LAYERS.md` - Migration details
- `CHANGELOG_LAYERS.md` - Complete changelog

### External Articles

- [Nuxt Layers Docs](https://nuxt.com/docs/getting-started/layers)
- [Modular site architecture with Nuxt layers](https://davestewart.co.uk/blog/nuxt-layers/)
- [Authoring Nuxt Layers](https://nuxt.com/docs/guide/going-further/layers)

### Demo Pages

- `/layers-example` - Layers architecture demonstration
- `/demo-dates` - Date components demonstration

## 🚨 Important Reminders

1. **Layers Architecture**: organize by business domain, not by file type
2. **Always prioritize using CD/** components from the base layer
3. **Base layer**: for shared code (CD components, utils, types)
4. **Business layers**: for specific domains (blog, shop, auth, etc.)
5. **Use Composition API** (`<script setup>`)
6. **Type with TypeScript**
7. **Tailwind v4 = CSS configuration**, no `.config.js`
8. **Nuxt UI v4** = renamed components (see above)

## 🎓 Getting Started

1. Read `.cursorrules`
2. Look at `components/Demo/` for examples
3. Read `EXAMPLES_I18N.md` for i18n
4. Start coding!

---

**Good luck with your development!**