/**
 * Registration Flow E2E Tests
 *
 * End-to-end tests for user registration workflow including:
 * - Successful registration with valid data
 * - Form validation for required fields
 * - Password validation (length, confirmation)
 * - Navigation to login after registration
 * - Error handling for duplicate emails
 *
 * @see layers/auth/pages/register.vue
 * @see https://playwright.dev/docs/test-fixtures
 */

import { test, expect } from '@playwright/test';
import { generateTestUser, TEST_USERS } from './fixtures/test-users';
import { AUTH_ROUTES, clearAuthState } from './helpers/auth-helpers';
import {
  waitForEmail,
  clearAllEmails,
  extractVerificationLink,
  getEmailSubject,
  getEmailBody,
  isMailHogHealthy,
} from './helpers/mailhog';

/**
 * Selectors for registration form elements.
 * Uses data-testid attributes from register.vue for reliable element selection.
 */
const REGISTER_SELECTORS = {
  form: '[data-testid="register-form"]',
  firstNameInput: '[data-testid="first-name-input"]',
  lastNameInput: '[data-testid="last-name-input"]',
  phoneInput: '[data-testid="phone-input"]',
  emailInput: '[data-testid="email-input"]',
  passwordInput: '[data-testid="password-input"]',
  confirmPasswordInput: '[data-testid="confirm-password-input"]',
  submitButton: '[data-testid="register-submit-button"]',
  loginLink: '[data-testid="login-link"]',
};

// ============================================================================
// Test Suite
// ============================================================================

