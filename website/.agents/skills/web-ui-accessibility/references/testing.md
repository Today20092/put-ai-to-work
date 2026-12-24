# Accessibility testing

Tools turn part of the checklist into repeatable pass/fail **evidence**. They don't prove a page is accessible: a 2017 GOV.UK audit found the best tool fully caught about 40% of planted barriers, and Deque reports about 57% of issues by volume. Keep a manual pass.

Use what the project already has first. When adding tools, pick one per layer, read its current docs, and put project-specific commands, exceptions and timings in the repository, not here.

## Layers (all free; open source unless noted)

| Layer | Tool | Notes |
| --- | --- | --- |
| Source lint, every commit | [eslint-plugin-jsx-a11y](https://github.com/jsx-eslint/eslint-plugin-jsx-a11y) (React/JSX), [eslint-plugin-astro](https://ota-meshi.github.io/eslint-plugin-astro/) `astro/jsx-a11y/*` (needs jsx-a11y installed), [eslint-plugin-vuejs-accessibility](https://github.com/vue-a11y/eslint-plugin-vuejs-accessibility), angular-eslint template rules | Catches missing alt, labels and ARIA misuse. Can't see rendered colours or custom-component behaviour. |
| Built HTML | [html-validate](https://html-validate.org/rules/) with its accessibility rules | Runs on the build output without a browser. |
| Rendered pages, CI | [Playwright](https://playwright.dev/docs/accessibility-testing) + [`@axe-core/playwright`](https://github.com/dequelabs/axe-core-npm/tree/develop/packages/playwright) | Main gate. Tag the WCAG A/AA rule sets up to 2.2 (`wcag2a`, `wcag2aa`, `wcag21a`, `wcag21aa`, `wcag22aa`). Scan each page type and key states (menu open, dialog open, form error) in light and dark themes at phone and desktop widths. Review axe's `incomplete` results; they need a person. |
| Accessibility tree | Playwright `getByRole` and `toMatchAriaSnapshot` | Pins names, roles and structure of navigation, forms and dialogs. |
| Media features | Playwright `page.emulateMedia({ colorScheme, forcedColors, reducedMotion })` | Smoke-test dark mode, forced colours and reduced motion. |
| Token contrast | A short script using [Color.js](https://colorjs.io/docs/contrast) `contrastWCAG21` | No maintained token linter exists. List the text/background and UI/background pairs in each theme, fail below 4.5:1 text, 3:1 large text and 3:1 UI parts. Covers focus rings, borders and icons that axe misses. |
| Whole-site crawl (optional) | [pa11y-ci](https://github.com/pa11y/pa11y-ci) with `--sitemap`, [Unlighthouse](https://github.com/harlan-zw/unlighthouse), Lighthouse CI | Broad but shallow. Assert specific audit results, not the score. |
| Second engine (optional) | IBM [accessibility-checker](https://github.com/IBMa/equal-access) | Different rules from axe; useful for a periodic deeper scan. |
| Dev feedback | Astro dev toolbar Audit, browser DevTools accessibility pane | Quick hints while editing; a quiet toolbar isn't a CI pass. |

Run browser tests against a local production build, with no arbitrary waits or retries hiding failures. Fix the cause rather than disabling a rule; keep any exception narrow and explained.

## Manual pass

Before launch and after major UI changes:

- **[Accessibility Insights for Web](https://accessibilityinsights.io/docs/web/overview/)** (free browser extension): FastPass, then the guided Assessment. The Assessment targets WCAG 2.1 AA, so check the 2.2 additions by hand: target size (2.5.8), focus not obscured (2.4.11), dragging alternatives (2.5.7), consistent help (3.2.6), redundant entry (3.3.7), accessible authentication (3.3.8).
- **Keyboard only** through the main tasks; 200% zoom; 320 px width.
- **A screen reader** on one key page: [NVDA](https://www.nvaccess.org/) on Windows, VoiceOver on Apple devices, TalkBack on Android.
- When real users are available, ask them to find the main action and complete the task; their confusion is evidence.

## Notes

- Licences: axe-core is MPL-2.0 and Pa11y is LGPL-3.0, both fine as dev tools. Playwright, Lighthouse and the IBM checker are Apache-2.0. WAVE is free to use in the browser but is not open source, and its API is paid. The `apca-w3` package has a restrictive licence; Color.js also computes APCA if you want it as a hint.
- Check each tool's current release and peer requirements before installing.
