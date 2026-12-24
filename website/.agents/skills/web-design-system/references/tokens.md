# Tokens

Read when unifying tokens, adding status colors, or moving dark styling into tokens.

## Tiers

| Tier | Holds | Changes per theme? | Used in components? |
| --- | --- | --- | --- |
| 1. Primitive | Raw values: brand scales, neutrals (`--brand-600`, `--neutral-50`) | No | No, token files only |
| 2. Semantic | Roles (`--background`, `--primary`, `--border`) referencing primitives | **Yes**, the only tier that does | Yes |
| 3. Component (optional) | Specific surfaces aliasing semantic tokens (`--header-bg`, `--radius-card`) | No, inherits through tier 2 | Yes |

This is Primer's base → functional → component split and Material 3's ref → sys → comp. Forbidding tier 1 in components turns "is it themeable?" into a lint question. A theme is a complete set of values for one shared set of role names (Carbon): add a role only when every theme defines it.

About 10 primitives and 12 semantic roles carry a whole content site (Starlight). If brand scales are generated, give each step a job (Radix: steps 1–2 app backgrounds, 3–5 component backgrounds, 6–8 borders, 9–10 solids, 11–12 text) so dark mode is a scale swap, not a re-pick.

## Colour space: write in OKLCH, mix in OKLab

Write primitives as `oklch(L C H)`: lightness 0–1, chroma (how vivid), hue angle. OKLab and OKLCH are one perceptual space in two notations; OKLCH is the readable one.

- **Ramps by editing numbers.** A brand scale keeps one hue and steps L (and tapers C toward the ends), so shades look evenly spaced and equal L looks equally light across hues. Agents can derive hover, pressed and dark-mode steps by changing one number instead of guessing hex.
- **Mix in OKLab**: `color-mix(in oklab, var(--primary) 14%, var(--card))`. It blends in a straight line with no grey or muddy middle. Mixing `in oklch` travels round the hue wheel (blue → purple → pink); use it only when you want that. Promote repeated mixes to named tokens.
- **Derive with relative colour syntax** when a step is a fixed offset: `oklch(from var(--brand-600) calc(l + 0.1) c h)`. It's Baseline 2024; fall back to a named primitive if older browsers matter.
- **Contrast isn't L.** WCAG contrast uses sRGB luminance, so two colours with equal L can score differently. Run [check-contrast.mjs](guardrails.md#contrast-for-every-token-pair), which reads `oklch()` and hex, on the final values.
- **Mind the gamut.** High chroma can fall outside sRGB, and browsers then map it differently. Keep chroma inside sRGB, or put P3 values under `@media (color-gamut: p3)` with an sRGB value as the default.
- **Converting hex** gives the same colour, so it's safe to do on its own; do it in one change and check screenshots match. Keep hex where a consumer can't read `oklch()`: meta `theme-color`, native code, emails, and helpers that parse `#rrggbb`.

## Semantic set (shadcn naming)

Pairs: the base token is the surface, `-foreground` is text and icons on it. Use `name`/`name-foreground`, never `-background` suffixes.

- `background`/`foreground`, `card`, `popover`, `primary`, `secondary`, `muted`, `accent`, `destructive` (each with `-foreground`)
- `border`, `input`, `ring`
- `chart-1` … `chart-5`
- `sidebar`, `sidebar-foreground`, `sidebar-primary`, `sidebar-primary-foreground`, `sidebar-accent`, `sidebar-accent-foreground`, `sidebar-border`, `sidebar-ring`
- Additions: `success`, `warning`, `info` (each with `-foreground`)
- `--radius` as the base; derive `--radius-sm…` with `calc()` in `@theme inline`

Model elevation as surfaces, not shadows: in dark mode, raised surfaces get lighter (Apple HIG base/elevated), so `--card` sits above `--background`. Promote repeated `color-mix()` hover formulas to named tokens such as `--primary-hover`.

## Starter CSS (Tailwind v4, class-based dark)