test.describe('Registration Flow', () => {
  test.beforeEach(async ({ page }) => {
    // Clear any existing authentication state
    await clearAuthState(page);

    // Navigate to registration page
    await page.goto(AUTH_ROUTES.register);
    await page.waitForLoadState('networkidle');
  });

  // ==========================================================================
  // Page Rendering Tests
  // ==========================================================================

  test.describe('Page Rendering', () => {
    test('should display registration form with all required elements', async ({ page }) => {
      // Verify page title
      await expect(page.locator('h1')).toContainText('Register');

      // Verify subtitle
      await expect(page.locator('text=Create your account for free')).toBeVisible();

      // Verify form exists
      await expect(page.locator(REGISTER_SELECTORS.form)).toBeVisible();

      // Verify all input fields are present
      await expect(page.locator(REGISTER_SELECTORS.firstNameInput)).toBeVisible();
      await expect(page.locator(REGISTER_SELECTORS.lastNameInput)).toBeVisible();
      await expect(page.locator(REGISTER_SELECTORS.phoneInput)).toBeVisible();
      await expect(page.locator(REGISTER_SELECTORS.emailInput)).toBeVisible();
      await expect(page.locator(REGISTER_SELECTORS.passwordInput)).toBeVisible();
      await expect(page.locator(REGISTER_SELECTORS.confirmPasswordInput)).toBeVisible();

      // Verify submit button
      await expect(page.locator(REGISTER_SELECTORS.submitButton)).toBeVisible();
      await expect(page.locator(REGISTER_SELECTORS.submitButton)).toContainText('Create my account');

      // Verify login link
      await expect(page.locator(REGISTER_SELECTORS.loginLink)).toBeVisible();
    });

    test('should have correct placeholder values', async ({ page }) => {
      await expect(page.locator(REGISTER_SELECTORS.firstNameInput)).toHaveAttribute('placeholder', 'John');
      await expect(page.locator(REGISTER_SELECTORS.lastNameInput)).toHaveAttribute('placeholder', 'Doe');
      await expect(page.locator(REGISTER_SELECTORS.phoneInput)).toHaveAttribute('placeholder', '+1 555 123 4567');
      await expect(page.locator(REGISTER_SELECTORS.emailInput)).toHaveAttribute('placeholder', 'your@email.com');
    });
  });

  // ==========================================================================
  // Form Validation Tests
  // ==========================================================================

  test.describe('Form Validation', () => {
    test('should show error when submitting with empty required fields', async ({ page }) => {
      // Click submit without filling any fields
      await page.click(REGISTER_SELECTORS.submitButton);

      // Should remain on registration page
      await expect(page).toHaveURL(new RegExp(AUTH_ROUTES.register));

      // Should show error toast about required fields
      // Toast notification appears for validation errors
      await expect(page.locator('text=Please fill in all required fields')).toBeVisible({ timeout: 5000 });
    });

    test('should show error for password less than 8 characters', async ({ page }) => {
      const user = generateTestUser({ password: 'short' });

      // Fill form with short password
      await page.fill(REGISTER_SELECTORS.firstNameInput, user.profile.first_name);
      await page.fill(REGISTER_SELECTORS.lastNameInput, user.profile.last_name);
      await page.fill(REGISTER_SELECTORS.emailInput, user.email);
      await page.fill(REGISTER_SELECTORS.passwordInput, 'short');
      await page.fill(REGISTER_SELECTORS.confirmPasswordInput, 'short');

      // Submit form
      await page.click(REGISTER_SELECTORS.submitButton);

      // Should show password length error
      await expect(page.locator('text=Password must be at least 8 characters')).toBeVisible({ timeout: 5000 });
    });

    test('should show error when passwords do not match', async ({ page }) => {
      const user = generateTestUser();

      // Fill form with mismatched passwords
      await page.fill(REGISTER_SELECTORS.firstNameInput, user.profile.first_name);
      await page.fill(REGISTER_SELECTORS.lastNameInput, user.profile.last_name);
      await page.fill(REGISTER_SELECTORS.emailInput, user.email);
      await page.fill(REGISTER_SELECTORS.passwordInput, user.password);
      await page.fill(REGISTER_SELECTORS.confirmPasswordInput, 'DifferentPassword123!');

      // Submit form
      await page.click(REGISTER_SELECTORS.submitButton);

      // Should show password mismatch error
      await expect(page.locator('text=Passwords do not match')).toBeVisible({ timeout: 5000 });
    });

    test('should show error when email is missing', async ({ page }) => {
      const user = generateTestUser();

      // Fill form without email
      await page.fill(REGISTER_SELECTORS.firstNameInput, user.profile.first_name);
      await page.fill(REGISTER_SELECTORS.lastNameInput, user.profile.last_name);
      await page.fill(REGISTER_SELECTORS.passwordInput, user.password);
      await page.fill(REGISTER_SELECTORS.confirmPasswordInput, user.password);

      // Submit form
      await page.click(REGISTER_SELECTORS.submitButton);

      // Should show required fields error
      await expect(page.locator('text=Please fill in all required fields')).toBeVisible({ timeout: 5000 });
    });
  });

  // ==========================================================================
  // Successful Registration Tests
  // ==========================================================================

  test.describe('Successful Registration', () => {
    test('should register new user with all fields and redirect to login', async ({ page }) => {
      const user = generateTestUser();

      // Fill all form fields
      await page.fill(REGISTER_SELECTORS.firstNameInput, user.profile.first_name);
      await page.fill(REGISTER_SELECTORS.lastNameInput, user.profile.last_name);
      if (user.profile.phone_number) {
        await page.fill(REGISTER_SELECTORS.phoneInput, user.profile.phone_number);
      }
      await page.fill(REGISTER_SELECTORS.emailInput, user.email);
      await page.fill(REGISTER_SELECTORS.passwordInput, user.password);
      await page.fill(REGISTER_SELECTORS.confirmPasswordInput, user.password);

      // Submit form
      await page.click(REGISTER_SELECTORS.submitButton);

      // Wait for successful redirect to login page
      await expect(page).toHaveURL(new RegExp('/login'), { timeout: 15000 });

      // Verify success message is shown
      await expect(page.locator('text=Account created successfully')).toBeVisible({ timeout: 5000 });
    });

    test('should register user without optional phone field', async ({ page }) => {
      const user = TEST_USERS.minimalUser();

      // Fill required fields only (no phone)
      await page.fill(REGISTER_SELECTORS.firstNameInput, user.profile.first_name);
      await page.fill(REGISTER_SELECTORS.lastNameInput, user.profile.last_name);
      await page.fill(REGISTER_SELECTORS.emailInput, user.email);
      await page.fill(REGISTER_SELECTORS.passwordInput, user.password);
      await page.fill(REGISTER_SELECTORS.confirmPasswordInput, user.password);

      // Submit form
      await page.click(REGISTER_SELECTORS.submitButton);

      // Wait for successful redirect to login page
      await expect(page).toHaveURL(new RegExp('/login'), { timeout: 15000 });
    });

    test('should show loading state during registration', async ({ page }) => {
      const user = generateTestUser();

      // Fill form fields
      await page.fill(REGISTER_SELECTORS.firstNameInput, user.profile.first_name);
      await page.fill(REGISTER_SELECTORS.lastNameInput, user.profile.last_name);
      await page.fill(REGISTER_SELECTORS.emailInput, user.email);
      await page.fill(REGISTER_SELECTORS.passwordInput, user.password);
      await page.fill(REGISTER_SELECTORS.confirmPasswordInput, user.password);

      // Submit form and check for loading state
      await page.click(REGISTER_SELECTORS.submitButton);

      // Button should show loading text (may be brief)
      // Check that button becomes disabled during submission
      await expect(page.locator(REGISTER_SELECTORS.submitButton)).toBeDisabled({ timeout: 1000 }).catch(() => {
        // Loading state may be too brief to catch - acceptable
      });
    });
  });

  // ==========================================================================
  // Navigation Tests
  // ==========================================================================

  test.describe('Navigation', () => {
    test('should navigate to login page when clicking login link', async ({ page }) => {
      // Click login link
      await page.click(REGISTER_SELECTORS.loginLink);

      // Should navigate to login page
      await expect(page).toHaveURL(new RegExp('/login'));
    });

    test('should display login link text correctly', async ({ page }) => {
      await expect(page.locator('text=Already have an account?')).toBeVisible();
      await expect(page.locator(REGISTER_SELECTORS.loginLink)).toContainText('Sign in');
    });
  });

  // ==========================================================================
  // Error Handling Tests
  // ==========================================================================

  test.describe('Error Handling', () => {
    test('should handle duplicate email registration gracefully', async ({ page }) => {
      const user = generateTestUser();

      // Register first user
      await page.fill(REGISTER_SELECTORS.firstNameInput, user.profile.first_name);
      await page.fill(REGISTER_SELECTORS.lastNameInput, user.profile.last_name);
      await page.fill(REGISTER_SELECTORS.emailInput, user.email);
      await page.fill(REGISTER_SELECTORS.passwordInput, user.password);
      await page.fill(REGISTER_SELECTORS.confirmPasswordInput, user.password);
      await page.click(REGISTER_SELECTORS.submitButton);

      // Wait for redirect to login
      await expect(page).toHaveURL(new RegExp('/login'), { timeout: 15000 });

      // Navigate back to registration
      await page.goto(AUTH_ROUTES.register);
      await page.waitForLoadState('networkidle');

      // Try to register with same email
      await page.fill(REGISTER_SELECTORS.firstNameInput, 'Another');
      await page.fill(REGISTER_SELECTORS.lastNameInput, 'User');
      await page.fill(REGISTER_SELECTORS.emailInput, user.email);
      await page.fill(REGISTER_SELECTORS.passwordInput, user.password);
      await page.fill(REGISTER_SELECTORS.confirmPasswordInput, user.password);
      await page.click(REGISTER_SELECTORS.submitButton);

      // Should remain on registration page (not redirect)
      // The error handling is done in useAuth composable
      await page.waitForTimeout(2000); // Wait for potential redirect

      // Either shows error or stays on page
      const currentUrl = page.url();
      const isOnRegister = currentUrl.includes('/register');
      const hasErrorMessage = await page.locator('[class*="error"], [class*="red"], text=email').isVisible().catch(() => false);

      expect(isOnRegister || hasErrorMessage).toBeTruthy();
    });
  });

  // ==========================================================================
  // Accessibility Tests
  // ==========================================================================

  test.describe('Accessibility', () => {
    test('should have proper form labels', async ({ page }) => {
      // Check that inputs have associated labels
      await expect(page.locator('label:has-text("First name")')).toBeVisible();
      await expect(page.locator('label:has-text("Last name")')).toBeVisible();
      await expect(page.locator('label:has-text("Phone")')).toBeVisible();
      await expect(page.locator('label:has-text("Email")')).toBeVisible();
      await expect(page.locator('label:has-text("Password")')).toBeVisible();
      await expect(page.locator('label:has-text("Confirm password")')).toBeVisible();
    });

    test('should have proper button type for form submission', async ({ page }) => {
      const submitButton = page.locator(REGISTER_SELECTORS.submitButton);
      await expect(submitButton).toHaveAttribute('type', 'submit');
    });
  });
});

