/**
 * MailHog Helper Functions for E2E Tests
 *
 * Provides utilities for interacting with MailHog email testing service.
 * Used to retrieve verification emails, extract links, and manage test mailbox.
 *
 * @see https://github.com/mailhog/MailHog
 * @see https://github.com/mailhog/MailHog/blob/master/docs/APIv2.md
 */

/**
 * MailHog configuration for test environment.
 * Default URL assumes Docker Compose E2E environment.
 */
export const MAILHOG_CONFIG = {
  /** Base URL for MailHog API */
  apiUrl: process.env.MAILHOG_API_URL || 'http://localhost:8025',
  /** Polling interval when waiting for emails (in ms) */
  pollInterval: 1000,
  /** Maximum time to wait for email delivery (in ms) */
  defaultTimeout: 10000,
} as const;

/**
 * MailHog API endpoints
 */
export const MAILHOG_ENDPOINTS = {
  /** Get all messages */
  messages: '/api/v2/messages',
  /** Delete all messages */
  deleteAll: '/api/v1/messages',
  /** Search messages */
  search: '/api/v2/search',
} as const;

/**
 * MailHog email address structure
 */
export interface MailHogAddress {
  Relays: string[] | null;
  Mailbox: string;
  Domain: string;
  Params: string;
}

/**
 * MailHog email headers
 */
export interface MailHogHeaders {
  'Content-Type'?: string[];
  'Date'?: string[];
  'From'?: string[];
  'MIME-Version'?: string[];
  'Message-ID'?: string[];
  'Received'?: string[];
  'Return-Path'?: string[];
  'Subject'?: string[];
  'To'?: string[];
  [key: string]: string[] | undefined;
}

/**
 * MailHog MIME content structure
 */
export interface MailHogMIME {
  Parts?: MailHogMIMEPart[];
}

/**
 * MailHog MIME part structure
 */
export interface MailHogMIMEPart {
  Headers: MailHogHeaders;
  Body: string;
  Size: number;
  MIME: MailHogMIME | null;
}

/**
 * MailHog email content structure
 */
export interface MailHogContent {
  Headers: MailHogHeaders;
  Body: string;
  Size: number;
  MIME: MailHogMIME | null;
}

/**
 * MailHog raw email structure
 */
export interface MailHogRaw {
  From: string;
  To: string[];
  Data: string;
  Helo: string;
}

/**
 * Complete MailHog message structure
 */
export interface MailHogMessage {
  ID: string;
  From: MailHogAddress;
  To: MailHogAddress[];
  Content: MailHogContent;
  Created: string;
  MIME: MailHogMIME | null;
  Raw: MailHogRaw;
}

/**
 * MailHog API v2 messages response structure
 */
export interface MailHogMessagesResponse {
  total: number;
  count: number;
  start: number;
  items: MailHogMessage[];
}

/**
 * Result type for email operations
 */
export interface MailHogResult<T> {
  success: boolean;
  data?: T;
  error?: string;
}

/**
 * Options for email retrieval with polling
 */
export interface WaitForEmailOptions {
  /** Maximum time to wait for email (in ms) */
  timeout?: number;
  /** Interval between polling attempts (in ms) */
  pollInterval?: number;
  /** Optional subject filter */
  subject?: string;
}

/**
 * Extracted link information
 */
export interface ExtractedLink {
  url: string;
  text?: string;
}

/**
 * Fetches all messages from MailHog.
 *
 * @returns Promise with array of messages or error
 *
 * @example
 * ```typescript
 * const result = await getAllMessages();
 * if (result.success && result.data) {
 *   console.log(`Found ${result.data.length} emails`);
 * }
 * ```
 */
export async function getAllMessages(): Promise<MailHogResult<MailHogMessage[]>> {
  try {
    const response = await fetch(`${MAILHOG_CONFIG.apiUrl}${MAILHOG_ENDPOINTS.messages}`);

    if (!response.ok) {
      return {
        success: false,
        error: `MailHog API returned ${response.status}: ${response.statusText}`,
      };
    }

    const data: MailHogMessagesResponse = await response.json();
    return {
      success: true,
      data: data.items || [],
    };
  } catch (error) {
    const errorMessage = error instanceof Error ? error.message : 'Failed to fetch messages from MailHog';
    return { success: false, error: errorMessage };
  }
}