Values are a neutral OKLCH starting point; replace primitives with the brand and re-run the [contrast check](guardrails.md#contrast-for-every-token-pair) for both themes.

```css
@import 'tailwindcss';

@custom-variant dark (&:where(.dark, .dark *));

/* Tier 1: primitives. Token files only. */
:root {
  --neutral-0: oklch(1 0 0);
  --neutral-50: oklch(0.985 0 0);
  --neutral-100: oklch(0.97 0 0);
  --neutral-200: oklch(0.922 0 0);
  --neutral-400: oklch(0.708 0 0);
  --neutral-500: oklch(0.556 0 0);
  --neutral-600: oklch(0.5 0 0);
  --neutral-700: oklch(0.371 0 0);
  --neutral-800: oklch(0.269 0 0);
  --neutral-900: oklch(0.205 0 0);
  --neutral-950: oklch(0.145 0 0);
  --brand-400: oklch(0.62 0.19 264);
  --brand-600: oklch(0.49 0.22 264);
  --red-400: oklch(0.7 0.19 22);
  --red-600: oklch(0.577 0.245 27);
  --green-300: oklch(0.87 0.14 155);
  --green-700: oklch(0.45 0.12 155);
  --amber-300: oklch(0.88 0.15 90);
  --amber-800: oklch(0.47 0.11 60);
  --blue-300: oklch(0.81 0.1 250);
  --blue-700: oklch(0.49 0.17 255);
}

/* Tier 2: semantic, light. */
:root {
  color-scheme: light;
  --radius: 0.625rem;
  --background: var(--neutral-0);
  --foreground: var(--neutral-950);
  --card: var(--neutral-0);
  --card-foreground: var(--neutral-950);
  --popover: var(--neutral-0);
  --popover-foreground: var(--neutral-950);
  --primary: var(--brand-600);
  --primary-foreground: var(--neutral-0);
  --secondary: var(--neutral-100);
  --secondary-foreground: var(--neutral-900);
  --muted: var(--neutral-100);
  --muted-foreground: var(--neutral-600); /* 4.5:1 on --muted too */
  --accent: var(--neutral-100);
  --accent-foreground: var(--neutral-900);
  --destructive: var(--red-600);
  --destructive-foreground: var(--neutral-0);
  --success: var(--green-700);
  --success-foreground: var(--neutral-0);
  --warning: var(--amber-300);
  --warning-foreground: var(--amber-800);
  --info: var(--blue-700);
  --info-foreground: var(--neutral-0);
  --border: var(--neutral-200);
  --input: var(--neutral-500); /* 3:1 against the field background, WCAG 1.4.11 */
  --ring: var(--brand-600);
  --chart-1: var(--brand-600);
  --chart-2: var(--green-700);
  --chart-3: var(--amber-300);
  --chart-4: var(--blue-300);
  --chart-5: var(--red-600);
  --sidebar: var(--neutral-50);
  --sidebar-foreground: var(--neutral-950);
  --sidebar-primary: var(--brand-600);
  --sidebar-primary-foreground: var(--neutral-0);
  --sidebar-accent: var(--neutral-100);
  --sidebar-accent-foreground: var(--neutral-900);
  --sidebar-border: var(--neutral-200);
  --sidebar-ring: var(--brand-600);
}

/* Tier 2: semantic, dark. Same names, new values. */
.dark {
  color-scheme: dark;
  --background: var(--neutral-950);
  --foreground: var(--neutral-50);
  --card: var(--neutral-900); /* raised = lighter */
  --card-foreground: var(--neutral-50);
  --popover: var(--neutral-900);
  --popover-foreground: var(--neutral-50);
  --primary: var(--brand-400);
  --primary-foreground: var(--neutral-950);
  --secondary: var(--neutral-800);
  --secondary-foreground: var(--neutral-50);
  --muted: var(--neutral-800);
  --muted-foreground: var(--neutral-400);
  --accent: var(--neutral-800);
  --accent-foreground: var(--neutral-50);
  --destructive: var(--red-400);
  --destructive-foreground: var(--neutral-950);
  --success: var(--green-300);
  --success-foreground: var(--neutral-950);
  --warning: var(--amber-300);
  --warning-foreground: var(--neutral-950);
  --info: var(--blue-300);
  --info-foreground: var(--neutral-950);
  --border: var(--neutral-800);
  --input: var(--neutral-500);
  --ring: var(--brand-400);
  --chart-1: var(--brand-400);
  --chart-2: var(--green-300);
  --chart-3: var(--amber-300);
  --chart-4: var(--blue-300);
  --chart-5: var(--red-400);
  --sidebar: var(--neutral-900);
  --sidebar-foreground: var(--neutral-50);
  --sidebar-primary: var(--brand-400);
  --sidebar-primary-foreground: var(--neutral-950);
  --sidebar-accent: var(--neutral-800);
  --sidebar-accent-foreground: var(--neutral-50);
  --sidebar-border: var(--neutral-800);
  --sidebar-ring: var(--brand-400);
}

/* Expose semantic tokens as utilities (bg-background, text-primary-foreground). */
@theme inline {
  --color-background: var(--background);
  --color-foreground: var(--foreground);
  --color-card: var(--card);
  --color-card-foreground: var(--card-foreground);
  --color-popover: var(--popover);
  --color-popover-foreground: var(--popover-foreground);
  --color-primary: var(--primary);
  --color-primary-foreground: var(--primary-foreground);
  --color-secondary: var(--secondary);
  --color-secondary-foreground: var(--secondary-foreground);
  --color-muted: var(--muted);
  --color-muted-foreground: var(--muted-foreground);
  --color-accent: var(--accent);
  --color-accent-foreground: var(--accent-foreground);
  --color-destructive: var(--destructive);
  --color-destructive-foreground: var(--destructive-foreground);
  --color-success: var(--success);
  --color-success-foreground: var(--success-foreground);
  --color-warning: var(--warning);
  --color-warning-foreground: var(--warning-foreground);
  --color-info: var(--info);
  --color-info-foreground: var(--info-foreground);
  --color-border: var(--border);
  --color-input: var(--input);
  --color-ring: var(--ring);
  --color-chart-1: var(--chart-1);
  --color-chart-2: var(--chart-2);
  --color-chart-3: var(--chart-3);
  --color-chart-4: var(--chart-4);
  --color-chart-5: var(--chart-5);
  --color-sidebar: var(--sidebar);
  --color-sidebar-foreground: var(--sidebar-foreground);
  --color-sidebar-primary: var(--sidebar-primary);
  --color-sidebar-primary-foreground: var(--sidebar-primary-foreground);
  --color-sidebar-accent: var(--sidebar-accent);
  --color-sidebar-accent-foreground: var(--sidebar-accent-foreground);
  --color-sidebar-border: var(--sidebar-border);
  --color-sidebar-ring: var(--sidebar-ring);
  --radius-sm: calc(var(--radius) - 4px);
  --radius-md: calc(var(--radius) - 2px);
  --radius-lg: var(--radius);
  --radius-xl: calc(var(--radius) + 4px);
}

@layer base {
  body {
    background-color: var(--background);
    color: var(--foreground);
  }
}
```

Why `@theme inline`: these theme variables reference other variables, and `inline` makes the utility use the variable's value rather than a copy resolved too early (Tailwind theme docs). Primitives stay out of `@theme`, so no `bg-neutral-500` utility exists to misuse; if the project already exposes a palette, the [raw-color check](guardrails.md#raw-color-check) bans those classes instead.

Alternatives in common use, same rules:

- One block per scheme with a nested `@variant dark { … }` inside `:root` (T3 Code).
- `light-dark(light, dark)` values driven by `color-scheme` (Cloudflare Kumo). Requires `color-scheme` to follow the chosen theme, which the boot script sets.
- Starlight-style: dark under `:root`, light under `:root[data-theme='light']`.

Pick the one the project already uses; keep a single selector convention.

## `color-scheme` and `theme-color`

- Set `color-scheme` beside the tokens (`:root` light, `.dark` dark), never pinned once globally. It colors the canvas, scrollbars and form controls, and drives `light-dark()`.
- Add `<meta name="color-scheme" content="light dark">` early in `<head>` so the canvas matches before CSS loads.
- Use two scoped `theme-color` metas, and let the toggle update them when a stored preference overrides the system:

```html
<meta name="theme-color" content="#ffffff" media="(prefers-color-scheme: light)" />
<meta name="theme-color" content="#0a0a0a" media="(prefers-color-scheme: dark)" />
```

These hex values are a documented guardrail exception: meta tags cannot read CSS variables.

## Adding a token

1. Define it under every theme selector (`:root` and `.dark`) with a primitive reference.
2. Expose it in `@theme inline` if utilities need it.
3. Add its pair to the contrast check and its row to `docs/design-system.md`.
