/**
 * Index Page Component Tests
 *
 * Tests for the home/index page including:
 * - Page rendering (title, description, sections)
 * - Documentation content display
 * - Demo layer example component
 * - External documentation links
 *
 * @see index.vue
 */

import { mount, flushPromises } from '@vue/test-utils'
import { describe, it, expect, beforeEach, vi } from 'vitest'
import { setActivePinia, createPinia } from 'pinia'
import IndexPage from './index.vue'
import { mockRouter, mockToast, resetAllMocks } from '~/test/setup'

// ============================================================================
// Mock Dependencies
// ============================================================================

// Mock useAuthStore - user must be authenticated for this page
const mockAuthStore = {
  access: 'valid-auth-token',
  refresh: 'valid-refresh-token',
  user: {
    id: 'user-1',
    email: 'user@example.com',
    first_name: 'Test',
    last_name: 'User',
  },
  isAuthenticated: true,
}
vi.stubGlobal('useAuthStore', () => mockAuthStore)

// ============================================================================
// Component Stubs
// ============================================================================

/**
 * Stub for DemoLayersExample component
 * Represents the layers example component from the demo layer
 */
const DemoLayersExampleStub = {
  name: 'DemoLayersExample',
  template: `
    <div class="demo-layers-example-stub" data-testid="demo-layers-example">
      <h2>Demo Layer Example</h2>
      <p>This component demonstrates the layers architecture.</p>
    </div>
  `,
}

/**
 * Stub for CDButton component
 */
const CDButtonStub = {
  name: 'CDButton',
  template: `
    <button
      :type="type || 'button'"
      :disabled="disabled"
      :class="['cd-button', color]"
      data-testid="cd-button"
    >
      <slot />{{ label }}
    </button>
  `,
  props: ['type', 'disabled', 'color', 'label', 'size', 'class'],
}

// ============================================================================
// Test Suite
// ============================================================================

