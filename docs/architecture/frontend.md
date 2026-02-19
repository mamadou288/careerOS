# Frontend Architecture

This document provides a deep-dive into the Nuxt frontend architecture, covering the layers system, components, state management, and key design patterns.

## Table of Contents

- [Overview](#overview)
- [Project Structure](#project-structure)
- [Layers Architecture](#layers-architecture)
- [Component System](#component-system)
- [State Management](#state-management)
- [Composables Pattern](#composables-pattern)
- [Routing and Navigation](#routing-and-navigation)
- [Internationalization](#internationalization)
- [Styling Architecture](#styling-architecture)
- [Authentication Flow](#authentication-flow)
- [Testing Architecture](#testing-architecture)
- [Configuration](#configuration)
- [Related Documentation](#related-documentation)

---

## Overview

The frontend is built with Nuxt 4 and Vue 3, using a **modular layers architecture** that organizes code by business domain rather than by file type. Key features include:

- **Modular Layers Architecture** for domain-driven organization
- **Custom Design (CD) Components** for consistent UI patterns
- **Pinia State Management** with automatic persistence
- **Nuxt UI v4** with Tailwind CSS v4 for styling
- **Internationalization (i18n)** with English and French support
- **Vitest** for comprehensive testing

---

## Project Structure

```
apps/frontend/
├── layers/                       # 🎯 Modular layers (domain organization)
│   ├── base/                     # Base layer (shared infrastructure)
│   │   ├── components/CD/        # Custom Design components
│   │   ├── composables/          # Shared composables
│   │   ├── plugins/              # Nuxt plugins
│   │   ├── types/                # Common TypeScript types
│   │   ├── utils/                # Utility functions
│   │   └── nuxt.config.ts        # Layer configuration
│   │
│   ├── auth/                     # Auth layer (authentication domain)
│   │   ├── components/Auth/      # Auth-specific components
│   │   ├── composables/          # Auth composables (useAuth)
│   │   ├── middleware/           # Auth middleware
│   │   ├── pages/                # Login, register, forgot-password
│   │   ├── stores/               # Auth Pinia store
│   │   ├── types/                # User types
│   │   └── nuxt.config.ts        # Layer configuration
│   │
│   ├── site/                     # Site layer (core layout)
│   │   ├── components/Site/      # Navbar, Sidebar
│   │   ├── layouts/              # Default layout
│   │   └── nuxt.config.ts        # Layer configuration
│   │
│   └── demo/                     # Demo layer (examples)
│       ├── components/Demo/      # Demo components
│       ├── pages/                # Demo pages
│       └── nuxt.config.ts        # Layer configuration
│
├── assets/
│   └── css/
│       └── main.css              # Global styles + Tailwind v4 config
│
├── pages/                        # Root pages (non-layer)
│   └── index.vue                 # Homepage
│
├── public/                       # Static assets
│
├── test/
│   └── setup.ts                  # Vitest global setup
│
├── app.config.ts                 # App configuration (Nuxt UI theme)
├── app.vue                       # Root application component
├── nuxt.config.ts                # Main Nuxt configuration
├── vitest.config.ts              # Vitest configuration
└── package.json                  # Dependencies
```

---

## Layers Architecture

### What is a Layer?

A **Nuxt layer** is a self-contained module that groups all related code for a business domain:

```
layer/
├── components/           # Domain-specific components
├── composables/          # Domain-specific composables
├── pages/                # Domain routes
├── stores/               # Domain Pinia stores
├── middleware/           # Domain route middleware
├── types/                # Domain TypeScript types
├── plugins/              # Domain plugins
└── nuxt.config.ts        # Layer configuration
```

### Benefits of Layers Architecture

| Benefit | Description |
|---------|-------------|
| **Domain Organization** | Code grouped by business function, not file type |
| **Self-Contained Modules** | Each layer is independent and testable |
| **Easy Feature Toggling** | Enable/disable entire features by adding/removing layers |
| **Reduced Git Conflicts** | Team members work in isolated domains |
| **Clear Dependencies** | Explicit layer ordering shows dependencies |
| **Better Maintainability** | Smaller, focused modules are easier to understand |

### Layer Configuration

Layers are registered in the main `nuxt.config.ts`:

```typescript
// nuxt.config.ts
export default defineNuxtConfig({
  // Order matters: base first, then dependent layers
  extends: [
    './layers/base',   // Infrastructure (CD components, utils)
    './layers/site',   // Core layout (navbar, sidebar)
    './layers/auth',   // Authentication domain
    './layers/demo',   // Demo examples (can be disabled)
  ],
});
```

### Layer Internal Configuration

Each layer has its own `nuxt.config.ts`:

```typescript
// layers/auth/nuxt.config.ts
export default defineNuxtConfig({
  // Declare dependency on base layer
  extends: ['../base'],

  // Auto-register components with prefix
  components: {
    dirs: [{ path: 'components', pathPrefix: true }],
  },

  // Auto-import composables, stores, types
  imports: {
    dirs: ['composables', 'stores', 'types'],
  },
});
```

### Available Layers

#### Base Layer (`layers/base/`)

The **infrastructure layer** providing shared functionality across all domains:

**CD Components** (Custom Design):
- `<CDButton>` - Styled button with loading states
- `<CDInput>` - Text input with validation
- `<CDSelect>` - Dropdown selection
- `<CDDatePicker>` - Date picker component
- `<CDTimePicker>` - Time picker component
- `<CDDateTimePicker>` - Combined date and time
- `<CDDateRangePicker>` - Date range selection
- `<CDToast>` - Toast notification display

**Composables**:
- `useCustomToast()` - Toast notification management

**Plugins**:
- `apiData.ts` - API data fetching utilities

#### Auth Layer (`layers/auth/`)

The **authentication domain** with complete auth flows:

**Pages**:
- `/login` - User login form
- `/register` - User registration
- `/forgot-password` - Password reset request

**Components**:
- `<AuthPasswordInput>` - Password field with visibility toggle

**Stores**:
- `useAuthStore()` - Authentication state (tokens, user, organization)

**Composables**:
- `useAuth()` - Authentication API operations

**Middleware**:
- `auth.ts` - Route protection middleware

#### Site Layer (`layers/site/`)

The **layout layer** for application structure:

**Components**:
- `<SiteNavbar>` - Top navigation bar
- `<SiteSidebar>` - Side navigation panel

**Layouts**:
- `default.vue` - Main application layout

#### Demo Layer (`layers/demo/`)

**Example components** for reference and testing:

**Pages**:
- `/demo-components` - Component showcase
- `/demo-dates` - Date picker demonstrations

**Components**:
- Various example components showing patterns

### Creating a New Layer

```bash
# 1. Create layer structure
npx nuxi layer my-feature

# 2. Move to layers directory
mv my-feature layers/my-feature

# 3. Configure the layer
```

```typescript
// layers/my-feature/nuxt.config.ts
export default defineNuxtConfig({
  extends: ['../base'],  // Depend on base layer

  components: {
    dirs: [{ path: 'components', pathPrefix: true }],
  },

  imports: {
    dirs: ['composables', 'stores', 'types'],
  },
});
```

```typescript
// nuxt.config.ts (main)
export default defineNuxtConfig({
  extends: [
    './layers/base',
    './layers/site',
    './layers/auth',
    './layers/my-feature',  // Add new layer
    './layers/demo',
  ],
});
```

### Layer Aliases

For cleaner imports, configure path aliases:

```typescript
// nuxt.config.ts
import { resolve } from 'path'

export default defineNuxtConfig({
  alias: {
    '#base': resolve(__dirname, 'layers/base'),
    '#auth': resolve(__dirname, 'layers/auth'),
    '#site': resolve(__dirname, 'layers/site'),
  },
});
```

---

## Component System

### Component Hierarchy

```
┌─────────────────────────────────────────────────────────────────┐
│                      Component Hierarchy                         │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │                     Nuxt UI v4                           │    │
│  │  (UButton, UInput, UModal, UCard, etc.)                 │    │
│  └─────────────────────────────────────────────────────────┘    │
│                            │                                     │
│                            ▼                                     │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │                CD Components (Base Layer)                │    │
│  │  Wrap Nuxt UI with project-specific defaults             │    │
│  │  (CDButton, CDInput, CDSelect, CDToast, etc.)           │    │
│  └─────────────────────────────────────────────────────────┘    │
│                            │                                     │
│                            ▼                                     │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │               Domain Components (Layer-specific)         │    │
│  │  Business logic and domain UI                            │    │
│  │  (AuthPasswordInput, SiteNavbar, DemoButton, etc.)      │    │
│  └─────────────────────────────────────────────────────────┘    │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### CD Components Pattern

CD (Custom Design) components wrap Nuxt UI components with project-specific defaults:

```vue
<!-- layers/base/components/CD/Button.vue -->
<template>
  <UButton
    :label="label"
    :type="type"
    :size="size"
    :color="color"
    :variant="variant"
    :icon="icon"
    :trailing-icon="trailingIcon"
    :disabled="disabled"
    :loading="loading"
    :block="block"
    :class="[buttonClass, 'cursor-pointer']"
    @click="$emit('click')"
  >
    <slot />
  </UButton>
</template>

<script lang="ts" setup>
interface Props {
  label?: string;
  type?: 'button' | 'submit' | 'reset';
  size?: 'xs' | 'sm' | 'md' | 'lg' | 'xl';
  color?: 'primary' | 'neutral' | 'secondary' | 'success' | 'info' | 'warning' | 'error';
  variant?: 'link' | 'solid' | 'outline' | 'soft' | 'ghost';
  icon?: string;
  trailingIcon?: string;
  disabled?: boolean;
  loading?: boolean;
  block?: boolean;
  buttonClass?: string;
}

defineProps<Props>();
defineEmits(['click']);
</script>
```

### Available CD Components

| Component | Purpose | Base Component |
|-----------|---------|----------------|
| `CDButton` | Action buttons | UButton |
| `CDInput` | Text input fields | UInput |
| `CDSelect` | Dropdown selections | USelect |
| `CDDatePicker` | Date selection | VueDatePicker |
| `CDTimePicker` | Time selection | VueDatePicker |
| `CDDateTimePicker` | Date and time | VueDatePicker |
| `CDDateRangePicker` | Date range | VueDatePicker |
| `CDToast` | Notification display | Custom |

### Using CD Components

```vue
<template>
  <div>
    <!-- CD components are auto-imported globally -->
    <CDInput
      v-model="email"
      label="Email"
      type="email"
      required
    />

    <CDButton
      label="Submit"
      color="primary"
      :loading="isSubmitting"
      @click="handleSubmit"
    />
  </div>
</template>

<script setup lang="ts">
const email = ref('');
const isSubmitting = ref(false);

const handleSubmit = async () => {
  isSubmitting.value = true;
  // Handle form submission
};
</script>
```

### Component Naming Convention

Components are prefixed based on their layer for namespacing:

| Layer | Prefix | Example |
|-------|--------|---------|
| Base | `CD` | `CDButton`, `CDInput` |
| Auth | `Auth` | `AuthPasswordInput` |
| Site | `Site` | `SiteNavbar`, `SiteSidebar` |
| Demo | `Demo` | `DemoButton`, `DemoDatepickers` |

### Component Best Practices

```vue
<template>
  <div class="p-4">
    <!-- Use i18n for all visible text -->
    <h2>{{ $t('components.myComponent.title') }}</h2>

    <!-- Prefer CD components over raw Nuxt UI -->
    <CDButton
      :label="$t('common.buttons.save')"
      @click="handleClick"
    />
  </div>
</template>

<script setup lang="ts">
// Always use TypeScript with script setup
interface Props {
  title?: string;
}

// Define props with defaults
const props = withDefaults(defineProps<Props>(), {
  title: '',
});

// Type emits explicitly
const emit = defineEmits<{
  save: [value: string];
}>();

// Use composables
const { t } = useI18n();
const toast = useCustomToast();

const handleClick = () => {
  emit('save', props.title);
  toast.add({
    title: t('common.success'),
    color: 'green',
  });
};
</script>
```

---

## State Management

### Pinia Architecture

State management uses Pinia with automatic persistence:

```
┌─────────────────────────────────────────────────────────────────┐
│                      Pinia Architecture                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │                      Components                          │    │
│  │                          │                               │    │
│  │              ┌───────────┴───────────┐                   │    │
│  │              ▼                       ▼                   │    │
│  │  ┌─────────────────────┐  ┌─────────────────────┐       │    │
│  │  │   useAuthStore()    │  │   useMyStore()      │       │    │
│  │  ├─────────────────────┤  ├─────────────────────┤       │    │
│  │  │ State:              │  │ State:              │       │    │
│  │  │ - access            │  │ - data              │       │    │
│  │  │ - refresh           │  │ - isLoading         │       │    │
│  │  │ - user              │  │                     │       │    │
│  │  │ - currentHospital   │  │ Getters:            │       │    │
│  │  │                     │  │ - computed values   │       │    │
│  │  │ Getters:            │  │                     │       │    │
│  │  │ - isAuthenticated   │  │ Actions:            │       │    │
│  │  │                     │  │ - fetchData()       │       │    │
│  │  │ Actions:            │  │ - updateData()      │       │    │
│  │  │ - setTokenPairs()   │  └─────────────────────┘       │    │
│  │  │ - setUser()         │                                │    │
│  │  │ - logout()          │                                │    │
│  │  │ - refreshToken()    │                                │    │
│  │  └─────────────────────┘                                │    │
│  │              │                                           │    │
│  │              ▼                                           │    │
│  │  ┌─────────────────────────────────────────────────┐    │    │
│  │  │              LocalStorage (Persistence)          │    │    │
│  │  │              persist: true                       │    │    │
│  │  └─────────────────────────────────────────────────┘    │    │
│  └─────────────────────────────────────────────────────────┘    │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### Auth Store Implementation

```typescript
// layers/auth/stores/auth.ts
import { defineStore } from 'pinia';
import type { ILoginResponse, IUser, IHospital } from '../types/IUsers';

export const useAuthStore = defineStore('auth', {
  state: () => ({
    access: null as string | null,
    refresh: null as string | null,
    user: null as IUser | null,
    currentHospital: null as IHospital | null,
  }),

  getters: {
    isAuthenticated: (state) => !!state.access,
  },

  actions: {
    setTokenPairs(tokenPairs: ILoginResponse) {
      this.access = tokenPairs.access;
      this.refresh = tokenPairs.refresh;
    },

    setUser(currentUser: IUser) {
      this.user = currentUser;
      // Auto-select hospital if only one available
      if (!this.currentHospital && currentUser.hospitals.length > 0) {
        this.currentHospital = currentUser.hospitals[0];
      }
    },

    async refreshAccessToken(): Promise<boolean> {
      if (!this.refresh) {
        this.logout();
        return false;
      }

      try {
        const response = await fetch('/api/token/refresh/', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ refresh: this.refresh }),
        });

        if (!response.ok) {
          this.logout();
          return false;
        }

        const data = await response.json();
        this.access = data.access;
        return true;
      } catch {
        this.logout();
        return false;
      }
    },

    logout() {
      this.access = null;
      this.refresh = null;
      this.user = null;

      const router = useRouter();
      router.push('/login');
    },
  },

  // Enable automatic persistence to localStorage
  persist: true,
});
```

### Creating a New Store

```typescript
// layers/my-feature/stores/myStore.ts
import { defineStore } from 'pinia';

interface MyState {
  items: Item[];
  isLoading: boolean;
  error: string | null;
}

export const useMyStore = defineStore('myStore', {
  state: (): MyState => ({
    items: [],
    isLoading: false,
    error: null,
  }),

  getters: {
    // Computed properties
    activeItems: (state) => state.items.filter(i => i.active),
    itemCount: (state) => state.items.length,
  },

  actions: {
    async fetchItems() {
      this.isLoading = true;
      this.error = null;

      try {
        const response = await fetch('/api/items/');
        const data = await response.json();
        this.items = data;
      } catch (err) {
        this.error = 'Failed to fetch items';
      } finally {
        this.isLoading = false;
      }
    },

    addItem(item: Item) {
      this.items.push(item);
    },
  },

  // Enable persistence
  persist: true,
});
```

### Using Stores in Components

```vue
<template>
  <div>
    <p v-if="store.isLoading">Loading...</p>
    <p v-else-if="store.error">{{ store.error }}</p>
    <ul v-else>
      <li v-for="item in store.activeItems" :key="item.id">
        {{ item.name }}
      </li>
    </ul>
    <p>Total: {{ store.itemCount }}</p>
  </div>
</template>

<script setup lang="ts">
const store = useMyStore();

// Fetch on mount
onMounted(() => {
  store.fetchItems();
});
</script>
```

### Persistence Configuration

Pinia persistence is enabled via `pinia-plugin-persistedstate`:

```typescript
// Base layer plugin configures persistence
// Stores with `persist: true` auto-save to localStorage

// Advanced persistence options
export const useMyStore = defineStore('myStore', {
  state: () => ({ /* ... */ }),

  persist: {
    // Custom storage key
    key: 'my-custom-key',

    // Choose storage
    storage: sessionStorage, // or localStorage (default)

    // Persist only specific paths
    paths: ['user', 'preferences'],
  },
});
```

---

## Composables Pattern

### What are Composables?

Composables are reusable functions that encapsulate reactive state and logic:

```typescript
// layers/base/composables/useCustomToast.ts
interface Toast {
  id: string;
  title: string;
  description?: string;
  color?: 'green' | 'red' | 'yellow' | 'blue';
  duration?: number;
}

export const useCustomToast = () => {
  // Shared state using useState
  const toasts = useState<Toast[]>('toasts', () => []);

  const add = (toast: Omit<Toast, 'id'>) => {
    const id = Math.random().toString(36).substring(2, 9);
    const duration = toast.duration || 3000;

    toasts.value.push({ id, ...toast });

    // Auto-remove after duration
    setTimeout(() => remove(id), duration);
  };

  const remove = (id: string) => {
    toasts.value = toasts.value.filter(t => t.id !== id);
  };

  return {
    toasts,
    add,
    remove,
  };
};
```

### Auth Composable

```typescript
// layers/auth/composables/useAuth.ts
import type { ILoginResponse, IUser, IUserRegister } from '../types/IUsers';

export const useAuth = () => {
  const toast = useCustomToast();

  const login = async (email: string, password: string) => {
    try {
      const response = await fetch('/api/login/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password }),
      });

      if (!response.ok) {
        toast.add({
          title: 'Error',
          description: 'Invalid email or password',
          color: 'red',
        });
        return null;
      }

      const tokenPair: ILoginResponse = await response.json();
      return await processToken(tokenPair);
    } catch (error) {
      toast.add({
        title: 'Error',
        description: 'An error occurred. Please try again.',
        color: 'red',
      });
      return null;
    }
  };

  const register = async (userRegister: IUserRegister) => {
    // Registration logic
  };

  const reset = async (email: string) => {
    // Password reset logic
  };

  const getUserInfo = async (token: string): Promise<IUser | null> => {
    // Fetch user profile
  };

  const logout = async () => {
    // Logout logic
  };

  return {
    login,
    logout,
    register,
    reset,
    getUserInfo,
  };
};
```

### Composable Best Practices

```typescript
// Good: Single responsibility
export const useItemSearch = () => {
  const query = ref('');
  const results = ref<Item[]>([]);
  const isSearching = ref(false);

  const search = async () => {
    isSearching.value = true;
    try {
      results.value = await fetchItems(query.value);
    } finally {
      isSearching.value = false;
    }
  };

  // Debounced search
  const debouncedSearch = useDebounceFn(search, 300);

  watch(query, debouncedSearch);

  return {
    query,
    results,
    isSearching,
    search,
  };
};

// Good: Composable composition
export const useUserDashboard = () => {
  const auth = useAuth();
  const store = useAuthStore();
  const items = useItemSearch();

  const userItems = computed(() =>
    items.results.value.filter(i => i.userId === store.user?.id)
  );

  return {
    user: computed(() => store.user),
    items: userItems,
    search: items.query,
  };
};
```

---

## Routing and Navigation

### Route Structure

Routes are defined by file structure within layers:

```
layers/
├── auth/pages/
│   ├── login.vue           → /login
│   ├── register.vue        → /register
│   └── forgot-password.vue → /forgot-password
│
├── demo/pages/
│   ├── demo-components.vue → /demo-components
│   └── demo-dates.vue      → /demo-dates
│
└── (root)/pages/
    └── index.vue           → /
```

### Route Middleware

```typescript
// layers/auth/middleware/auth.ts
export default defineNuxtRouteMiddleware((to, from) => {
  const authStore = useAuthStore();

  // Redirect to login if not authenticated
  if (!authStore.isAuthenticated && to.path !== '/login') {
    return navigateTo('/login');
  }

  // Redirect to home if authenticated and trying to access login
  if (authStore.isAuthenticated && to.path === '/login') {
    return navigateTo('/');
  }
});
```

### Applying Middleware

```vue
<!-- pages/protected.vue -->
<script setup lang="ts">
definePageMeta({
  middleware: ['auth'],
});
</script>
```

### Programmatic Navigation

```typescript
const router = useRouter();

// Navigate to a page
router.push('/dashboard');

// Navigate with params
router.push({ path: '/users', query: { id: '123' } });

// Replace current history entry
router.replace('/login');

// Navigate back
router.back();
```

---

## Internationalization

### i18n Configuration

The project supports English and French:

```typescript
// nuxt.config.ts
export default defineNuxtConfig({
  modules: ['@nuxtjs/i18n'],

  i18n: {
    locales: ['en', 'fr'],
    defaultLocale: 'en',
    strategy: 'prefix_except_default',
  },
});
```

### Translation Files

```json
// locales/en.json
{
  "common": {
    "buttons": {
      "save": "Save",
      "cancel": "Cancel",
      "delete": "Delete"
    },
    "actions": {
      "loading": "Loading..."
    }
  },
  "auth": {
    "login": {
      "title": "Sign In",
      "email": "Email Address",
      "password": "Password"
    }
  }
}
```

### Using i18n in Components

```vue
<template>
  <div>
    <!-- In template -->
    <h1>{{ $t('auth.login.title') }}</h1>

    <!-- With interpolation -->
    <p>{{ $t('greeting', { name: userName }) }}</p>

    <!-- Language switcher -->
    <select v-model="locale">
      <option value="en">English</option>
      <option value="fr">Français</option>
    </select>
  </div>
</template>

<script setup lang="ts">
const { t, locale } = useI18n();

// In script
const welcomeMessage = computed(() => t('common.welcome'));
</script>
```

---

## Styling Architecture

### Tailwind CSS v4

Tailwind v4 uses CSS-first configuration:

```css
/* assets/css/main.css */
@import "tailwindcss";
@import "@nuxt/ui";

@theme {
  /* Custom colors */
  --color-redtest-50: #fdf3f3;
  --color-redtest-500: #e44f4f;
  --color-redtest-900: #792323;

  /* Custom values */
  --spacing-72: 18rem;
}
```

### Nuxt UI v4 Theme

```typescript
// app.config.ts
export default defineAppConfig({
  ui: {
    primary: 'redtest',
    gray: 'cool',

    colors: {
      primary: 'redtest',
      neutral: 'slate',
      secondary: 'blue',
      success: 'green',
      info: 'sky',
      warning: 'amber',
      error: 'red',
    },

    // Component customization
    input: {
      placeholder: 'placeholder-gray-400 dark:placeholder-gray-500',
    },
  },
});
```

### Component Styling Patterns

```vue
<template>
  <div class="p-4 bg-white dark:bg-gray-900">
    <!-- Responsive design -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
      <!-- Dark mode support -->
      <div class="text-gray-900 dark:text-white">
        <!-- Hover and focus states -->
        <button class="hover:bg-primary-100 focus:ring-2 focus:ring-primary-500">
          Click me
        </button>
      </div>
    </div>
  </div>
</template>
```

### Dark Mode

```vue
<!-- components/DarkMode.vue -->
<template>
  <UButton
    :icon="colorMode.value === 'dark' ? 'i-heroicons-sun' : 'i-heroicons-moon'"
    color="gray"
    variant="ghost"
    @click="toggleColorMode"
  />
</template>

<script setup lang="ts">
const colorMode = useColorMode();

const toggleColorMode = () => {
  colorMode.preference = colorMode.value === 'dark' ? 'light' : 'dark';
};
</script>
```

---

## Authentication Flow

### Login Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                        Login Flow                                │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  1. User submits login form                                     │
│     │                                                            │
│     ▼                                                            │
│  2. useAuth().login(email, password)                            │
│     │                                                            │
│     ▼                                                            │
│  3. POST /api/login/ → Backend                                  │
│     │                                                            │
│     ▼                                                            │
│  4. Receive JWT tokens (access + refresh)                       │
│     │                                                            │
│     ▼                                                            │
│  5. Fetch user profile: GET /api/profile/                       │
│     │                                                            │
│     ▼                                                            │
│  6. useAuthStore().setTokenPairs(tokens)                        │
│     useAuthStore().setUser(user)                                │
│     │                                                            │
│     ▼                                                            │
│  7. Tokens persisted to localStorage                            │
│     │                                                            │
│     ▼                                                            │
│  8. Navigate to dashboard: router.push('/')                     │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### Token Refresh

```typescript
// Automatic token refresh on 401 response
const authStore = useAuthStore();

// Intercept API calls
const response = await fetch('/api/data/', {
  headers: {
    'Authorization': `Bearer ${authStore.access}`,
  },
});

if (response.status === 401) {
  // Token expired, try refresh
  const refreshed = await authStore.refreshAccessToken();

  if (refreshed) {
    // Retry request with new token
    return fetch('/api/data/', {
      headers: {
        'Authorization': `Bearer ${authStore.access}`,
      },
    });
  }

  // Refresh failed, logout
  authStore.logout();
}
```

---

## Testing Architecture

### Vitest Configuration

```typescript
// vitest.config.ts
import { defineConfig } from 'vitest/config';
import vue from '@vitejs/plugin-vue';

export default defineConfig({
  plugins: [vue()],

  test: {
    environment: 'jsdom',
    globals: true,
    setupFiles: ['./test/setup.ts'],

    coverage: {
      provider: 'v8',
      reporter: ['text', 'json', 'html'],
    },
  },

  resolve: {
    alias: {
      '~': new URL('./', import.meta.url).pathname,
    },
  },
});
```

### Test File Organization

Tests are co-located with source files:

```
layers/auth/
├── pages/
│   ├── login.vue
│   └── login.spec.ts     # Page tests
├── stores/
│   ├── auth.ts
│   └── auth.spec.ts      # Store tests
└── composables/
    ├── useAuth.ts
    └── useAuth.spec.ts   # Composable tests
```

### Component Testing

```typescript
import { mount } from '@vue/test-utils';
import { describe, it, expect, beforeEach, vi } from 'vitest';
import MyComponent from '~/layers/feature/components/MyComponent.vue';

describe('MyComponent', () => {
  let wrapper;

  beforeEach(() => {
    wrapper = mount(MyComponent, {
      global: {
        stubs: {
          NuxtLink: true,
          CDButton: true,
          CDInput: true,
        },
      },
      props: {
        title: 'Test Title',
      },
    });
  });

  it('displays the title', () => {
    expect(wrapper.text()).toContain('Test Title');
  });

  it('emits save event on button click', async () => {
    await wrapper.find('button').trigger('click');
    expect(wrapper.emitted('save')).toBeTruthy();
  });
});
```

### Store Testing

```typescript
import { setActivePinia, createPinia } from 'pinia';
import { describe, it, expect, beforeEach, vi } from 'vitest';
import { useAuthStore } from '~/layers/auth/stores/auth';

describe('AuthStore', () => {
  beforeEach(() => {
    setActivePinia(createPinia());
  });

  it('initializes with null user', () => {
    const store = useAuthStore();
    expect(store.user).toBeNull();
    expect(store.isAuthenticated).toBe(false);
  });

  it('sets tokens and becomes authenticated', () => {
    const store = useAuthStore();

    store.setTokenPairs({
      access: 'access-token',
      refresh: 'refresh-token',
    });

    expect(store.access).toBe('access-token');
    expect(store.isAuthenticated).toBe(true);
  });
});
```

### Running Tests

```bash
# Run all tests
npm test

# Watch mode
npm run test -- --watch

# With coverage
npm run test:coverage

# Visual UI
npm run test:ui
```

---

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `BASE_URL` | Backend API URL | - |
| `NUXT_PUBLIC_BASE_URL` | Public API URL | - |

### Runtime Config

```typescript
// nuxt.config.ts
export default defineNuxtConfig({
  runtimeConfig: {
    // Private (server-only)
    baseUrl: '',

    // Public (exposed to client)
    public: {
      baseUrl: process.env.BASE_URL,
    },
  },
});
```

```typescript
// Using in components
const config = useRuntimeConfig();
const apiUrl = config.public.baseUrl;
```

### Build Configuration

```typescript
// nuxt.config.ts
export default defineNuxtConfig({
  build: {
    transpile: [
      '@vuepic/vue-datepicker',  // Fix SSR hydration
    ],
  },

  devtools: { enabled: true },

  modules: [
    '@nuxt/ui',
  ],
});
```

---

## Related Documentation

### Architecture

- [System Architecture Overview](./overview.md) - High-level system design
- [Backend Architecture](./backend.md) - Django apps and API patterns

### Frontend Guides

- [Layers Architecture](../frontend/layers-architecture.md) - Layer creation guide
- [Components Guide](../frontend/components.md) - CD Components reference
- [State Management](../frontend/state-management.md) - Pinia patterns
- [Internationalization](../frontend/internationalization.md) - i18n setup
- [Testing Guide](../frontend/testing.md) - Vitest patterns

### Cookbooks

- [Add New Frontend Layer](../cookbooks/add-new-frontend-layer.md) - Tutorial
- [Customize Authentication](../cookbooks/customize-authentication.md) - Auth customization

### Frontend-Specific Documentation

- [Frontend README](../../apps/frontend/README.md) - Quick start
- [Layers Guide](../../apps/frontend/LAYERS_GUIDE.md) - Layer system guide
