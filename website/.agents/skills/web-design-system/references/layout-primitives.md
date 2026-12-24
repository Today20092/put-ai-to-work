# Layout primitives

Read when repeated container, section or spacing markup appears across pages, or when adding shared page framing.

Encode layout rules in components so pages compose them instead of restating widths, gutters and rhythm. Each primitive does one job, takes content as children, and draws color only from semantic tokens. Add a primitive when its pattern repeats; three similar wrappers justify one.

Section and page design (which sections a page needs, CTA variants, reading order) belongs to [web-ui-accessibility](../../web-ui-accessibility/references/sections-layouts.md); this file covers the building blocks.

## Order of reuse

1. The project's existing layouts, headers, footers and `ui/` primitives (shadcn/Base UI). Extend them before adding new ones.
2. The primitives below. Place them in `src/components/ui/`; site-structure's folder standard applies on Astro sites.
3. Every Layout's intrinsic patterns (Stack, Cluster, Sidebar, Switcher, Center, Grid) when a layout needs to adapt without breakpoints.

## Primitives

| Primitive | Job | Typical props |
| --- | --- | --- |
| `Container` | Max width plus responsive side gutters; centers content | `size="default" \| "narrow" \| "wide"`, `as` |
| `Section` | Vertical rhythm between page regions; optional tone; labelled landmark | `tone="default" \| "muted" \| "card"`, `labelledby`, `as` |
| `PageHeader` | The page's single `h1`, optional kicker and lede | `title`, `kicker`, `lede` |
| `Stack` | Vertical flow with consistent gap between children | `gap` (spacing token) |
| `Cluster` | Wrapping horizontal group (tags, buttons, nav links) | `gap`, `justify`, `align` |
| Shared layout | `<html>` shell: head, boot script, skip link, header, `<main>`, footer | page `title`, `description` |

Keep header, footer and the document shell in one shared layout so the theme boot script, skip link and landmarks exist on every route.

## Astro + Tailwind examples

```astro
---
// Container.astro
interface Props { size?: 'narrow' | 'default' | 'wide'; as?: string; class?: string }
const { size = 'default', as: Tag = 'div', class: className } = Astro.props
const width = { narrow: 'max-w-3xl', default: 'max-w-6xl', wide: 'max-w-7xl' }[size]
---
<Tag class:list={['mx-auto w-full px-5 sm:px-8', width, className]}><slot /></Tag>
```

```astro
---
// Section.astro
import Container from './Container.astro'
interface Props { tone?: 'default' | 'muted' | 'card'; labelledby?: string; class?: string }
const { tone = 'default', labelledby, class: className } = Astro.props
const toneClass = { default: '', muted: 'bg-muted text-foreground', card: 'bg-card text-card-foreground' }[tone]
---
<section aria-labelledby={labelledby} class:list={['py-12 sm:py-16', toneClass, className]}>
  <Container><slot /></Container>
</section>
```

```astro
---
// PageHeader.astro
interface Props { title: string; kicker?: string; lede?: string }
const { title, kicker, lede } = Astro.props
---
<header class="flex flex-col gap-3 pb-8">
  {kicker && <p class="text-sm font-medium text-muted-foreground">{kicker}</p>}
  <h1 class="text-4xl font-semibold tracking-tight text-balance">{title}</h1>
  {lede && <p class="max-w-prose text-lg text-muted-foreground">{lede}</p>}
</header>
```

```astro
---
// Stack.astro and Cluster.astro share this shape.
interface Props { gap?: 'sm' | 'md' | 'lg'; class?: string }
const { gap = 'md', class: className } = Astro.props
const gapClass = { sm: 'gap-2', md: 'gap-4', lg: 'gap-8' }[gap]
---
<div class:list={['flex flex-col', gapClass, className]}><slot /></div>
<!-- Cluster: 'flex flex-wrap items-center' instead of 'flex flex-col' -->
```

Use the project's spacing and width tokens in place of these Tailwind defaults when it defines them; the widths and gutters are the project's decision, recorded once in these components and in `docs/design-system.md`.

In React projects the same primitives are small components using `cn()` and the same classes. Polymorphic `as` props are optional; add them when a primitive must render as a landmark element.

## Rules

- A primitive's colors come only from semantic tokens, so tones follow the theme without `dark:` variants.
- `Section` with a visible heading sets `aria-labelledby` to that heading's id, so landmark navigation names the region.
- Keep one `h1` per page, from `PageHeader` or the page itself.
- Pages pass content and destinations; primitives own spacing, width and tone. Add a variant only for an evidenced content need.
