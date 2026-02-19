/**
 * Authentication Helper Functions for E2E Tests
 *
 * Encapsulates common authentication workflows for Playwright E2E tests.
 * These helpers interact with the frontend authentication forms and navigation.
 *
 * @see https://playwright.dev/docs/api/class-page
 * @see ./apps/frontend/layers/auth/composables/useAuth.ts - auth composable patterns
 * @see ./apps/frontend/layers/auth/pages/login.vue - login page implementation
 */

import type { Page } from '@playwright/test';
import type { TestUser, TestLoginCredentials } from '../fixtures/test-users';

/**
 * Authentication result type for login operations
 */
export interface AuthResult {
  success: boolean;
  error?: string;
}

/**
 * Selectors for authentication forms.
 * Uses data-testid attributes for reliable element selection.
 * Note: data-testid attributes must be added to components in future subtasks.
 */
export const AUTH_SELECTORS = {
  // Login page selectors
  login: {
    emailInput: '[data-testid="login-email-input"]',
    passwordInput: '[data-testid="login-password-input"]',
    submitButton: '[data-testid="login-submit-button"]',
    errorMessage: '[data-testid="login-error-message"]',
    successMessage: '[data-testid="login-success-message"]',
    forgotPasswordLink: '[data-testid="login-forgot-password-link"]',
    registerLink: '[data-testid="login-register-link"]',
  },

  // Registration page selectors
  register: {
    firstNameInput: '[data-testid="register-firstname-input"]',
    lastNameInput: '[data-testid="register-lastname-input"]',
    phoneInput: '[data-testid="register-phone-input"]',
    emailInput: '[data-testid="register-email-input"]',
    passwordInput: '[data-testid="register-password-input"]',
    confirmPasswordInput: '[data-testid="register-confirm-password-input"]',
    submitButton: '[data-testid="register-submit-button"]',
    errorMessage: '[data-testid="register-error-message"]',
    successMessage: '[data-testid="register-success-message"]',
    loginLink: '[data-testid="register-login-link"]',
  },

  // Logout selectors
  logout: {
    button: '[data-testid="logout-button"]',
    confirmButton: '[data-testid="logout-confirm-button"]',
  },

  // Navigation and common elements
  common: {
    toast: '[data-testid="toast-message"]',
    toastSuccess: '[data-testid="toast-success"]',
    toastError: '[data-testid="toast-error"]',
    userMenu: '[data-testid="user-menu"]',
    userAvatar: '[data-testid="user-avatar"]',
  },
} as const;

/**
 * Routes used in authentication flows
 */
export const AUTH_ROUTES = {
  login: '/login',
  register: '/register',
  home: '/',
  dashboard: '/',
  profile: '/profile',
  forgotPassword: '/forgot-password',
} as const;

/**
 * Logs in a user via the login form.
 * Navigates to login page, fills credentials, and submits.
 *
 * @param page - Playwright Page object
 * @param credentials - Login credentials (email and password)
 * @param options - Optional configuration
 * @returns AuthResult indicating success or failure
 *
 * @example
 * ```typescript
 * const result = await loginUser(page, { email: 'test@example.com', password: 'password123' });
 * expect(result.success).toBe(true);
 * ```
 */
export async function loginUser(
  page: Page,
  credentials: TestLoginCredentials,
  options: {
    navigateToLogin?: boolean;
    waitForRedirect?: boolean;
  } = {}
): Promise<AuthResult> {
  const { navigateToLogin = true, waitForRedirect = true } = options;

  try {
    // Navigate to login page if needed
    if (navigateToLogin) {
      await page.goto(AUTH_ROUTES.login);
      await page.waitForLoadState('networkidle');
    }

    // Fill in email
    await page.fill(AUTH_SELECTORS.login.emailInput, credentials.email);

    // Fill in password
    await page.fill(AUTH_SELECTORS.login.passwordInput, credentials.password);

    // Submit the form
    await page.click(AUTH_SELECTORS.login.submitButton);

    // Wait for response
    if (waitForRedirect) {
      // Wait for successful redirect away from login page
      await page.waitForURL((url) => !url.pathname.includes('/login'), {
        timeout: 10000,
      });
    }

    return { success: true };
  } catch (error) {
    const errorMessage = error instanceof Error ? error.message : 'Login failed';
    return { success: false, error: errorMessage };
  }
}

/**
 * Registers a new user via the registration form.
 * Navigates to register page, fills all fields, and submits.
 *
 * @param page - Playwright Page object
 * @param user - Complete test user data
 * @param options - Optional configuration
 * @returns AuthResult indicating success or failure
 *
 * @example
 * ```typescript
 * const user = generateTestUser();
 * const result = await registerUser(page, user);
 * expect(result.success).toBe(true);
 * ```
 */
export async function registerUser(
  page: Page,
  user: TestUser,
  options: {
    navigateToRegister?: boolean;
    waitForRedirect?: boolean;
  } = {}
): Promise<AuthResult> {
  const { navigateToRegister = true, waitForRedirect = true } = options;

  try {
    // Navigate to registration page if needed
    if (navigateToRegister) {
      await page.goto(AUTH_ROUTES.register);
      await page.waitForLoadState('networkidle');
    }

    // Fill in first name
    await page.fill(AUTH_SELECTORS.register.firstNameInput, user.profile.first_name);

    // Fill in last name
    await page.fill(AUTH_SELECTORS.register.lastNameInput, user.profile.last_name);

    // Fill in phone (optional)
    if (user.profile.phone_number) {
      await page.fill(AUTH_SELECTORS.register.phoneInput, user.profile.phone_number);
    }

    // Fill in email
    await page.fill(AUTH_SELECTORS.register.emailInput, user.email);

    // Fill in password
    await page.fill(AUTH_SELECTORS.register.passwordInput, user.password);

    // Fill in password confirmation
    await page.fill(AUTH_SELECTORS.register.confirmPasswordInput, user.password);

    // Submit the form
    await page.click(AUTH_SELECTORS.register.submitButton);

    // Wait for response
    if (waitForRedirect) {
      // Wait for redirect to login page after successful registration
      await page.waitForURL((url) => url.pathname.includes('/login'), {
        timeout: 10000,
      });
    }

    return { success: true };
  } catch (error) {
    const errorMessage = error instanceof Error ? error.message : 'Registration failed';
    return { success: false, error: errorMessage };
  }
}

