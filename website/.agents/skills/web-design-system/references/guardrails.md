# Guardrails

Read when adding checks, or before claiming dark mode or contrast works. Agents follow a failing check more reliably than prose, so every rule in `docs/design-system.md` that a script can enforce gets one, with an error message naming the replacement. For choosing between a custom script, Stylelint or ESLint rules, use [project-tool-fit](../../project-tool-fit/SKILL.md).

## Raw-color check

Bundled: [`scripts/check-raw-colors.mjs`](../scripts/check-raw-colors.mjs). Dependency-free Node; copy it into the project's `scripts/` or fold its rules into an existing validator.

```sh
node scripts/check-raw-colors.mjs --tokens src/styles/tokens.css --allow-dark src/components/ui src
```

It fails, with `file:line` and the replacement to use, on:

| Rule | Example caught |
| --- | --- |
| Tailwind palette classes, with variants and opacity | `bg-white`, `text-gray-500`, `hover:bg-blue-500/50` |
| Arbitrary color values | `text-[#ff0000]`, `bg-[oklch(…)]` |
| Hex literals outside token files | `#3b82f6`, `shadow-[0_0_0_1px_#fff]` |
| Raw color functions outside token files | `rgb(…)`, `hsl(…)`, `oklch(…)` in component CSS or JS |
| `dark:` variants outside `--allow-dark` directories | `dark:bg-slate-900` in feature code |
| `.dark` selectors outside token files | `.dark .card { … }` |

Exceptions are explicit and justified on the line: `// design-system-allow: QR codes need pure black`. Typical legitimate exceptions: third-party map or chart styles, QR codes, `theme-color` metas, brand logos with mandated colors. Prefer turning recurring exceptions into tokens (`--scrim` for `bg-black/40` overlays, `--social-x-foreground` for text on brand tiles). Vendored `ui/` primitives often keep a few `dark:` variants; allow that directory with `--allow-dark` and migrate it opportunistically.

Wire it into the project's validate/lint script and CI. When adopting it on an existing site, record the starting count and lower it per phase; gate new files immediately. Run `node scripts/selftest.mjs` after editing the bundled scripts.

Also ban primitive (tier 1) tokens outside token files when the project names them distinctively, for example `var(--neutral-500)` or `bg-brand-600` in a component. Add a pattern for the project's primitive prefix.

## The false-pass trap

Browser tests that emulate `prefers-color-scheme: dark` (Playwright `colorScheme: 'dark'`, Puppeteer `emulateMediaFeatures`) **only prove something if the page honours the preference**. If the layout forces `class="light"`, pins `color-scheme: light`, or styles the page from light-only tokens, every "dark" run silently tests the light theme and passes. Contrast results from such runs say nothing about dark mode.

Assert the theme is applied before any dark-project check:

```ts
// Playwright: run in every *-dark project before axe or screenshots.
await expect(page.locator('html')).toHaveClass(/(^|\s)dark(\s|$)/)
const bg = await page.evaluate(() => getComputedStyle(document.body).backgroundColor)
expect(bg).not.toBe(lightBackground) // the resolved light --background, e.g. 'rgb(255, 255, 255)'
```

Test the stored-preference path too, independent of emulation:

```ts
await page.addInitScript(() => localStorage.setItem('theme', 'dark'))
await page.emulateMedia({ colorScheme: 'light' })
await page.goto('/')
await expect(page.locator('html')).toHaveClass(/(^|\s)dark(\s|$)/)
```

When a project's dark run cannot pass that assertion yet, mark the dark run as failing or skipped with the reason rather than reporting it green.

## Contrast for every token pair

Bundled: [`scripts/check-contrast.mjs`](../scripts/check-contrast.mjs). It resolves `var()` chains in `:root` and `.dark`, then checks, in both themes:

- every `x` / `x-foreground` pair, plus `foreground` on `background`, at **4.5:1** (WCAG 2.2 SC 1.4.3; 3:1 applies only to large text, so 4.5:1 is the safe floor for tokens);
- `muted-foreground` on `background` and `card` at 4.5:1;
- `input` and `ring` against `background` at **3:1** (SC 1.4.11 non-text contrast for field boundaries and focus indicators).

```sh
node scripts/check-contrast.mjs src/styles/tokens.css
```

Thresholds are not rounded: 4.49:1 fails. Values with alpha (`oklch(1 0 0 / 15%)`) are reported as SKIP because their contrast depends on what sits beneath; measure those against the actual composed background or replace them with opaque tokens. Adapt the selectors if themes use `[data-theme]` or `light-dark()`.

A token check proves the palette, not the page. Rendered contrast (text over images, gradients, opacity) still needs axe's `color-contrast` rule in both real themes, run through the workflow in [web-ui-accessibility](../../web-ui-accessibility/SKILL.md).

## Forced colors

In `forced-colors: active` (Windows High Contrast), the browser replaces author colors with the user's palette (`Canvas`, `CanvasText`, `Highlight`, `ButtonText`, …). Background colors and box shadows may vanish.

- Keep real borders and outlines for boundaries and focus; a shadow-only card or ring disappears. A `transparent` border or outline survives and becomes visible.
- Use system color keywords for custom accents inside `@media (forced-colors: active)`, for example `accent-color: Highlight`.
- Gate decorative effects with `@media (forced-colors: none)`.
- Check: emulate with Playwright `page.emulateMedia({ forcedColors: 'active' })` or Chrome DevTools rendering, and confirm controls, focus and selected states remain visible.

## Visual regression (optional)

Per route and per theme screenshots catch token changes that ripple unexpectedly. With Playwright already installed, `expect(page).toHaveScreenshot()` in a light and a dark project per route is enough; skip Storybook unless a component catalog is wanted. Screenshot setup, Linux baselines and CI belong to `frontend-quality`. Assert the theme (above) before each dark screenshot, or the baseline captures the light theme.
