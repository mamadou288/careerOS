/**
 * Test Organization Fixtures
 *
 * Factory functions for generating unique test organization data.
 * Uses timestamp-based names/codes to prevent conflicts during parallel test execution.
 *
 * @see https://playwright.dev/docs/test-fixtures
 */

/**
 * Supported language codes for organizations
 */
export type OrganizationLanguage = 'EN' | 'FR';

/**
 * Complete test organization data
 */
export interface TestOrganization {
  name: string;
  code: string;
  is_active?: boolean;
  language?: OrganizationLanguage;
}

/**
 * Test organization update data
 */
export interface TestOrganizationUpdate {
  name?: string;
  code?: string;
  is_active?: boolean;
  language?: OrganizationLanguage;
}

/**
 * Organization member role
 */
export type OrganizationMemberRole = 'owner' | 'admin' | 'member';

/**
 * Test organization invitation data
 */
export interface TestOrganizationInvite {
  email: string;
  role?: OrganizationMemberRole;
}

// Default organization settings
const DEFAULT_ORG_LANGUAGE: OrganizationLanguage = 'EN';
const DEFAULT_ORG_ACTIVE = true;

/**
 * Generates a unique organization name using timestamp and random suffix.
 * Format: Test-Org-{timestamp}-{random}
 *
 * @param prefix - Optional prefix for the name (default: 'Test-Org')
 * @returns Unique organization name string
 */
export function generateOrgName(prefix: string = 'Test-Org'): string {
  const timestamp = Date.now();
  const random = Math.random().toString(36).substring(2, 8);
  return `${prefix}-${timestamp}-${random}`;
}

/**
 * Generates a unique organization code using timestamp and random suffix.
 * Format: {prefix}-{timestamp}-{random}
 * Code is lowercase and limited to 50 characters.
 *
 * @param prefix - Optional prefix for the code (default: 'org')
 * @returns Unique organization code string
 */
export function generateOrgCode(prefix: string = 'org'): string {
  const timestamp = Date.now();
  const random = Math.random().toString(36).substring(2, 6);
  const code = `${prefix}-${timestamp}-${random}`.toLowerCase();
  // Ensure code doesn't exceed 50 characters
  return code.substring(0, 50);
}

/**
 * Generates a unique test organization with all fields.
 * Creates unique name and code to avoid conflicts between test runs.
 *
 * @param overrides - Optional partial organization data to override defaults
 * @returns Complete test organization object
 */
export function generateTestOrganization(overrides?: Partial<TestOrganization>): TestOrganization {
  const random = Math.random().toString(36).substring(2, 6);

  const defaultOrg: TestOrganization = {
    name: generateOrgName(),
    code: generateOrgCode(),
    is_active: DEFAULT_ORG_ACTIVE,
    language: DEFAULT_ORG_LANGUAGE,
  };

  // Merge overrides with defaults
  if (overrides) {
    return {
      ...defaultOrg,
      ...overrides,
    };
  }

  return defaultOrg;
}

/**
 * Generates random organization update data for testing edits.
 *
 * @param overrides - Optional partial organization data to override defaults
 * @returns Organization update data
 */
export function generateOrganizationUpdate(overrides?: Partial<TestOrganizationUpdate>): TestOrganizationUpdate {
  const random = Math.random().toString(36).substring(2, 6);

  const defaultUpdate: TestOrganizationUpdate = {
    name: `Updated-Org-${random}`,
    code: `updated-${random}`.toLowerCase(),
  };

  return {
    ...defaultUpdate,
    ...overrides,
  };
}

/**
 * Generates test organization invitation data.
 *
 * @param email - Email address to invite
 * @param role - Optional role for the invited user (default: 'member')
 * @returns Organization invitation data
 */
export function generateOrganizationInvite(
  email: string,
  role: OrganizationMemberRole = 'member'
): TestOrganizationInvite {
  return {
    email,
    role,
  };
}

/**
 * Predefined test organizations for specific scenarios.
 * Use these for consistent test data when unique names aren't required.
 */
export const TEST_ORGANIZATIONS = {
  /**
   * Standard valid organization for creation tests
   */
  validOrg: (): TestOrganization => generateTestOrganization(),

  /**
   * Organization with English language setting
   */
  englishOrg: (): TestOrganization =>
    generateTestOrganization({
      language: 'EN',
    }),

  /**
   * Organization with French language setting
   */
  frenchOrg: (): TestOrganization =>
    generateTestOrganization({
      language: 'FR',
    }),

  /**
   * Inactive organization for testing status handling
   */
  inactiveOrg: (): TestOrganization =>
    generateTestOrganization({
      is_active: false,
    }),

  /**
   * Organization with minimal required fields
   */
  minimalOrg: (): TestOrganization => ({
    name: generateOrgName('Minimal'),
    code: generateOrgCode('min'),
  }),
} as const;

/**
 * Invalid organization data for testing error handling
 */
export const INVALID_ORGANIZATIONS = {
  /**
   * Organization with empty name (for validation testing)
   */
  emptyName: (): Partial<TestOrganization> => ({
    name: '',
    code: generateOrgCode(),
  }),

  /**
   * Organization with empty code (for validation testing)
   */
  emptyCode: (): Partial<TestOrganization> => ({
    name: generateOrgName(),
    code: '',
  }),

  /**
   * Organization with name exceeding maximum length
   */
  nameTooLong: (): Partial<TestOrganization> => ({
    name: 'A'.repeat(300), // Exceeds 255 character limit
    code: generateOrgCode(),
  }),

  /**
   * Organization with code exceeding maximum length
   */
  codeTooLong: (): Partial<TestOrganization> => ({
    name: generateOrgName(),
    code: 'a'.repeat(60), // Exceeds 50 character limit
  }),

  /**
   * Empty organization data
   */
  empty: (): Partial<TestOrganization> => ({
    name: '',
    code: '',
  }),
} as const;

/**
 * Test member roles for organization membership tests
 */
export const TEST_MEMBER_ROLES = {
  owner: 'owner' as OrganizationMemberRole,
  admin: 'admin' as OrganizationMemberRole,
  member: 'member' as OrganizationMemberRole,
} as const;
