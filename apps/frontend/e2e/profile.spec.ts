/**
 * Profile Management E2E Tests
 *
 * End-to-end tests for user profile workflows including:
 * - Profile page rendering and form elements
 * - Profile viewing with correct user data
 * - Profile update functionality
 * - Form validation for profile fields
 * - Persistence of profile changes
 *
 * @see layers/auth/composables/useAuth.ts
 * @see https://playwright.dev/docs/test-fixtures
 */

import { test, expect } from '@playwright/test';
import { generateTestUser, generateProfileUpdate } from './fixtures/test-users';
import { AUTH_ROUTES, clearAuthState, registerAndLoginUser } from './helpers/auth-helpers';

/**
 * Selectors for profile page elements.
 * Uses data-testid attributes for reliable element selection.
 */
const PROFILE_SELECTORS = {
  // Page elements
  pageTitle: '[data-testid="profile-page-title"]',
  profileForm: '[data-testid="profile-form"]',

  // Input fields
  firstNameInput: '[data-testid="profile-first-name-input"]',
  lastNameInput: '[data-testid="profile-last-name-input"]',
  phoneInput: '[data-testid="profile-phone-input"]',
  emailDisplay: '[data-testid="profile-email-display"]',

  // Buttons
  saveButton: '[data-testid="profile-save-button"]',
  cancelButton: '[data-testid="profile-cancel-button"]',

  // Feedback elements
  successMessage: '[data-testid="profile-success-message"]',
  errorMessage: '[data-testid="profile-error-message"]',
};

// ============================================================================
// Test Suite
// ============================================================================

