# Base Layer

This layer contains all the base and shared functionalities of the project.

## Structure

```
layers/base/
├── components/
│   └── CD/              # Custom Design Components (CDButton, CDInput, etc.)
├── composables/         # Reusable composables (useCustomToast, etc.)
├── types/              # Common TypeScript types
├── utils/              # Utility functions
├── nuxt.config.ts      # Layer configuration
└── README.md           # This documentation
```

## Purpose

The **base** layer provides the foundational infrastructure for all other layers and the main application:

- **CD Components**: Custom component library based on Nuxt UI
- **Composables**: Reusable functions (toasts, utilities, etc.)
- **Types**: Shared TypeScript interfaces and types
- **Utils**: Utility functions (formatting, validation, etc.)

## Best Practices

### When to add something to the base layer?

**DO ADD**:

- UI components reusable across multiple layers
- Composables used by multiple features
- Types shared between multiple modules
- Global utilities

**AVOID**:

- Domain-specific business logic
- Components used in only one layer
- Types specific to a single feature

### CD Components Organization

All components in the `CD/` folder are:

- Automatically imported globally
- Prefixed with `CD` (e.g., `<CDButton>`)
- Available in all layers and pages

### Composables

Base layer composables:

- Are auto-imported throughout the application
- Should be generic and reusable
- Examples: `useCustomToast`, `useApi`, `useFormatter`

## Usage Examples

### From another layer

```vue
<template>
  <div>
    <!-- CD components are available everywhere -->
    <CDButton label="Save" @click="handleSave" />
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

## Dependencies

The base layer:

- **Must not depend on any other layer**
- Can use Nuxt modules (Nuxt UI, Pinia, etc.)
- Serves as the foundation for other layers

## Resources

- [Nuxt Layers Documentation](https://nuxt.com/docs/getting-started/layers)
- [Layers Architecture - Full Article](https://davestewart.co.uk/blog/nuxt-layers/)
