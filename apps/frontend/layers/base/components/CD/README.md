# CD Components (Custom Design)

Custom template components based on Nuxt UI v4 and third-party libraries.

## Color Configuration

Semantic colors used by CD components are defined in `app.config.ts`:

```typescript
export default defineAppConfig({
  ui: {
    colors: {
      primary: "redtest", // Custom primary color
      neutral: "slate", // Neutral color (gray)
      secondary: "blue", // Secondary color
      success: "green", // Success
      info: "sky", // Information
      warning: "amber", // Warning
      error: "red", // Error
    },
  },
});
```

These colors are automatically applied to all Nuxt UI components (buttons, inputs, etc.).

> **Note**: Colors reference native Tailwind CSS palettes (red, green, blue, etc.) or your custom colors defined in `assets/css/main.css` with `@theme`.

### Customizing Colors

To modify colors, edit `app.config.ts` and use any Tailwind color or your custom palette:

```typescript
colors: {
  primary: "purple",    // Uses Tailwind's purple palette
  success: "emerald",   // Uses Tailwind's emerald palette
  error: "rose",        // Uses Tailwind's rose palette
}
```

## DatePicker

### New DatePicker (Vue3DatePicker - Recommended)

The `CDDatePicker` now uses `@vuepic/vue-datepicker` for better flexibility and customization.

#### Basic Usage

```vue
<template>
  <CDDatePicker
    id="my-date"
    v-model="date"
    label="Date of birth"
    placeholder="Select a date"
  />
</template>

<script setup lang="ts">
const date = ref<string | null>(null);
</script>
```

#### Props

| Prop           | Type                     | Default           | Description                                    |
| -------------- | ------------------------ | ----------------- | ---------------------------------------------- |
| `id`           | `string`                 | `""`              | Field ID                                       |
| `modelValue`   | `string \| Date \| null` | `null`            | Date picker value (ISO string format recommended) |
| `label`        | `string`                 | `""`              | Field label                                    |
| `error`        | `string`                 | `""`              | Error message to display                       |
| `requiredShow` | `boolean`                | `false`           | Show required field asterisk                   |
| `color`        | `"primary" \| "neutral"` | `"primary"`       | Theme color                                    |
| `size`         | `"sm" \| "md" \| "lg"`   | `"lg"`            | Field size                                     |
| `mode`         | `"date" \| "datetime"`   | `"date"`          | Selection mode                                 |
| `disabled`     | `boolean`                | `false`           | Disable the field                              |
| `clearable`    | `boolean`                | `true`            | Allow clearing                                 |
| `placeholder`  | `string`                 | `"Select a date"` | Placeholder text                               |
| `minDate`      | `Date`                   | `undefined`       | Minimum selectable date                        |
| `maxDate`      | `Date`                   | `undefined`       | Maximum selectable date                        |

#### Events

- `@update:modelValue`: Emitted on value change
- `@change`: Emitted on change validation
- `@blur`: Emitted on focus loss
- `@focus`: Emitted on focus gain
- `@cleared`: Emitted on clearing

#### Examples

**Simple date**

```vue
<CDDatePicker id="birthdate" v-model="birthdate" label="Date of birth" />
```

**Date with time**

```vue
<CDDatePicker
  id="appointment"
  v-model="appointment"
  label="Appointment"
  mode="datetime"
/>
```

**Date with constraints**

```vue
<CDDatePicker
  id="future-date"
  v-model="futureDate"
  label="Select a future date"
  :min-date="new Date()"
  :max-date="maxDate"
/>
```

**Date with validation**

```vue
<CDDatePicker
  id="required-date"
  v-model="requiredDate"
  label="Required date"
  :required-show="true"
  :error="!requiredDate ? 'This field is required' : ''"
/>
```

### Legacy DatePicker (VCalendar)

The old DatePicker based on `v-calendar` is still available via `CDDatePickerVCalendar` if needed for compatibility.

```vue
<CDDatePickerVCalendar v-model="dateRange" range />
```

## DateTimePicker

Specialized picker for date + time with inline time picker.

```vue
<CDDateTimePicker
  id="meeting"
  v-model="meetingTime"
  label="Meeting time"
  placeholder="Select date and time"
/>
```

### Props

| Prop                | Type             | Default      | Description         |
| ------------------- | ---------------- | ------------ | ------------------- |
| `id`                | `string`         | **required** | Field ID            |
| `modelValue`        | `string \| Date` | `null`       | Date-time value     |
| `is24?`             | `boolean`        | `true`       | 24h format          |
| `timePickerInline?` | `boolean`        | `true`       | Inline time picker  |

## DateRangePicker

Date range picker with dual calendar and preset shortcuts.

```vue
<CDDateRangePicker
  id="period"
  v-model="period"
  label="Period"
  :shortcuts="true"
/>
```

### Props

| Prop         | Type                             | Default      | Description       |
| ------------ | -------------------------------- | ------------ | ----------------- |
| `id`         | `string`                         | **required** | Field ID          |
| `modelValue` | `{ start: string, end: string }` | `null`       | Date range        |
| `shortcuts?` | `boolean`                        | `true`       | Show shortcuts    |
| `clearable?` | `boolean`                        | `false`      | Clear button      |

