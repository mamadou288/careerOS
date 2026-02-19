/**
 * JWT Token Utilities
 *
 * Provides utilities for decoding and analyzing JWT tokens, particularly
 * for extracting expiration times and determining when tokens need refresh.
 *
 * JWT tokens are structured as: header.payload.signature
 * The payload contains claims including 'exp' (expiration time in Unix seconds)
 *
 * @see https://jwt.io/introduction
 */

/**
 * JWT Token Payload interface
 * Contains standard JWT claims that we're interested in
 */
export interface JWTPayload {
  /** Subject (usually user ID) */
  sub?: string
  /** Expiration time (Unix timestamp in seconds) */
  exp?: number
  /** Issued at time (Unix timestamp in seconds) */
  iat?: number
  /** JWT ID */
  jti?: string
  /** Token type */
  token_type?: string
  /** User ID (Django Simple JWT specific) */
  user_id?: number | string
  /** Any other claims */
  [key: string]: unknown
}

/**
 * Result of token expiration analysis
 */
export interface TokenExpirationInfo {
  /** Whether the token is expired */
  isExpired: boolean
  /** Whether the token needs to be refreshed (based on threshold) */
  needsRefresh: boolean
  /** Expiration timestamp in milliseconds */
  expiresAt: number | null
  /** Issued at timestamp in milliseconds */
  issuedAt: number | null
  /** Time until expiration in milliseconds (negative if expired) */
  timeUntilExpiry: number | null
  /** Percentage of token lifetime that has passed (0-100) */
  lifetimePercentage: number | null
}

/**
 * Decodes a base64url encoded string
 *
 * Base64url encoding differs from standard base64:
 * - Uses '-' instead of '+'
 * - Uses '_' instead of '/'
 * - May omit padding '=' characters
 *
 * @param input - Base64url encoded string
 * @returns Decoded string
 */
export function decodeBase64Url(input: string): string {
  // Replace base64url characters with standard base64
  let base64 = input.replace(/-/g, '+').replace(/_/g, '/')

  // Add padding if necessary
  const padding = base64.length % 4
  if (padding) {
    base64 += '='.repeat(4 - padding)
  }

  // Decode base64 to string
  try {
    // Browser environment - use atob
    if (typeof atob === 'function') {
      return decodeURIComponent(
        atob(base64)
          .split('')
          .map((c) => '%' + ('00' + c.charCodeAt(0).toString(16)).slice(-2))
          .join('')
      )
    }
    // Node.js environment - use Buffer
    if (typeof Buffer !== 'undefined') {
      return Buffer.from(base64, 'base64').toString('utf-8')
    }
    throw new Error('No base64 decoder available')
  } catch {
    throw new Error('Failed to decode base64url string')
  }
}

/**
 * Decodes a JWT token and extracts the payload
 *
 * @param token - JWT token string
 * @returns Decoded payload object
 * @throws Error if token is invalid or cannot be decoded
 */
export function decodeJwtPayload(token: string): JWTPayload {
  if (!token || typeof token !== 'string') {
    throw new Error('Invalid token: token must be a non-empty string')
  }

  const parts = token.split('.')
  if (parts.length !== 3) {
    throw new Error('Invalid token: JWT must have exactly 3 parts')
  }

  const [, payloadPart] = parts

  if (!payloadPart) {
    throw new Error('Invalid token: payload part is empty')
  }

  try {
    const decodedPayload = decodeBase64Url(payloadPart)
    return JSON.parse(decodedPayload) as JWTPayload
  } catch (error) {
    if (error instanceof Error && error.message.includes('Invalid token')) {
      throw error
    }
    throw new Error('Invalid token: failed to decode payload')
  }
}

/**
 * Extracts the expiration timestamp from a JWT token
 *
 * @param token - JWT token string
 * @returns Expiration timestamp in milliseconds, or null if no exp claim
 */
export function getTokenExpirationTime(token: string): number | null {
  try {
    const payload = decodeJwtPayload(token)
    if (typeof payload.exp === 'number') {
      // Convert seconds to milliseconds
      return payload.exp * 1000
    }
    return null
  } catch {
    return null
  }
}

/**
 * Extracts the issued-at timestamp from a JWT token
 *
 * @param token - JWT token string
 * @returns Issued-at timestamp in milliseconds, or null if no iat claim
 */