/**
 * Logs out the current user.
 * Clicks logout button and waits for redirect to login page.
 *
 * @param page - Playwright Page object
 * @param options - Optional configuration
 * @returns AuthResult indicating success or failure
 *
 * @example
 * ```typescript
 * const result = await logoutUser(page);
 * expect(result.success).toBe(true);
 * await expect(page).toHaveURL('/login');
 * ```
 */
export async function logoutUser(
  page: Page,
  options: {
    waitForRedirect?: boolean;
  } = {}
): Promise<AuthResult> {
  const { waitForRedirect = true } = options;

  try {
    // Click logout button
    await page.click(AUTH_SELECTORS.logout.button);

    // Handle confirmation dialog if present
    const confirmButton = page.locator(AUTH_SELECTORS.logout.confirmButton);
    if (await confirmButton.isVisible({ timeout: 1000 }).catch(() => false)) {
      await confirmButton.click();
    }

    // Wait for redirect to login page
    if (waitForRedirect) {
      await page.waitForURL((url) => url.pathname.includes('/login'), {
        timeout: 10000,
      });
    }

    return { success: true };
  } catch (error) {
    const errorMessage = error instanceof Error ? error.message : 'Logout failed';
    return { success: false, error: errorMessage };
  }
}

/**
 * Registers and then logs in a new user in sequence.
 * Useful for tests that need an authenticated user without an existing account.
 *
 * @param page - Playwright Page object
 * @param user - Complete test user data
 * @returns AuthResult indicating success or failure
 *
 * @example
 * ```typescript
 * const user = generateTestUser();
 * const result = await registerAndLoginUser(page, user);
 * expect(result.success).toBe(true);
 * ```
 */
export async function registerAndLoginUser(
  page: Page,
  user: TestUser
): Promise<AuthResult> {
  // First register the user
  const registerResult = await registerUser(page, user);
  if (!registerResult.success) {
    return registerResult;
  }

  // Then login with the same credentials
  const loginResult = await loginUser(page, {
    email: user.email,
    password: user.password,
  });

  return loginResult;
}

/**
 * Checks if the user is currently authenticated.
 * Verifies authentication state by checking for authenticated UI elements.
 *
 * @param page - Playwright Page object
 * @returns Promise<boolean> - true if authenticated, false otherwise
 *
 * @example
 * ```typescript
 * const isLoggedIn = await isAuthenticated(page);
 * expect(isLoggedIn).toBe(true);
 * ```
 */
export async function isAuthenticated(page: Page): Promise<boolean> {
  try {
    // Check for authenticated-only elements (user menu, avatar, logout button)
    const userMenu = page.locator(AUTH_SELECTORS.common.userMenu);
    const logoutButton = page.locator(AUTH_SELECTORS.logout.button);

    const hasUserMenu = await userMenu.isVisible({ timeout: 2000 }).catch(() => false);
    const hasLogoutButton = await logoutButton.isVisible({ timeout: 2000 }).catch(() => false);

    return hasUserMenu || hasLogoutButton;
  } catch {
    return false;
  }
}

/**
 * Waits for a toast message to appear.
 * Useful for verifying success/error feedback after form submissions.
 *
 * @param page - Playwright Page object
 * @param type - Type of toast to wait for ('success' | 'error' | 'any')
 * @param timeout - Maximum time to wait in milliseconds
 * @returns Promise<string | null> - Toast message text or null if not found
 *
 * @example
 * ```typescript
 * await loginUser(page, credentials);
 * const toast = await waitForToast(page, 'success');
 * expect(toast).toContain('Successfully logged in');
 * ```
 */
export async function waitForToast(
  page: Page,
  type: 'success' | 'error' | 'any' = 'any',
  timeout: number = 5000
): Promise<string | null> {
  try {
    let selector: string;

    switch (type) {
      case 'success':
        selector = AUTH_SELECTORS.common.toastSuccess;
        break;
      case 'error':
        selector = AUTH_SELECTORS.common.toastError;
        break;
      default:
        selector = AUTH_SELECTORS.common.toast;
    }

    const toast = page.locator(selector);
    await toast.waitFor({ state: 'visible', timeout });

    return await toast.textContent();
  } catch {
    return null;
  }
}

/**
 * Clears authentication state by clearing cookies and localStorage.
 * Useful in beforeEach hooks to ensure clean test state.
 *
 * @param page - Playwright Page object
 *
 * @example
 * ```typescript
 * test.beforeEach(async ({ page }) => {
 *   await clearAuthState(page);
 * });
 * ```
 */
export async function clearAuthState(page: Page): Promise<void> {
  // Clear cookies
  await page.context().clearCookies();

  // Navigate to base URL first to ensure we can access localStorage
  await page.goto('/');

  // Clear localStorage and sessionStorage
  await page.evaluate(() => {
    localStorage.clear();
    sessionStorage.clear();
  });
}