describe('IndexPage', () => {
  beforeEach(() => {
    // Create fresh Pinia instance for each test
    setActivePinia(createPinia())

    // Reset all mocks between tests
    resetAllMocks()

    // Reset auth store
    mockAuthStore.access = 'valid-auth-token'
    mockAuthStore.isAuthenticated = true
  })

  /**
   * Helper function to mount the index page with common configuration
   */
  const mountIndexPage = (options = {}) => {
    return mount(IndexPage, {
      global: {
        stubs: {
          NuxtLink: {
            template: '<a :href="to" :target="target"><slot /></a>',
            props: ['to', 'target'],
          },
          Icon: {
            template: '<span class="icon-stub" :data-icon="name"></span>',
            props: ['name', 'class'],
          },
          DemoLayersExample: DemoLayersExampleStub,
          CDButton: CDButtonStub,
        },
      },
      ...options,
    })
  }

  // ==========================================================================
  // Rendering Tests
  // ==========================================================================

  describe('rendering', () => {
    it('renders the page with title and description', () => {
      const wrapper = mountIndexPage()

      // Check page title
      expect(wrapper.find('h1').text()).toBe('Architecture Layers')

      // Check page description
      expect(wrapper.text()).toContain('Demonstration of modular organization by business domain')
    })

    it('renders the DemoLayersExample component', () => {
      const wrapper = mountIndexPage()

      // Check that the demo component is rendered
      const demoComponent = wrapper.find('[data-testid="demo-layers-example"]')
      expect(demoComponent.exists()).toBe(true)
    })

    it('renders the documentation section', () => {
      const wrapper = mountIndexPage()

      // Check documentation heading
      expect(wrapper.text()).toContain('Documentation')
    })

    it('renders the layer structure section', () => {
      const wrapper = mountIndexPage()

      // Check layer structure heading
      expect(wrapper.text()).toContain('Layer Structure')

      // Check that code block with structure is visible
      expect(wrapper.find('pre').exists()).toBe(true)
      expect(wrapper.find('code').exists()).toBe(true)
    })
  })

  // ==========================================================================
  // Documentation Content Tests
  // ==========================================================================

  describe('documentation content', () => {
    it('displays the layer structure diagram', () => {
      const wrapper = mountIndexPage()

      // Check for key layer paths in the code block
      const codeContent = wrapper.find('pre').text()
      expect(codeContent).toContain('layers/')
      expect(codeContent).toContain('base/')
      expect(codeContent).toContain('site/')
      expect(codeContent).toContain('demo/')
    })

    it('displays base layer description', () => {
      const wrapper = mountIndexPage()

      // Check for base layer components mention
      expect(wrapper.text()).toContain('CD components')
      expect(wrapper.text()).toContain('composables')
    })

    it('displays site layer description', () => {
      const wrapper = mountIndexPage()

      // Check for site layer components mention
      expect(wrapper.text()).toContain('Layout')
      expect(wrapper.text()).toContain('navbar')
      expect(wrapper.text()).toContain('sidebar')
    })

    it('displays demo layer description', () => {
      const wrapper = mountIndexPage()

      // Check for demo layer mention
      expect(wrapper.text()).toContain('Example business layer')
    })

    it('displays instructions for creating a new layer', () => {
      const wrapper = mountIndexPage()

      // Check for layer creation instructions
      expect(wrapper.text()).toContain('Create a new layer')
      expect(wrapper.text()).toContain('Create the structure')
      expect(wrapper.text()).toContain('nuxi layer')
      expect(wrapper.text()).toContain('Add nuxt.config.ts')
      expect(wrapper.text()).toContain('Extend in root nuxt.config.ts')
    })

    it('displays nuxt config extension example', () => {
      const wrapper = mountIndexPage()

      // Check for extends configuration example
      expect(wrapper.text()).toContain('extends:')
      expect(wrapper.text()).toContain('./layers/base')
      expect(wrapper.text()).toContain('./layers/site')
    })
  })

  // ==========================================================================
  // Resources Section Tests
  // ==========================================================================

  describe('resources section', () => {
    it('displays resources heading', () => {
      const wrapper = mountIndexPage()

      expect(wrapper.text()).toContain('Resources')
    })

    it('renders Nuxt Layers documentation link', () => {
      const wrapper = mountIndexPage()

      // Check for Nuxt documentation link
      expect(wrapper.text()).toContain('Nuxt Layers Documentation')

      // Find the link
      const links = wrapper.findAll('a')
      const nuxtDocsLink = links.find(link =>
        link.attributes('href')?.includes('nuxt.com/docs/getting-started/layers')
      )
      expect(nuxtDocsLink).toBeDefined()
      expect(nuxtDocsLink?.attributes('target')).toBe('_blank')
    })

    it('renders article link about layers', () => {
      const wrapper = mountIndexPage()

      // Check for article link
      expect(wrapper.text()).toContain('Complete article on Layers')

      // Find the link
      const links = wrapper.findAll('a')
      const articleLink = links.find(link =>
        link.attributes('href')?.includes('davestewart.co.uk')
      )
      expect(articleLink).toBeDefined()
      expect(articleLink?.attributes('target')).toBe('_blank')
    })

    it('mentions LAYERS_GUIDE.md reference', () => {
      const wrapper = mountIndexPage()

      expect(wrapper.text()).toContain('LAYERS_GUIDE.md')
      expect(wrapper.text()).toContain('detailed guide')
    })

    it('mentions .cursorrules reference', () => {
      const wrapper = mountIndexPage()

      expect(wrapper.text()).toContain('.cursorrules')
      expect(wrapper.text()).toContain('complete rules')
    })
  })

  // ==========================================================================
  // Structure Tests
  // ==========================================================================

  describe('page structure', () => {
    it('has proper heading hierarchy', () => {
      const wrapper = mountIndexPage()

      // Check h1 exists
      const h1 = wrapper.find('h1')
      expect(h1.exists()).toBe(true)

      // Check h2 headings exist
      const h2Elements = wrapper.findAll('h2')
      expect(h2Elements.length).toBeGreaterThan(0)

      // Check h3 headings exist for subsections
      const h3Elements = wrapper.findAll('h3')
      expect(h3Elements.length).toBeGreaterThan(0)
    })

    it('has ordered list for layer creation steps', () => {
      const wrapper = mountIndexPage()

      const orderedList = wrapper.find('ol')
      expect(orderedList.exists()).toBe(true)

      const listItems = orderedList.findAll('li')
      expect(listItems.length).toBe(3) // Three steps to create a layer
    })

    it('has unordered list for resources', () => {
      const wrapper = mountIndexPage()

      const unorderedLists = wrapper.findAll('ul')
      expect(unorderedLists.length).toBeGreaterThan(0)
    })

    it('uses proper styling classes', () => {
      const wrapper = mountIndexPage()

      // Check for shadow and rounded styling on cards
      expect(wrapper.find('.shadow-lg').exists()).toBe(true)
      expect(wrapper.find('.rounded-lg').exists()).toBe(true)

      // Check for proper spacing
      expect(wrapper.find('.space-y-6').exists()).toBe(true)
    })
  })

  // ==========================================================================
  // Dark Mode Support Tests
  // ==========================================================================

  describe('dark mode support', () => {
    it('has dark mode classes for text colors', () => {
      const wrapper = mountIndexPage()

      // Check for dark mode text color classes
      const htmlContent = wrapper.html()
      expect(htmlContent).toContain('dark:text-neutral-400')
    })

    it('has dark mode classes for background colors', () => {
      const wrapper = mountIndexPage()

      // Check for dark mode background color classes
      const htmlContent = wrapper.html()
      expect(htmlContent).toContain('dark:bg-gray-800')
      expect(htmlContent).toContain('dark:bg-gray-900')
    })

    it('has dark mode classes for prose content', () => {
      const wrapper = mountIndexPage()

      // Check for dark prose class
      const htmlContent = wrapper.html()
      expect(htmlContent).toContain('dark:prose-invert')
    })
  })

  // ==========================================================================
  // Accessibility Tests
  // ==========================================================================

  describe('accessibility', () => {
    it('has descriptive heading text', () => {
      const wrapper = mountIndexPage()

      // Check that headings are descriptive
      const h1Text = wrapper.find('h1').text()
      expect(h1Text.length).toBeGreaterThan(0)
      expect(h1Text).toBe('Architecture Layers')
    })

    it('external links have target="_blank"', () => {
      const wrapper = mountIndexPage()

      const externalLinks = wrapper.findAll('a[target="_blank"]')
      expect(externalLinks.length).toBeGreaterThanOrEqual(2)
    })

    it('code blocks are wrapped in pre/code elements', () => {
      const wrapper = mountIndexPage()

      const preElements = wrapper.findAll('pre')
      expect(preElements.length).toBeGreaterThan(0)

      // Each pre should contain a code element
      preElements.forEach(pre => {
        expect(pre.find('code').exists()).toBe(true)
      })
    })
  })

  // ==========================================================================
  // Component Integration Tests
  // ==========================================================================

  describe('component integration', () => {
    it('mounts without errors', () => {
      expect(() => mountIndexPage()).not.toThrow()
    })

    it('renders all main sections', async () => {
      const wrapper = mountIndexPage()
      await flushPromises()

      // Main title section
      expect(wrapper.find('h1').exists()).toBe(true)

      // Demo component section
      expect(wrapper.find('[data-testid="demo-layers-example"]').exists()).toBe(true)

      // Documentation section
      expect(wrapper.text()).toContain('Documentation')

      // Resources section
      expect(wrapper.text()).toContain('Resources')
    })

    it('has correct page structure with main wrapper', () => {
      const wrapper = mountIndexPage()

      // Should have a main wrapper div
      expect(wrapper.find('div').exists()).toBe(true)

      // Should have margin/padding classes for layout
      expect(wrapper.find('.mb-8').exists()).toBe(true)
    })
  })
})
