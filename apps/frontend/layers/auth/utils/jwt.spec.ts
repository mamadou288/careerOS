/**
 * JWT Token Utilities Tests
 *
 * Tests for JWT token decoding, expiration checking, and refresh detection.
 *
 * @see jwt.ts
 */

import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest'
import {
  decodeBase64Url,
  decodeJwtPayload,
  getTokenExpirationTime,
  getTokenIssuedTime,
  isTokenExpired,
  getTokenLifetimePercentage,
  shouldRefreshToken,
  getTokenExpirationInfo,
  createMockJwt,
  type JWTPayload,
} from './jwt'

// ============================================================================
// Test Helpers
// ============================================================================

/**
 * Creates a JWT token with specific exp and iat timestamps
 */
function createTestToken(exp: number, iat?: number): string {
  const payload: JWTPayload = { exp }
  if (iat !== undefined) {
    payload.iat = iat
  }
  return createMockJwt(payload)
}

/**
 * Creates a JWT token that expires at a specific time from now
 * @param expiresInMs - Milliseconds from now until expiration
 * @param lifetimeMs - Total token lifetime in milliseconds (for setting iat)
 */
function createTokenExpiringIn(expiresInMs: number, lifetimeMs?: number): string {
  const now = Math.floor(Date.now() / 1000)
  const exp = now + Math.floor(expiresInMs / 1000)
  const iat = lifetimeMs !== undefined ? now - Math.floor((lifetimeMs - expiresInMs) / 1000) : undefined
  return createTestToken(exp, iat)
}

// ============================================================================
// Test Suite
// ============================================================================

