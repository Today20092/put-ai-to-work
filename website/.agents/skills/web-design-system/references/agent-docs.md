# Agent docs template

Read when writing or updating `docs/design-system.md`. This is the one canonical place humans and agents read for styling decisions. If the project already has a UI consistency doc, extend it instead of creating a second source of truth.

## AGENTS.md pointer

Add one line to `AGENTS.md`, naming when to read the doc:

```markdown
- For any styling, color, theme or layout change, read [the design system](docs/design-system.md) and run `<the project's check command>`.
```

Optionally add a nested `src/components/AGENTS.md` with one line pointing to `docs/design-system.md`, so the pointer loads where components are edited. Keep the rules and token values only in the token files and `docs/design-system.md`.

## `docs/design-system.md` structure

```markdown
# Design system

Tokens live in `<path to token file>`. Components use semantic tokens only; a theme
is a complete set of values for these names, so theme changes are token swaps.

## Tokens

| Token | Role | Light | Dark | Pairs with |
| --- | --- | --- | --- | --- |
| `background` / `foreground` | Page surface and body text | `oklch(1 0 0)` / `oklch(0.145 0 0)` | `oklch(0.145 0 0)` / `oklch(0.985 0 0)` | `muted-foreground` |
| `card` / `card-foreground` | Raised surfaces | … | … | |
| `primary` / `primary-foreground` | Main action, links | … | … | |
| `muted` / `muted-foreground` | Subdued surfaces, secondary text | … | … | |
| `destructive`, `success`, `warning`, `info` (+ `-foreground`) | Status | … | … | |
| `border`, `input`, `ring` | Dividers, field boundaries, focus | … | … | 3:1 on `background` |

## Which token for…

| Need | Use |
| --- | --- |
| Page background | `bg-background text-foreground` |
| Card or panel | `bg-card text-card-foreground` |
| Hover / selected row | `bg-accent text-accent-foreground` |
| Secondary text | `text-muted-foreground` |
| Error / success / warning / info | `bg-destructive text-destructive-foreground`, `bg-success …` |
| Link | `text-primary` |
| Focus | `ring-ring` (outline kept for forced colors) |

## Do / don't

- Do use semantic utilities; dark mode follows automatically.
- Do add a token (both themes, `@theme inline`, contrast check, this table) when no role fits.
- Use primitives (`--neutral-*`, `--brand-*`) only inside the token file.

## Forbidden (enforced by `<validate command>`)

Quote each rule with the exact message the check prints, for example:

- `Tailwind palette class "bg-white". Use a semantic token utility: bg-background, …`
- `Hex color #3b82f6 outside the token file. Reference a semantic token: …`
- `dark: variant in feature code. Dark mode comes from token values; …`
- `.dark selector outside the token file. Move the value into a semantic token …`

Exemptions: `design-system-allow: <reason>` on the line. Current exemptions: <list>.

## Components and layout

| Component | Use for | Location |
| --- | --- | --- |
| `Container` | Width and gutters | `src/components/ui/Container.astro` |
| `Section` | Page regions, tone, landmark label | … |
| `PageHeader` | The page's `h1`, kicker, lede | … |
| `Stack` / `Cluster` | Vertical flow / wrapping rows | … |
| `ui/*` | shadcn/Base UI primitives: Button, Card, Badge, … | `src/components/ui/` |

## Theme

System/Light/Dark, resolved by the inline boot script in `<layout file>`; stored under
`localStorage.theme`. Do not add per-page theme scripts or pin `class="light"`.

## Adding a token

<the steps from tokens.md, with the project's contrast command>
```

Fill every `…` and `<…>` from the project; take the token steps from [adding a token](tokens.md#adding-a-token). The doc is done when its token table matches the token files value for value and its forbidden list quotes the real check output.
