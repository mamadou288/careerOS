# Internationalization (i18n)

This document provides comprehensive documentation for internationalization (i18n) setup and usage in the frontend application, covering translation management, language switching, and best practices for multilingual support.

## Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Setup and Configuration](#setup-and-configuration)
- [Translation Files](#translation-files)
- [Usage in Components](#usage-in-components)
- [Language Switching](#language-switching)
- [Formatting and Pluralization](#formatting-and-pluralization)
- [SEO Considerations](#seo-considerations)
- [Best Practices](#best-practices)
- [Troubleshooting](#troubleshooting)
- [Related Documentation](#related-documentation)

---

## Overview

The frontend supports **multilingual content** through the `@nuxtjs/i18n` module, providing:

- **Multiple Languages** - English (EN) and French (FR) by default
- **Lazy Loading** - Translation files loaded on-demand per locale
- **SEO Optimization** - Automatic locale-aware routing and meta tags
- **Type Safety** - TypeScript support for translation keys
- **Vue Integration** - Seamless integration with Vue 3 Composition API
- **Persistence** - User language preference saved across sessions

### Supported Languages

| Language | Code | Default |
|----------|------|---------|
| English | `en` | Yes |
| French | `fr` | No |

---

## Architecture

### Package Dependencies

```json
{
  "dependencies": {
    "@nuxtjs/i18n": "^8.0.0"
  }
}
```

### File Structure

```
apps/frontend/
├── locales/                    # Translation files
│   ├── en.json                 # English translations
│   └── fr.json                 # French translations
├── layers/
│   └── base/
│       └── locales/            # Layer-specific translations (optional)
│           ├── en.json
│           └── fr.json
├── components/
│   └── LanguageSwitcher.vue    # Language toggle component
├── nuxt.config.ts              # i18n module configuration
└── i18n.config.ts              # i18n configuration (optional)
```

### Translation Hierarchy

```
┌─────────────────────────────────────────────────────────────────────┐
│                    i18n Translation Architecture                      │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌─────────────────────────────────────────────────────────────┐    │
│  │                   @nuxtjs/i18n Module                        │    │
│  │           (Auto-configured in nuxt.config.ts)               │    │
│  └─────────────────────────────────────────────────────────────┘    │
│                              │                                       │
│           ┌──────────────────┼──────────────────┐                   │
│           ▼                  ▼                  ▼                   │
│  ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐       │
│  │ Root Locales    │ │ Layer Locales   │ │ Component i18n  │       │
│  │                 │ │  (Optional)     │ │  (Scoped)       │       │
│  ├─────────────────┤ ├─────────────────┤ ├─────────────────┤       │
│  │ locales/en.json │ │ layers/*/       │ │ <i18n> blocks   │       │
│  │ locales/fr.json │ │ locales/*.json  │ │ in SFCs         │       │
│  └─────────────────┘ └─────────────────┘ └─────────────────┘       │
│           │                  │                  │                   │
│           └──────────────────┼──────────────────┘                   │
│                              ▼                                       │
│                    ┌─────────────────┐                              │
│                    │ Merged Messages │                              │
│                    │   per Locale    │                              │
│                    └─────────────────┘                              │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Setup and Configuration

### Module Configuration

Configure the i18n module in `nuxt.config.ts`:

```typescript
// nuxt.config.ts
export default defineNuxtConfig({
  modules: [
    '@nuxtjs/i18n',
  ],

  i18n: {
    // Supported locales
    locales: [
      {
        code: 'en',
        name: 'English',
        file: 'en.json',
      },
      {
        code: 'fr',
        name: 'Français',
        file: 'fr.json',
      },
    ],

    // Default locale
    defaultLocale: 'en',

    // Fallback locale when translation is missing
    fallbackLocale: 'en',

    // Translation files directory
    langDir: 'locales',

    // Lazy load translation files
    lazy: true,

    // URL strategy for locale routing
    strategy: 'prefix_except_default',

    // Detect browser language
    detectBrowserLanguage: {
      useCookie: true,
      cookieKey: 'i18n_redirected',
      redirectOn: 'root',
    },

    // Vue I18n configuration
    vueI18n: './i18n.config.ts',
  },
});
```

### Vue I18n Configuration

Create an optional `i18n.config.ts` for advanced Vue I18n settings:

```typescript
// i18n.config.ts
export default defineI18nConfig(() => ({
  legacy: false,
  locale: 'en',
  fallbackLocale: 'en',

  // Number formatting
  numberFormats: {
    en: {
      currency: {
        style: 'currency',
        currency: 'USD',
      },
      percent: {
        style: 'percent',
        minimumFractionDigits: 1,
      },
    },
    fr: {
      currency: {
        style: 'currency',
        currency: 'EUR',
      },
      percent: {
        style: 'percent',
        minimumFractionDigits: 1,
      },
    },
  },

  // Date/time formatting
  datetimeFormats: {
    en: {
      short: {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
      },
      long: {
        year: 'numeric',
        month: 'long',
        day: 'numeric',
        weekday: 'long',
        hour: 'numeric',
        minute: 'numeric',
      },
    },
    fr: {
      short: {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
      },
      long: {
        year: 'numeric',
        month: 'long',
        day: 'numeric',
        weekday: 'long',
        hour: 'numeric',
        minute: 'numeric',
      },
    },
  },
}));
```

### URL Strategies

| Strategy | URL Example | Description |
|----------|-------------|-------------|
| `prefix` | `/en/about`, `/fr/about` | All routes have locale prefix |
| `prefix_except_default` | `/about`, `/fr/about` | Default locale has no prefix |
| `prefix_and_default` | `/en/about`, `/fr/about` | All locales prefixed, including default |
| `no_prefix` | `/about` | No URL prefix, locale stored in cookie |

---

## Translation Files

### File Structure

Organize translations in JSON files under the `locales/` directory:

```json
// locales/en.json
{
  "common": {
    "buttons": {
      "save": "Save",
      "cancel": "Cancel",
      "delete": "Delete",
      "edit": "Edit",
      "submit": "Submit",
      "confirm": "Confirm",
      "close": "Close"
    },
    "actions": {
      "loading": "Loading...",
      "saving": "Saving...",
      "deleting": "Deleting..."
    },
    "messages": {
      "success": "Operation completed successfully",
      "error": "An error occurred",
      "confirmDelete": "Are you sure you want to delete this item?"
    }
  },
  "auth": {
    "login": {
      "title": "Sign In",
      "email": "Email Address",
      "password": "Password",
      "rememberMe": "Remember me",
      "forgotPassword": "Forgot password?",
      "submit": "Sign In",
      "noAccount": "Don't have an account?",
      "signUp": "Sign up"
    },
    "register": {
      "title": "Create Account",
      "firstName": "First Name",
      "lastName": "Last Name",
      "email": "Email Address",
      "password": "Password",
      "confirmPassword": "Confirm Password",
      "submit": "Create Account",
      "hasAccount": "Already have an account?",
      "signIn": "Sign in"
    },
    "errors": {
      "invalidCredentials": "Invalid email or password",
      "emailRequired": "Email is required",
      "passwordRequired": "Password is required",
      "passwordMismatch": "Passwords do not match"
    }
  },
  "navigation": {
    "home": "Home",
    "dashboard": "Dashboard",
    "settings": "Settings",
    "profile": "Profile",
    "logout": "Logout"
  },
  "validation": {
    "required": "{field} is required",
    "email": "Please enter a valid email address",
    "minLength": "{field} must be at least {min} characters",
    "maxLength": "{field} must not exceed {max} characters"
  }
}
```

```json
// locales/fr.json
{
  "common": {
    "buttons": {
      "save": "Enregistrer",
      "cancel": "Annuler",
      "delete": "Supprimer",
      "edit": "Modifier",
      "submit": "Soumettre",
      "confirm": "Confirmer",
      "close": "Fermer"
    },
    "actions": {
      "loading": "Chargement...",
      "saving": "Enregistrement...",
      "deleting": "Suppression..."
    },
    "messages": {
      "success": "Opération effectuée avec succès",
      "error": "Une erreur s'est produite",
      "confirmDelete": "Êtes-vous sûr de vouloir supprimer cet élément ?"
    }
  },
  "auth": {
    "login": {
      "title": "Connexion",
      "email": "Adresse e-mail",
      "password": "Mot de passe",
      "rememberMe": "Se souvenir de moi",
      "forgotPassword": "Mot de passe oublié ?",
      "submit": "Se connecter",
      "noAccount": "Vous n'avez pas de compte ?",
      "signUp": "S'inscrire"
    },
    "register": {
      "title": "Créer un compte",
      "firstName": "Prénom",
      "lastName": "Nom",
      "email": "Adresse e-mail",
      "password": "Mot de passe",
      "confirmPassword": "Confirmer le mot de passe",
      "submit": "Créer un compte",
      "hasAccount": "Vous avez déjà un compte ?",
      "signIn": "Se connecter"
    },
    "errors": {
      "invalidCredentials": "Email ou mot de passe invalide",
      "emailRequired": "L'adresse e-mail est requise",
      "passwordRequired": "Le mot de passe est requis",
      "passwordMismatch": "Les mots de passe ne correspondent pas"
    }
  },
  "navigation": {
    "home": "Accueil",
    "dashboard": "Tableau de bord",
    "settings": "Paramètres",
    "profile": "Profil",
    "logout": "Déconnexion"
  },
  "validation": {
    "required": "{field} est requis",
    "email": "Veuillez entrer une adresse e-mail valide",
    "minLength": "{field} doit contenir au moins {min} caractères",
    "maxLength": "{field} ne doit pas dépasser {max} caractères"
  }
}
```

### Translation Key Naming Conventions

| Pattern | Example | Usage |
|---------|---------|-------|
| `domain.page.element` | `auth.login.title` | Page-specific translations |
| `common.category.key` | `common.buttons.save` | Shared translations |
| `validation.type` | `validation.required` | Validation messages |
| `errors.code` | `errors.notFound` | Error messages |

### Layer-Specific Translations

Layers can have their own translation files that merge with root translations:

```json
// layers/auth/locales/en.json
{
  "auth": {
    "passwordReset": {
      "title": "Reset Password",
      "instructions": "Enter your email to receive reset instructions",
      "submit": "Send Reset Link",
      "success": "Check your email for reset instructions"
    }
  }
}
```

---

## Usage in Components

### Template Usage

Use the `$t()` function in templates:

```vue
<template>
  <div class="login-form">
    <!-- Simple translation -->
    <h1>{{ $t('auth.login.title') }}</h1>

    <!-- Form fields with translations -->
    <CDInput
      v-model="email"
      :label="$t('auth.login.email')"
      :placeholder="$t('auth.login.email')"
      type="email"
    />

    <CDInput
      v-model="password"
      :label="$t('auth.login.password')"
      type="password"
    />

    <!-- Button with translated label -->
    <CDButton
      :label="$t('auth.login.submit')"
      :loading="isLoading"
      @click="handleLogin"
    />

    <!-- Translation with interpolation -->
    <p>{{ $t('validation.minLength', { field: $t('auth.login.password'), min: 8 }) }}</p>

    <!-- Link with translation -->
    <NuxtLink to="/register">
      {{ $t('auth.login.noAccount') }} {{ $t('auth.login.signUp') }}
    </NuxtLink>
  </div>
</template>

<script setup lang="ts">
const email = ref('')
const password = ref('')
const isLoading = ref(false)

const handleLogin = () => {
  // Login logic
}
</script>
```

### Script Usage

Use the `useI18n()` composable in the script:

```vue
<script setup lang="ts">
const { t, locale, locales, setLocale } = useI18n()

// Simple translation
const pageTitle = computed(() => t('auth.login.title'))

// Translation with named parameters
const validationMessage = computed(() =>
  t('validation.minLength', { field: t('auth.login.password'), min: 8 })
)

// Access current locale
const currentLocale = computed(() => locale.value)

// Get available locales
const availableLocales = computed(() => locales.value)

// Change locale programmatically
const switchToFrench = () => {
  setLocale('fr')
}

// Conditional logic based on locale
const formatDate = (date: Date) => {
  if (locale.value === 'fr') {
    return date.toLocaleDateString('fr-FR')
  }
  return date.toLocaleDateString('en-US')
}
</script>
```

### Dynamic Keys

Handle dynamic translation keys:

```vue
<script setup lang="ts">
const { t } = useI18n()

// Dynamic key based on status
const status = ref<'pending' | 'approved' | 'rejected'>('pending')
const statusMessage = computed(() => t(`status.${status.value}`))

// Dynamic key from data
interface Item {
  id: string
  type: string
}

const items = ref<Item[]>([])

const getItemLabel = (item: Item) => {
  return t(`items.types.${item.type}`)
}
</script>
```

### Pluralization

Handle plural forms:

```json
// locales/en.json
{
  "items": {
    "count": "No items | {count} item | {count} items"
  },
  "notifications": {
    "unread": "You have no unread notifications | You have {n} unread notification | You have {n} unread notifications"
  }
}
```

```vue
<script setup lang="ts">
const { t } = useI18n()

const itemCount = ref(5)

// Using pluralization
const itemMessage = computed(() => t('items.count', { count: itemCount.value }, itemCount.value))

// Alternative syntax
const notificationMessage = computed(() => t('notifications.unread', itemCount.value))
</script>

<template>
  <p>{{ $t('items.count', { count: itemCount }, itemCount) }}</p>
  <p>{{ $t('notifications.unread', itemCount) }}</p>
</template>
```

---

## Language Switching

### LanguageSwitcher Component

Create a reusable language switcher:

```vue
<!-- components/LanguageSwitcher.vue -->
<template>
  <UDropdownMenu :items="languageItems">
    <UButton
      :label="currentLocale?.name"
      variant="ghost"
      trailing-icon="i-heroicons-chevron-down"
    />
  </UDropdownMenu>
</template>

<script setup lang="ts">
const { locale, locales, setLocale } = useI18n()

interface LocaleObject {
  code: string
  name: string
}

const currentLocale = computed(() =>
  (locales.value as LocaleObject[]).find(l => l.code === locale.value)
)

const languageItems = computed(() => [
  (locales.value as LocaleObject[]).map(l => ({
    label: l.name,
    click: () => setLocale(l.code),
    active: l.code === locale.value,
  })),
])
</script>
```

### Simple Toggle Button

For two-language setups, a simple toggle:

```vue
<!-- components/LanguageToggle.vue -->
<template>
  <UButton
    :label="locale === 'en' ? 'FR' : 'EN'"
    variant="ghost"
    size="sm"
    @click="toggleLocale"
  />
</template>

<script setup lang="ts">
const { locale, setLocale } = useI18n()

const toggleLocale = () => {
  setLocale(locale.value === 'en' ? 'fr' : 'en')
}
</script>
```

### Locale-Aware Navigation

Use `localePath` for locale-aware links:

```vue
<template>
  <nav>
    <!-- Locale-aware links -->
    <NuxtLink :to="localePath('/')">{{ $t('navigation.home') }}</NuxtLink>
    <NuxtLink :to="localePath('/dashboard')">{{ $t('navigation.dashboard') }}</NuxtLink>
    <NuxtLink :to="localePath('/settings')">{{ $t('navigation.settings') }}</NuxtLink>

    <!-- Switch locale link -->
    <NuxtLink :to="switchLocalePath('fr')">Français</NuxtLink>
    <NuxtLink :to="switchLocalePath('en')">English</NuxtLink>
  </nav>
</template>

<script setup lang="ts">
const localePath = useLocalePath()
const switchLocalePath = useSwitchLocalePath()
</script>
```

### Programmatic Locale Change

```vue
<script setup lang="ts">
const { setLocale } = useI18n()
const switchLocalePath = useSwitchLocalePath()
const router = useRouter()

// Method 1: Using setLocale (changes locale without navigation)
const changeLocale = (code: string) => {
  setLocale(code)
}

// Method 2: Using switchLocalePath (navigates to localized route)
const navigateToLocale = (code: string) => {
  router.push(switchLocalePath(code))
}
</script>
```

---

## Formatting and Pluralization

### Number Formatting

```vue
<script setup lang="ts">
const { n } = useI18n()

const price = ref(1234.56)
const percentage = ref(0.1534)

// Format as currency
const formattedPrice = computed(() => n(price.value, 'currency'))

// Format as percentage
const formattedPercentage = computed(() => n(percentage.value, 'percent'))
</script>

<template>
  <p>Price: {{ $n(price, 'currency') }}</p>
  <p>Rate: {{ $n(percentage, 'percent') }}</p>
</template>
```

### Date/Time Formatting

```vue
<script setup lang="ts">
const { d } = useI18n()

const eventDate = ref(new Date())

// Format date
const shortDate = computed(() => d(eventDate.value, 'short'))
const longDate = computed(() => d(eventDate.value, 'long'))
</script>

<template>
  <p>Date: {{ $d(eventDate, 'short') }}</p>
  <p>Full Date: {{ $d(eventDate, 'long') }}</p>
</template>
```

### Relative Time

```vue
<script setup lang="ts">
// Using @vueuse/core for relative time
import { useTimeAgo } from '@vueuse/core'

const { locale } = useI18n()

const createdAt = ref(new Date('2024-01-15'))

// Locale-aware relative time
const timeAgo = useTimeAgo(createdAt, {
  messages: {
    justNow: locale.value === 'fr' ? "à l'instant" : 'just now',
    past: (n) => (locale.value === 'fr' ? `il y a ${n}` : `${n} ago`),
    future: (n) => (locale.value === 'fr' ? `dans ${n}` : `in ${n}`),
    // ... other messages
  },
})
</script>
```

---

## SEO Considerations

### Meta Tags

Set locale-aware meta tags:

```vue
<script setup lang="ts">
const { locale, t } = useI18n()
const localePath = useLocalePath()

useHead({
  title: t('pages.home.title'),
  htmlAttrs: {
    lang: locale.value,
  },
  meta: [
    { name: 'description', content: t('pages.home.description') },
    { property: 'og:title', content: t('pages.home.title') },
    { property: 'og:locale', content: locale.value },
  ],
  link: [
    { rel: 'canonical', href: `https://example.com${localePath('/')}` },
    { rel: 'alternate', hreflang: 'en', href: 'https://example.com/' },
    { rel: 'alternate', hreflang: 'fr', href: 'https://example.com/fr/' },
    { rel: 'alternate', hreflang: 'x-default', href: 'https://example.com/' },
  ],
})
</script>
```

### Sitemap Configuration

Configure sitemap for multiple locales:

```typescript
// nuxt.config.ts
export default defineNuxtConfig({
  sitemap: {
    hostname: 'https://example.com',
    i18n: true,
  },
})
```

---

## Best Practices

### 1. Always Use Translation Keys

```vue
<!-- Good: Using translation keys -->
<h1>{{ $t('pages.home.title') }}</h1>
<CDButton :label="$t('common.buttons.save')" />

<!-- Avoid: Hardcoded text -->
<h1>Welcome to Our App</h1>
<CDButton label="Save" />
```

### 2. Organize Translations by Domain

```json
{
  "auth": {
    "login": { },
    "register": { }
  },
  "dashboard": {
    "widgets": { },
    "stats": { }
  },
  "settings": {
    "profile": { },
    "preferences": { }
  }
}
```

### 3. Use Interpolation for Dynamic Content

```json
{
  "greeting": "Hello, {name}!",
  "itemsSelected": "{count} items selected"
}
```

```vue
<p>{{ $t('greeting', { name: user.firstName }) }}</p>
```

### 4. Handle Missing Translations Gracefully

```typescript
// i18n.config.ts
export default defineI18nConfig(() => ({
  fallbackLocale: 'en',
  fallbackWarn: false,
  missingWarn: process.env.NODE_ENV === 'development',
}))
```

### 5. Keep Translation Files Synchronized

Ensure all locale files have the same keys:

```bash
# Use a tool or script to verify translation completeness
npx i18n-ally --check
```

### 6. Use Computed Properties for Complex Translations

```vue
<script setup lang="ts">
const { t, locale } = useI18n()

// Good: Computed property updates when locale changes
const welcomeMessage = computed(() => t('welcome.message'))

// Avoid: Static assignment won't update on locale change
const welcomeMessageStatic = t('welcome.message')
</script>
```

### 7. Prefer Named Parameters Over Positional

```json
{
  "welcome": "Welcome {name} to {appName}",
  "welcome_positional": "Welcome {0} to {1}"
}
```

```vue
<!-- Better: Named parameters are self-documenting -->
{{ $t('welcome', { name: 'John', appName: 'MyApp' }) }}

<!-- Avoid: Positional parameters are less clear -->
{{ $t('welcome_positional', ['John', 'MyApp']) }}
```

---

## Troubleshooting

### Translation Not Found

**Error:** Translation key shows as raw key `auth.login.title`

**Solutions:**
1. Verify the key exists in the locale file
2. Check for typos in the translation key
3. Ensure locale file is properly loaded
4. Restart dev server after adding new translations

### Locale Not Persisting

**Issue:** Language resets to default on page refresh

**Solutions:**
1. Verify cookie settings in i18n configuration:
   ```typescript
   detectBrowserLanguage: {
     useCookie: true,
     cookieKey: 'i18n_redirected',
   }
   ```
2. Check browser cookie settings
3. Ensure `redirectOn: 'root'` is set correctly

### SSR Hydration Mismatch

**Error:** Hydration mismatch with locale-specific content

**Solutions:**
1. Use `onMounted` for client-only locale logic
2. Ensure server and client have same initial locale
3. Use `<ClientOnly>` wrapper for locale-dependent content:
   ```vue
   <ClientOnly>
     <LanguageSwitcher />
   </ClientOnly>
   ```

### Lazy Loading Issues

**Error:** Translations not loading for non-default locales

**Solutions:**
1. Verify `lazy: true` is set in configuration
2. Check that locale files exist at the correct paths
3. Ensure `langDir` points to the correct directory
4. Check browser network tab for failed requests

### Date/Number Formatting Not Working

**Issue:** Dates or numbers display incorrectly

**Solutions:**
1. Verify formats are defined in `i18n.config.ts`
2. Use correct format key names
3. Ensure locale-specific formats are complete:
   ```typescript
   datetimeFormats: {
     en: { short: { /* ... */ } },
     fr: { short: { /* ... */ } },
   }
   ```

### Type Errors with Translation Keys

**Error:** TypeScript errors with `$t()` or `t()`

**Solutions:**
1. Generate types for translation keys:
   ```bash
   npx nuxi generate-i18n-types
   ```
2. Ensure `@nuxtjs/i18n` types are included in `tsconfig.json`
3. Use type-safe wrapper if needed:
   ```typescript
   const { t } = useI18n<{ message: typeof import('./locales/en.json') }>()
   ```

### Debug Commands

```bash
# Check i18n configuration
npx nuxi info

# Clear Nuxt cache and rebuild
rm -rf .nuxt .output
npm run build

# Verify locale files are valid JSON
npx jsonlint locales/en.json
npx jsonlint locales/fr.json
```

---

## Related Documentation

### Frontend Guides

- [Components Guide](./components.md) - CD Components with i18n integration
- [Layers Architecture](./layers-architecture.md) - Layer-specific translations
- [State Management](./state-management.md) - Persisting locale preferences
- [Testing Guide](./testing.md) - Testing i18n in components

### Architecture

- [Frontend Architecture](../architecture/frontend.md) - Overall frontend design
- [Configuration Guide](../configuration/environment-variables.md) - i18n environment settings

### External Resources

- [@nuxtjs/i18n Documentation](https://i18n.nuxtjs.org/)
- [Vue I18n Documentation](https://vue-i18n.intlify.dev/)
- [ICU Message Format](https://unicode-org.github.io/icu/userguide/format_parse/messages/)
- [CLDR Plural Rules](https://cldr.unicode.org/index/cldr-spec/plural-rules)