export function getTokenIssuedTime(token: string): number | null {
  try {
    const payload = decodeJwtPayload(token)
    if (typeof payload.iat === 'number') {
      // Convert seconds to milliseconds
      return payload.iat * 1000
    }
    return null
  } catch {
    return null
  }
}

/**
 * Checks if a JWT token is expired
 *
 * @param token - JWT token string
 * @param bufferMs - Buffer time in milliseconds to consider token expired early (default: 0)
 * @returns true if token is expired (or will expire within buffer), false otherwise
 */
export function isTokenExpired(token: string, bufferMs = 0): boolean {
  const expirationTime = getTokenExpirationTime(token)
  if (expirationTime === null) {
    // If we can't determine expiration, assume it's expired for safety
    return true
  }
  return Date.now() + bufferMs >= expirationTime
}

/**
 * Calculates the percentage of token lifetime that has passed
 *
 * @param token - JWT token string
 * @returns Percentage (0-100) of lifetime passed, or null if cannot be calculated
 */
export function getTokenLifetimePercentage(token: string): number | null {
  const issuedAt = getTokenIssuedTime(token)
  const expiresAt = getTokenExpirationTime(token)

  if (issuedAt === null || expiresAt === null) {
    return null
  }

  const totalLifetime = expiresAt - issuedAt
  if (totalLifetime <= 0) {
    return 100 // Invalid lifetime, consider fully expired
  }

  const elapsed = Date.now() - issuedAt
  const percentage = (elapsed / totalLifetime) * 100

  // Clamp between 0 and 100
  return Math.max(0, Math.min(100, percentage))
}

/**
 * Checks if a token needs to be refreshed based on lifetime percentage
 *
 * @param token - JWT token string
 * @param thresholdPercentage - Percentage of lifetime after which refresh is needed (default: 80)
 * @returns true if token should be refreshed, false otherwise
 */
export function shouldRefreshToken(token: string, thresholdPercentage = 80): boolean {
  // First check if token is expired
  if (isTokenExpired(token)) {
    return true
  }

  const lifetimePercentage = getTokenLifetimePercentage(token)
  if (lifetimePercentage === null) {
    // If we can't determine lifetime, refresh to be safe
    return true
  }

  return lifetimePercentage >= thresholdPercentage
}

/**
 * Gets comprehensive information about a token's expiration status
 *
 * @param token - JWT token string
 * @param refreshThresholdPercentage - Percentage threshold for refresh (default: 80)
 * @returns TokenExpirationInfo object with all expiration details
 */
export function getTokenExpirationInfo(
  token: string,
  refreshThresholdPercentage = 80
): TokenExpirationInfo {
  const expiresAt = getTokenExpirationTime(token)
  const issuedAt = getTokenIssuedTime(token)
  const now = Date.now()

  const isExpired = expiresAt === null ? true : now >= expiresAt
  const timeUntilExpiry = expiresAt === null ? null : expiresAt - now
  const lifetimePercentage = getTokenLifetimePercentage(token)

  const needsRefresh =
    isExpired ||
    (lifetimePercentage !== null && lifetimePercentage >= refreshThresholdPercentage) ||
    (lifetimePercentage === null && expiresAt === null)

  return {
    isExpired,
    needsRefresh,
    expiresAt,
    issuedAt,
    timeUntilExpiry,
    lifetimePercentage,
  }
}

/**
 * Creates a mock JWT token for testing purposes
 * WARNING: This is for testing only - never use in production
 *
 * @param payload - Payload to encode
 * @returns Mock JWT token string
 */
export function createMockJwt(payload: JWTPayload): string {
  const header = { alg: 'HS256', typ: 'JWT' }

  const encodeBase64Url = (obj: object): string => {
    const json = JSON.stringify(obj)
    // Browser environment
    if (typeof btoa === 'function') {
      return btoa(json).replace(/\+/g, '-').replace(/\//g, '_').replace(/=/g, '')
    }
    // Node.js environment
    if (typeof Buffer !== 'undefined') {
      return Buffer.from(json).toString('base64').replace(/\+/g, '-').replace(/\//g, '_').replace(/=/g, '')
    }
    throw new Error('No base64 encoder available')
  }

  const headerEncoded = encodeBase64Url(header)
  const payloadEncoded = encodeBase64Url(payload)
  const signature = 'mock-signature' // Not a real signature

  return `${headerEncoded}.${payloadEncoded}.${signature}`
}
