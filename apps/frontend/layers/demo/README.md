# Demo Layer

This layer is a **functional module example** that demonstrates how to organize a business domain in a layers architecture.

## Structure

```
layers/demo/
├── components/
│   └── Demo/            # Demo components
│       ├── button.vue
│       ├── datepickers.vue
│       ├── input.vue
│       ├── select.vue
│       └── time.vue
├── pages/
│   └── demo-dates.vue   # Demo pages
├── nuxt.config.ts       # Layer configuration
└── README.md            # This documentation
```

## Purpose

The **demo** layer is a concrete example of a **business layer** (or domain) that:

- Contains components specific to the "demo" domain
- Exposes pages accessible via routing
- Uses components from the **base** layer (CD)
- Can be easily enabled/disabled

## Use Cases

This layer serves as an example for creating your own business layers:

- **Blog**: Articles, categories, comments
- **Shop**: Products, cart, checkout
- **Auth**: Login, register, profile
- **Admin**: Dashboard, user management

## How to Create a New Layer

### 1. Create the structure

```bash
mkdir -p layers/my-feature/{components,pages,composables,stores}
```

### 2. Create the configuration

```typescript
// layers/my-feature/nuxt.config.ts
import { fileURLToPath } from "url";

export default defineNuxtConfig({
  // If you use CD components, extend the base layer
  extends: ["../base"],

  components: [
    {
      path: fileURLToPath(new URL("./components/MyFeature", import.meta.url)),
      // The MyFeature folder serves as prefix: Card.vue -> MyFeatureCard
    },
  ],
});
```

### 3. Add the layer to root config

```typescript
// nuxt.config.ts
export default defineNuxtConfig({
  extends: [
    "./layers/base",
    "./layers/demo",
    "./layers/my-feature", // <- New layer
  ],
});
```

## Configuration

### Enable/Disable the layer

```typescript
// nuxt.config.ts
const isDev = process.env.NODE_ENV === "development";

export default defineNuxtConfig({
  extends: [
    "./layers/base",
    isDev && "./layers/demo", // Active only in dev
  ].filter(Boolean), // Removes falsy values
});
```

## Component Example

```vue
<!-- layers/demo/components/Demo/button.vue -->
<template>
  <div class="space-y-4">
    <h2>Button Demo</h2>

    <!-- Uses CD components from base layer -->
    <CDButton label="Primary button" color="primary" />
    <CDButton label="Secondary button" color="secondary" />
  </div>
</template>

<script setup lang="ts">
// Base layer composables are available
const toast = useCustomToast();
</script>
```

## Layer Pages

Layer pages are automatically added to routing:

- `layers/demo/pages/demo-dates.vue` -> `/demo-dates`
- `layers/demo/pages/index.vue` -> `/demo` (if created)

## Dependencies

The demo layer:

- **Depends on the base layer** (for CD components)
- **Must not** depend on other business layers
- Can use global Pinia stores

## Best Practices

### DO

- Organize by logical business domain
- Use CD components from the base layer
- Document the layer with a README
- Name components explicitly

### AVOID

- Creating dependencies between business layers
- Duplicating components that should be in base
- Creating too many layers (prefer simplicity)

## Learn More

See the complete documentation in the project's main README and the reference article on layers.
