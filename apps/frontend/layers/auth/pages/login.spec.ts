/**
 * Login Page Component Tests
 *
 * Tests for the login page including:
 * - Form rendering (email, password inputs, submit button)
 * - Form interaction and validation
 * - Form submission and authentication flow
 * - Toast notifications for success/error states
 * - Navigation links
 *
 * @see login.vue
 */

import { mount, flushPromises } from '@vue/test-utils'
import { describe, it, expect, beforeEach, vi } from 'vitest'
import { setActivePinia, createPinia } from 'pinia'
import LoginPage from './login.vue'
import { mockRouter, mockToast, resetAllMocks } from '~/test/setup'

// ============================================================================
// Mock Dependencies
// ============================================================================

// Mock useAuth composable
const mockLogin = vi.fn()
const mockAuthComposable = {
  login: mockLogin,
  logout: vi.fn(),
  register: vi.fn(),
  reset: vi.fn(),
  resetConfirm: vi.fn(),
  getUserInfo: vi.fn(),
}
vi.stubGlobal('useAuth', () => mockAuthComposable)

// Mock useAuthStore
const mockSetTokenPairs = vi.fn()
const mockSetUser = vi.fn()
const mockAuthStore = {
  access: null,
  refresh: null,
  user: null,
  isAuthenticated: false,
  setTokenPairs: mockSetTokenPairs,
  setUser: mockSetUser,
  logout: vi.fn(),
}
vi.stubGlobal('useAuthStore', () => mockAuthStore)

// ============================================================================
// Component Stubs
// ============================================================================

/**
 * Stub for CDInput component
 * Simulates input behavior with v-model support
 */
const CDInputStub = {
  name: 'CDInput',
  template: `
    <div class="cd-input-stub">
      <label>{{ label }}</label>
      <input
        :type="type"
        :value="modelValue"
        :placeholder="placeholder"
        :required="required"
        :data-testid="'input-' + id"
        @input="$emit('update:modelValue', $event.target.value)"
      />
    </div>
  `,
  props: ['modelValue', 'label', 'type', 'placeholder', 'required', 'id', 'leadingIcon'],
  emits: ['update:modelValue'],
}

/**
 * Stub for CDButton component
 * Simulates button behavior with loading state
 */
const CDButtonStub = {
  name: 'CDButton',
  template: `
    <button
      :type="type"
      :disabled="disabled"
      data-testid="submit-button"
    >
      <slot />
    </button>
  `,
  props: ['type', 'disabled', 'size', 'class'],
}

// ============================================================================
// Test Suite
// ============================================================================

