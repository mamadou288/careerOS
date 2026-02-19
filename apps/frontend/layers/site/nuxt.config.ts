/**
 * Site Layer - Configuration
 *
 * This layer contains the site's base structure:
 * - Main layout with navbar and sidebar
 * - Navigation components
 * - Site-specific composables
 *
 * IMPORTANT: This layer depends on the base layer for CD components
 */
export default defineNuxtConfig({
  // 🔗 Dependency: extends the base layer to access CD components
  extends: ["../base"],

  // 🧩 Components configuration
  components: {
    dirs: [{ path: "components", pathPrefix: true }],
  },
});
