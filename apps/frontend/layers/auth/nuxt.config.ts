/**
 * Auth Layer - Configuration
 *
 * This layer contains all authentication features:
 * - Login, register, forgot password pages
 * - Pinia store for authentication management
 * - Composables for auth API calls
 * - TypeScript types for users
 *
 * IMPORTANT: This layer depends on the base layer for CD components and toast
 */
export default defineNuxtConfig({
  // 🔗 Dependency: extends the base layer to access CD components
  extends: ["../base"],
  // 🧩 Components configuration
  components: {
    dirs: [{ path: "components", pathPrefix: true }],
  },

  // 📥 Auto-imports for composables, stores and types
  imports: {
    dirs: ["composables", "stores", "types"],
  },
});