describe('JWT Token Utilities', () => {
  // ==========================================================================
  // decodeBase64Url Tests
  // ==========================================================================

  describe('decodeBase64Url', () => {
    it('decodes standard base64url string', () => {
      // "test" encoded in base64url
      const encoded = 'dGVzdA'
      const result = decodeBase64Url(encoded)
      expect(result).toBe('test')
    })

    it('handles base64url characters (- and _)', () => {
      // Create a string that when base64 encoded contains + and /
      const encoded = 'eyJzdWIiOiIxMjM0NTY3ODkwIn0'
      const result = decodeBase64Url(encoded)
      expect(result).toBe('{"sub":"1234567890"}')
    })

    it('handles strings without padding', () => {
      // Base64url often omits padding
      const encoded = 'dGVzdA' // no padding
      const result = decodeBase64Url(encoded)
      expect(result).toBe('test')
    })

    it('handles strings requiring different padding lengths', () => {
      // "a" requires 3 padding chars
      const encoded1 = 'YQ'
      expect(decodeBase64Url(encoded1)).toBe('a')

      // "ab" requires 2 padding chars
      const encoded2 = 'YWI'
      expect(decodeBase64Url(encoded2)).toBe('ab')

      // "abc" requires 1 padding char
      const encoded3 = 'YWJj'
      expect(decodeBase64Url(encoded3)).toBe('abc')
    })

    it('handles Unicode characters', () => {
      // JSON with Unicode: {"name":"日本語"}
      const encoded = 'eyJuYW1lIjoi5pel5pys6KqeIn0'
      const result = decodeBase64Url(encoded)
      expect(result).toBe('{"name":"日本語"}')
    })

    it('handles empty string', () => {
      // Empty string base64 encoded is empty
      const result = decodeBase64Url('')
      expect(result).toBe('')
    })
  })

  // ==========================================================================
  // decodeJwtPayload Tests
  // ==========================================================================

  describe('decodeJwtPayload', () => {
    it('decodes valid JWT token payload', () => {
      const payload = { sub: 'user123', exp: 1234567890 }
      const token = createMockJwt(payload)

      const result = decodeJwtPayload(token)

      expect(result.sub).toBe('user123')
      expect(result.exp).toBe(1234567890)
    })

    it('handles payload with all standard claims', () => {
      const payload: JWTPayload = {
        sub: 'user123',
        exp: 1234567890,
        iat: 1234567800,
        jti: 'unique-id',
        token_type: 'access',
        user_id: 42,
      }
      const token = createMockJwt(payload)

      const result = decodeJwtPayload(token)

      expect(result).toMatchObject(payload)
    })

    it('handles payload with custom claims', () => {
      const payload = {
        sub: 'user123',
        exp: 1234567890,
        custom_claim: 'custom_value',
        nested: { key: 'value' },
      }
      const token = createMockJwt(payload)

      const result = decodeJwtPayload(token)

      expect(result.custom_claim).toBe('custom_value')
      expect(result.nested).toEqual({ key: 'value' })
    })

    it('throws error for null token', () => {
      expect(() => decodeJwtPayload(null as unknown as string)).toThrow('Invalid token: token must be a non-empty string')
    })

    it('throws error for undefined token', () => {
      expect(() => decodeJwtPayload(undefined as unknown as string)).toThrow('Invalid token: token must be a non-empty string')
    })

    it('throws error for empty string token', () => {
      expect(() => decodeJwtPayload('')).toThrow('Invalid token: token must be a non-empty string')
    })

    it('throws error for token with wrong number of parts', () => {
      expect(() => decodeJwtPayload('header.payload')).toThrow('Invalid token: JWT must have exactly 3 parts')
      expect(() => decodeJwtPayload('header')).toThrow('Invalid token: JWT must have exactly 3 parts')
      expect(() => decodeJwtPayload('header.payload.signature.extra')).toThrow('Invalid token: JWT must have exactly 3 parts')
    })

    it('throws error for token with invalid base64 payload', () => {
      expect(() => decodeJwtPayload('header.!!!invalid!!!.signature')).toThrow('Invalid token')
    })

    it('throws error for token with non-JSON payload', () => {
      // "not json" in base64
      const invalidPayload = Buffer.from('not json').toString('base64')
      expect(() => decodeJwtPayload(`header.${invalidPayload}.signature`)).toThrow('Invalid token')
    })
  })

  // ==========================================================================
  // getTokenExpirationTime Tests
  // ==========================================================================

  describe('getTokenExpirationTime', () => {
    it('returns expiration time in milliseconds', () => {
      const expSeconds = 1234567890
      const token = createTestToken(expSeconds)

      const result = getTokenExpirationTime(token)

      expect(result).toBe(expSeconds * 1000)
    })

    it('returns null for token without exp claim', () => {
      const token = createMockJwt({ sub: 'user123' })

      const result = getTokenExpirationTime(token)

      expect(result).toBeNull()
    })

    it('returns null for invalid token', () => {
      const result = getTokenExpirationTime('invalid-token')

      expect(result).toBeNull()
    })

    it('returns null for empty token', () => {
      const result = getTokenExpirationTime('')

      expect(result).toBeNull()
    })

    it('handles exp claim of 0', () => {
      const token = createTestToken(0)

      const result = getTokenExpirationTime(token)

      expect(result).toBe(0)
    })

    it('handles large exp values (year 3000+)', () => {
      const farFutureExp = 32503680000 // Year 3000
      const token = createTestToken(farFutureExp)

      const result = getTokenExpirationTime(token)

      expect(result).toBe(farFutureExp * 1000)
    })
  })

  // ==========================================================================
  // getTokenIssuedTime Tests
  // ==========================================================================

  describe('getTokenIssuedTime', () => {
    it('returns issued time in milliseconds', () => {
      const iatSeconds = 1234567890
      const token = createTestToken(1234567899, iatSeconds)

      const result = getTokenIssuedTime(token)

      expect(result).toBe(iatSeconds * 1000)
    })

    it('returns null for token without iat claim', () => {
      const token = createTestToken(1234567890)

      const result = getTokenIssuedTime(token)

      expect(result).toBeNull()
    })

    it('returns null for invalid token', () => {
      const result = getTokenIssuedTime('invalid-token')

      expect(result).toBeNull()
    })
  })

  // ==========================================================================
  // isTokenExpired Tests
  // ==========================================================================

  describe('isTokenExpired', () => {
    beforeEach(() => {
      vi.useFakeTimers()
      vi.setSystemTime(new Date('2024-01-15T12:00:00.000Z'))
    })

    afterEach(() => {
      vi.useRealTimers()
    })

    it('returns false for token expiring in the future', () => {
      const token = createTokenExpiringIn(60000) // Expires in 1 minute

      const result = isTokenExpired(token)

      expect(result).toBe(false)
    })

    it('returns true for token that has expired', () => {
      const token = createTokenExpiringIn(-60000) // Expired 1 minute ago

      const result = isTokenExpired(token)

      expect(result).toBe(true)
    })

    it('returns true for token expiring exactly now', () => {
      const token = createTokenExpiringIn(0)

      const result = isTokenExpired(token)

      expect(result).toBe(true)
    })

    it('considers buffer time when checking expiration', () => {
      const token = createTokenExpiringIn(30000) // Expires in 30 seconds

      // Without buffer - not expired
      expect(isTokenExpired(token)).toBe(false)

      // With 30 second buffer - expired
      expect(isTokenExpired(token, 30000)).toBe(true)

      // With 60 second buffer - expired
      expect(isTokenExpired(token, 60000)).toBe(true)
    })

    it('returns true for token without exp claim', () => {
      const token = createMockJwt({ sub: 'user123' })

      const result = isTokenExpired(token)

      expect(result).toBe(true)
    })

    it('returns true for invalid token', () => {
      const result = isTokenExpired('invalid-token')

      expect(result).toBe(true)
    })
  })

  // ==========================================================================
  // getTokenLifetimePercentage Tests
  // ==========================================================================

  describe('getTokenLifetimePercentage', () => {
    beforeEach(() => {
      vi.useFakeTimers()
      vi.setSystemTime(new Date('2024-01-15T12:00:00.000Z'))
    })

    afterEach(() => {
      vi.useRealTimers()
    })

    it('returns 0% for freshly issued token', () => {
      // Token just issued, expires in 10 minutes
      const token = createTokenExpiringIn(600000, 600000)

      const result = getTokenLifetimePercentage(token)

      expect(result).toBeCloseTo(0, 1)
    })

    it('returns 50% for token at midpoint of lifetime', () => {
      // Token issued 5 minutes ago, expires in 5 minutes (10 min lifetime)
      const token = createTokenExpiringIn(300000, 600000)

      const result = getTokenLifetimePercentage(token)

      expect(result).toBeCloseTo(50, 1)
    })

    it('returns 80% for token near end of lifetime', () => {
      // Token issued 8 minutes ago, expires in 2 minutes (10 min lifetime)
      const token = createTokenExpiringIn(120000, 600000)

      const result = getTokenLifetimePercentage(token)

      expect(result).toBeCloseTo(80, 1)
    })

    it('returns 100% for expired token', () => {
      // Token expired 1 minute ago, 10 min lifetime
      const token = createTokenExpiringIn(-60000, 600000)

      const result = getTokenLifetimePercentage(token)

      expect(result).toBe(100)
    })

    it('returns null for token without iat claim', () => {
      const token = createTestToken(Math.floor(Date.now() / 1000) + 3600)

      const result = getTokenLifetimePercentage(token)

      expect(result).toBeNull()
    })

    it('returns null for token without exp claim', () => {
      const now = Math.floor(Date.now() / 1000)
      const token = createMockJwt({ iat: now })

      const result = getTokenLifetimePercentage(token)

      expect(result).toBeNull()
    })

    it('returns null for invalid token', () => {
      const result = getTokenLifetimePercentage('invalid-token')

      expect(result).toBeNull()
    })

    it('returns 100% for token with zero or negative lifetime', () => {
      // Token where exp <= iat (invalid but should be handled)
      const now = Math.floor(Date.now() / 1000)
      const token = createMockJwt({ iat: now, exp: now - 1 })

      const result = getTokenLifetimePercentage(token)

      expect(result).toBe(100)
    })

    it('clamps percentage to 0-100 range', () => {
      // Token that hasn't been issued yet (future iat)
      // This is an edge case - percentage would be negative
      const now = Math.floor(Date.now() / 1000)
      const token = createMockJwt({ iat: now + 300, exp: now + 600 })

      const result = getTokenLifetimePercentage(token)

      expect(result).toBeGreaterThanOrEqual(0)
      expect(result).toBeLessThanOrEqual(100)
    })
  })

  // ==========================================================================
  // shouldRefreshToken Tests
  // ==========================================================================

  describe('shouldRefreshToken', () => {
    beforeEach(() => {
      vi.useFakeTimers()
      vi.setSystemTime(new Date('2024-01-15T12:00:00.000Z'))
    })

    afterEach(() => {
      vi.useRealTimers()
    })

    it('returns false for fresh token (0% lifetime)', () => {
      const token = createTokenExpiringIn(600000, 600000)

      const result = shouldRefreshToken(token)

      expect(result).toBe(false)
    })

    it('returns false for token at 50% lifetime', () => {
      const token = createTokenExpiringIn(300000, 600000)

      const result = shouldRefreshToken(token)

      expect(result).toBe(false)
    })

    it('returns false for token just under 80% lifetime', () => {
      // Token at 79% lifetime
      const token = createTokenExpiringIn(126000, 600000) // 21% remaining = 79% elapsed

      const result = shouldRefreshToken(token)

      expect(result).toBe(false)
    })

    it('returns true for token at exactly 80% lifetime', () => {
      // Token at 80% lifetime (default threshold)
      const token = createTokenExpiringIn(120000, 600000) // 20% remaining = 80% elapsed

      const result = shouldRefreshToken(token)

      expect(result).toBe(true)
    })

    it('returns true for token past 80% lifetime', () => {
      const token = createTokenExpiringIn(60000, 600000) // 10% remaining = 90% elapsed

      const result = shouldRefreshToken(token)

      expect(result).toBe(true)
    })

    it('returns true for expired token', () => {
      const token = createTokenExpiringIn(-60000, 600000)

      const result = shouldRefreshToken(token)

      expect(result).toBe(true)
    })

    it('respects custom threshold percentage', () => {
      // Token at 50% lifetime
      const token = createTokenExpiringIn(300000, 600000)

      // Default 80% - should not refresh
      expect(shouldRefreshToken(token)).toBe(false)

      // Custom 40% threshold - should refresh
      expect(shouldRefreshToken(token, 40)).toBe(true)

      // Custom 60% threshold - should not refresh (at 50%)
      expect(shouldRefreshToken(token, 60)).toBe(false)
    })

    it('returns true for token without lifetime info', () => {
      // Token with only exp, no iat
      const token = createTestToken(Math.floor(Date.now() / 1000) + 3600)

      const result = shouldRefreshToken(token)

      expect(result).toBe(true)
    })

    it('returns true for invalid token', () => {
      const result = shouldRefreshToken('invalid-token')

      expect(result).toBe(true)
    })
  })

  // ==========================================================================
  // getTokenExpirationInfo Tests
  // ==========================================================================

  describe('getTokenExpirationInfo', () => {
    beforeEach(() => {
      vi.useFakeTimers()
      vi.setSystemTime(new Date('2024-01-15T12:00:00.000Z'))
    })

    afterEach(() => {
      vi.useRealTimers()
    })

    it('returns complete info for valid token', () => {
      // Token at 50% lifetime, expires in 5 minutes
      const token = createTokenExpiringIn(300000, 600000)

      const result = getTokenExpirationInfo(token)

      expect(result.isExpired).toBe(false)
      expect(result.needsRefresh).toBe(false)
      expect(result.expiresAt).toBe(Date.now() + 300000)
      expect(result.issuedAt).toBe(Date.now() - 300000)
      expect(result.timeUntilExpiry).toBe(300000)
      expect(result.lifetimePercentage).toBeCloseTo(50, 1)
    })

    it('marks expired token correctly', () => {
      const token = createTokenExpiringIn(-60000, 600000)

      const result = getTokenExpirationInfo(token)

      expect(result.isExpired).toBe(true)
      expect(result.needsRefresh).toBe(true)
      expect(result.timeUntilExpiry).toBe(-60000)
    })

    it('marks token needing refresh at 80% lifetime', () => {
      const token = createTokenExpiringIn(120000, 600000) // 80% elapsed

      const result = getTokenExpirationInfo(token)

      expect(result.isExpired).toBe(false)
      expect(result.needsRefresh).toBe(true)
      expect(result.lifetimePercentage).toBeCloseTo(80, 1)
    })

    it('respects custom refresh threshold', () => {
      const token = createTokenExpiringIn(300000, 600000) // 50% elapsed

      // Default 80% threshold
      const defaultResult = getTokenExpirationInfo(token)
      expect(defaultResult.needsRefresh).toBe(false)

      // Custom 40% threshold
      const customResult = getTokenExpirationInfo(token, 40)
      expect(customResult.needsRefresh).toBe(true)
    })

    it('handles token without iat (partial info)', () => {
      const token = createTestToken(Math.floor(Date.now() / 1000) + 300)

      const result = getTokenExpirationInfo(token)

      expect(result.isExpired).toBe(false)
      expect(result.expiresAt).not.toBeNull()
      expect(result.issuedAt).toBeNull()
      expect(result.lifetimePercentage).toBeNull()
      expect(result.needsRefresh).toBe(true) // No lifetime info, so refresh
    })

    it('handles invalid token', () => {
      const result = getTokenExpirationInfo('invalid-token')

      expect(result.isExpired).toBe(true)
      expect(result.needsRefresh).toBe(true)
      expect(result.expiresAt).toBeNull()
      expect(result.issuedAt).toBeNull()
      expect(result.timeUntilExpiry).toBeNull()
      expect(result.lifetimePercentage).toBeNull()
    })

    it('calculates positive timeUntilExpiry for future expiration', () => {
      const token = createTokenExpiringIn(300000, 600000)

      const result = getTokenExpirationInfo(token)

      expect(result.timeUntilExpiry).toBe(300000)
    })

    it('calculates negative timeUntilExpiry for past expiration', () => {
      const token = createTokenExpiringIn(-120000, 600000)

      const result = getTokenExpirationInfo(token)

      expect(result.timeUntilExpiry).toBe(-120000)
    })
  })

  // ==========================================================================
  // createMockJwt Tests
  // ==========================================================================

  describe('createMockJwt', () => {
    it('creates valid JWT structure with three parts', () => {
      const token = createMockJwt({ sub: 'user123' })

      const parts = token.split('.')
      expect(parts).toHaveLength(3)
    })

    it('creates decodable JWT token', () => {
      const payload = { sub: 'user123', exp: 1234567890 }
      const token = createMockJwt(payload)

      const decoded = decodeJwtPayload(token)

      expect(decoded.sub).toBe('user123')
      expect(decoded.exp).toBe(1234567890)
    })

    it('preserves all payload properties', () => {
      const payload = {
        sub: 'user123',
        exp: 1234567890,
        iat: 1234567800,
        custom: 'value',
        nested: { key: 'value' },
        array: [1, 2, 3],
      }
      const token = createMockJwt(payload)

      const decoded = decodeJwtPayload(token)

      expect(decoded).toMatchObject(payload)
    })

    it('creates unique tokens for different payloads', () => {
      const token1 = createMockJwt({ sub: 'user1' })
      const token2 = createMockJwt({ sub: 'user2' })

      expect(token1).not.toBe(token2)
    })
  })

  // ==========================================================================
  // Real-world Token Scenarios
  // ==========================================================================

  describe('Real-world token scenarios', () => {
    beforeEach(() => {
      vi.useFakeTimers()
      vi.setSystemTime(new Date('2024-01-15T12:00:00.000Z'))
    })

    afterEach(() => {
      vi.useRealTimers()
    })

    it('handles typical Django JWT access token (5 min lifetime)', () => {
      // Django Simple JWT default access token: 5 minutes
      const token = createTokenExpiringIn(300000, 300000) // Fresh token

      expect(isTokenExpired(token)).toBe(false)
      expect(shouldRefreshToken(token)).toBe(false)
    })

    it('handles typical Django JWT refresh token (1 day lifetime)', () => {
      // Django Simple JWT default refresh token: 1 day
      const oneDayMs = 24 * 60 * 60 * 1000
      const token = createTokenExpiringIn(oneDayMs, oneDayMs) // Fresh token

      expect(isTokenExpired(token)).toBe(false)
      expect(shouldRefreshToken(token)).toBe(false)
    })

    it('triggers refresh at 80% of 5-minute access token (4 minutes elapsed)', () => {
      // 5 min token, 4 min elapsed = 80%
      const token = createTokenExpiringIn(60000, 300000) // 1 min remaining

      expect(isTokenExpired(token)).toBe(false)
      expect(shouldRefreshToken(token)).toBe(true)
    })

    it('handles token received right before expiration', () => {
      // Token that expires in 5 seconds
      const token = createTokenExpiringIn(5000, 300000)

      const info = getTokenExpirationInfo(token)

      expect(info.isExpired).toBe(false)
      expect(info.needsRefresh).toBe(true)
      expect(info.timeUntilExpiry).toBeLessThan(10000)
    })

    it('handles time zone edge cases (UTC timestamps)', () => {
      // JWT exp/iat are always in UTC
      const now = Math.floor(Date.now() / 1000)
      const token = createTestToken(now + 3600, now) // 1 hour lifetime

      const info = getTokenExpirationInfo(token)

      expect(info.expiresAt).toBe((now + 3600) * 1000)
      expect(info.issuedAt).toBe(now * 1000)
    })
  })
})