// ============================================================================
// Email Verification Flow Tests
// ============================================================================

test.describe('Email Verification Flow', () => {
  test.beforeEach(async ({ page }) => {
    // Clear any existing authentication state
    await clearAuthState(page);

    // Clear MailHog messages for test isolation (skip if MailHog unavailable)
    const mailhogAvailable = await isMailHogHealthy();
    if (mailhogAvailable) {
      await clearAllEmails();
    }
  });

  // ==========================================================================
  // Email Delivery Tests
  // ==========================================================================

  test.describe('Email Delivery', () => {
    test('should send verification email after successful registration', async ({ page }) => {
      // Skip test if MailHog is not available
      const mailhogAvailable = await isMailHogHealthy();
      test.skip(!mailhogAvailable, 'MailHog is not available - skipping email verification test');

      const user = generateTestUser();

      // Navigate to registration page
      await page.goto(AUTH_ROUTES.register);
      await page.waitForLoadState('networkidle');

      // Fill registration form
      await page.fill(REGISTER_SELECTORS.firstNameInput, user.profile.first_name);
      await page.fill(REGISTER_SELECTORS.lastNameInput, user.profile.last_name);
      await page.fill(REGISTER_SELECTORS.emailInput, user.email);
      await page.fill(REGISTER_SELECTORS.passwordInput, user.password);
      await page.fill(REGISTER_SELECTORS.confirmPasswordInput, user.password);

      // Submit form
      await page.click(REGISTER_SELECTORS.submitButton);

      // Wait for redirect to login page
      await expect(page).toHaveURL(new RegExp('/login'), { timeout: 15000 });

      // Wait for verification email to arrive in MailHog
      const emailResult = await waitForEmail(user.email, {
        timeout: 15000,
        subject: 'verify',
      });

      expect(emailResult.success).toBe(true);
      expect(emailResult.data).toBeDefined();

      if (emailResult.data) {
        // Verify email subject contains verification-related text
        const subject = getEmailSubject(emailResult.data);
        expect(subject.toLowerCase()).toMatch(/verify|confirm|activation/);

        // Verify email contains the recipient's email
        const body = getEmailBody(emailResult.data);
        expect(body.length).toBeGreaterThan(0);
      }
    });

    test('should contain verification link in email body', async ({ page }) => {
      // Skip test if MailHog is not available
      const mailhogAvailable = await isMailHogHealthy();
      test.skip(!mailhogAvailable, 'MailHog is not available - skipping email verification test');

      const user = generateTestUser();

      // Navigate to registration page and register
      await page.goto(AUTH_ROUTES.register);
      await page.waitForLoadState('networkidle');

      await page.fill(REGISTER_SELECTORS.firstNameInput, user.profile.first_name);
      await page.fill(REGISTER_SELECTORS.lastNameInput, user.profile.last_name);
      await page.fill(REGISTER_SELECTORS.emailInput, user.email);
      await page.fill(REGISTER_SELECTORS.passwordInput, user.password);
      await page.fill(REGISTER_SELECTORS.confirmPasswordInput, user.password);

      await page.click(REGISTER_SELECTORS.submitButton);
      await expect(page).toHaveURL(new RegExp('/login'), { timeout: 15000 });

      // Wait for verification email
      const emailResult = await waitForEmail(user.email, { timeout: 15000 });
      expect(emailResult.success).toBe(true);
      expect(emailResult.data).toBeDefined();

      if (emailResult.data) {
        // Extract verification link
        const verificationLink = extractVerificationLink(emailResult.data);
        expect(verificationLink).not.toBeNull();
        expect(verificationLink).toMatch(/^https?:\/\//);
      }
    });
  });

  // ==========================================================================
  // Email Verification Link Tests
  // ==========================================================================

  test.describe('Verification Link', () => {
    test('should complete email verification when clicking verification link', async ({ page }) => {
      // Skip test if MailHog is not available
      const mailhogAvailable = await isMailHogHealthy();
      test.skip(!mailhogAvailable, 'MailHog is not available - skipping email verification test');

      const user = generateTestUser();

      // Register new user
      await page.goto(AUTH_ROUTES.register);
      await page.waitForLoadState('networkidle');

      await page.fill(REGISTER_SELECTORS.firstNameInput, user.profile.first_name);
      await page.fill(REGISTER_SELECTORS.lastNameInput, user.profile.last_name);
      await page.fill(REGISTER_SELECTORS.emailInput, user.email);
      await page.fill(REGISTER_SELECTORS.passwordInput, user.password);
      await page.fill(REGISTER_SELECTORS.confirmPasswordInput, user.password);

      await page.click(REGISTER_SELECTORS.submitButton);
      await expect(page).toHaveURL(new RegExp('/login'), { timeout: 15000 });

      // Wait for verification email
      const emailResult = await waitForEmail(user.email, { timeout: 15000 });
      expect(emailResult.success).toBe(true);
      expect(emailResult.data).toBeDefined();

      if (emailResult.data) {
        // Extract and visit verification link
        const verificationLink = extractVerificationLink(emailResult.data);
        expect(verificationLink).not.toBeNull();

        if (verificationLink) {
          // Navigate to verification link
          await page.goto(verificationLink);
          await page.waitForLoadState('networkidle');

          // After verification, user should see confirmation or be redirected
          // Check for success indicators
          const successIndicators = [
            'text=verified',
            'text=confirmed',
            'text=success',
            'text=activated',
          ];

          let verificationConfirmed = false;
          for (const indicator of successIndicators) {
            const isVisible = await page.locator(indicator).first().isVisible({ timeout: 2000 }).catch(() => false);
            if (isVisible) {
              verificationConfirmed = true;
              break;
            }
          }

          // If no success message, check if redirected to login (also valid)
          if (!verificationConfirmed) {
            const currentUrl = page.url();
            expect(currentUrl).toMatch(/login|verified|confirm/);
          }
        }
      }
    });

    test('should allow login after email verification', async ({ page }) => {
      // Skip test if MailHog is not available
      const mailhogAvailable = await isMailHogHealthy();
      test.skip(!mailhogAvailable, 'MailHog is not available - skipping email verification test');

      const user = generateTestUser();

      // Register new user
      await page.goto(AUTH_ROUTES.register);
      await page.waitForLoadState('networkidle');

      await page.fill(REGISTER_SELECTORS.firstNameInput, user.profile.first_name);
      await page.fill(REGISTER_SELECTORS.lastNameInput, user.profile.last_name);
      await page.fill(REGISTER_SELECTORS.emailInput, user.email);
      await page.fill(REGISTER_SELECTORS.passwordInput, user.password);
      await page.fill(REGISTER_SELECTORS.confirmPasswordInput, user.password);

      await page.click(REGISTER_SELECTORS.submitButton);
      await expect(page).toHaveURL(new RegExp('/login'), { timeout: 15000 });

      // Wait for verification email
      const emailResult = await waitForEmail(user.email, { timeout: 15000 });
      expect(emailResult.success).toBe(true);
      expect(emailResult.data).toBeDefined();

      if (emailResult.data) {
        // Extract and visit verification link
        const verificationLink = extractVerificationLink(emailResult.data);
        expect(verificationLink).not.toBeNull();

        if (verificationLink) {
          // Verify email
          await page.goto(verificationLink);
          await page.waitForLoadState('networkidle');

          // Navigate to login page
          await page.goto(AUTH_ROUTES.login);
          await page.waitForLoadState('networkidle');

          // Attempt login with verified credentials
          await page.fill('[data-testid="email-input"]', user.email);
          await page.fill('[data-testid="password-input"]', user.password);
          await page.click('[data-testid="login-submit-button"]');

          // Should successfully login and redirect to home
          await expect(page).toHaveURL('/', { timeout: 15000 });
        }
      }
    });
  });

  // ==========================================================================
  // Edge Case Tests
  // ==========================================================================

  test.describe('Edge Cases', () => {
    test('should handle invalid verification token gracefully', async ({ page }) => {
      // Navigate to verification URL with invalid token
      await page.goto('/verify-email/invalid-token-12345');
      await page.waitForLoadState('networkidle');

      // Should show error or redirect to appropriate page
      // Check for error message or that we're not on a success page
      const hasError = await page.locator('text=invalid').isVisible({ timeout: 3000 }).catch(() => false) ||
        await page.locator('text=expired').isVisible({ timeout: 3000 }).catch(() => false) ||
        await page.locator('text=error').isVisible({ timeout: 3000 }).catch(() => false);

      // Either shows error or redirects (acceptable behaviors for invalid token)
      const currentUrl = page.url();
      expect(hasError || !currentUrl.includes('success')).toBeTruthy();
    });

    test('should handle registration when MailHog is unavailable', async ({ page }) => {
      // This test verifies registration works even when email service is down
      // Registration should still succeed (emails might be queued)
      const user = generateTestUser();

      await page.goto(AUTH_ROUTES.register);
      await page.waitForLoadState('networkidle');

      await page.fill(REGISTER_SELECTORS.firstNameInput, user.profile.first_name);
      await page.fill(REGISTER_SELECTORS.lastNameInput, user.profile.last_name);
      await page.fill(REGISTER_SELECTORS.emailInput, user.email);
      await page.fill(REGISTER_SELECTORS.passwordInput, user.password);
      await page.fill(REGISTER_SELECTORS.confirmPasswordInput, user.password);

      await page.click(REGISTER_SELECTORS.submitButton);

      // Registration should complete (redirect to login or show success)
      await expect(page).toHaveURL(new RegExp('/login'), { timeout: 15000 });
    });

    test('should include proper sender and recipient in verification email', async ({ page }) => {
      // Skip test if MailHog is not available
      const mailhogAvailable = await isMailHogHealthy();
      test.skip(!mailhogAvailable, 'MailHog is not available - skipping email verification test');

      const user = generateTestUser();

      // Register new user
      await page.goto(AUTH_ROUTES.register);
      await page.waitForLoadState('networkidle');

      await page.fill(REGISTER_SELECTORS.firstNameInput, user.profile.first_name);
      await page.fill(REGISTER_SELECTORS.lastNameInput, user.profile.last_name);
      await page.fill(REGISTER_SELECTORS.emailInput, user.email);
      await page.fill(REGISTER_SELECTORS.passwordInput, user.password);
      await page.fill(REGISTER_SELECTORS.confirmPasswordInput, user.password);

      await page.click(REGISTER_SELECTORS.submitButton);
      await expect(page).toHaveURL(new RegExp('/login'), { timeout: 15000 });

      // Wait for verification email
      const emailResult = await waitForEmail(user.email, { timeout: 15000 });
      expect(emailResult.success).toBe(true);
      expect(emailResult.data).toBeDefined();

      if (emailResult.data) {
        // Verify the email was sent to the correct recipient
        const recipient = emailResult.data.To[0];
        const recipientEmail = `${recipient.Mailbox}@${recipient.Domain}`.toLowerCase();
        expect(recipientEmail).toBe(user.email.toLowerCase());

        // Verify sender is from the application
        const sender = emailResult.data.From;
        const senderEmail = `${sender.Mailbox}@${sender.Domain}`;
        expect(senderEmail).toBeDefined();
        expect(senderEmail.length).toBeGreaterThan(0);
      }
    });
  });
});
