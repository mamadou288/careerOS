export default defineNuxtConfig({
  // 🔗 Dependency: extends the base layer to access CD components
  extends: ["../base"],

  components: {
    dirs: [{ path: "components", pathPrefix: true }],
  },
});
