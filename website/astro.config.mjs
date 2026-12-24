// @ts-check
import react from "@astrojs/react";
import tailwindcss from "@tailwindcss/vite";
import { defineConfig } from "astro/config";

/** The /parts page shows every ready-made part. It exists only in the preview, never online.
 * @type {import("astro").AstroIntegration} */
const partsPage = {
  name: "parts-page",
  hooks: {
    "astro:config:setup": ({ command, injectRoute }) => {
      if (command === "dev") injectRoute({ pattern: "/parts", entrypoint: "./src/parts/Parts.astro" });
    },
  },
};

export default defineConfig({
  // After the first publish, put the website's address here: site: "https://...",
  integrations: [react(), partsPage],
  devToolbar: { enabled: false },
  vite: { plugins: [tailwindcss()] },
});
