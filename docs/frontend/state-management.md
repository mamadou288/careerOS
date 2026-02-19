# State Management

This document provides comprehensive documentation for state management using Pinia in the frontend application, covering store creation, persistence, patterns, and best practices.

## Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Pinia Setup](#pinia-setup)
- [Available Stores](#available-stores)
  - [Auth Store](#auth-store)
- [Creating a New Store](#creating-a-new-store)
- [State Persistence](#state-persistence)
- [Store Patterns](#store-patterns)
- [Testing Stores](#testing-stores)
- [Best Practices](#best-practices)
- [Troubleshooting](#troubleshooting)
- [Related Documentation](#related-documentation)

---

## Overview

The frontend uses **Pinia** for state management, providing:

- **Type Safety** - Full TypeScript integration with inferred types
- **Composition API** - Works seamlessly with Vue 3 Composition API
- **Devtools Support** - Time-travel debugging in Vue DevTools
- **Hot Module Replacement** - State preserved during development
- **Persistence** - Automatic state hydration from local storage
- **Modular Design** - Stores are organized by domain within layers

### Key Principles

1. **Domain-Driven** - Stores belong to their respective layers
2. **Single Responsibility** - Each store manages one domain
3. **Persistence by Default** - Auth and critical state persisted
4. **Composable Actions** - Actions can call other stores/composables

---

## Architecture

### Package Dependencies

```json
{
  "dependencies": {
    "pinia": "^2.3.1",
    "@pinia/nuxt": "^0.5.0",
    "@pinia-plugin-persistedstate/nuxt": "^1.2.1"
  }
}
```

### Store Location

Stores are organized within their respective layers:

```
apps/frontend/
├── layers/
│   ├── base/
│   │   └── nuxt.config.ts      # Pinia module configuration
│   └── auth/
│       └── stores/
│           ├── auth.ts         # Authentication store
│           └── auth.spec.ts    # Store tests
└── nuxt.config.ts              # Main config extends layers
```

### Store Hierarchy

```
┌─────────────────────────────────────────────────────────────────┐
│                    Pinia Store Architecture                      │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │                  Pinia Root Instance                     │    │
│  │          (Auto-configured by @pinia/nuxt)               │    │
│  └─────────────────────────────────────────────────────────┘    │
│                              │                                   │
│         ┌────────────────────┼────────────────────┐             │
│         ▼                    ▼                    ▼             │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐  │
│  │   Auth Store    │  │  Feature Store  │  │  Other Stores   │  │
│  │                 │  │   (per layer)   │  │   (per layer)   │  │
│  ├─────────────────┤  ├─────────────────┤  ├─────────────────┤  │
│  │ • access token  │  │ • feature data  │  │ • domain data   │  │
│  │ • refresh token │  │ • loading state │  │ • UI state      │  │
│  │ • user data     │  │ • error state   │  │ • cached items  │  │
│  │ • organization  │  │                 │  │                 │  │
│  │ [persist: true] │  │                 │  │                 │  │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘  │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## Pinia Setup

### Automatic Configuration

Pinia is automatically configured through the Nuxt modules. The `@pinia/nuxt` and `@pinia-plugin-persistedstate/nuxt` packages handle:

- Pinia store registration
- Auto-imports for `defineStore`, `storeToRefs`
- SSR state hydration
- Persistence plugin integration

### Module Configuration

The Pinia module is included via the layers architecture. No manual configuration is typically needed:

```typescript
// nuxt.config.ts (implicit through layers)
export default defineNuxtConfig({
  modules: [
    '@pinia/nuxt',
    '@pinia-plugin-persistedstate/nuxt',
  ],
});
```

---

## Available Stores

### Auth Store

The authentication store manages user authentication state, tokens, and organization context.

**Location:** `layers/auth/stores/auth.ts`

#### State

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `access` | `string \| null` | `null` | JWT access token |
| `refresh` | `string \| null` | `null` | JWT refresh token |
| `user` | `IUser \| null` | `null` | Current user object |
| `currentHospital` | `IHospital \| null` | `null` | Selected organization |

#### Getters

| Getter | Return Type | Description |
|--------|-------------|-------------|
| `isAuthenticated` | `boolean` | Whether user has valid access token |

#### Actions

| Action | Arguments | Return | Description |
|--------|-----------|--------|-------------|
| `setTokenPairs` | `ILoginResponse` | `void` | Set access and refresh tokens |
| `setUser` | `IUser` | `void` | Set current user and auto-select organization |
| `setCurrentHospital` | `string` (id) | `void` | Switch active organization |
| `getUser` | - | `IUser \| null` | Get current user |
| `getCurrentHospital` | - | `IHospital \| null` | Get active organization |
| `refreshUser` | - | `Promise<void>` | Refresh user data from API |
| `refreshAccessToken` | - | `Promise<boolean>` | Refresh JWT access token |
| `logout` | - | `void` | Clear auth state and redirect to login |

#### Usage Examples

**Basic Authentication Check:**

```vue
<template>
  <div v-if="authStore.isAuthenticated">
    <p>Welcome, {{ authStore.user?.profile.first_name }}!</p>
    <CDButton label="Logout" @click="authStore.logout" />
  </div>
  <div v-else>
    <NuxtLink to="/login">Please sign in</NuxtLink>
  </div>
</template>

<script setup lang="ts">
const authStore = useAuthStore();
</script>
```

**Login Flow:**

```vue
<script setup lang="ts">
const authStore = useAuthStore();
const auth = useAuth();

const handleLogin = async (email: string, password: string) => {
  const response = await auth.login(email, password);

  if (response) {
    // Store tokens
    authStore.setTokenPairs(response);

    // Fetch and store user info
    const userInfo = await auth.getUserInfo(response.access);
    if (userInfo) {
      authStore.setUser(userInfo);
    }

    // Redirect to dashboard
    navigateTo('/dashboard');
  }
};
</script>
```

**Organization Switching:**

```vue
<template>
  <CDSelect
    v-model="selectedHospitalId"
    label="Select Organization"
    :items="authStore.user?.hospitals || []"
    item-value="id"
    item-label="name"
    @update:model-value="switchOrganization"
  />
</template>

<script setup lang="ts">
const authStore = useAuthStore();
const selectedHospitalId = ref(authStore.currentHospital?.id);

const switchOrganization = (id: string) => {
  authStore.setCurrentHospital(id);
};
</script>
```

**Token Refresh:**

```vue
<script setup lang="ts">
const authStore = useAuthStore();

// API interceptor example
const fetchWithAuth = async (url: string) => {
  const response = await fetch(url, {
    headers: {
      Authorization: `Bearer ${authStore.access}`,
    },
  });

  if (response.status === 401) {
    const refreshed = await authStore.refreshAccessToken();
    if (refreshed) {
      // Retry with new token
      return fetch(url, {
        headers: {
          Authorization: `Bearer ${authStore.access}`,
        },
      });
    }
    // Refresh failed, user was logged out
  }

  return response;
};
</script>
```

---

## Creating a New Store

### Step 1: Create Store File

Create the store in the appropriate layer's `stores/` directory:

```typescript
// layers/my-feature/stores/myFeature.ts
import { defineStore } from 'pinia';
import type { IItem } from '../types/IItem';

export const useMyFeatureStore = defineStore('my-feature', {
  state: () => ({
    items: [] as IItem[],
    selectedItem: null as IItem | null,
    isLoading: false,
    error: null as string | null,
  }),

  getters: {
    itemCount: (state) => state.items.length,
    hasItems: (state) => state.items.length > 0,
    sortedItems: (state) => [...state.items].sort((a, b) =>
      a.name.localeCompare(b.name)
    ),
  },

  actions: {
    async fetchItems() {
      this.isLoading = true;
      this.error = null;

      try {
        const response = await $fetch<IItem[]>('/api/items');
        this.items = response;
      } catch (err) {
        this.error = 'Failed to fetch items';
        console.error('fetchItems error:', err);
      } finally {
        this.isLoading = false;
      }
    },

    addItem(item: IItem) {
      this.items.push(item);
    },

    removeItem(id: string) {
      this.items = this.items.filter(item => item.id !== id);
    },

    selectItem(id: string) {
      this.selectedItem = this.items.find(item => item.id === id) ?? null;
    },

    clearSelection() {
      this.selectedItem = null;
    },

    reset() {
      this.items = [];
      this.selectedItem = null;
      this.isLoading = false;
      this.error = null;
    },
  },

  // Optional: Enable persistence
  // persist: true,
});
```

### Step 2: Update Layer Config

Ensure the layer's `nuxt.config.ts` includes stores auto-import:

```typescript
// layers/my-feature/nuxt.config.ts
export default defineNuxtConfig({
  components: {
    dirs: [{ path: 'components', pathPrefix: true }],
  },

  imports: {
    dirs: ['composables', 'stores', 'types'],
  },
});
```

### Step 3: Use the Store

The store is now auto-imported and available throughout the application:

```vue
<template>
  <div>
    <div v-if="store.isLoading">Loading...</div>
    <div v-else-if="store.error" class="text-red-500">{{ store.error }}</div>
    <div v-else>
      <ul>
        <li v-for="item in store.sortedItems" :key="item.id">
          {{ item.name }}
        </li>
      </ul>
    </div>
  </div>
</template>

<script setup lang="ts">
const store = useMyFeatureStore();

onMounted(() => {
  store.fetchItems();
});
</script>
```

---

## State Persistence

### Enabling Persistence

Add the `persist` option to any store to automatically save and restore state:

```typescript
export const useMyStore = defineStore('my-store', {
  state: () => ({
    items: [],
    settings: {},
  }),

  // Simple persistence (all state to localStorage)
  persist: true,
});
```

### Persistence Options

For fine-grained control over persistence:

```typescript
export const useMyStore = defineStore('my-store', {
  state: () => ({
    publicData: [],
    sensitiveData: null,
    temporaryData: [],
  }),

  persist: {
    // Custom storage key
    key: 'my-custom-key',

    // Only persist specific paths
    paths: ['publicData', 'settings'],

    // Use sessionStorage instead of localStorage
    storage: sessionStorage,

    // Serialize with custom logic
    serializer: {
      serialize: JSON.stringify,
      deserialize: JSON.parse,
    },

    // Hooks for persistence lifecycle
    beforeRestore: (ctx) => {
      console.log('About to restore', ctx.store.$id);
    },
    afterRestore: (ctx) => {
      console.log('Restored', ctx.store.$id);
    },
  },
});
```

### Multiple Persistence Configs

```typescript
export const useMultiPersistStore = defineStore('multi-persist', {
  state: () => ({
    localData: {},
    sessionData: {},
  }),

  persist: [
    {
      key: 'local-data',
      paths: ['localData'],
      storage: localStorage,
    },
    {
      key: 'session-data',
      paths: ['sessionData'],
      storage: sessionStorage,
    },
  ],
});
```

### Auth Store Persistence

The auth store uses simple persistence to maintain authentication across page refreshes:

```typescript
export const useAuthStore = defineStore('auth', {
  state: () => ({
    access: null as string | null,
    refresh: null as string | null,
    user: null as IUser | null,
    currentHospital: null as IHospital | null,
  }),

  // Tokens and user data persist to localStorage
  persist: true,
});
```

### Security Considerations

When persisting authentication data:

1. **Use HttpOnly cookies** for production tokens when possible
2. **Clear on logout** - Always clear persisted state on logout
3. **Token expiration** - Implement token refresh before expiration
4. **Sensitive data** - Avoid persisting sensitive user information

---

## Store Patterns

### Accessing Store with Reactivity

Use `storeToRefs` for reactive access to state and getters:

```vue
<script setup lang="ts">
import { storeToRefs } from 'pinia';

const store = useAuthStore();

// Reactive references
const { user, isAuthenticated, currentHospital } = storeToRefs(store);

// Actions are not refs - access directly
const { logout, refreshUser } = store;
</script>
```

### Composing with Other Stores

Stores can access other stores:

```typescript
export const useCartStore = defineStore('cart', {
  state: () => ({
    items: [] as CartItem[],
  }),

  actions: {
    async checkout() {
      // Access auth store
      const authStore = useAuthStore();

      if (!authStore.isAuthenticated) {
        throw new Error('Must be logged in to checkout');
      }

      // Perform checkout with user context
      await $fetch('/api/checkout', {
        method: 'POST',
        body: {
          userId: authStore.user?.id,
          items: this.items,
        },
      });

      this.items = [];
    },
  },
});
```

### Using Composables in Stores

Stores can use composables for API calls:

```typescript
export const useAuthStore = defineStore('auth', {
  // ... state and getters

  actions: {
    async refreshUser() {
      const auth = useAuth(); // Composable for API calls

      try {
        const userInfo = await auth.getUserInfo(this.access!);
        if (!userInfo) {
          this.logout();
          return;
        }

        this.setUser(userInfo);
      } catch (error) {
        this.logout();
      }
    },
  },
});
```

### Watchers and Subscriptions

Subscribe to store changes:

```vue
<script setup lang="ts">
const authStore = useAuthStore();

// Watch specific state changes
watch(
  () => authStore.currentHospital,
  (newHospital, oldHospital) => {
    console.log('Organization changed:', newHospital?.name);
    // Refetch data for new organization
  }
);

// Subscribe to all mutations
authStore.$subscribe((mutation, state) => {
  console.log('Store mutation:', mutation.type);
});

// Subscribe to actions
authStore.$onAction(({ name, args, after, onError }) => {
  console.log(`Action ${name} called with:`, args);

  after((result) => {
    console.log(`Action ${name} finished with:`, result);
  });

  onError((error) => {
    console.error(`Action ${name} failed:`, error);
  });
});
</script>
```

---

## Testing Stores

### Test Setup

Create test files alongside store files:

```
layers/auth/stores/
├── auth.ts           # Store implementation
└── auth.spec.ts      # Store tests
```

### Basic Store Testing

```typescript
import { describe, it, expect, beforeEach } from 'vitest';
import { setActivePinia, createPinia } from 'pinia';
import { useMyFeatureStore } from './myFeature';

describe('MyFeatureStore', () => {
  beforeEach(() => {
    // Create fresh Pinia instance for each test
    setActivePinia(createPinia());
  });

  describe('initial state', () => {
    it('initializes with empty items', () => {
      const store = useMyFeatureStore();
      expect(store.items).toEqual([]);
    });

    it('initializes with isLoading false', () => {
      const store = useMyFeatureStore();
      expect(store.isLoading).toBe(false);
    });
  });

  describe('getters', () => {
    it('itemCount returns correct count', () => {
      const store = useMyFeatureStore();
      store.items = [{ id: '1' }, { id: '2' }];
      expect(store.itemCount).toBe(2);
    });

    it('hasItems returns true when items exist', () => {
      const store = useMyFeatureStore();
      store.items = [{ id: '1' }];
      expect(store.hasItems).toBe(true);
    });
  });

  describe('actions', () => {
    it('addItem adds item to list', () => {
      const store = useMyFeatureStore();
      const newItem = { id: '1', name: 'Test Item' };

      store.addItem(newItem);

      expect(store.items).toContainEqual(newItem);
    });

    it('removeItem removes item from list', () => {
      const store = useMyFeatureStore();
      store.items = [{ id: '1' }, { id: '2' }];

      store.removeItem('1');

      expect(store.items).toHaveLength(1);
      expect(store.items[0].id).toBe('2');
    });

    it('reset clears all state', () => {
      const store = useMyFeatureStore();
      store.items = [{ id: '1' }];
      store.selectedItem = { id: '1' };

      store.reset();

      expect(store.items).toEqual([]);
      expect(store.selectedItem).toBeNull();
    });
  });
});
```

### Testing Async Actions

```typescript
import { vi } from 'vitest';

// Mock fetch
const mockFetch = vi.fn();
vi.stubGlobal('$fetch', mockFetch);

describe('async actions', () => {
  it('fetchItems sets items on success', async () => {
    const mockItems = [{ id: '1', name: 'Item 1' }];
    mockFetch.mockResolvedValue(mockItems);

    const store = useMyFeatureStore();
    await store.fetchItems();

    expect(store.items).toEqual(mockItems);
    expect(store.isLoading).toBe(false);
    expect(store.error).toBeNull();
  });

  it('fetchItems sets error on failure', async () => {
    mockFetch.mockRejectedValue(new Error('Network error'));

    const store = useMyFeatureStore();
    await store.fetchItems();

    expect(store.items).toEqual([]);
    expect(store.isLoading).toBe(false);
    expect(store.error).toBe('Failed to fetch items');
  });
});
```

### Testing with Mock Router

```typescript
// Mock router for logout redirect testing
const mockRouter = { push: vi.fn() };
vi.stubGlobal('useRouter', () => mockRouter);

describe('logout action', () => {
  it('clears auth state and redirects', () => {
    const store = useAuthStore();
    store.access = 'token';
    store.user = { id: '1', email: 'test@example.com' };

    store.logout();

    expect(store.access).toBeNull();
    expect(store.user).toBeNull();
    expect(mockRouter.push).toHaveBeenCalledWith('/login');
  });
});
```

### Running Store Tests

```bash
# Run all tests
npm test

# Run store tests only
npm test -- --filter stores

# Watch mode
npm test -- --watch

# With coverage
npm run test:coverage
```

---

## Best Practices

### 1. Keep Stores Focused

Each store should manage a single domain:

```typescript
// Good: Focused store
export const useCartStore = defineStore('cart', {
  state: () => ({
    items: [],
    total: 0,
  }),
});

// Avoid: Mixed concerns
export const useAppStore = defineStore('app', {
  state: () => ({
    cartItems: [],
    user: null,
    settings: {},
    notifications: [],
  }),
});
```

### 2. Use Getters for Derived State

```typescript
// Good: Computed via getter
getters: {
  total: (state) => state.items.reduce((sum, item) => sum + item.price, 0),
  itemCount: (state) => state.items.length,
}

// Avoid: Storing computed values
state: () => ({
  items: [],
  total: 0,        // Redundant - can be computed
  itemCount: 0,    // Redundant - can be computed
}),
```

### 3. Handle Loading and Error States

```typescript
export const useDataStore = defineStore('data', {
  state: () => ({
    items: [],
    isLoading: false,
    error: null as string | null,
  }),

  actions: {
    async fetchItems() {
      this.isLoading = true;
      this.error = null;

      try {
        this.items = await $fetch('/api/items');
      } catch (err) {
        this.error = 'Failed to load items';
      } finally {
        this.isLoading = false;
      }
    },
  },
});
```

### 4. Type Your State

```typescript
import type { IItem, IFilter } from '../types';

interface State {
  items: IItem[];
  filters: IFilter;
  selectedId: string | null;
}

export const useItemStore = defineStore('items', {
  state: (): State => ({
    items: [],
    filters: { search: '', category: null },
    selectedId: null,
  }),
});
```

### 5. Use storeToRefs for Reactivity

```vue
<script setup lang="ts">
import { storeToRefs } from 'pinia';

const store = useAuthStore();

// Correct: Reactive references
const { user, isAuthenticated } = storeToRefs(store);

// Incorrect: Loses reactivity
const { user, isAuthenticated } = store;
</script>
```

### 6. Clear State on Logout

```typescript
actions: {
  logout() {
    // Clear all stores
    this.$reset();  // Built-in reset method

    // Or manually clear
    this.access = null;
    this.refresh = null;
    this.user = null;

    // Redirect
    const router = useRouter();
    router.push('/login');
  },
},
```

### 7. Avoid Direct State Mutation Outside Actions

```vue
<script setup lang="ts">
const store = useCartStore();

// Good: Use actions
store.addItem(newItem);
store.removeItem(itemId);

// Avoid: Direct mutation
store.items.push(newItem);  // Not recommended
store.items = [...store.items, newItem];  // Not recommended
</script>
```

---

## Troubleshooting

### Store Not Found

**Error:** `[pinia] useXxxStore() was called but no active Pinia found`

**Solutions:**
1. Ensure `@pinia/nuxt` is installed
2. Verify store is in layer's `stores/` directory
3. Check layer is included in `nuxt.config.ts` extends
4. Restart dev server

### Persistence Not Working

**Error:** State not restored after page refresh

**Solutions:**
1. Ensure `@pinia-plugin-persistedstate/nuxt` is installed
2. Add `persist: true` to store definition
3. Check browser localStorage/sessionStorage is accessible
4. Verify no errors in browser console

### Reactivity Lost

**Issue:** Store state changes don't update component

**Solutions:**
1. Use `storeToRefs()` for state/getters
2. Don't destructure store without storeToRefs
3. Ensure you're not reassigning refs directly

```vue
<script setup lang="ts">
import { storeToRefs } from 'pinia';

// Correct
const store = useAuthStore();
const { user } = storeToRefs(store);

// Wrong - loses reactivity
const { user } = useAuthStore();
</script>
```

### Circular Dependencies

**Error:** Maximum call stack exceeded

**Solutions:**
1. Don't import stores at module level
2. Access other stores inside actions only
3. Use lazy initialization patterns

```typescript
// Good: Access in action
actions: {
  doSomething() {
    const otherStore = useOtherStore();  // Inside action
    otherStore.someAction();
  },
}

// Avoid: Top-level access
const otherStore = useOtherStore();  // Outside store definition
export const useMyStore = defineStore('my', { ... });
```

### SSR Hydration Issues

**Error:** Hydration mismatch

**Solutions:**
1. Ensure persistent state matches server state
2. Use `onMounted` for client-only store initialization
3. Check for browser-only APIs in store logic

```vue
<script setup lang="ts">
const store = useMyStore();

// Client-only initialization
onMounted(() => {
  store.fetchClientData();
});
</script>
```

---

## Related Documentation

### Frontend Guides

- [Layers Architecture](./layers-architecture.md) - Understanding the layers system
- [Components Guide](./components.md) - CD Components reference
- [Internationalization](./internationalization.md) - i18n setup
- [Testing Guide](./testing.md) - Vitest patterns

### Architecture

- [Frontend Architecture](../architecture/frontend.md) - Complete frontend architecture
- [Authentication](../features/authentication.md) - Auth system documentation

### External Resources

- [Pinia Documentation](https://pinia.vuejs.org/)
- [Pinia Persisted State Plugin](https://prazdevs.github.io/pinia-plugin-persistedstate/)
- [Vue 3 Composition API](https://vuejs.org/guide/extras/composition-api-faq.html)
- [@pinia/nuxt Module](https://pinia.vuejs.org/ssr/nuxt.html)