### Available Shortcuts

- Today
- Last 7 days
- Last 30 days
- This month

**Value example**:

```typescript
const period = ref({
  start: "2024-01-01",
  end: "2024-01-31",
});
```

## DateOrAgeInput

Smart component allowing input of either a date of birth or an age, with automatic conversion.

```vue
<CDDateOrAgeInput id="dob" v-model="dateOfBirth" label="Date of birth" />
```

### Features

- Toggle between "Date" and "Age" mode via buttons
- Automatic age calculation from date
- Automatic date calculation from age (January 1st of the year)
- Display conversions below fields

### Props

| Prop               | Type             | Default                 | Description       |
| ------------------ | ---------------- | ----------------------- | ----------------- |
| `id`               | `string`         | **required**            | Field ID          |
| `modelValue`       | `string \| Date` | `null`                  | Date of birth     |
| `label?`           | `string`         | `"Date of birth"`       | Label             |
| `datePlaceholder?` | `string`         | `"Select a date"`       | Date placeholder  |
| `agePlaceholder?`  | `string`         | `"Enter age in years"`  | Age placeholder   |
| `maxDate?`         | `Date`           | `new Date()`            | Maximum date      |

## TimePicker

The `CDTimePicker` uses `@vuepic/vue-datepicker` in time-picker only mode.

### Usage

```vue
<template>
  <CDTimePicker v-model="time" />
  <CDTimePicker v-model="time" compact />
</template>

<script setup lang="ts">
const time = ref<string>("09:00");
</script>
```

### Props

| Prop         | Type      | Default | Description              |
| ------------ | --------- | ------- | ------------------------ |
| `modelValue` | `string`  | `""`    | Time in HH:mm format     |
| `compact`    | `boolean` | `false` | Compact mode (width: 8rem) |

## Button

The `CDButton` wraps Nuxt UI's `UButton` with custom styles.

### Usage

```vue
<CDButton>Click here</CDButton>
<CDButton color="neutral" variant="outline">Cancel</CDButton>
<CDButton size="sm" loading>Loading...</CDButton>
```

## Input

The `CDInput` offers custom input fields with icon support, validation, and native HTML attributes.

### Usage

```vue
<CDInput
  v-model="email"
  type="email"
  label="Email"
  placeholder="example@email.com"
  :required-show="true"
/>

<CDInput
  v-model="password"
  type="password"
  label="Password"
  trailing-icon="i-heroicons-eye"
/>

<!-- Number input with constraints -->
<CDInput
  v-model.number="age"
  type="number"
  label="Age"
  :min="0"
  :max="150"
  :step="1"
/>
```

### Props

| Prop            | Type                                   | Default  | Description              |
| --------------- | -------------------------------------- | -------- | ------------------------ |
| `modelValue`    | `string \| number`                     | `""`     | Field value              |
| `label?`        | `string`                               | `""`     | Field label              |
| `type?`         | `string`                               | `"text"` | HTML input type          |
| `placeholder?`  | `string`                               | `""`     | Placeholder text         |
| `disabled?`     | `boolean`                              | `false`  | Disable the field        |
| `required?`     | `boolean`                              | `false`  | Required field           |
| `size?`         | `"xs" \| "sm" \| "md" \| "lg" \| "xl"` | `"md"`   | Size                     |
| `leadingIcon?`  | `string`                               | -        | Left icon                |
| `trailingIcon?` | `string`                               | -        | Right icon               |
| `min?`          | `number \| string`                     | -        | Minimum value (number)   |
| `max?`          | `number \| string`                     | -        | Maximum value (number)   |
| `step?`         | `number \| string`                     | -        | Increment (number)       |
| `maxlength?`    | `number`                               | -        | Max length (text)        |
| `autocomplete?` | `string`                               | -        | HTML autocomplete attribute |

## Select (Native HTML)

The `CDSelect` uses Nuxt UI v4's `USelect`, a wrapper around the native HTML `<select>` element. Ideal for simple and performant use cases.

