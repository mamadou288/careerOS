# E2E Testing with Playwright

This directory contains end-to-end tests for the Nuxt frontend application using [Playwright](https://playwright.dev/).

## Tech Stack

- **Playwright**: v1.48.0+
- **Browser**: Chromium (default)
- **Test Runner**: @playwright/test
- **Language**: TypeScript

## Quick Start

```bash
# Install dependencies (if not already done)
npm install

# Install Playwright browsers
npx playwright install

# Run E2E tests (headless mode)
npm run test:e2e

# Run E2E tests (visible browser)
npm run test:e2e:headed

# Run tests with UI mode (interactive)
npm run test:e2e:ui

# Debug tests step-by-step
npm run test:e2e:debug

# View test report
npm run test:e2e:report
```

## Project Structure

```
e2e/
├── README.md                   # This documentation
├── fixtures/
│   └── test-users.ts           # Test data factories and fixtures
├── helpers/
│   └── auth-helpers.ts         # Authentication utilities and selectors
├── auth-registration.spec.ts   # Registration flow tests
├── auth-login.spec.ts          # Login/logout flow tests
└── profile.spec.ts             # Profile management tests
```

## Test Organization

Tests are organized by **user journey** (feature-based), not by page:

| Test File | Description |
|-----------|-------------|
| `auth-registration.spec.ts` | User registration workflow |
| `auth-login.spec.ts` | Login, logout, and session management |
| `profile.spec.ts` | Profile viewing and updating |

## Writing Tests

### Basic Test Structure

```typescript
import { test, expect } from '@playwright/test'
import { generateTestUser } from './fixtures/test-users'
import { clearAuthState, AUTH_ROUTES } from './helpers/auth-helpers'

test.describe('Feature Name', () => {
  test.beforeEach(async ({ page }) => {
    // Clear authentication state for test isolation
    await clearAuthState(page)

    // Navigate to starting point
    await page.goto(AUTH_ROUTES.login)
    await page.waitForLoadState('networkidle')
  })

  test('should perform expected action', async ({ page }) => {
    // Arrange - setup test data
    const user = generateTestUser()

    // Act - perform user actions
    await page.fill('[data-testid="email-input"]', user.email)
    await page.fill('[data-testid="password-input"]', user.password)
    await page.click('[data-testid="submit-button"]')

    // Assert - verify expected outcome
    await expect(page).toHaveURL('/')
    await expect(page.locator('h1')).toBeVisible()
  })
})
```

### Using Test Fixtures

The `fixtures/test-users.ts` file provides factory functions for generating unique test data:

```typescript
import {
  generateTestUser,
  generateTestEmail,
  generateProfileUpdate,
  TEST_USERS,
  INVALID_CREDENTIALS,
} from './fixtures/test-users'

// Generate a unique test user
const user = generateTestUser()
console.log(user.email) // e.g., "test-1699876543210-abc123@e2e.test"

// Generate with custom overrides
const customUser = generateTestUser({
  password: 'CustomPassword123!',
  profile: { first_name: 'Custom' },
})

// Use predefined invalid credentials for error testing
const invalidCreds = INVALID_CREDENTIALS.nonExistentUser()
const wrongPassword = INVALID_CREDENTIALS.wrongPassword('user@example.com')
```

### Using Authentication Helpers

The `helpers/auth-helpers.ts` file provides common authentication utilities:

```typescript
import {
  loginUser,
  registerUser,
  logoutUser,
  registerAndLoginUser,
  clearAuthState,
  isAuthenticated,
  waitForToast,
  AUTH_ROUTES,
  AUTH_SELECTORS,
} from './helpers/auth-helpers'

// Register and login in one step
const user = generateTestUser()
await registerAndLoginUser(page, user)

// Login an existing user
await loginUser(page, { email: user.email, password: user.password })

// Check authentication state
const isLoggedIn = await isAuthenticated(page)

// Wait for toast messages
const toastText = await waitForToast(page, 'success')
```

### Element Selectors

Always use `data-testid` attributes for reliable element selection:

```typescript
// Good - stable, test-specific selector
await page.click('[data-testid="login-submit-button"]')

// Avoid - fragile CSS selectors
await page.click('.btn-primary') // May change with styling
await page.click('button:first-child') // Position-dependent
```

### Available Selectors

Predefined selectors are exported from `helpers/auth-helpers.ts`:

```typescript
import { AUTH_SELECTORS, AUTH_ROUTES } from './helpers/auth-helpers'

// Login selectors
AUTH_SELECTORS.login.emailInput      // '[data-testid="login-email-input"]'
AUTH_SELECTORS.login.passwordInput   // '[data-testid="login-password-input"]'
AUTH_SELECTORS.login.submitButton    // '[data-testid="login-submit-button"]'

// Registration selectors
AUTH_SELECTORS.register.firstNameInput
AUTH_SELECTORS.register.emailInput
AUTH_SELECTORS.register.submitButton

// Routes
AUTH_ROUTES.login     // '/login'
AUTH_ROUTES.register  // '/register'
AUTH_ROUTES.profile   // '/profile'
AUTH_ROUTES.home      // '/'
```

## Configuration

The Playwright configuration is defined in `playwright.config.ts`:

| Setting | Value | Description |
|---------|-------|-------------|
| `testDir` | `./e2e` | Directory containing test files |
| `baseURL` | `http://localhost:3000` | Nuxt dev server URL |
| `timeout` | 30000ms | Global test timeout |
| `retries` | 2 (CI) / 0 (local) | Retry failed tests |
| `workers` | 1 (CI) / auto (local) | Parallel workers |

### Artifacts on Failure

When tests fail, Playwright captures:

- **Screenshots**: Automatically saved to `test-results/`
- **Videos**: Recorded on first retry
- **Traces**: Full execution trace for debugging

View traces with:
```bash
npx playwright show-trace test-results/path-to-trace.zip
```

## Running Tests

### Local Development

```bash
# Run all E2E tests (headless)
npm run test:e2e

# Run in headed mode (visible browser)
npm run test:e2e:headed

# Run with interactive UI
npm run test:e2e:ui

# Debug mode (step through tests)
npm run test:e2e:debug

# Run a specific test file
npx playwright test auth-login.spec.ts

# Run tests matching a pattern
npx playwright test -g "should login"
```

### CI/CD

Tests run automatically in GitHub Actions:

- Executed on every PR and push to main
- Runs in headless mode with Chromium
- Uploads artifacts (reports, videos) on failure
- Retries failed tests up to 2 times

## Best Practices

### DO

- Use `data-testid` attributes for stable element selection
- Generate unique test data (timestamps) to avoid conflicts
- Clear authentication state in `beforeEach` hooks
- Use `waitForLoadState('networkidle')` after navigation
- Follow Arrange-Act-Assert pattern for test clarity
- Use descriptive test names that explain the scenario
- Extract reusable logic into helper functions

### DON'T

- Don't use fragile CSS class selectors
- Don't hardcode API URLs - use `AUTH_ROUTES` constants
- Don't share test user accounts between tests
- Don't skip test isolation - each test should work independently
- Don't use `test.only` in committed code (CI will fail)
- Don't commit sensitive credentials (use environment variables)

## Test Patterns

### Authentication Required Tests

```typescript
test.describe('Protected Feature', () => {
  test.beforeEach(async ({ page }) => {
    await clearAuthState(page)
    const user = generateTestUser()
    await registerAndLoginUser(page, user)
  })

  test('should access protected route', async ({ page }) => {
    await page.goto('/protected')
    await expect(page.locator('h1')).toContainText('Protected Content')
  })
})
```

### Form Validation Tests

```typescript
test('should show error for invalid input', async ({ page }) => {
  // Submit without required fields
  await page.click('[data-testid="submit-button"]')

  // Verify error message
  await expect(page.locator('text=Please fill in all fields')).toBeVisible()

  // Should remain on same page
  await expect(page).toHaveURL(new RegExp('/form'))
})
```

### API Interaction Tests

```typescript
test('should handle API success', async ({ page }) => {
  await page.fill('[data-testid="email-input"]', user.email)
  await page.click('[data-testid="submit-button"]')

  // Wait for redirect (indicates API success)
  await expect(page).toHaveURL('/', { timeout: 15000 })

  // Verify success feedback
  await expect(page.locator('text=Success')).toBeVisible()
})
```

## Troubleshooting

### Tests are Flaky

1. **Increase timeouts** for slow networks:
   ```typescript
   await expect(page).toHaveURL('/dashboard', { timeout: 15000 })
   ```

2. **Wait for network idle** after navigation:
   ```typescript
   await page.goto('/page')
   await page.waitForLoadState('networkidle')
   ```

3. **Use retries** for CI stability:
   ```typescript
   // In playwright.config.ts
   retries: process.env.CI ? 2 : 0
   ```

### Elements Not Found

1. **Check selector** matches component:
   ```bash
   npx playwright test --debug
   ```

2. **Wait for element** to be visible:
   ```typescript
   await page.locator('[data-testid="element"]').waitFor({ state: 'visible' })
   ```

3. **Verify data-testid** exists in component:
   ```vue
   <button data-testid="submit-button">Submit</button>
   ```

### Backend Not Available

1. **Start backend** before running tests:
   ```bash
   cd apps/backend
   docker-compose up db redis
   python manage.py runserver
   ```

2. **Check environment** variables:
   ```bash
   # Frontend .env
   BASE_URL=http://localhost:8000
   ```

## Resources

- [Playwright Documentation](https://playwright.dev/docs/intro)
- [Playwright Best Practices](https://playwright.dev/docs/best-practices)
- [Playwright Test API](https://playwright.dev/docs/api/class-test)
- [Locator API](https://playwright.dev/docs/api/class-locator)
- [Assertions](https://playwright.dev/docs/api/class-playwrightassertions)

---

**Happy Testing!**