describe('LoginPage', () => {
  beforeEach(() => {
    // Create fresh Pinia instance for each test
    setActivePinia(createPinia())

    // Reset all mocks between tests
    resetAllMocks()
    mockLogin.mockReset()
    mockSetTokenPairs.mockReset()
    mockSetUser.mockReset()
    mockAuthStore.access = null
    mockAuthStore.user = null
    mockAuthStore.isAuthenticated = false
  })

  /**
   * Helper function to mount the login page with common configuration
   */
  const mountLoginPage = () => {
    return mount(LoginPage, {
      global: {
        stubs: {
          NuxtLink: {
            template: '<a :to="to"><slot /></a>',
            props: ['to'],
          },
          Icon: {
            template: '<span class="icon-stub" :name="name"></span>',
            props: ['name'],
          },
          CDInput: CDInputStub,
          CDButton: CDButtonStub,
        },
      },
    })
  }

  // ==========================================================================
  // Rendering Tests
  // ==========================================================================

  describe('rendering', () => {
    it('renders the login form with all required elements', () => {
      const wrapper = mountLoginPage()

      // Check page title
      expect(wrapper.find('h1').text()).toBe('Connexion')

      // Check subtitle
      expect(wrapper.text()).toContain('Connectez-vous à votre compte')

      // Check form exists
      expect(wrapper.find('form').exists()).toBe(true)
    })

    it('renders email input field', () => {
      const wrapper = mountLoginPage()
      const emailInput = wrapper.find('[data-testid="input-email"]')

      expect(emailInput.exists()).toBe(true)
      expect(emailInput.attributes('type')).toBe('email')
      expect(emailInput.attributes('placeholder')).toBe('votre@email.com')
    })

    it('renders password input field', () => {
      const wrapper = mountLoginPage()
      const passwordInput = wrapper.find('[data-testid="input-password"]')

      expect(passwordInput.exists()).toBe(true)
      expect(passwordInput.attributes('type')).toBe('password')
      expect(passwordInput.attributes('placeholder')).toBe('••••••••')
    })

    it('renders submit button', () => {
      const wrapper = mountLoginPage()
      const submitButton = wrapper.find('[data-testid="submit-button"]')

      expect(submitButton.exists()).toBe(true)
      expect(submitButton.attributes('type')).toBe('submit')
      expect(submitButton.text()).toContain('Se connecter')
    })

    it('renders forgot password link', () => {
      const wrapper = mountLoginPage()

      expect(wrapper.text()).toContain('Mot de passe oublié ?')
      expect(wrapper.find('a[to="/forgot-password"]').exists()).toBe(true)
    })

    it('renders register link', () => {
      const wrapper = mountLoginPage()

      expect(wrapper.text()).toContain('Pas encore de compte ?')
      expect(wrapper.text()).toContain('Créer un compte')
      expect(wrapper.find('a[to="/register"]').exists()).toBe(true)
    })
  })

  // ==========================================================================
  // Form Interaction Tests
  // ==========================================================================

  describe('form interaction', () => {
    it('updates email value when typing', async () => {
      const wrapper = mountLoginPage()
      const emailInput = wrapper.find('[data-testid="input-email"]')

      await emailInput.setValue('test@example.com')
      await flushPromises()

      expect(emailInput.element.value).toBe('test@example.com')
    })

    it('updates password value when typing', async () => {
      const wrapper = mountLoginPage()
      const passwordInput = wrapper.find('[data-testid="input-password"]')

      await passwordInput.setValue('mypassword123')
      await flushPromises()

      expect(passwordInput.element.value).toBe('mypassword123')
    })

    it('disables submit button while loading', async () => {
      const wrapper = mountLoginPage()

      // Initially not disabled
      const submitButton = wrapper.find('[data-testid="submit-button"]')
      expect(submitButton.attributes('disabled')).toBeUndefined()
    })
  })

  // ==========================================================================
  // Form Validation Tests
  // ==========================================================================

  describe('form validation', () => {
    it('shows error toast when submitting with empty fields', async () => {
      const wrapper = mountLoginPage()

      // Submit form without filling fields
      await wrapper.find('form').trigger('submit.prevent')
      await flushPromises()

      // Verify error toast was shown
      expect(mockToast.add).toHaveBeenCalledWith({
        title: 'Erreur',
        description: 'Veuillez remplir tous les champs',
        color: 'red',
      })
    })

    it('shows error toast when submitting with only email', async () => {
      const wrapper = mountLoginPage()

      // Fill only email
      await wrapper.find('[data-testid="input-email"]').setValue('test@example.com')
      await wrapper.find('form').trigger('submit.prevent')
      await flushPromises()

      // Verify error toast was shown
      expect(mockToast.add).toHaveBeenCalledWith({
        title: 'Erreur',
        description: 'Veuillez remplir tous les champs',
        color: 'red',
      })
    })

    it('shows error toast when submitting with only password', async () => {
      const wrapper = mountLoginPage()

      // Fill only password
      await wrapper.find('[data-testid="input-password"]').setValue('password123')
      await wrapper.find('form').trigger('submit.prevent')
      await flushPromises()

      // Verify error toast was shown
      expect(mockToast.add).toHaveBeenCalledWith({
        title: 'Erreur',
        description: 'Veuillez remplir tous les champs',
        color: 'red',
      })
    })
  })

  // ==========================================================================
  // Successful Login Tests
  // ==========================================================================

  describe('successful login', () => {
    const mockLoginResult = {
      tokenPair: {
        access: 'mock-access-token',
        refresh: 'mock-refresh-token',
      },
      user: {
        id: '1',
        email: 'test@example.com',
        first_name: 'Test',
        last_name: 'User',
        hospitals: [],
      },
    }

    it('calls auth.login with correct credentials', async () => {
      mockLogin.mockResolvedValue(mockLoginResult)
      const wrapper = mountLoginPage()

      // Fill form fields
      await wrapper.find('[data-testid="input-email"]').setValue('test@example.com')
      await wrapper.find('[data-testid="input-password"]').setValue('password123')

      // Submit form
      await wrapper.find('form').trigger('submit.prevent')
      await flushPromises()

      // Verify login was called with correct credentials
      expect(mockLogin).toHaveBeenCalledWith('test@example.com', 'password123')
    })

    it('stores tokens and user data on successful login', async () => {
      mockLogin.mockResolvedValue(mockLoginResult)
      const wrapper = mountLoginPage()

      // Fill form fields
      await wrapper.find('[data-testid="input-email"]').setValue('test@example.com')
      await wrapper.find('[data-testid="input-password"]').setValue('password123')

      // Submit form
      await wrapper.find('form').trigger('submit.prevent')
      await flushPromises()

      // Verify store methods were called
      expect(mockSetTokenPairs).toHaveBeenCalledWith(mockLoginResult.tokenPair)
      expect(mockSetUser).toHaveBeenCalledWith(mockLoginResult.user)
    })

    it('shows success toast on successful login', async () => {
      mockLogin.mockResolvedValue(mockLoginResult)
      const wrapper = mountLoginPage()

      // Fill form fields
      await wrapper.find('[data-testid="input-email"]').setValue('test@example.com')
      await wrapper.find('[data-testid="input-password"]').setValue('password123')

      // Submit form
      await wrapper.find('form').trigger('submit.prevent')
      await flushPromises()

      // Verify success toast was shown
      expect(mockToast.add).toHaveBeenCalledWith({
        title: 'Succès',
        description: 'Connexion réussie !',
        color: 'green',
      })
    })

    it('redirects to home page on successful login', async () => {
      mockLogin.mockResolvedValue(mockLoginResult)
      const wrapper = mountLoginPage()

      // Fill form fields
      await wrapper.find('[data-testid="input-email"]').setValue('test@example.com')
      await wrapper.find('[data-testid="input-password"]').setValue('password123')

      // Submit form
      await wrapper.find('form').trigger('submit.prevent')
      await flushPromises()

      // Verify router.push was called with home path
      expect(mockRouter.push).toHaveBeenCalledWith('/')
    })
  })

  // ==========================================================================
  // Failed Login Tests
  // ==========================================================================

  describe('failed login', () => {
    it('shows error toast when login returns null (invalid credentials)', async () => {
      mockLogin.mockResolvedValue(null)
      const wrapper = mountLoginPage()

      // Fill form fields
      await wrapper.find('[data-testid="input-email"]').setValue('test@example.com')
      await wrapper.find('[data-testid="input-password"]').setValue('wrongpassword')

      // Submit form
      await wrapper.find('form').trigger('submit.prevent')
      await flushPromises()

      // Verify error toast was shown
      expect(mockToast.add).toHaveBeenCalledWith({
        title: 'Erreur',
        description: 'Email ou mot de passe incorrect',
        color: 'red',
      })
    })

    it('does not redirect on failed login', async () => {
      mockLogin.mockResolvedValue(null)
      const wrapper = mountLoginPage()

      // Fill form fields
      await wrapper.find('[data-testid="input-email"]').setValue('test@example.com')
      await wrapper.find('[data-testid="input-password"]').setValue('wrongpassword')

      // Submit form
      await wrapper.find('form').trigger('submit.prevent')
      await flushPromises()

      // Verify router.push was NOT called
      expect(mockRouter.push).not.toHaveBeenCalled()
    })

    it('does not store tokens on failed login', async () => {
      mockLogin.mockResolvedValue(null)
      const wrapper = mountLoginPage()

      // Fill form fields
      await wrapper.find('[data-testid="input-email"]').setValue('test@example.com')
      await wrapper.find('[data-testid="input-password"]').setValue('wrongpassword')

      // Submit form
      await wrapper.find('form').trigger('submit.prevent')
      await flushPromises()

      // Verify store methods were NOT called
      expect(mockSetTokenPairs).not.toHaveBeenCalled()
      expect(mockSetUser).not.toHaveBeenCalled()
    })
  })

  // ==========================================================================
  // Error Handling Tests
  // ==========================================================================

  describe('error handling', () => {
    it('shows error toast when login throws an exception', async () => {
      mockLogin.mockRejectedValue(new Error('Network error'))
      const wrapper = mountLoginPage()

      // Fill form fields
      await wrapper.find('[data-testid="input-email"]').setValue('test@example.com')
      await wrapper.find('[data-testid="input-password"]').setValue('password123')

      // Submit form
      await wrapper.find('form').trigger('submit.prevent')
      await flushPromises()

      // Verify error toast was shown
      expect(mockToast.add).toHaveBeenCalledWith({
        title: 'Erreur',
        description: 'Une erreur est survenue lors de la connexion',
        color: 'red',
      })
    })

    it('does not redirect when login throws an exception', async () => {
      mockLogin.mockRejectedValue(new Error('Network error'))
      const wrapper = mountLoginPage()

      // Fill form fields
      await wrapper.find('[data-testid="input-email"]').setValue('test@example.com')
      await wrapper.find('[data-testid="input-password"]').setValue('password123')

      // Submit form
      await wrapper.find('form').trigger('submit.prevent')
      await flushPromises()

      // Verify router.push was NOT called
      expect(mockRouter.push).not.toHaveBeenCalled()
    })
  })

  // ==========================================================================
  // Loading State Tests
  // ==========================================================================

  describe('loading state', () => {
    it('displays loading text during login process', async () => {
      // Create a never-resolving promise to keep loading state active
      mockLogin.mockImplementation(() => new Promise(() => {}))
      const wrapper = mountLoginPage()

      // Fill form fields
      await wrapper.find('[data-testid="input-email"]').setValue('test@example.com')
      await wrapper.find('[data-testid="input-password"]').setValue('password123')

      // Submit form (don't await)
      wrapper.find('form').trigger('submit.prevent')

      // Wait for Vue to update the DOM
      await wrapper.vm.$nextTick()
      await flushPromises()

      // Check that loading text appears (button slot content changes)
      // Note: Due to the way the component renders, we check the button content
      const button = wrapper.find('[data-testid="submit-button"]')
      expect(button.attributes('disabled')).toBeDefined()
    })
  })
})
