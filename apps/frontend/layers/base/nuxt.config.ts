export default defineNuxtConfig({
  components: {
    dirs: [{ path: "components", pathPrefix: true }],
  },
  imports: {
    dirs: ["composables", "utils"],
  },
});
