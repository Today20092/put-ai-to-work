# Sources and reading list

Read when a decision needs its primary source, or when the user wants background reading. Distilled from design-system research dated 2026-11-14; re-check version-sensitive library behavior with Context7 or the official docs before relying on it.

## What each source contributes

| Source | Takeaway used in this skill |
| --- | --- |
| [shadcn theming](https://ui.shadcn.com/docs/theming) | `name`/`name-foreground` pairs under `:root` and `.dark`, exposed with `@theme inline`; recipe for adding tokens such as `warning` |
| [shadcn dark mode for Astro](https://ui.shadcn.com/docs/dark-mode/astro) | Inline script reading `localStorage.theme` with a `prefers-color-scheme` fallback; Light/Dark/System toggle |
| [Tailwind dark mode](https://tailwindcss.com/docs/dark-mode), [theme variables](https://tailwindcss.com/docs/theme) | Class-based `@custom-variant dark`; inline head script to avoid FOUC; `inline` when theme variables reference other variables |
| [Astro `is:inline`](https://docs.astro.build/en/reference/directives-reference/#isinline), [tutorial](https://docs.astro.build/en/tutorial/6-islands/2/) | Unbundled script runs synchronously where placed |
| [Starlight props.css](https://github.com/withastro/starlight/blob/main/packages/starlight/src/style/props.css), [ThemeProvider.astro](https://github.com/withastro/starlight/blob/main/packages/starlight/src/components/ThemeProvider.astro) | ~10 primitives and ~12 semantic aliases are enough for a content site; light theme by inverting the gray ramp |
| [T3 Code index.css](https://github.com/pingdotgg/t3code/blob/64d70f8828e840ccd1f0d483499d96e9b42bc99e/apps/web/src/index.css), [useTheme.ts](https://github.com/pingdotgg/t3code/blob/64d70f8828e840ccd1f0d483499d96e9b42bc99e/apps/web/src/hooks/useTheme.ts) | shadcn names plus `info`/`success`/`warning`; nested `@variant dark`; system as a real choice; `no-transitions` during switch; cross-tab `storage` sync |
| [Cloudflare Kumo AGENTS.md](https://github.com/cloudflare/kumo/blob/main/AGENTS.md), [lint rules](https://github.com/cloudflare/kumo/tree/main/lint) | Semantic tokens only; raw Tailwind colors and `dark:` fail lint; `light-dark()` in custom properties |
| [Primer color](https://primer.style/foundations/color/overview) | Base → functional → component tiers; base tokens never used in code |
| [Material 3 tokens](https://m3.material.io/foundations/design-tokens/overview), [color roles](https://m3.material.io/styles/color/roles) | ref/sys/comp tiers; paired `on-` roles |
| [Carbon themes](https://carbondesignsystem.com/elements/themes/overview/), [color tokens](https://carbondesignsystem.com/elements/color/tokens/) | A theme is a full value set for one shared set of role names |
| [CSS Color 4 OKLab/OKLCH](https://www.w3.org/TR/css-color-4/#ok-lab), [CSS Color 5 color-mix and relative colours](https://www.w3.org/TR/css-color-5/), [Björn Ottosson, OKLab](https://bottosson.github.io/posts/oklab/) | Write tokens in OKLCH, mix in OKLab; OKLCH interpolation takes the hue path; contrast is still sRGB luminance |
| [Radix Colors scale](https://www.radix-ui.com/colors/docs/palette-composition/understanding-the-scale) | Each scale step has a job, so dark mode is a scale swap |
| [Apple HIG dark mode](https://developer.apple.com/design/human-interface-guidelines/dark-mode), [color](https://developer.apple.com/design/human-interface-guidelines/color) | Semantic colors adapt to appearance; elevated surfaces get lighter in dark mode |
| [Samsung One UI](https://design.samsung.com/global/contents/one-ui/), [developer portal](https://developer.samsung.com/one-ui) | Principle-level only; useful for large-screen ergonomics, not token naming |
| [DTCG format 2025.10](https://www.designtokens.org/tr/2025.10/format/), [Style Dictionary](https://styledictionary.com/info/tokens/) | JSON token interchange (`$value`, `$type`); a Community Group Candidate Recommendation, not a W3C Standard. Needed only when tokens feed Figma or native apps |
| [WCAG 1.4.3](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html), [1.4.11](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html) | 4.5:1 text, 3:1 large text and UI components; thresholds not rounded |
| MDN: [prefers-color-scheme](https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-color-scheme), [color-scheme](https://developer.mozilla.org/en-US/docs/Web/CSS/color-scheme), [light-dark()](https://developer.mozilla.org/en-US/docs/Web/CSS/color_value/light-dark), [forced-colors](https://developer.mozilla.org/en-US/docs/Web/CSS/@media/forced-colors), [prefers-reduced-motion](https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion) | Theme defaults, browser UI colors, system color keywords |
| [axe rules](https://github.com/dequelabs/axe-core/blob/develop/doc/rule-descriptions.md), [Playwright emulation](https://playwright.dev/docs/emulation), [visual comparisons](https://playwright.dev/docs/test-snapshots) | `color-contrast` rule; `colorScheme` emulation is meaningful only if the page honours it |
| [agents.md](https://agents.md/), [Codex AGENTS.md](https://developers.openai.com/codex/guides/agents-md), [Claude Code memory](https://code.claude.com/docs/en/memory) | Short AGENTS.md linking detail docs; nested files load where they matter |
| [shadcn MCP](https://ui.shadcn.com/docs/mcp), [skills](https://ui.shadcn.com/docs/skills), [registry](https://ui.shadcn.com/docs/registry) | Agents install from registries; a private registry can publish house primitives and tokens |
| [Stylelint color-no-hex](https://stylelint.io/user-guide/rules/color-no-hex), [Storybook visual tests](https://storybook.js.org/docs/writing-tests/visual-testing) | Off-the-shelf alternatives to the bundled checks |
| [Google Stitch DESIGN.md](https://stitch.withgoogle.com/docs/design-md/overview) | A design-doc convention for agents (page renders client-side; only its title was verified) |

## Reading list

| Title | Author | Free? | Why |
| --- | --- | --- | --- |
| [Atomic Design](https://atomicdesign.bradfrost.com/) | Brad Frost | Yes | Atoms → pages vocabulary for the primitive layer |
| [Every Layout](https://every-layout.dev/) | Heydon Pickering, Andy Bell | Partly | Stack, Cluster, Sidebar, Switcher, Center |
| [Refactoring UI](https://www.refactoringui.com/) | Adam Wathan, Steve Schoger | No | Practical color, spacing, hierarchy, depth |
| [Design Systems](https://www.smashingmagazine.com/design-systems-book/) | Alla Kholmatova | No | Functional vs perceptual patterns; shared language |
| [Laws of UX](https://lawsofux.com/) | Jon Yablonski | Yes (site) | Short usability heuristics |
| [Don't Make Me Think, Revisited](https://sensible.com/dont-make-me-think/) | Steve Krug | No | Navigation and scanning basics |
| [The Design of Everyday Things](https://mitpress.mit.edu/9780262640374/the-design-of-everyday-things/) | Don Norman | No | Affordances, signifiers, feedback |
| [Primer](https://primer.style/), [Carbon](https://carbondesignsystem.com/), [Material 3](https://m3.material.io/), [Radix Colors](https://www.radix-ui.com/colors) | GitHub, IBM, Google, WorkOS | Yes | Living references for tiers, themes and scales |