> [USelect Documentation](https://ui.nuxt.com/docs/components/select)

### Usage

```vue
<CDSelect
  v-model="selectedOption"
  :items="items"
  label="Choose an option"
  placeholder="Select..."
/>
```

### Props

| Prop          | Type                                                                                   | Default             | Description        |
| ------------- | -------------------------------------------------------------------------------------- | ------------------- | ------------------ |
| `modelValue`  | `any`                                                                                  | `undefined`         | Selected value     |
| `label`       | `string`                                                                               | `""`                | Field label        |
| `placeholder` | `string`                                                                               | `"Select an option"`| Placeholder text   |
| `items`       | `Array<{label: string, value: any}>`                                                   | `[]`                | Items list         |
| `disabled`    | `boolean`                                                                              | `false`             | Disable select     |
| `required`    | `boolean`                                                                              | `false`             | Required field     |
| `size`        | `"xs" \| "sm" \| "md" \| "lg" \| "xl"`                                                 | `"md"`              | Field size         |
| `color`       | `"primary" \| "neutral" \| "secondary" \| "success" \| "info" \| "warning" \| "error"` | `"primary"`         | Color              |
| `variant`     | `"outline" \| "soft" \| "subtle" \| "ghost" \| "none"`                                 | `"outline"`         | Style variant      |
| `multiple`    | `boolean`                                                                              | `false`             | Multiple selection |
| `loading`     | `boolean`                                                                              | `false`             | Loading state      |

### Examples

**Simple select**

```vue
<CDSelect v-model="selectedValue" :items="items" label="Choose" />
```

**Multiple selection**

```vue
<CDSelect v-model="selectedValues" :items="items" label="Multiple" multiple />
```

## SelectMenu (Advanced)

The `CDSelectMenu` uses Nuxt UI v4's `USelectMenu` for a rich selection experience with search, clearing, and more.

> [USelectMenu Documentation](https://ui.nuxt.com/docs/components/select-menu)

### Usage

```vue
<CDSelectMenu
  v-model="selectedOption"
  :options="options"
  label="Choose an option"
  searchable
  clearable
/>
```

### Props

| Prop          | Type                                                                                   | Default              | Description          |
| ------------- | -------------------------------------------------------------------------------------- | -------------------- | -------------------- |
| `modelValue`  | `any`                                                                                  | `undefined`          | Selected value       |
| `label`       | `string`                                                                               | `""`                 | Field label          |
| `placeholder` | `string`                                                                               | `"Select an option"` | Placeholder text     |
| `options`     | `Array<{label: string, value: any}>`                                                   | `[]`                 | Options list         |
| `disabled`    | `boolean`                                                                              | `false`              | Disable select       |
| `required`    | `boolean`                                                                              | `false`              | Required field       |
| `size`        | `"xs" \| "sm" \| "md" \| "lg" \| "xl"`                                                 | `"md"`               | Field size           |
| `color`       | `"primary" \| "neutral" \| "secondary" \| "success" \| "info" \| "warning" \| "error"` | `"primary"`          | Color                |
| `variant`     | `"outline" \| "soft" \| "subtle" \| "ghost" \| "none"`                                 | `"outline"`          | Style variant        |
| `searchable`  | `boolean`                                                                              | `false`              | Enable search        |
| `clearable`   | `boolean`                                                                              | `false`              | Allow clearing       |
| `multiple`    | `boolean`                                                                              | `false`              | Multiple selection   |
| `loading`     | `boolean`                                                                              | `false`              | Loading state        |

### Examples

**Simple SelectMenu**

```vue
<CDSelectMenu v-model="selectedValue" :options="options" label="Choose" />
```

**SelectMenu with search**

```vue
<CDSelectMenu
  v-model="selectedValue"
  :options="options"
  label="Search"
  searchable
/>
```

**Clearable SelectMenu**

```vue
<CDSelectMenu
  v-model="selectedValue"
  :options="options"
  label="With clearing"
  clearable
/>
```

**Multiple selection**

```vue
<CDSelectMenu
  v-model="selectedValues"
  :options="options"
  label="Multiple"
  multiple
/>
```

### When to use CDSelect vs CDSelectMenu?

| Criteria      | CDSelect (Native) | CDSelectMenu (Advanced) |
| ------------- | ----------------- | ----------------------- |
| Performance   | Best              | Good                    |
| Search        | No                | Yes                     |
| Clearing      | No                | Yes                     |
| Accessibility | Native            | ARIA                    |
| Mobile        | Native UI         | Custom UI               |
| SEO           | Best              | Good                    |

**Recommendation:** Use `CDSelect` for simple cases (< 20 options), and `CDSelectMenu` when you need search or a richer UX.

## Toast

The `CDToast` manages toast notifications via the `useCustomToast` composable.

### Usage

```vue
<template>
  <CDToast />
</template>

<script setup lang="ts">
const toast = useCustomToast();

// Display a notification
toast.success("Operation successful!");
toast.error("An error occurred");
toast.info("Information");
toast.warning("Warning");
</script>
```

## Customization

All CD components support:

- Automatic dark mode
- Tailwind CSS v4 theme
- Custom colors via CSS variables
- Accessibility (ARIA, keyboard navigation)
- Strict TypeScript

## Dependencies

- `@nuxt/ui`: v4.x
- `@vuepic/vue-datepicker`: v10.x
- `v-calendar`: v3.x (legacy, optional)
- `@iconify/vue`: For icons

## Migration from v-calendar to Vue3DatePicker

If you were using the old DatePicker:

**Before (v-calendar)**

```vue
<CDDatePicker v-model="date" />
<!-- date: Date object -->
```

**After (Vue3DatePicker)**

```vue
<CDDatePicker v-model="date" />
<!-- date: ISO string (e.g., "2024-11-13T10:00:00.000Z") -->
```

**Conversion**

```typescript
// Date object to ISO string
const date = ref(new Date().toISOString());

// ISO string to Date object (if needed)
const dateObject = new Date(date.value);
```
