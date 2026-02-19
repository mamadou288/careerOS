# Auth Layer - Authentication

## Description

This layer contains all the authentication functionalities of the application:
- Login, registration, and forgot password pages
- Pinia store for authentication state management
- Composables for authentication API calls
- TypeScript types for users and authentication

## Structure

```
layers/auth/
├── components/
│   └── Auth/              # Auth-specific components (if needed)
├── composables/
│   └── useAuth.ts         # Composable for auth API calls
├── pages/
│   ├── login.vue          # Login page
│   ├── register.vue       # Registration page
│   └── forgot-password.vue # Forgot password page
├── stores/
│   └── auth.ts            # Pinia store for authentication
├── types/
│   └── IUsers.ts          # TypeScript types for users
├── nuxt.config.ts         # Layer configuration
└── README.md              # Documentation
```

## Dependencies

This layer depends on the **base layer** for:
- CD Components (CDButton, CDInput)
- useCustomToast composable
- Pinia configuration

## Usage

### Authentication Store

```typescript
const authStore = useAuthStore();

// Check if user is logged in
if (authStore.isAuthenticated) {
  console.log('User logged in:', authStore.user);
}

// Set tokens after login
authStore.setTokenPairs({ access: '...', refresh: '...' });
authStore.setUser(userData);

// Logout
authStore.logout(); // Redirects to /login
```

### useAuth Composable

```typescript
const auth = useAuth();

// Login
const result = await auth.login(email, password);
if (result) {
  authStore.setTokenPairs(result.tokenPair);
  authStore.setUser(result.user);
}

// Registration
await auth.register({
  email: '...',
  password: '...',
  profile: {
    first_name: '...',
    last_name: '...',
  },
});

// Password reset
await auth.reset(email);

// Get user information
const user = await auth.getUserInfo(token);
```

## Pages

### `/login`
Login page with email and password.
- Layout: `false` (no layout)
- Redirects to `/` after successful login

### `/register`
Registration page with complete form.
- Layout: `false`
- Fields: first name, last name, phone (optional), email, password
- Redirects to `/login` after successful registration

### `/forgot-password`
Password reset page.
- Layout: `false`
- Sends a password reset email

## Types

### IUser
```typescript
interface IUser {
  email: string;
  profile: IProfile | null;
  hospitals: IHospital[];
}
```

### IUserRegister
```typescript
interface IUserRegister {
  email: string;
  password: string;
  profile: IProfile;
}
```

### ILoginResponse
```typescript
interface ILoginResponse {
  access: string;
  refresh: string;
}
```

## API Configuration

The API endpoints used are:
- `POST /api/login/` - Login
- `POST /api/register/` - Registration
- `POST /api/accounts/reset-password/` - Reset request
- `POST /api/reset-password/confirm/` - Reset confirmation
- `GET /api/profile/` - Get user profile
- `POST /api/logout/` - Logout

## Customization

### Modify user fields

Edit `layers/auth/types/IUsers.ts` to add or modify fields.

### Customize pages

Pages use CD components from the base layer. You can customize them by modifying files in `layers/auth/pages/`.

### Add custom validation

Add your validation logic in pages or create dedicated composables in `layers/auth/composables/`.

## Notes

- Authentication pages do not use the default layout (`layout: false`)
- The store uses `persist: true` to save state in localStorage
- Tokens are securely stored in the Pinia store
- Logout automatically redirects to `/login`
