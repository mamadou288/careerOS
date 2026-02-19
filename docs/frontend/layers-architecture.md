# Nuxt Layers Architecture

This document provides comprehensive documentation for the Nuxt layers architecture system used in the frontend application, covering layer creation, configuration, organization patterns, and best practices.

## Table of Contents

- [Overview](#overview)
- [Architecture Diagram](#architecture-diagram)
- [Core Concepts](#core-concepts)
- [Available Layers](#available-layers)
- [Layer Configuration](#layer-configuration)
- [Creating a New Layer](#creating-a-new-layer)
- [Layer Dependencies](#layer-dependencies)
- [Component Naming Conventions](#component-naming-conventions)
- [Auto-Imports](#auto-imports)
- [Path Aliases](#path-aliases)
- [Conditional Layers](#conditional-layers)
- [Testing Layers](#testing-layers)
- [Best Practices](#best-practices)
- [Troubleshooting](#troubleshooting)
- [Related Documentation](#related-documentation)

---

## Overview

The Nuxt layers architecture organizes code by **business domain** rather than by file type. This approach provides:

- **Modular Organization** - Self-contained feature modules
- **Clear Boundaries** - Explicit dependencies between domains
- **Easy Feature Toggling** - Enable/disable entire features
- **Reduced Git Conflicts** - Team members work in isolated domains
- **Better Maintainability** - Smaller, focused modules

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
├── layouts/              # Domain layouts
└── nuxt.config.ts        # Layer configuration
```

Each layer can contain any combination of these directories - only include what the layer needs.

---

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                      Nuxt Layers Architecture                        │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌─────────────────────────────────────────────────────────────┐    │
│  │                    Main Nuxt Config                          │    │
│  │                    nuxt.config.ts                            │    │
│  │                                                              │    │
│  │  extends: [                                                  │    │
│  │    './layers/base',   ← Infrastructure (first)              │    │
│  │    './layers/site',   ← Core Layout                         │    │
│  │    './layers/auth',   ← Authentication                      │    │
│  │    './layers/demo',   ← Examples (can disable)              │    │
│  │  ]                                                           │    │
│  └─────────────────────────────────────────────────────────────┘    │
│                              │                                       │
│           ┌──────────────────┼──────────────────┐                   │
│           ▼                  ▼                  ▼                   │
│  ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐       │
│  │   Base Layer    │ │   Site Layer    │ │   Auth Layer    │       │
│  ├─────────────────┤ ├─────────────────┤ ├─────────────────┤       │
│  │ CD Components   │ │ Layouts         │ │ Login Page      │       │
│  │ Composables     │ │ Navbar          │ │ Register Page   │       │
│  │ Plugins         │ │ Sidebar         │ │ Auth Store      │       │
│  │ Types           │ │                 │ │ Auth Middleware │       │
│  └─────────────────┘ └─────────────────┘ └─────────────────┘       │
│         ▲                    ▲                  ▲                   │
│         │                    │                  │                   │
│         └────────────────────┴──────────────────┘                   │
│                              │                                       │
│                    All layers can use base                          │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Core Concepts

### Layer Hierarchy

Layers are loaded in order, with earlier layers providing foundations for later ones:

| Order | Layer | Purpose |
|-------|-------|---------|
| 1 | `base` | Infrastructure - CD components, utilities, plugins |
| 2 | `site` | Core layout - Navbar, sidebar, default layout |
| 3 | `auth` | Authentication - Login, register, auth stores |
| 4 | `demo` | Examples - Demonstration pages and components |

### Layer Independence

Each layer should be as independent as possible:

- **Base layer** - Must not depend on any other layer
- **Business layers** - Can depend on base and each other
- **Demo layer** - Depends on all layers for demonstrations

### What Goes in Each Layer?

| Content Type | Where It Goes |
|--------------|---------------|
| Shared UI components | `base` layer |
| Global utilities | `base` layer |
| Common types | `base` layer |
| Layout components | `site` layer |
| Navigation | `site` layer |
| Feature-specific components | Feature layer |
| Feature pages | Feature layer |
| Feature stores | Feature layer |
| Feature middleware | Feature layer |

---

## Available Layers

### Base Layer (`layers/base/`)

The **infrastructure layer** providing shared functionality across all domains.

**Structure:**

```
layers/base/
├── components/
│   └── CD/                  # Custom Design components
│       ├── Button.vue
│       ├── Input.vue
│       ├── Select.vue
│       ├── DatePicker.vue
│       ├── TimePicker.vue
│       ├── DateTimePicker.vue
│       ├── DateRangePicker.vue
│       └── Toast.vue
├── composables/
│   └── useCustomToast.ts    # Toast notification composable
├── plugins/
│   └── apiData.ts           # API data utilities
├── nuxt.config.ts
└── README.md
```

**Available CD Components:**

| Component | Purpose | Base Component |
|-----------|---------|----------------|
| `<CDButton>` | Action buttons | Nuxt UI UButton |
| `<CDInput>` | Text input fields | Nuxt UI UInput |
| `<CDSelect>` | Dropdown selections | Nuxt UI USelect |
| `<CDDatePicker>` | Date selection | VueDatePicker |
| `<CDTimePicker>` | Time selection | VueDatePicker |
| `<CDDateTimePicker>` | Date and time | VueDatePicker |
| `<CDDateRangePicker>` | Date range | VueDatePicker |
| `<CDToast>` | Notification display | Custom |

**Available Composables:**

| Composable | Purpose |
|------------|---------|
| `useCustomToast()` | Toast notification management |

### Site Layer (`layers/site/`)

The **layout layer** providing core application structure.

**Structure:**

```
layers/site/
├── components/
│   └── Site/
│       ├── Navbar.vue       # Top navigation bar
│       └── Sidebar.vue      # Side navigation panel
├── layouts/
│   └── default.vue          # Default application layout
├── nuxt.config.ts
└── README.md
```

**Components:**

| Component | Purpose |
|-----------|---------|
| `<SiteNavbar>` | Top navigation bar with logo and actions |
| `<SiteSidebar>` | Side navigation with links |

**Layouts:**

| Layout | Purpose |
|--------|---------|
| `default.vue` | Main layout with navbar, sidebar, and content area |

### Auth Layer (`layers/auth/`)

The **authentication domain** with complete auth flows.

**Structure:**

```
layers/auth/
├── components/
│   └── Auth/
│       └── PasswordInput.vue   # Password field with visibility toggle
├── composables/
│   └── useAuth.ts              # Authentication API operations
├── middleware/
│   └── auth.ts                 # Route protection middleware
├── pages/
│   ├── login.vue               # Login page
│   ├── register.vue            # Registration page
│   └── forgot-password.vue     # Password reset page
├── stores/
│   └── auth.ts                 # Authentication Pinia store
├── types/
│   └── IUsers.ts               # User type definitions
├── nuxt.config.ts
└── README.md
```

**Pages:**

| Page | Route | Purpose |
|------|-------|---------|
| `login.vue` | `/login` | User login form |
| `register.vue` | `/register` | User registration |
| `forgot-password.vue` | `/forgot-password` | Password reset request |

**Stores:**

| Store | Purpose |
|-------|---------|
| `useAuthStore()` | Authentication state (tokens, user, organization) |

**Composables:**

| Composable | Purpose |
|------------|---------|
| `useAuth()` | Login, logout, register, password reset |

**Middleware:**

| Middleware | Purpose |
|------------|---------|
| `auth.ts` | Redirect unauthenticated users to login |

### Demo Layer (`layers/demo/`)

The **examples layer** for demonstration and testing.

**Structure:**

```
layers/demo/
├── components/
│   └── Demo/
│       ├── DarkMode.vue
│       ├── LayersExample.vue
│       ├── button.vue
│       ├── datepickers.vue
│       ├── input.vue
│       ├── select.vue
│       └── time.vue
├── pages/
│   ├── demo-components.vue    # Component showcase
│   └── demo-dates.vue         # Date picker demonstrations
├── nuxt.config.ts
└── README.md
```

**Note:** This layer can be conditionally disabled in production.

---

## Layer Configuration

### Main Configuration

Layers are registered in the main `nuxt.config.ts`:

```typescript
// nuxt.config.ts
export default defineNuxtConfig({
  compatibilityDate: "2024-11-01",
  devtools: { enabled: true },

  modules: ["@nuxt/ui"],

  css: ["~/assets/css/main.css"],

  // Layers configuration (order matters: base first)
  extends: [
    "./layers/base",   // Base layer: CD components, composables, plugins
    "./layers/site",   // Site layer: layout, navbar, sidebar
    "./layers/auth",   // Auth layer: authentication, stores, user types
    "./layers/demo",   // Demo layer: examples (can be disabled)
  ],

  build: {
    transpile: [
      "@vuepic/vue-datepicker",
    ],
  },

  runtimeConfig: {
    public: {
      baseUrl: process.env.BASE_URL,
    },
  },
});
```

### Layer Internal Configuration

Each layer has its own `nuxt.config.ts`:

```typescript
// layers/auth/nuxt.config.ts
export default defineNuxtConfig({
  // Auto-register components with prefix
  components: {
    dirs: [{ path: 'components', pathPrefix: true }],
  },
});
```

### Component Path Prefix

The `pathPrefix: true` option creates component prefixes based on directory names:

```
layers/auth/components/Auth/PasswordInput.vue → <AuthPasswordInput>
layers/base/components/CD/Button.vue → <CDButton>
layers/site/components/Site/Navbar.vue → <SiteNavbar>
```

---

## Creating a New Layer

### Step 1: Create Layer Structure

```bash
# Using Nuxi CLI
npx nuxi layer my-feature

# Move to layers directory
mv my-feature layers/my-feature
```

Or manually create the structure:

```bash
mkdir -p layers/my-feature/components/MyFeature
mkdir -p layers/my-feature/pages
mkdir -p layers/my-feature/composables
mkdir -p layers/my-feature/stores
mkdir -p layers/my-feature/types
```

### Step 2: Create Layer Configuration

```typescript
// layers/my-feature/nuxt.config.ts
export default defineNuxtConfig({
  // Auto-register components with prefix
  components: {
    dirs: [{ path: 'components', pathPrefix: true }],
  },
});
```

### Step 3: Add Layer to Main Config

```typescript
// nuxt.config.ts
export default defineNuxtConfig({
  extends: [
    './layers/base',
    './layers/site',
    './layers/auth',
    './layers/my-feature',  // Add new layer
    './layers/demo',        // Demo should be last
  ],
});
```

### Step 4: Create Layer README

```markdown
# My Feature Layer

This layer contains the my-feature functionality.

## Structure

\`\`\`
layers/my-feature/
├── components/
│   └── MyFeature/       # Feature-specific components
├── pages/               # Feature pages
├── composables/         # Feature composables
├── stores/              # Feature Pinia stores
├── types/               # Feature TypeScript types
├── nuxt.config.ts       # Layer configuration
└── README.md            # This documentation
\`\`\`

## Dependencies

This layer depends on the `base` layer for:
- CD (Custom Design) components
- Base composables
```

### Step 5: Add Components

```vue
<!-- layers/my-feature/components/MyFeature/Card.vue -->
<template>
  <div class="p-4 bg-white dark:bg-gray-800 rounded-lg shadow">
    <h3 class="text-lg font-medium">{{ title }}</h3>
    <p class="text-gray-600 dark:text-gray-400">
      <slot />
    </p>
  </div>
</template>

<script setup lang="ts">
interface Props {
  title: string;
}

defineProps<Props>();
</script>
```

Component is now available as `<MyFeatureCard>` throughout the app.

---

## Layer Dependencies

### Dependency Declaration

Layers can explicitly declare dependencies:

```typescript
// layers/my-feature/nuxt.config.ts
export default defineNuxtConfig({
  // This layer depends on base
  extends: ['../base'],

  components: {
    dirs: [{ path: 'components', pathPrefix: true }],
  },
});
```

### Dependency Matrix

| Layer | Depends On |
|-------|------------|
| `base` | None (must be independent) |
| `site` | `base` |
| `auth` | `base` |
| `demo` | `base`, `site`, `auth` |
| `(feature)` | `base`, optionally others |

### Best Practice: Minimal Dependencies

Keep dependencies minimal:

```typescript
// Good: Only depend on what you need
extends: ['../base']

// Avoid: Depending on unrelated layers
extends: ['../base', '../auth', '../site', '../other']
```

---

## Component Naming Conventions

### Prefixes by Layer

| Layer | Prefix | Examples |
|-------|--------|----------|
| `base` | `CD` | `CDButton`, `CDInput`, `CDSelect` |
| `site` | `Site` | `SiteNavbar`, `SiteSidebar` |
| `auth` | `Auth` | `AuthPasswordInput`, `AuthLoginForm` |
| `demo` | `Demo` | `DemoButton`, `DemoDatepickers` |
| `(feature)` | `FeatureName` | `ShopCart`, `BlogPost` |

### Directory Structure

Components should be organized in prefixed directories:

```
layers/shop/components/
└── Shop/                 # Prefix directory
    ├── Cart.vue          → <ShopCart>
    ├── ProductCard.vue   → <ShopProductCard>
    └── Checkout.vue      → <ShopCheckout>
```

### Component vs. Composable Naming

| Type | Pattern | Example |
|------|---------|---------|
| Component | `Prefix + Name` | `<ShopCart>` |
| Composable | `use + Feature + Name` | `useShopCart()` |
| Store | `use + Feature + Store` | `useShopStore()` |
| Type | `I + Name` | `IProduct`, `ICart` |

---

## Auto-Imports

### What Gets Auto-Imported?

| Directory | Auto-Import Scope |
|-----------|-------------------|
| `components/` | Global (available everywhere) |
| `composables/` | Global |
| `stores/` | Global (via Pinia) |
| `utils/` | Global |
| `types/` | Manual import required |

### Composables Auto-Import

```typescript
// layers/my-feature/composables/useMyFeature.ts
export const useMyFeature = () => {
  const items = ref<Item[]>([]);
  const isLoading = ref(false);

  const fetchItems = async () => {
    isLoading.value = true;
    // ...
  };

  return {
    items,
    isLoading,
    fetchItems,
  };
};
```

Usage (auto-imported):

```vue
<script setup lang="ts">
// No import needed!
const { items, isLoading, fetchItems } = useMyFeature();
</script>
```

### Type Imports

Types require explicit imports:

```typescript
// layers/my-feature/types/IItem.ts
export interface IItem {
  id: string;
  name: string;
  price: number;
}
```

```vue
<script setup lang="ts">
import type { IItem } from '~/layers/my-feature/types/IItem';

const items = ref<IItem[]>([]);
</script>
```

---

## Path Aliases

### Recommended Aliases

Configure aliases in the main `nuxt.config.ts`:

```typescript
import { resolve } from 'path';

export default defineNuxtConfig({
  alias: {
    '#base': resolve(__dirname, 'layers/base'),
    '#site': resolve(__dirname, 'layers/site'),
    '#auth': resolve(__dirname, 'layers/auth'),
    '#demo': resolve(__dirname, 'layers/demo'),
  },
});
```

### Using Aliases

```typescript
// Instead of:
import { IUser } from '~/layers/auth/types/IUsers';

// Use:
import { IUser } from '#auth/types/IUsers';
```

### Default Nuxt Aliases

| Alias | Path |
|-------|------|
| `~` or `@` | Project root |
| `~~` or `@@` | Project root |
| `assets/` | Project assets |
| `public/` | Public directory |

---

## Conditional Layers

### Environment-Based Loading

Enable/disable layers based on environment:

```typescript
// nuxt.config.ts
const isDev = process.env.NODE_ENV === 'development';

export default defineNuxtConfig({
  extends: [
    './layers/base',
    './layers/site',
    './layers/auth',
    isDev && './layers/demo',  // Only in development
  ].filter(Boolean),
});
```

### Feature Flag Loading

```typescript
// nuxt.config.ts
const enableShop = process.env.FEATURE_SHOP === 'true';

export default defineNuxtConfig({
  extends: [
    './layers/base',
    './layers/site',
    './layers/auth',
    enableShop && './layers/shop',
  ].filter(Boolean),
});
```

---

## Testing Layers

### Test File Location

Tests are co-located with source files:

```
layers/auth/
├── pages/
│   ├── login.vue
│   └── login.spec.ts        # Page tests
├── stores/
│   ├── auth.ts
│   └── auth.spec.ts         # Store tests
└── composables/
    ├── useAuth.ts
    └── useAuth.spec.ts      # Composable tests
```

### Testing Layer Components

```typescript
import { mount } from '@vue/test-utils';
import { describe, it, expect, beforeEach } from 'vitest';
import MyFeatureCard from '~/layers/my-feature/components/MyFeature/Card.vue';

describe('MyFeatureCard', () => {
  let wrapper;

  beforeEach(() => {
    wrapper = mount(MyFeatureCard, {
      props: {
        title: 'Test Title',
      },
      slots: {
        default: 'Content here',
      },
    });
  });

  it('renders the title', () => {
    expect(wrapper.text()).toContain('Test Title');
  });

  it('renders slot content', () => {
    expect(wrapper.text()).toContain('Content here');
  });
});
```

### Testing Layer Stores

```typescript
import { setActivePinia, createPinia } from 'pinia';
import { describe, it, expect, beforeEach } from 'vitest';
import { useMyFeatureStore } from '~/layers/my-feature/stores/myFeature';

describe('MyFeatureStore', () => {
  beforeEach(() => {
    setActivePinia(createPinia());
  });

  it('initializes with empty items', () => {
    const store = useMyFeatureStore();
    expect(store.items).toEqual([]);
  });
});
```

### Running Layer Tests

```bash
# Run all tests
npm test

# Run tests for a specific layer
npm test -- --filter layers/my-feature

# Watch mode
npm run test -- --watch
```

---

## Best Practices

### Layer Organization

| Practice | Description |
|----------|-------------|
| **Single Responsibility** | Each layer should have one clear purpose |
| **Minimal Dependencies** | Only depend on layers you actually need |
| **Base Independence** | Base layer must not depend on other layers |
| **Consistent Naming** | Use layer prefix for all components |
| **README Documentation** | Every layer should have a README.md |

### When to Create a New Layer

**DO create a layer for:**

- New business domain (shop, blog, admin)
- Self-contained feature with multiple components
- Feature that might be disabled/enabled
- Feature with its own pages, stores, and types

**DON'T create a layer for:**

- Single utility function (use base layer)
- Single component (use appropriate existing layer)
- Cross-cutting concerns (use base layer)
- UI-only changes (use site layer)

### Layer Checklist

When creating a new layer, ensure:

- [ ] Layer has its own `nuxt.config.ts`
- [ ] Components are in prefixed directory
- [ ] Layer is added to main `nuxt.config.ts`
- [ ] README.md documents the layer
- [ ] Tests are co-located with source files
- [ ] Dependencies are minimal and explicit

### Code Organization Within Layers

```
layers/my-feature/
├── components/
│   └── MyFeature/           # All components in prefixed directory
│       ├── index.ts         # Optional barrel export
│       ├── List.vue
│       ├── Item.vue
│       └── Form.vue
├── composables/
│   ├── useMyFeature.ts      # Main composable
│   └── useMyFeatureApi.ts   # API-specific composable
├── stores/
│   └── myFeature.ts         # Single store file
├── types/
│   └── index.ts             # All types exported from index
└── pages/
    ├── my-feature/
    │   ├── index.vue        # /my-feature
    │   └── [id].vue         # /my-feature/:id
    └── my-feature.vue       # Layout wrapper (optional)
```

---

## Troubleshooting

### Common Issues

**Component not found:**

```
[Vue warn]: Failed to resolve component: MyFeatureCard
```

**Solutions:**
1. Verify component is in correctly prefixed directory
2. Check `nuxt.config.ts` has `pathPrefix: true`
3. Ensure layer is listed in main config's `extends`
4. Restart dev server: `npm run dev`

**Composable not auto-imported:**

```
ReferenceError: useMyFeature is not defined
```

**Solutions:**
1. Verify composable is in `composables/` directory
2. Export is named export (not default)
3. Restart dev server

**Layer order issues:**

```
Error: Cannot read property of undefined
```

**Solutions:**
1. Base layer must be first in `extends`
2. Dependent layers must come after their dependencies
3. Check circular dependency issues

**Type not found:**

```
Cannot find name 'IMyType'
```

**Solutions:**
1. Types require explicit import
2. Use: `import type { IMyType } from '~/layers/my-feature/types'`
3. Or configure type auto-imports in layer config

### Debug Commands

```bash
# Check layer registration
npx nuxi info

# Clear Nuxt cache
rm -rf .nuxt

# Rebuild
npm run build

# Check TypeScript
npx nuxi typecheck
```

### Verification Commands

```bash
# Verify layer structure
ls -la layers/my-feature/

# Check component registration
grep -r "extends" nuxt.config.ts

# Test development server
npx nuxi dev
```

---

## Related Documentation

### Architecture

- [Frontend Architecture](../architecture/frontend.md) - Complete frontend architecture overview
- [System Architecture Overview](../architecture/overview.md) - High-level system design

### Frontend Guides

- [Components Guide](./components.md) - CD Components reference
- [State Management](./state-management.md) - Pinia patterns
- [Internationalization](./internationalization.md) - i18n setup
- [Testing Guide](./testing.md) - Vitest patterns

### Layer-Specific Documentation

- [Base Layer README](../../apps/frontend/layers/base/README.md)
- [Site Layer README](../../apps/frontend/layers/site/README.md)
- [Auth Layer README](../../apps/frontend/layers/auth/README.md)
- [Demo Layer README](../../apps/frontend/layers/demo/README.md)

### External Resources

- [Nuxt Layers Documentation](https://nuxt.com/docs/getting-started/layers)
- [Authoring Nuxt Layers](https://nuxt.com/docs/guide/going-further/layers)
- [Modular Site Architecture with Nuxt Layers](https://davestewart.co.uk/blog/nuxt-layers/)
