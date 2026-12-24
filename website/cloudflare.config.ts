// Docs: https://developers.cloudflare.com/workers/static-assets/
export default {
  worker: {
    // Part of the free address: https://my-website.<account>.workers.dev
    name: "my-website",
    compatibilityDate: "2026-12-17",
    assets: { notFoundHandling: "404-page" },
  },
};
