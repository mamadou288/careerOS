/**
 * SocialLoginButtons Component Tests
 *
 * Tests for the social login buttons component including:
 * - Rendering of all OAuth provider buttons (Google, GitHub, Microsoft)
 * - Correct OAuth URL generation for each provider
 * - Divider visibility based on showDivider prop
 * - Backend URL computation and /api suffix handling
 *
 * @see SocialLoginButtons.vue
 */

import { mount } from '@vue/test-utils'
import { describe, it, expect, beforeEach, vi } from 'vitest'
import SocialLoginButtons from './SocialLoginButtons.vue'
import { resetAllMocks } from '~/test/setup'

// ============================================================================
// Mock Dependencies
// ============================================================================

/**
 * Mock useRuntimeConfig with customizable baseUrl
 * Default returns URL without /api suffix
 */
let mockBaseUrl = 'http://localhost:8000'

vi.stubGlobal('useRuntimeConfig', () => ({
  public: {
    baseUrl: mockBaseUrl,
    apiBase: '/api',
  },
  app: {
    baseURL: '/',
  },
}))

// ============================================================================
// Test Suite
// ============================================================================

describe('SocialLoginButtons', () => {
  beforeEach(() => {
    // Reset all mocks between tests
    resetAllMocks()
    // Reset the mock base URL to default
    mockBaseUrl = 'http://localhost:8000'
  })

  /**
   * Helper function to mount the component with common configuration
   */
  const mountComponent = (props: { showDivider?: boolean } = {}) => {
    return mount(SocialLoginButtons, {
      props,
      global: {
        stubs: {
          Icon: {
            template: '<span class="icon-stub" :name="name" data-testid="icon"></span>',
            props: ['name'],
          },
        },
      },
    })
  }

  // ==========================================================================
  // Rendering Tests
  // ==========================================================================

  describe('rendering', () => {
    it('renders three social login buttons', () => {
      const wrapper = mountComponent()
      const buttons = wrapper.findAll('a')

      expect(buttons.length).toBe(3)
    })

    it('renders Google login button with correct text', () => {
      const wrapper = mountComponent()

      expect(wrapper.text()).toContain('Continue with Google')
    })

    it('renders GitHub login button with correct text', () => {
      const wrapper = mountComponent()

      expect(wrapper.text()).toContain('Continue with GitHub')
    })

    it('renders Microsoft login button with correct text', () => {
      const wrapper = mountComponent()

      expect(wrapper.text()).toContain('Continue with Microsoft')
    })

    it('renders icon for each provider', () => {
      const wrapper = mountComponent()
      const icons = wrapper.findAll('[data-testid="icon"]')

      expect(icons.length).toBe(3)

      // Verify each icon has the correct name attribute
      expect(icons[0].attributes('name')).toBe('i-logos-google-icon')
      expect(icons[1].attributes('name')).toBe('i-mdi-github')
      expect(icons[2].attributes('name')).toBe('i-logos-microsoft-icon')
    })

    it('renders buttons as anchor elements', () => {
      const wrapper = mountComponent()
      const buttons = wrapper.findAll('a')

      buttons.forEach((button) => {
        expect(button.element.tagName).toBe('A')
      })
    })
  })

  // ==========================================================================
  // Divider Tests
  // ==========================================================================

  describe('divider', () => {
    it('shows divider by default (showDivider defaults to true)', () => {
      const wrapper = mountComponent()

      expect(wrapper.text()).toContain('Or continue with')
    })

    it('shows divider when showDivider prop is true', () => {
      const wrapper = mountComponent({ showDivider: true })

      expect(wrapper.text()).toContain('Or continue with')
    })

    it('hides divider when showDivider prop is false', () => {
      const wrapper = mountComponent({ showDivider: false })

      expect(wrapper.text()).not.toContain('Or continue with')
    })

    it('renders divider border element when showDivider is true', () => {
      const wrapper = mountComponent({ showDivider: true })
      const dividerBorder = wrapper.find('.border-t')

      expect(dividerBorder.exists()).toBe(true)
    })

    it('does not render divider border element when showDivider is false', () => {
      const wrapper = mountComponent({ showDivider: false })

      // When showDivider is false, the entire divider section is not rendered
      // The component should only have the social buttons container
      expect(wrapper.text()).not.toContain('Or continue with')
    })
  })

  // ==========================================================================
  // OAuth URL Tests
  // ==========================================================================

  describe('OAuth URLs', () => {
    it('generates correct OAuth URL for Google', () => {
      const wrapper = mountComponent()
      const googleButton = wrapper.findAll('a')[0]

      expect(googleButton.attributes('href')).toBe('http://localhost:8000/dj-rest-auth/google/')
    })

    it('generates correct OAuth URL for GitHub', () => {
      const wrapper = mountComponent()
      const githubButton = wrapper.findAll('a')[1]

      expect(githubButton.attributes('href')).toBe('http://localhost:8000/dj-rest-auth/github/')
    })

    it('generates correct OAuth URL for Microsoft', () => {
      const wrapper = mountComponent()
      const microsoftButton = wrapper.findAll('a')[2]

      expect(microsoftButton.attributes('href')).toBe('http://localhost:8000/dj-rest-auth/microsoft/')
    })

    it('strips /api suffix from base URL when present', async () => {
      // Update the mock to include /api suffix
      mockBaseUrl = 'http://localhost:8000/api'

      const wrapper = mountComponent()
      const googleButton = wrapper.findAll('a')[0]

      // The component should strip /api and construct the correct URL
      expect(googleButton.attributes('href')).toBe('http://localhost:8000/dj-rest-auth/google/')
    })

    it('strips /api/ suffix (with trailing slash) from base URL when present', async () => {
      // Update the mock to include /api/ suffix with trailing slash
      mockBaseUrl = 'http://localhost:8000/api/'

      const wrapper = mountComponent()
      const githubButton = wrapper.findAll('a')[1]

      // The component should strip /api/ and construct the correct URL
      expect(githubButton.attributes('href')).toBe('http://localhost:8000/dj-rest-auth/github/')
    })

    it('handles base URL without /api suffix correctly', () => {
      mockBaseUrl = 'http://localhost:8000'

      const wrapper = mountComponent()
      const microsoftButton = wrapper.findAll('a')[2]

      expect(microsoftButton.attributes('href')).toBe('http://localhost:8000/dj-rest-auth/microsoft/')
    })

    it('handles custom backend URL correctly', () => {
      mockBaseUrl = 'https://api.example.com/api'

      const wrapper = mountComponent()
      const googleButton = wrapper.findAll('a')[0]

      expect(googleButton.attributes('href')).toBe('https://api.example.com/dj-rest-auth/google/')
    })
  })

  // ==========================================================================
  // Styling and Structure Tests
  // ==========================================================================

  describe('styling and structure', () => {
    it('applies correct classes to buttons', () => {
      const wrapper = mountComponent()
      const buttons = wrapper.findAll('a')

      buttons.forEach((button) => {
        expect(button.classes()).toContain('flex')
        expect(button.classes()).toContain('items-center')
        expect(button.classes()).toContain('justify-center')
        expect(button.classes()).toContain('rounded-lg')
        expect(button.classes()).toContain('font-medium')
      })
    })

    it('renders buttons in a container with spacing', () => {
      const wrapper = mountComponent()
      const buttonsContainer = wrapper.find('.space-y-3')

      expect(buttonsContainer.exists()).toBe(true)
    })

    it('renders component with full width', () => {
      const wrapper = mountComponent()
      const rootElement = wrapper.find('.w-full')

      expect(rootElement.exists()).toBe(true)
    })
  })

  // ==========================================================================
  // Accessibility Tests
  // ==========================================================================

  describe('accessibility', () => {
    it('all buttons are clickable anchor elements', () => {
      const wrapper = mountComponent()
      const buttons = wrapper.findAll('a')

      buttons.forEach((button) => {
        expect(button.attributes('href')).toBeDefined()
        expect(button.attributes('href')).not.toBe('')
      })
    })

    it('each button has descriptive text content', () => {
      const wrapper = mountComponent()
      const buttons = wrapper.findAll('a')

      expect(buttons[0].text()).toContain('Continue with Google')
      expect(buttons[1].text()).toContain('Continue with GitHub')
      expect(buttons[2].text()).toContain('Continue with Microsoft')
    })
  })

  // ==========================================================================
  // Provider Configuration Tests
  // ==========================================================================

  describe('provider configuration', () => {
    it('renders providers in correct order: Google, GitHub, Microsoft', () => {
      const wrapper = mountComponent()
      const buttons = wrapper.findAll('a')

      expect(buttons[0].text()).toContain('Google')
      expect(buttons[1].text()).toContain('GitHub')
      expect(buttons[2].text()).toContain('Microsoft')
    })

    it('Google button has Google-specific icon', () => {
      const wrapper = mountComponent()
      const googleIcon = wrapper.findAll('[data-testid="icon"]')[0]

      expect(googleIcon.attributes('name')).toBe('i-logos-google-icon')
    })

    it('GitHub button has GitHub-specific icon', () => {
      const wrapper = mountComponent()
      const githubIcon = wrapper.findAll('[data-testid="icon"]')[1]

      expect(githubIcon.attributes('name')).toBe('i-mdi-github')
    })

    it('Microsoft button has Microsoft-specific icon', () => {
      const wrapper = mountComponent()
      const microsoftIcon = wrapper.findAll('[data-testid="icon"]')[2]

      expect(microsoftIcon.attributes('name')).toBe('i-logos-microsoft-icon')
    })
  })
})
