/**
 * Test User Fixtures
 *
 * Factory functions for generating unique test user data.
 * Uses timestamp-based emails to prevent conflicts during parallel test execution.
 *
 * @see https://playwright.dev/docs/test-fixtures
 */

/**
 * Test user profile data
 */
export interface TestUserProfile {
  first_name: string;
  last_name: string;
  phone_number?: string;
}

/**
 * Complete test user registration data
 */
export interface TestUser {
  email: string;
  password: string;
  profile: TestUserProfile;
}

/**
 * Login credentials for authentication tests
 */
export interface TestLoginCredentials {
  email: string;
  password: string;
}

/**
 * Test profile update data
 */
export interface TestProfileUpdate {
  first_name?: string;
  last_name?: string;
  phone_number?: string;
}

// Default test password that meets security requirements (8+ characters, complexity)
const DEFAULT_TEST_PASSWORD = 'SecureTestPass123!';

// Default test phone number
const DEFAULT_TEST_PHONE = '+1 555 123 4567';

/**
 * Generates a unique test email using timestamp and random suffix.
 * Format: test-{timestamp}-{random}@e2e.test
 *
 * @param prefix - Optional prefix for the email (default: 'test')
 * @returns Unique email string
 */
export function generateTestEmail(prefix: string = 'test'): string {
  const timestamp = Date.now();
  const random = Math.random().toString(36).substring(2, 8);
  return `${prefix}-${timestamp}-${random}@e2e.test`;
}

/**
 * Generates a unique test user with all registration fields.
 * Creates unique email to avoid conflicts between test runs.
 *
 * @param overrides - Optional partial user data to override defaults
 * @returns Complete test user object
 */
export function generateTestUser(overrides?: Partial<TestUser>): TestUser {
  const timestamp = Date.now();
  const random = Math.random().toString(36).substring(2, 6);

  const defaultUser: TestUser = {
    email: generateTestEmail(),
    password: DEFAULT_TEST_PASSWORD,
    profile: {
      first_name: `TestFirst${random}`,
      last_name: `TestLast${random}`,
      phone_number: DEFAULT_TEST_PHONE,
    },
  };

  // Merge overrides with defaults
  if (overrides) {
    return {
      ...defaultUser,
      ...overrides,
      profile: {
        ...defaultUser.profile,
        ...overrides.profile,
      },
    };
  }

  return defaultUser;
}

/**
 * Generates login credentials from an existing test user.
 *
 * @param user - Test user to extract credentials from
 * @returns Login credentials object
 */
export function getLoginCredentials(user: TestUser): TestLoginCredentials {
  return {
    email: user.email,
    password: user.password,
  };
}

/**
 * Generates login credentials with custom email and default password.
 *
 * @param email - Email address
 * @param password - Optional password (defaults to secure test password)
 * @returns Login credentials object
 */
export function generateLoginCredentials(
  email?: string,
  password: string = DEFAULT_TEST_PASSWORD
): TestLoginCredentials {
  return {
    email: email ?? generateTestEmail(),
    password,
  };
}

/**
 * Generates random profile update data for testing profile edits.
 *
 * @param overrides - Optional partial profile data to override defaults
 * @returns Profile update data
 */
export function generateProfileUpdate(overrides?: Partial<TestProfileUpdate>): TestProfileUpdate {
  const random = Math.random().toString(36).substring(2, 6);

  const defaultUpdate: TestProfileUpdate = {
    first_name: `UpdatedFirst${random}`,
    last_name: `UpdatedLast${random}`,
    phone_number: `+1 555 ${Math.floor(Math.random() * 900) + 100} ${Math.floor(Math.random() * 9000) + 1000}`,
  };

  return {
    ...defaultUpdate,
    ...overrides,
  };
}

/**
 * Predefined test users for specific scenarios.
 * Use these for consistent test data when unique emails aren't required.
 */
export const TEST_USERS = {
  /**
   * Standard valid user for registration tests
   */
  validUser: (): TestUser => generateTestUser(),

  /**
   * User with minimal required fields (no phone)
   */
  minimalUser: (): TestUser =>
    generateTestUser({
      profile: {
        first_name: 'Minimal',
        last_name: 'User',
        phone_number: undefined,
      },
    }),

  /**
   * User with weak password (for validation testing)
   */
  weakPasswordUser: (): TestUser =>
    generateTestUser({
      password: 'weak',
    }),

  /**
   * User with invalid email format (for validation testing)
   */
  invalidEmailUser: (): TestUser => ({
    email: 'not-an-email',
    password: DEFAULT_TEST_PASSWORD,
    profile: {
      first_name: 'Invalid',
      last_name: 'Email',
    },
  }),
} as const;

/**
 * Invalid credentials for testing error handling
 */
export const INVALID_CREDENTIALS = {
  /**
   * Non-existent user credentials
   */
  nonExistentUser: (): TestLoginCredentials => ({
    email: generateTestEmail('nonexistent'),
    password: DEFAULT_TEST_PASSWORD,
  }),

  /**
   * Wrong password for testing failed login
   */
  wrongPassword: (email: string): TestLoginCredentials => ({
    email,
    password: 'WrongPassword123!',
  }),

  /**
   * Empty credentials
   */
  empty: (): TestLoginCredentials => ({
    email: '',
    password: '',
  }),
} as const;