/**
 * Finds emails sent to a specific recipient address.
 *
 * @param recipientEmail - Email address of the recipient
 * @returns Promise with array of matching messages
 *
 * @example
 * ```typescript
 * const result = await getEmailsForRecipient('user@example.com');
 * if (result.success && result.data?.length) {
 *   const latestEmail = result.data[0];
 * }
 * ```
 */
export async function getEmailsForRecipient(
  recipientEmail: string
): Promise<MailHogResult<MailHogMessage[]>> {
  const allMessagesResult = await getAllMessages();

  if (!allMessagesResult.success) {
    return allMessagesResult;
  }

  const messages = allMessagesResult.data || [];
  const normalizedRecipient = recipientEmail.toLowerCase();

  const matchingMessages = messages.filter((message) => {
    return message.To.some((recipient) => {
      const emailAddress = `${recipient.Mailbox}@${recipient.Domain}`.toLowerCase();
      return emailAddress === normalizedRecipient;
    });
  });

  // Sort by creation date (most recent first)
  matchingMessages.sort((a, b) => {
    return new Date(b.Created).getTime() - new Date(a.Created).getTime();
  });

  return {
    success: true,
    data: matchingMessages,
  };
}

/**
 * Gets the most recent email for a recipient.
 *
 * @param recipientEmail - Email address of the recipient
 * @returns Promise with the latest message or undefined if none found
 *
 * @example
 * ```typescript
 * const result = await getLatestEmailForRecipient('user@example.com');
 * if (result.success && result.data) {
 *   console.log('Subject:', getEmailSubject(result.data));
 * }
 * ```
 */
export async function getLatestEmailForRecipient(
  recipientEmail: string
): Promise<MailHogResult<MailHogMessage | undefined>> {
  const result = await getEmailsForRecipient(recipientEmail);

  if (!result.success) {
    return { success: false, error: result.error };
  }

  return {
    success: true,
    data: result.data?.[0],
  };
}

/**
 * Waits for an email to arrive for a specific recipient with polling.
 * Useful for handling email delivery delays in async operations.
 *
 * @param recipientEmail - Email address of the recipient
 * @param options - Configuration options for waiting
 * @returns Promise with the email message when found
 *
 * @example
 * ```typescript
 * // Wait up to 10 seconds for email
 * const result = await waitForEmail('user@example.com', { timeout: 10000 });
 * if (result.success && result.data) {
 *   const verificationLink = extractVerificationLink(result.data);
 * }
 * ```
 */
export async function waitForEmail(
  recipientEmail: string,
  options: WaitForEmailOptions = {}
): Promise<MailHogResult<MailHogMessage>> {
  const {
    timeout = MAILHOG_CONFIG.defaultTimeout,
    pollInterval = MAILHOG_CONFIG.pollInterval,
    subject,
  } = options;

  const startTime = Date.now();

  while (Date.now() - startTime < timeout) {
    const result = await getEmailsForRecipient(recipientEmail);

    if (!result.success) {
      // API error, wait and retry
      await sleep(pollInterval);
      continue;
    }

    let messages = result.data || [];

    // Filter by subject if specified
    if (subject && messages.length > 0) {
      messages = messages.filter((msg) => {
        const msgSubject = getEmailSubject(msg);
        return msgSubject.toLowerCase().includes(subject.toLowerCase());
      });
    }

    if (messages.length > 0) {
      return {
        success: true,
        data: messages[0],
      };
    }

    // Wait before next poll
    await sleep(pollInterval);
  }

  return {
    success: false,
    error: `Timeout waiting for email to ${recipientEmail}${subject ? ` with subject containing "${subject}"` : ''}`,
  };
}

/**
 * Deletes all messages from MailHog.
 * Useful for test isolation between test runs.
 *
 * @returns Promise indicating success or failure
 *
 * @example
 * ```typescript
 * // Clear mailbox before test
 * test.beforeEach(async () => {
 *   await clearAllEmails();
 * });
 * ```
 */
export async function clearAllEmails(): Promise<MailHogResult<void>> {
  try {
    const response = await fetch(`${MAILHOG_CONFIG.apiUrl}${MAILHOG_ENDPOINTS.deleteAll}`, {
      method: 'DELETE',
    });

    if (!response.ok) {
      return {
        success: false,
        error: `Failed to clear emails: ${response.status} ${response.statusText}`,
      };
    }

    return { success: true };
  } catch (error) {
    const errorMessage = error instanceof Error ? error.message : 'Failed to clear MailHog messages';
    return { success: false, error: errorMessage };
  }
}

