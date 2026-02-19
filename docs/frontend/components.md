# Frontend Components

This document provides comprehensive documentation for the CD (Custom Design) component library and Nuxt UI usage patterns in the frontend application.

## Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [CD Components](#cd-components)
  - [CDButton](#cdbutton)
  - [CDInput](#cdinput)
  - [CDSelect](#cdselect)
  - [CDSelectMenu](#cdselectmenu)
  - [CDDatePicker](#cddatepicker)
  - [CDTimePicker](#cdtimepicker)
  - [CDDateTimePicker](#cddatetimepicker)
  - [CDDateRangePicker](#cddaterangepicker)
  - [CDDateOrAgeInput](#cddateorageinput)
  - [CDToast](#cdtoast)
- [Composables](#composables)
  - [useCustomToast](#usecustomtoast)
- [Nuxt UI Components](#nuxt-ui-components)
- [Theming & Configuration](#theming--configuration)
- [Best Practices](#best-practices)
- [Troubleshooting](#troubleshooting)
- [Related Documentation](#related-documentation)

---

## Overview

The frontend uses a **Custom Design (CD) component library** built on top of Nuxt UI v4. These components provide:

- **Consistent styling** - Unified look and feel across the application
- **Type safety** - Full TypeScript support with defined prop interfaces
- **Accessibility** - Built on accessible Nuxt UI primitives
- **Dark mode** - Automatic theme switching support
- **Form integration** - Works seamlessly with UFormField for validation

### Key Principles

1. **CD First** - Always use `CD*` components when available before reaching for raw Nuxt UI components
2. **Composition API** - All components use Vue 3 Composition API with `<script setup>`
3. **v-model Support** - Form components support two-way binding
4. **Auto-imports** - Components are automatically available throughout the application

---

## Architecture

```
layers/base/components/CD/
├── Button.vue          # CDButton - Action buttons
├── Input.vue           # CDInput - Text input fields
├── Select.vue          # CDSelect - Dropdown select
├── SelectMenu.vue      # CDSelectMenu - Searchable select with advanced features
├── DatePicker.vue      # CDDatePicker - Single date selection
├── TimePicker.vue      # CDTimePicker - Time selection
├── DateTimePicker.vue  # CDDateTimePicker - Combined date and time
├── DateRangePicker.vue # CDDateRangePicker - Date range selection
├── DateOrAgeInput.vue  # CDDateOrAgeInput - Date or age input (DOB use case)
└── Toast.vue           # CDToast - Notification container
```

### Component Hierarchy

```
┌─────────────────────────────────────────────────────────────┐
│                    Application Layer                         │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌────────────────────────────────────────────────────────┐ │
│  │                   CD Components                         │ │
│  │  (Wrapper components with project-specific defaults)   │ │
│  │                                                         │ │
│  │  CDButton, CDInput, CDSelect, CDDatePicker, etc.       │ │
│  └────────────────────────────────────────────────────────┘ │
│                          │                                   │
│                          ▼                                   │
│  ┌────────────────────────────────────────────────────────┐ │
│  │                   Nuxt UI v4                            │ │
│  │  (UButton, UInput, USelect, UCalendar, etc.)           │ │
│  └────────────────────────────────────────────────────────┘ │
│                          │                                   │
│                          ▼                                   │
│  ┌────────────────────────────────────────────────────────┐ │
│  │                   Reka UI                               │ │
│  │  (Headless accessible primitives)                      │ │
│  └────────────────────────────────────────────────────────┘ │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## CD Components

### CDButton

A customized button component wrapping `UButton` with project-specific defaults.

#### Props

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `label` | `string` | - | Button text content |
| `type` | `'button' \| 'submit' \| 'reset'` | `'button'` | HTML button type |
| `size` | `'xs' \| 'sm' \| 'md' \| 'lg' \| 'xl'` | `'md'` | Button size |
| `color` | `'primary' \| 'neutral' \| 'secondary' \| 'success' \| 'info' \| 'warning' \| 'error'` | `'primary'` | Button color theme |
| `variant` | `'link' \| 'solid' \| 'outline' \| 'soft' \| 'ghost'` | `'solid'` | Button style variant |
| `icon` | `string` | - | Leading icon name (Iconify format) |
| `trailingIcon` | `string` | - | Trailing icon name |
| `disabled` | `boolean` | `false` | Disable button interactions |
| `loading` | `boolean` | `false` | Show loading spinner |
| `block` | `boolean` | `false` | Full-width button |
| `buttonClass` | `string` | - | Additional CSS classes |

#### Events

| Event | Payload | Description |
|-------|---------|-------------|
| `click` | - | Emitted when button is clicked |

#### Usage Examples

```vue
<template>
  <!-- Basic button -->
  <CDButton label="Save" @click="handleSave" />

  <!-- Submit button with loading state -->
  <CDButton
    label="Submit Form"
    type="submit"
    :loading="isSubmitting"
  />

  <!-- Destructive action with icon -->
  <CDButton
    label="Delete"
    color="error"
    icon="i-heroicons-trash"
    @click="handleDelete"
  />

  <!-- Outline variant -->
  <CDButton
    label="Cancel"
    color="neutral"
    variant="outline"
    @click="handleCancel"
  />

  <!-- Full-width button -->
  <CDButton label="Sign In" block />

  <!-- Button with slot content -->
  <CDButton color="success">
    <span>Custom Content</span>
  </CDButton>
</template>
```

---

### CDInput

A text input component with label support and form field integration.

#### Props

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `modelValue` | `string \| number` | `''` | Input value (v-model) |
| `label` | `string` | `''` | Field label |
| `type` | `string` | `'text'` | HTML input type (text, email, password, number, etc.) |
| `placeholder` | `string` | `''` | Placeholder text |
| `disabled` | `boolean` | `false` | Disable input |
| `required` | `boolean` | `false` | Mark field as required |
| `size` | `'xs' \| 'sm' \| 'md' \| 'lg' \| 'xl'` | `'md'` | Input size |
| `color` | `'primary' \| 'neutral' \| 'secondary' \| 'success' \| 'info' \| 'warning' \| 'error'` | `'primary'` | Color theme |
| `variant` | `'outline' \| 'none'` | `'outline'` | Input style |
| `leadingIcon` | `string` | - | Icon on the left |
| `trailingIcon` | `string` | - | Icon on the right |
| `min` | `number \| string` | - | Minimum value (for number inputs) |
| `max` | `number \| string` | - | Maximum value (for number inputs) |
| `step` | `number \| string` | - | Step increment (for number inputs) |
| `maxlength` | `number` | - | Maximum character length |
| `autocomplete` | `string` | - | Autocomplete attribute |
| `inputClass` | `string` | `''` | Additional CSS classes |

#### Events

| Event | Payload | Description |
|-------|---------|-------------|
| `update:modelValue` | `string \| number` | Emitted when value changes |

#### Usage Examples

```vue
<template>
  <!-- Basic text input -->
  <CDInput
    v-model="name"
    label="Full Name"
    placeholder="Enter your name"
    required
  />

  <!-- Email input with icon -->
  <CDInput
    v-model="email"
    type="email"
    label="Email Address"
    leading-icon="i-heroicons-envelope"
    autocomplete="email"
  />

  <!-- Password input -->
  <CDInput
    v-model="password"
    type="password"
    label="Password"
    leading-icon="i-heroicons-lock-closed"
    :maxlength="128"
  />

  <!-- Number input with constraints -->
  <CDInput
    v-model="quantity"
    type="number"
    label="Quantity"
    :min="1"
    :max="100"
    :step="1"
  />
</template>

<script setup lang="ts">
const name = ref('')
const email = ref('')
const password = ref('')
const quantity = ref(1)
</script>
```

---

### CDSelect

A basic dropdown select component with form field integration.

#### Props

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `modelValue` | `any` | - | Selected value (v-model) |
| `label` | `string` | `''` | Field label |
| `placeholder` | `string` | `'Select an option'` | Placeholder text |
| `items` | `Array<any>` | `[]` | Array of options |
| `disabled` | `boolean` | `false` | Disable select |
| `required` | `boolean` | `false` | Mark as required |
| `size` | `'xs' \| 'sm' \| 'md' \| 'lg' \| 'xl'` | `'md'` | Select size |
| `color` | `'primary' \| 'neutral' \| 'secondary' \| 'success' \| 'info' \| 'warning' \| 'error'` | `'primary'` | Color theme |
| `variant` | `'outline' \| 'soft' \| 'subtle' \| 'ghost' \| 'none'` | `'outline'` | Select style |
| `multiple` | `boolean` | `false` | Allow multiple selections |
| `trailingIcon` | `string` | - | Custom trailing icon |
| `loading` | `boolean` | `false` | Show loading state |
| `selectClass` | `string` | `''` | Additional CSS classes |

#### Usage Examples

```vue
<template>
  <!-- Simple select -->
  <CDSelect
    v-model="selectedCountry"
    label="Country"
    :items="countries"
  />

  <!-- Multiple select -->
  <CDSelect
    v-model="selectedTags"
    label="Tags"
    :items="availableTags"
    multiple
  />
</template>

<script setup lang="ts">
const selectedCountry = ref('')
const countries = [
  { label: 'United States', value: 'us' },
  { label: 'Canada', value: 'ca' },
  { label: 'United Kingdom', value: 'uk' },
]

const selectedTags = ref([])
const availableTags = [
  { label: 'Important', value: 'important' },
  { label: 'Urgent', value: 'urgent' },
  { label: 'Review', value: 'review' },
]
</script>
```

---

### CDSelectMenu

An advanced select component with search, clearable, and multiple selection features.

#### Props

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `modelValue` | `any` | - | Selected value(s) |
| `label` | `string` | `''` | Field label |
| `placeholder` | `string` | `'Select an option'` | Placeholder text |
| `options` | `Array<any>` | Required | Array of options |
| `disabled` | `boolean` | `false` | Disable component |
| `required` | `boolean` | `false` | Mark as required |
| `size` | `'xs' \| 'sm' \| 'md' \| 'lg' \| 'xl'` | `'md'` | Component size |
| `color` | `'primary' \| 'neutral' \| 'secondary' \| 'success' \| 'info' \| 'warning' \| 'error'` | `'primary'` | Color theme |
| `variant` | `'outline' \| 'soft' \| 'subtle' \| 'ghost' \| 'none'` | `'outline'` | Style variant |
| `searchable` | `boolean` | `false` | Enable search functionality |
| `clearable` | `boolean` | `false` | Allow clearing selection |
| `multiple` | `boolean` | `false` | Allow multiple selections |
| `trailingIcon` | `string` | - | Custom trailing icon |
| `loading` | `boolean` | `false` | Show loading state |

#### Usage Examples

```vue
<template>
  <!-- Searchable select -->
  <CDSelectMenu
    v-model="selectedUser"
    label="Assign To"
    :options="users"
    searchable
    clearable
    placeholder="Search users..."
  />

  <!-- Multi-select with search -->
  <CDSelectMenu
    v-model="selectedCategories"
    label="Categories"
    :options="categories"
    multiple
    searchable
    clearable
  />
</template>
```

---

### CDDatePicker

A date picker component using Vue3 DatePicker library.

#### Props

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `id` | `string` | Auto-generated | Unique identifier |
| `modelValue` | `string \| undefined \| null` | - | ISO date string (YYYY-MM-DD) |
| `label` | `string` | `''` | Field label |
| `error` | `string` | `''` | Error message to display |
| `requiredShow` | `boolean` | `false` | Show required asterisk |
| `color` | `'primary' \| 'neutral'` | `'primary'` | Color theme |
| `size` | `'sm' \| 'md' \| 'lg'` | `'lg'` | Picker size |
| `mode` | `'date' \| 'datetime'` | `'date'` | Selection mode |
| `disabled` | `boolean` | `false` | Disable picker |
| `clearable` | `boolean` | `true` | Allow clearing value |
| `placeholder` | `string` | `'Select a date'` | Placeholder text |
| `minDate` | `Date` | - | Minimum selectable date |
| `maxDate` | `Date` | - | Maximum selectable date |

#### Events

| Event | Payload | Description |
|-------|---------|-------------|
| `update:modelValue` | `string` | Date value changed |
| `change` | `string` | Date changed (after selection complete) |
| `blur` | - | Picker lost focus |
| `focus` | - | Picker received focus |
| `cleared` | - | Value was cleared |

#### Usage Examples

```vue
<template>
  <!-- Basic date picker -->
  <CDDatePicker
    v-model="birthDate"
    label="Date of Birth"
    :max-date="new Date()"
    required-show
  />

  <!-- Date picker with validation error -->
  <CDDatePicker
    v-model="eventDate"
    label="Event Date"
    :error="errors.eventDate"
    :min-date="new Date()"
  />
</template>

<script setup lang="ts">
const birthDate = ref<string | null>(null)
const eventDate = ref<string | null>(null)
const errors = reactive({ eventDate: '' })
</script>
```

---

### CDTimePicker

A time picker component for selecting hours and minutes.

#### Props

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `modelValue` | `string` | `''` | Time in HH:mm format |
| `compact` | `boolean` | `false` | Use compact width (128px) |

#### Events

| Event | Payload | Description |
|-------|---------|-------------|
| `update:modelValue` | `string` | Time value changed (HH:mm) |

#### Usage Examples

```vue
<template>
  <!-- Full-width time picker -->
  <CDTimePicker v-model="startTime" />

  <!-- Compact time picker -->
  <CDTimePicker v-model="endTime" compact />
</template>

<script setup lang="ts">
const startTime = ref('')
const endTime = ref('17:00')
</script>
```

---

### CDDateTimePicker

A combined date and time picker component.

#### Props

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `id` | `string` | Required | Unique identifier |
| `modelValue` | `string \| Date \| undefined \| null` | - | Date-time value |
| `label` | `string` | `''` | Field label |
| `error` | `string` | `''` | Error message |
| `requiredShow` | `boolean` | `false` | Show required asterisk |
| `disabled` | `boolean` | `false` | Disable picker |
| `clearable` | `boolean` | `true` | Allow clearing |
| `placeholder` | `string` | `'Select a date and time'` | Placeholder |
| `minDate` | `Date \| string` | - | Minimum date-time |
| `maxDate` | `Date \| string` | - | Maximum date-time |
| `is24` | `boolean` | `true` | Use 24-hour format |
| `timePickerInline` | `boolean` | `true` | Show time picker inline |
| `size` | `'sm' \| 'md' \| 'lg'` | `'lg'` | Picker size |

#### Usage Examples

```vue
<template>
  <CDDateTimePicker
    id="meeting-datetime"
    v-model="meetingDateTime"
    label="Meeting Time"
    :min-date="new Date()"
    required-show
  />
</template>

<script setup lang="ts">
const meetingDateTime = ref<string | null>(null)
</script>
```

---

### CDDateRangePicker

A date range picker for selecting start and end dates.

#### Props

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `id` | `string` | Required | Unique identifier |
| `modelValue` | `{ start: string; end: string } \| null` | `null` | Date range object |
| `label` | `string` | `''` | Field label |
| `error` | `string` | `''` | Error message |
| `requiredShow` | `boolean` | `false` | Show required asterisk |
| `color` | `'primary' \| 'neutral'` | `'primary'` | Color theme |
| `size` | `'sm' \| 'md' \| 'lg'` | `'lg'` | Picker size |
| `disabled` | `boolean` | `false` | Disable picker |
| `clearable` | `boolean` | `false` | Allow clearing |
| `placeholder` | `string` | `'Select a date range'` | Placeholder |
| `minDate` | `Date` | - | Minimum date |
| `maxDate` | `Date` | - | Maximum date |
| `shortcuts` | `boolean` | `true` | Show quick selection shortcuts |

#### Built-in Shortcuts

- **Today** - Current day only
- **Last 7 days** - Past week
- **Last 30 days** - Past month
- **This month** - Current calendar month

#### Usage Examples

```vue
<template>
  <CDDateRangePicker
    id="report-range"
    v-model="dateRange"
    label="Report Period"
    clearable
    :shortcuts="true"
  />
</template>

<script setup lang="ts">
interface DateRange {
  start: string
  end: string
}

const dateRange = ref<DateRange | null>(null)
</script>
```

---

### CDDateOrAgeInput

A specialized component for date of birth entry, allowing input via date picker or age.

#### Props

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `id` | `string` | Required | Unique identifier |
| `modelValue` | `Date \| string \| null \| undefined` | - | Date value |
| `label` | `string` | `'Date of birth'` | Field label |
| `datePlaceholder` | `string` | `'Select a date'` | Date picker placeholder |
| `agePlaceholder` | `string` | `'Enter age in years'` | Age input placeholder |
| `error` | `string` | `''` | Error message |
| `requiredShow` | `boolean` | `false` | Show required asterisk |
| `maxDate` | `Date` | `new Date()` | Maximum date (defaults to today) |
| `clearable` | `boolean` | `true` | Allow clearing value |

#### Features

- Toggle between date picker and age input modes
- Automatic age calculation from date
- Automatic date estimation from age (January 1st of birth year)
- Real-time display of calculated values

#### Usage Examples

```vue
<template>
  <CDDateOrAgeInput
    id="patient-dob"
    v-model="patientDob"
    label="Date of Birth"
    required-show
  />
</template>

<script setup lang="ts">
const patientDob = ref<string | null>(null)
</script>
```

---

### CDToast

A notification container component that displays toast messages. Works with the `useCustomToast` composable.

#### Features

- Fixed positioning (top-right corner)
- Animated enter/leave transitions
- Color-coded notifications (green, red, yellow, blue)
- Manual dismissal via close button
- Auto-dismissal after timeout

#### Usage

The `CDToast` component should be added once in your app's root layout:

```vue
<!-- layouts/default.vue -->
<template>
  <div>
    <NuxtPage />
    <CDToast />
  </div>
</template>
```

---

## Composables

### useCustomToast

A composable for managing toast notifications throughout the application.

#### API

```typescript
interface Toast {
  id: string
  title: string
  description?: string
  color?: 'green' | 'red' | 'yellow' | 'blue'
  duration?: number
}

const { toasts, add, remove } = useCustomToast()
```

#### Methods

| Method | Arguments | Description |
|--------|-----------|-------------|
| `add` | `Omit<Toast, 'id'>` | Add a new toast notification |
| `remove` | `id: string` | Remove a toast by ID |

#### Usage Examples

```vue
<script setup lang="ts">
const toast = useCustomToast()

// Success notification
const handleSuccess = () => {
  toast.add({
    title: 'Success!',
    description: 'Your changes have been saved.',
    color: 'green',
  })
}

// Error notification
const handleError = () => {
  toast.add({
    title: 'Error',
    description: 'Something went wrong. Please try again.',
    color: 'red',
    duration: 5000, // 5 seconds
  })
}

// Warning notification
const handleWarning = () => {
  toast.add({
    title: 'Warning',
    description: 'This action cannot be undone.',
    color: 'yellow',
  })
}

// Info notification
const handleInfo = () => {
  toast.add({
    title: 'Info',
    description: 'New features are available.',
    color: 'blue',
  })
}
</script>
```

---

## Nuxt UI Components

CD components are built on top of Nuxt UI v4. When CD components don't meet your needs, you can use Nuxt UI components directly.

### Commonly Used Nuxt UI Components

| Component | Description | When to Use |
|-----------|-------------|-------------|
| `UButton` | Base button component | When CDButton doesn't fit your needs |
| `UInput` | Base input component | For custom input layouts |
| `USelect` | Basic select | Simple dropdowns |
| `USelectMenu` | Advanced select | Searchable, async loading |
| `UFormField` | Form field wrapper | Labels, errors, help text |
| `UModal` | Modal dialog | Dialogs, confirmations |
| `UCard` | Card container | Content grouping |
| `UTable` | Data table | Tabular data display |
| `UPopover` | Popover container | Tooltips, dropdowns |
| `UCalendar` | Calendar picker | Custom date interfaces |
| `UIcon` | Icon component | Icons throughout UI |

### Nuxt UI Resources

- [Nuxt UI v4 Documentation](https://ui.nuxt.com/docs)
- [Component List](https://ui.nuxt.com/components)
- [Theming Guide](https://ui.nuxt.com/getting-started/theme)

---

## Theming & Configuration

### App Configuration

Colors and theme settings are configured in `app.config.ts`:

```typescript
export default defineAppConfig({
  ui: {
    primary: "redtest",
    gray: "cool",
    colors: {
      primary: "redtest",
      neutral: "slate",
      secondary: "blue",
      success: "green",
      info: "sky",
      warning: "amber",
      error: "red",
    },
    // Component-specific overrides
    input: {
      placeholder: "placeholder-gray-400 dark:placeholder-gray-500",
      color: {
        gray: {
          outline: "bg-primary-50 ring-primary-500 text-gray-900 dark:text-white",
        },
      },
    },
  },
})
```

### Semantic Colors

| Color | Purpose | Usage |
|-------|---------|-------|
| `primary` | Main brand color | Primary actions, links, focus states |
| `neutral` | Neutral gray | Backgrounds, borders, secondary text |
| `secondary` | Secondary brand | Alternative actions, accents |
| `success` | Positive feedback | Success messages, confirmations |
| `info` | Information | Helpful tips, neutral notifications |
| `warning` | Caution | Warning messages, important notices |
| `error` | Negative feedback | Errors, destructive actions |

### Dark Mode

Dark mode is automatically supported through Nuxt UI and Tailwind CSS:

```vue
<template>
  <!-- DarkMode toggle component -->
  <DarkMode />
</template>
```

Access current color mode:

```vue
<script setup lang="ts">
const colorMode = useColorMode()
const isDark = computed(() => colorMode.value === 'dark')
</script>
```

---

## Best Practices

### 1. Always Use CD Components First

```vue
<!-- Correct -->
<CDButton label="Save" @click="save" />

<!-- Avoid (unless CD doesn't meet your needs) -->
<UButton label="Save" @click="save" />
```

### 2. Use v-model for Form Inputs

```vue
<!-- Correct -->
<CDInput v-model="email" label="Email" />

<!-- Avoid -->
<CDInput :model-value="email" @update:model-value="email = $event" />
```

### 3. Leverage TypeScript

```vue
<script setup lang="ts">
interface FormData {
  email: string
  password: string
}

const form = reactive<FormData>({
  email: '',
  password: '',
})
</script>
```

### 4. Handle Loading States

```vue
<template>
  <CDButton
    label="Submit"
    :loading="isLoading"
    :disabled="isLoading"
    @click="submit"
  />
</template>
```

### 5. Show Form Errors Inline

```vue
<template>
  <CDInput
    v-model="email"
    label="Email"
    :color="errors.email ? 'error' : 'primary'"
  />
  <p v-if="errors.email" class="text-sm text-red-500">{{ errors.email }}</p>
</template>
```

### 6. Use Toast for Feedback

```vue
<script setup lang="ts">
const toast = useCustomToast()

const save = async () => {
  try {
    await api.save(data)
    toast.add({ title: 'Saved!', color: 'green' })
  } catch (error) {
    toast.add({ title: 'Error saving', color: 'red' })
  }
}
</script>
```

---

## Troubleshooting

### Component Not Found

**Error:** `Component 'CDButton' not found`

**Solution:** Ensure the base layer is properly configured in `nuxt.config.ts`:

```typescript
export default defineNuxtConfig({
  extends: ['./layers/base'],
})
```

### Icons Not Displaying

**Error:** Icons appear as empty boxes or text

**Solution:** Install and configure the icon library:

```bash
npm install @iconify/vue
```

Use Iconify format for icons:

```vue
<CDButton icon="i-heroicons-check" />
```

### Date Picker Not Working

**Error:** DatePicker shows errors or doesn't open

**Solution:** Ensure the vue-datepicker dependency is installed:

```bash
npm install @vuepic/vue-datepicker
```

### Dark Mode Flicker

**Issue:** Flash of wrong theme on page load

**Solution:** Configure color mode in `nuxt.config.ts`:

```typescript
export default defineNuxtConfig({
  colorMode: {
    preference: 'system',
    fallback: 'light',
  },
})
```

### Toast Not Appearing

**Issue:** Toasts don't show when calling `toast.add()`

**Solution:** Ensure `<CDToast />` is included in your layout:

```vue
<!-- layouts/default.vue -->
<template>
  <div>
    <slot />
    <CDToast />
  </div>
</template>
```

---

## Related Documentation

- [Layers Architecture](./layers-architecture.md) - Understanding the layers system
- [State Management](./state-management.md) - Pinia stores and patterns
- [Internationalization](./internationalization.md) - i18n setup and usage
- [Frontend Architecture](../architecture/frontend.md) - Overall frontend design

### External Resources

- [Nuxt UI v4 Documentation](https://ui.nuxt.com/docs)
- [Vue 3 Composition API](https://vuejs.org/guide/extras/composition-api-faq.html)
- [Tailwind CSS v4](https://tailwindcss.com/docs)
- [Vue Datepicker](https://vue3datepicker.com/)
- [Iconify Icons](https://icon-sets.iconify.design/)