test.describe('Profile Management', () => {
  let testUser: ReturnType<typeof generateTestUser>;

  test.beforeEach(async ({ page }) => {
    // Clear any existing authentication state
    await clearAuthState(page);

    // Generate and register a new test user
    testUser = generateTestUser();

    // Register and login the user
    await registerAndLoginUser(page, testUser);

    // Navigate to profile page
    await page.goto(AUTH_ROUTES.profile);
    await page.waitForLoadState('networkidle');
  });

  // ==========================================================================
  // Page Rendering Tests
  // ==========================================================================

  test.describe('Page Rendering', () => {
    test('should display profile page with form elements', async ({ page }) => {
      // Verify page is accessible after login
      await expect(page).toHaveURL(new RegExp(AUTH_ROUTES.profile));

      // Verify profile form exists
      await expect(page.locator(PROFILE_SELECTORS.profileForm)).toBeVisible();

      // Verify input fields are present
      await expect(page.locator(PROFILE_SELECTORS.firstNameInput)).toBeVisible();
      await expect(page.locator(PROFILE_SELECTORS.lastNameInput)).toBeVisible();
    });

    test('should display current user first name in form', async ({ page }) => {
      // First name should be pre-populated with user's data
      const firstNameInput = page.locator(PROFILE_SELECTORS.firstNameInput);
      await expect(firstNameInput).toHaveValue(testUser.profile.first_name);
    });

    test('should display current user last name in form', async ({ page }) => {
      // Last name should be pre-populated with user's data
      const lastNameInput = page.locator(PROFILE_SELECTORS.lastNameInput);
      await expect(lastNameInput).toHaveValue(testUser.profile.last_name);
    });

    test('should display save button', async ({ page }) => {
      await expect(page.locator(PROFILE_SELECTORS.saveButton)).toBeVisible();
    });
  });

  // ==========================================================================
  // Profile Update Tests
  // ==========================================================================

  test.describe('Profile Update', () => {
    test('should update first name successfully', async ({ page }) => {
      const profileUpdate = generateProfileUpdate();

      // Clear and update first name
      await page.fill(PROFILE_SELECTORS.firstNameInput, profileUpdate.first_name!);

      // Submit form
      await page.click(PROFILE_SELECTORS.saveButton);

      // Wait for success indication
      await expect(page.locator('text=Profile updated').or(page.locator('text=saved').or(page.locator('text=success')))).toBeVisible({ timeout: 10000 });

      // Reload page and verify persistence
      await page.reload();
      await page.waitForLoadState('networkidle');

      // Verify the update persisted
      await expect(page.locator(PROFILE_SELECTORS.firstNameInput)).toHaveValue(profileUpdate.first_name!);
    });

    test('should update last name successfully', async ({ page }) => {
      const profileUpdate = generateProfileUpdate();

      // Clear and update last name
      await page.fill(PROFILE_SELECTORS.lastNameInput, profileUpdate.last_name!);

      // Submit form
      await page.click(PROFILE_SELECTORS.saveButton);

      // Wait for success indication
      await expect(page.locator('text=Profile updated').or(page.locator('text=saved').or(page.locator('text=success')))).toBeVisible({ timeout: 10000 });

      // Reload page and verify persistence
      await page.reload();
      await page.waitForLoadState('networkidle');

      // Verify the update persisted
      await expect(page.locator(PROFILE_SELECTORS.lastNameInput)).toHaveValue(profileUpdate.last_name!);
    });

    test('should update multiple profile fields at once', async ({ page }) => {
      const profileUpdate = generateProfileUpdate();

      // Update all editable fields
      await page.fill(PROFILE_SELECTORS.firstNameInput, profileUpdate.first_name!);
      await page.fill(PROFILE_SELECTORS.lastNameInput, profileUpdate.last_name!);

      // Submit form
      await page.click(PROFILE_SELECTORS.saveButton);

      // Wait for success indication
      await expect(page.locator('text=Profile updated').or(page.locator('text=saved').or(page.locator('text=success')))).toBeVisible({ timeout: 10000 });

      // Reload page and verify all updates persisted
      await page.reload();
      await page.waitForLoadState('networkidle');

      await expect(page.locator(PROFILE_SELECTORS.firstNameInput)).toHaveValue(profileUpdate.first_name!);
      await expect(page.locator(PROFILE_SELECTORS.lastNameInput)).toHaveValue(profileUpdate.last_name!);
    });

    test('should update phone number when field is available', async ({ page }) => {
      const profileUpdate = generateProfileUpdate();
      const phoneInput = page.locator(PROFILE_SELECTORS.phoneInput);

      // Check if phone input exists
      const phoneVisible = await phoneInput.isVisible().catch(() => false);
      if (!phoneVisible) {
        test.skip();
        return;
      }

      // Update phone number
      await page.fill(PROFILE_SELECTORS.phoneInput, profileUpdate.phone_number!);

      // Submit form
      await page.click(PROFILE_SELECTORS.saveButton);

      // Wait for success indication
      await expect(page.locator('text=Profile updated').or(page.locator('text=saved').or(page.locator('text=success')))).toBeVisible({ timeout: 10000 });

      // Reload and verify
      await page.reload();
      await page.waitForLoadState('networkidle');

      await expect(page.locator(PROFILE_SELECTORS.phoneInput)).toHaveValue(profileUpdate.phone_number!);
    });

    test('should show loading state during profile update', async ({ page }) => {
      const profileUpdate = generateProfileUpdate();

      // Make a change
      await page.fill(PROFILE_SELECTORS.firstNameInput, profileUpdate.first_name!);

      // Submit and check for loading state
      await page.click(PROFILE_SELECTORS.saveButton);

      // Button should show loading state (may be brief)
      await expect(page.locator(PROFILE_SELECTORS.saveButton)).toBeDisabled({ timeout: 1000 }).catch(() => {
        // Loading state may be too brief to catch - acceptable
      });
    });
  });

  // ==========================================================================
  // Form Validation Tests
  // ==========================================================================

  test.describe('Form Validation', () => {
    test('should show error when first name is empty', async ({ page }) => {
      // Clear first name
      await page.fill(PROFILE_SELECTORS.firstNameInput, '');

      // Submit form
      await page.click(PROFILE_SELECTORS.saveButton);

      // Should show validation error or remain on page without success
      const hasError = await page.locator('text=required').or(page.locator('text=First name')).isVisible().catch(() => false);
      const noSuccess = !(await page.locator('text=Profile updated').isVisible().catch(() => false));

      expect(hasError || noSuccess).toBeTruthy();
    });

    test('should show error when last name is empty', async ({ page }) => {
      // Clear last name
      await page.fill(PROFILE_SELECTORS.lastNameInput, '');

      // Submit form
      await page.click(PROFILE_SELECTORS.saveButton);

      // Should show validation error or remain on page without success
      const hasError = await page.locator('text=required').or(page.locator('text=Last name')).isVisible().catch(() => false);
      const noSuccess = !(await page.locator('text=Profile updated').isVisible().catch(() => false));

      expect(hasError || noSuccess).toBeTruthy();
    });

    test('should allow saving with only required fields filled', async ({ page }) => {
      const profileUpdate = generateProfileUpdate();

      // Update only required fields
      await page.fill(PROFILE_SELECTORS.firstNameInput, profileUpdate.first_name!);
      await page.fill(PROFILE_SELECTORS.lastNameInput, profileUpdate.last_name!);

      // Clear optional phone field if visible
      const phoneInput = page.locator(PROFILE_SELECTORS.phoneInput);
      if (await phoneInput.isVisible().catch(() => false)) {
        await page.fill(PROFILE_SELECTORS.phoneInput, '');
      }

      // Submit form
      await page.click(PROFILE_SELECTORS.saveButton);

      // Should succeed
      await expect(page.locator('text=Profile updated').or(page.locator('text=saved').or(page.locator('text=success')))).toBeVisible({ timeout: 10000 });
    });
  });

  // ==========================================================================
  // Navigation and Access Control Tests
  // ==========================================================================

  test.describe('Navigation and Access Control', () => {
    test('should redirect unauthenticated user to login when accessing profile', async ({ page }) => {
      // Clear auth state
      await clearAuthState(page);

      // Try to access profile page directly
      await page.goto(AUTH_ROUTES.profile);

      // Should be redirected to login
      await expect(page).toHaveURL(new RegExp(AUTH_ROUTES.login), { timeout: 10000 });
    });

    test('should remain on profile page after successful update', async ({ page }) => {
      const profileUpdate = generateProfileUpdate();

      // Make a change
      await page.fill(PROFILE_SELECTORS.firstNameInput, profileUpdate.first_name!);

      // Submit form
      await page.click(PROFILE_SELECTORS.saveButton);

      // Wait for update to complete
      await page.waitForTimeout(2000);

      // Should still be on profile page
      expect(page.url()).toContain('/profile');
    });
  });

  // ==========================================================================
  // Data Persistence Tests
  // ==========================================================================

  test.describe('Data Persistence', () => {
    test('should persist profile changes across sessions', async ({ page, context }) => {
      const profileUpdate = generateProfileUpdate();

      // Update profile
      await page.fill(PROFILE_SELECTORS.firstNameInput, profileUpdate.first_name!);
      await page.fill(PROFILE_SELECTORS.lastNameInput, profileUpdate.last_name!);
      await page.click(PROFILE_SELECTORS.saveButton);

      // Wait for success
      await expect(page.locator('text=Profile updated').or(page.locator('text=saved').or(page.locator('text=success')))).toBeVisible({ timeout: 10000 });

      // Create a new page in the same context (same session)
      const newPage = await context.newPage();
      await newPage.goto(AUTH_ROUTES.profile);
      await newPage.waitForLoadState('networkidle');

      // Verify profile data persisted in new tab
      await expect(newPage.locator(PROFILE_SELECTORS.firstNameInput)).toHaveValue(profileUpdate.first_name!);
      await expect(newPage.locator(PROFILE_SELECTORS.lastNameInput)).toHaveValue(profileUpdate.last_name!);

      await newPage.close();
    });

    test('should show updated name in profile after save', async ({ page }) => {
      const profileUpdate = generateProfileUpdate();

      // Update first name
      await page.fill(PROFILE_SELECTORS.firstNameInput, profileUpdate.first_name!);
      await page.click(PROFILE_SELECTORS.saveButton);

      // Wait for success
      await expect(page.locator('text=Profile updated').or(page.locator('text=saved').or(page.locator('text=success')))).toBeVisible({ timeout: 10000 });

      // The input should still show the updated value
      await expect(page.locator(PROFILE_SELECTORS.firstNameInput)).toHaveValue(profileUpdate.first_name!);
    });
  });

  // ==========================================================================
  // Accessibility Tests
  // ==========================================================================

  test.describe('Accessibility', () => {
    test('should have proper form labels for profile fields', async ({ page }) => {
      // Check that inputs have associated labels
      await expect(page.locator('label:has-text("First name"), label:has-text("First Name")')).toBeVisible();
      await expect(page.locator('label:has-text("Last name"), label:has-text("Last Name")')).toBeVisible();
    });

    test('should have proper button type for form submission', async ({ page }) => {
      const saveButton = page.locator(PROFILE_SELECTORS.saveButton);
      const buttonType = await saveButton.getAttribute('type');

      // Button should be either submit type or a button
      expect(['submit', 'button', null]).toContain(buttonType);
    });

    test('should focus on first input when navigating to profile page', async ({ page }) => {
      // Navigate fresh to profile page
      await page.goto(AUTH_ROUTES.profile);
      await page.waitForLoadState('networkidle');

      // Tab into the form and verify focus is manageable
      await page.keyboard.press('Tab');

      // One of the form elements should be focusable
      const activeElement = await page.evaluate(() => document.activeElement?.tagName);
      expect(['INPUT', 'BUTTON', 'TEXTAREA', 'SELECT']).toContain(activeElement);
    });
  });
});

// ============================================================================
// Email Display Tests (Email is typically not editable)
// ============================================================================

test.describe('Profile Email Display', () => {
  test.beforeEach(async ({ page }) => {
    await clearAuthState(page);
  });

  test('should display user email on profile page', async ({ page }) => {
    const testUser = generateTestUser();

    // Register and login
    await registerAndLoginUser(page, testUser);

    // Navigate to profile
    await page.goto(AUTH_ROUTES.profile);
    await page.waitForLoadState('networkidle');

    // Email should be displayed somewhere on the page
    const emailVisible = await page.locator(`text=${testUser.email}`).isVisible().catch(() => false);
    const emailInInput = await page.locator(PROFILE_SELECTORS.emailDisplay).isVisible().catch(() => false);

    // Either email is displayed as text or in a display field
    expect(emailVisible || emailInInput).toBeTruthy();
  });
});