/**
 * Extracts the subject from a MailHog message.
 *
 * @param message - MailHog message object
 * @returns Subject string or empty string if not found
 *
 * @example
 * ```typescript
 * const subject = getEmailSubject(message);
 * expect(subject).toContain('Verify your email');
 * ```
 */
export function getEmailSubject(message: MailHogMessage): string {
  const subjectHeader = message.Content.Headers['Subject'];
  return subjectHeader?.[0] || '';
}

/**
 * Extracts the sender from a MailHog message.
 *
 * @param message - MailHog message object
 * @returns From email address string
 *
 * @example
 * ```typescript
 * const from = getEmailFrom(message);
 * expect(from).toContain('noreply@example.com');
 * ```
 */
export function getEmailFrom(message: MailHogMessage): string {
  const fromHeader = message.Content.Headers['From'];
  return fromHeader?.[0] || `${message.From.Mailbox}@${message.From.Domain}`;
}

/**
 * Gets the plain text body from a MailHog message.
 * Handles both simple and multipart MIME messages.
 *
 * @param message - MailHog message object
 * @returns Plain text body content
 *
 * @example
 * ```typescript
 * const body = getEmailBody(message);
 * expect(body).toContain('Click here to verify');
 * ```
 */
export function getEmailBody(message: MailHogMessage): string {
  // Check for multipart MIME content
  if (message.MIME?.Parts && message.MIME.Parts.length > 0) {
    // Look for text/plain part first
    for (const part of message.MIME.Parts) {
      const contentType = part.Headers['Content-Type']?.[0] || '';
      if (contentType.includes('text/plain')) {
        return part.Body;
      }
    }
    // Fall back to first part
    return message.MIME.Parts[0].Body;
  }

  // Simple single-part message
  return message.Content.Body;
}

/**
 * Gets the HTML body from a MailHog message.
 * Handles both simple and multipart MIME messages.
 *
 * @param message - MailHog message object
 * @returns HTML body content or empty string if not found
 *
 * @example
 * ```typescript
 * const htmlBody = getEmailHtmlBody(message);
 * const link = extractLinksFromHtml(htmlBody)[0];
 * ```
 */
export function getEmailHtmlBody(message: MailHogMessage): string {
  // Check for multipart MIME content
  if (message.MIME?.Parts && message.MIME.Parts.length > 0) {
    // Look for text/html part
    for (const part of message.MIME.Parts) {
      const contentType = part.Headers['Content-Type']?.[0] || '';
      if (contentType.includes('text/html')) {
        return part.Body;
      }
    }
  }

  // Check if main content is HTML
  const contentType = message.Content.Headers['Content-Type']?.[0] || '';
  if (contentType.includes('text/html')) {
    return message.Content.Body;
  }

  return '';
}

/**
 * Extracts all links (URLs) from email content.
 * Searches both plain text and HTML body.
 *
 * @param message - MailHog message object
 * @returns Array of extracted links
 *
 * @example
 * ```typescript
 * const links = extractLinksFromEmail(message);
 * const verifyLink = links.find(link => link.url.includes('verify'));
 * ```
 */
export function extractLinksFromEmail(message: MailHogMessage): ExtractedLink[] {
  const links: ExtractedLink[] = [];
  const seenUrls = new Set<string>();

  // Extract from plain text body
  const plainBody = getEmailBody(message);
  const plainLinks = extractLinksFromText(plainBody);
  for (const link of plainLinks) {
    if (!seenUrls.has(link.url)) {
      seenUrls.add(link.url);
      links.push(link);
    }
  }

  // Extract from HTML body
  const htmlBody = getEmailHtmlBody(message);
  if (htmlBody) {
    const htmlLinks = extractLinksFromHtml(htmlBody);
    for (const link of htmlLinks) {
      if (!seenUrls.has(link.url)) {
        seenUrls.add(link.url);
        links.push(link);
      }
    }
  }

  return links;
}

/**
 * Extracts verification link from a MailHog message.
 * Looks for common verification URL patterns.
 *
 * @param message - MailHog message object
 * @returns Verification URL or null if not found
 *
 * @example
 * ```typescript
 * const verifyLink = extractVerificationLink(message);
 * if (verifyLink) {
 *   await page.goto(verifyLink);
 * }
 * ```
 */
export function extractVerificationLink(message: MailHogMessage): string | null {
  const links = extractLinksFromEmail(message);

  // Common patterns for verification links
  const verificationPatterns = [
    /verify/i,
    /confirm/i,
    /activate/i,
    /registration/i,
    /account-confirm-email/i,
    /email-verification/i,
  ];

  for (const link of links) {
    for (const pattern of verificationPatterns) {
      if (pattern.test(link.url)) {
        return link.url;
      }
    }
  }

  return null;
}

