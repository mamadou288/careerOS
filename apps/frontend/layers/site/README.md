# Site Layer

This layer contains the base site structure with layout, navbar, and sidebar.

## Structure

```
site/
├── components/
│   └── Site/           # Site-specific components
│       ├── Navbar.vue  # Main navigation bar
│       └── Sidebar.vue # Side navigation bar
├── layouts/
│   └── default.vue    # Default layout with navbar and sidebar
├── composables/       # Site-specific composables
├── nuxt.config.ts     # Layer configuration
└── README.md          # This documentation
```

## Components

### SiteNavbar
Fixed navigation bar at the top of the page with:
- Site logo/title
- Actions (e.g., DarkMode)

### SiteSidebar
Fixed side navigation bar with:
- Navigation links
- Active styles for current page
- Dark mode support

## Layout

### default.vue
Default layout that provides:
- Fixed navbar at top
- Fixed sidebar on left (width: 256px / 64 in Tailwind)
- Main content area with padding
- Dark mode support

## Dependencies

This layer depends on the `base` layer for:
- CD (Custom Design) components
- Base composables

## Usage

To use the default layout in a page:

```vue
<script setup lang="ts">
// The default.vue layout will be automatically used
// No additional configuration needed
</script>

<template>
  <div>
    <!-- Your content here -->
  </div>
</template>
```

To use another layout or no layout, use `definePageMeta`:

```vue
<script setup lang="ts">
definePageMeta({
  layout: false, // No layout
  // or
  layout: 'other-layout', // Other custom layout
});
</script>
```
