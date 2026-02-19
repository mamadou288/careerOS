export default defineAppConfig({
  ui: {
    primary: "redtest",
    gray: "cool",
    // Semantic color definitions for Nuxt UI v4
    colors: {
      primary: "redtest",
      neutral: "slate",
      secondary: "blue",
      success: "green",
      info: "sky",
      warning: "amber",
      error: "red",
    },
    input: {
      placeholder: "placeholder-gray-400 dark:placeholder-gray-500",
      color: {
        gray: {
          outline:
            "bg-primary-50 ring-primary-500 text-gray-900 dark:text-white",
        },
        white: {
          outline:
            "bg-white ring-1 ring-primary-500 text-gray-900 dark:text-white",
        },
      },
      variant: {
        none: "bg-primary-50 dark:bg-gray-800",
      },
    },
    select: {
      color: {
        primary: {
          outline: "bg-primary-50 border-1 border-primary-500",
        },
      },
    },
  },
});