/**
 * Extracts password reset link from a MailHog message.
 * Looks for common password reset URL patterns.
 *
 * @param message - MailHog message object
 * @returns Password reset URL or null if not found
 *
 * @example
 * ```typescript
 * const resetLink = extractPasswordResetLink(message);
 * if (resetLink) {
 *   await page.goto(resetLink);
 * }
 * ```
 */
export function extractPasswordResetLink(message: MailHogMessage): string | null {
  const links = extractLinksFromEmail(message);

  // Common patterns for password reset links
  const resetPatterns = [
    /password.*reset/i,
    /reset.*password/i,
    /forgot.*password/i,
    /password-reset/i,
  ];

  for (const link of links) {
    for (const pattern of resetPatterns) {
      if (pattern.test(link.url)) {
        return link.url;
      }
    }
  }

  return null;
}

/**
 * Extracts all links from plain text content using URL regex.
 *
 * @param text - Plain text content
 * @returns Array of extracted links
 */
function extractLinksFromText(text: string): ExtractedLink[] {
  const links: ExtractedLink[] = [];

  // URL regex pattern for http/https links
  const urlPattern = /https?:\/\/[^\s<>"{}|\\^`\[\]]+/gi;
  const matches = text.match(urlPattern);

  if (matches) {
    for (const url of matches) {
      // Clean trailing punctuation that might be part of sentence
      const cleanUrl = url.replace(/[.,;:!?)]+$/, '');
      links.push({ url: cleanUrl });
    }
  }

  return links;
}

/**
 * Extracts links from HTML content using anchor tag parsing.
 *
 * @param html - HTML content
 * @returns Array of extracted links with optional text
 */
function extractLinksFromHtml(html: string): ExtractedLink[] {
  const links: ExtractedLink[] = [];

  // Match anchor tags with href
  const anchorPattern = /<a\s+[^>]*href=["']([^"']+)["'][^>]*>([^<]*)<\/a>/gi;
  let match;

  while ((match = anchorPattern.exec(html)) !== null) {
    const url = match[1];
    const text = match[2].trim();

    // Only include http/https URLs
    if (url.startsWith('http://') || url.startsWith('https://')) {
      links.push({ url, text: text || undefined });
    }
  }

  // Also extract plain URLs from href attributes (for tags without closing)
  const hrefPattern = /href=["'](https?:\/\/[^"']+)["']/gi;
  while ((match = hrefPattern.exec(html)) !== null) {
    const url = match[1];
    // Avoid duplicates
    if (!links.some((link) => link.url === url)) {
      links.push({ url });
    }
  }

  return links;
}

/**
 * Helper function for sleep/delay.
 *
 * @param ms - Milliseconds to sleep
 */
function sleep(ms: number): Promise<void> {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

/**
 * Checks if MailHog is accessible and responding.
 * Useful for test setup verification.
 *
 * @returns Promise indicating if MailHog is available
 *
 * @example
 * ```typescript
 * const isHealthy = await isMailHogHealthy();
 * if (!isHealthy) {
 *   throw new Error('MailHog is not available');
 * }
 * ```
 */
export async function isMailHogHealthy(): Promise<boolean> {
  try {
    const response = await fetch(`${MAILHOG_CONFIG.apiUrl}${MAILHOG_ENDPOINTS.messages}`);
    return response.ok;
  } catch {
    return false;
  }
}

/**
 * Gets the count of emails in the MailHog mailbox.
 *
 * @returns Promise with email count
 *
 * @example
 * ```typescript
 * const countBefore = await getEmailCount();
 * // ... perform action that sends email
 * await waitForEmail(email);
 * const countAfter = await getEmailCount();
 * expect(countAfter).toBe(countBefore + 1);
 * ```
 */
export async function getEmailCount(): Promise<MailHogResult<number>> {
  try {
    const response = await fetch(`${MAILHOG_CONFIG.apiUrl}${MAILHOG_ENDPOINTS.messages}`);

    if (!response.ok) {
      return {
        success: false,
        error: `MailHog API returned ${response.status}: ${response.statusText}`,
      };
    }

    const data: MailHogMessagesResponse = await response.json();
    return {
      success: true,
      data: data.total,
    };
  } catch (error) {
    const errorMessage = error instanceof Error ? error.message : 'Failed to get email count';
    return { success: false, error: errorMessage };
  }
}
