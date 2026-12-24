# Theme switching

Read when adding or repairing light/dark switching.

## Behaviour

- Three choices: **System**, **Light**, **Dark**. System is the absence of a stored value, so it follows `prefers-color-scheme` live.
- The theme is resolved by a blocking inline script in `<head>`, before any stylesheet, so the first paint is already correct (no flash). A bundled or deferred module runs after paint and flashes.
- The script sets the `.dark` class **and** `style.colorScheme` on `<html>`, and updates `theme-color`.
- Storage can throw (private mode, blocked cookies): wrap it and fall back to the system preference.
- Suppress color transitions during a switch so every surface changes at once; theme changes never animate.
- Remove any server-rendered `class="light"`, `data-theme` default or pinned `color-scheme: light`; they fight the script.

## Boot script

Place first in `<head>`, after the charset/viewport metas. Keeping it in its own component (for example `ThemeBoot.astro`) lets the raw-color check list that file with the token files, since meta tags need literal colors. In Astro, `is:inline` leaves the script unbundled so it runs synchronously where placed.

Put the `color-scheme` and `theme-color` metas from [tokens](tokens.md#color-scheme-and-theme-color) directly above it.

```astro
<script is:inline>
  ;(() => {
    const KEY = 'theme'
    const COLORS = { light: '#ffffff', dark: '#0a0a0a' } // design-system-allow: theme-color cannot read CSS variables
    const media = matchMedia('(prefers-color-scheme: dark)')
    const read = () => {
      try {
        const v = localStorage.getItem(KEY)
        return v === 'light' || v === 'dark' ? v : 'system'
      } catch {
        return 'system'
      }
    }
    const apply = (pref = read()) => {
      const dark = pref === 'dark' || (pref === 'system' && media.matches)
      const root = document.documentElement
      root.classList.toggle('dark', dark)
      root.style.colorScheme = dark ? 'dark' : 'light'
      root.dataset.themePreference = pref
      for (const meta of document.querySelectorAll('meta[name="theme-color"]')) {
        // A stored choice overrides the system-scoped metas.
        if (pref === 'system') meta.content = meta.media.includes('dark') ? COLORS.dark : COLORS.light
        else meta.content = COLORS[pref]
      }
    }
    const set = (pref) => {
      try {
        pref === 'system' ? localStorage.removeItem(KEY) : localStorage.setItem(KEY, pref)
      } catch {}
      const root = document.documentElement
      root.classList.add('no-transitions')
      apply(pref)
      requestAnimationFrame(() => requestAnimationFrame(() => root.classList.remove('no-transitions')))
    }
    window.__theme = { read, set, apply }
    apply()
    media.addEventListener('change', () => read() === 'system' && apply())
    addEventListener('storage', (e) => e.key === KEY && apply())
  })()
</script>
```

```css
.no-transitions,
.no-transitions * {
  transition: none !important;
}
```

Adapt the class name and storage key to the project's existing convention (for example, a `data-theme` attribute when the tokens use `[data-theme='dark']`). Keep `COLORS` equal to the resolved `--background` values.

## Toggle

Expose the three choices as a group of buttons with `aria-pressed`, or as a radio group. Reuse the project's own `ToggleGroup`, `RadioGroup` or menu primitive when it has one. A plain Astro version:

```astro
<div role="group" aria-label="Color theme" class="inline-flex gap-1 rounded-md border border-border p-1">
  {['system', 'light', 'dark'].map((value) => (
    <button
      type="button"
      data-theme-option={value}
      aria-pressed="false"
      class="rounded px-2 py-1 text-sm text-muted-foreground aria-pressed:bg-accent aria-pressed:text-accent-foreground"
    >
      {value[0].toUpperCase() + value.slice(1)}
    </button>
  ))}
</div>
<script>
  function sync() {
    const pref = window.__theme.read()
    for (const b of document.querySelectorAll('[data-theme-option]'))
      b.setAttribute('aria-pressed', String(b.dataset.themeOption === pref))
  }
  function init() {
    for (const b of document.querySelectorAll('[data-theme-option]'))
      b.addEventListener('click', () => {
        window.__theme.set(b.dataset.themeOption)
        sync()
      })
    sync()
  }
  init()
  document.addEventListener('astro:page-load', init) // only fires with view transitions
</script>
```

Labels are visible text, so the control's accessible name and state need no extra wiring. Test the toggle's keyboard, focus and state announcements through [web-ui-accessibility](../../web-ui-accessibility/SKILL.md).

For React islands (shadcn `ModeToggle` pattern), call `window.__theme.set()` from the menu items instead of reimplementing storage; the boot script stays the single source of truth.

## Astro view transitions

With `<ClientRouter />` (view transitions), each navigation swaps in the new page's `<html>` attributes, dropping the `.dark` class, and identical inline head scripts do not re-run. Re-apply after each swap:

```astro
<script is:inline>
  document.addEventListener('astro:after-swap', () => window.__theme.apply())
</script>
```

`astro:after-swap` fires after the new DOM is in place and before the new page paints. Use `astro:page-load` for re-binding listeners, as in the toggle above.

## CSP

A strict `script-src` blocks inline scripts unless each carries a nonce or the policy lists its hash:

- **Nonce**: the server or edge function (middleware, a Cloudflare Worker's HTMLRewriter) generates a fresh nonce per response, adds it to the header and stamps `nonce="…"` on every `<script>`. Verify on the deployed target, since a dev server may not run that code path.
- **Hash**: add `'sha256-…'` of the exact script text to `script-src`. Any edit to the script changes the hash; regenerate it in the build.
- **Framework support**: check whether the framework's CSP feature hashes inline scripts automatically (Astro has CSP support; confirm its current configuration with Context7 before relying on it).

Verify no CSP violation appears in the console on first load and after navigation.

## Other stacks

- **Next.js**: render the same inline script in the root layout `<head>` (or use `next-themes`, which does this). Add `suppressHydrationWarning` to `<html>`, since the class differs from the server render.
- **Plain HTML / server templates**: paste the boot script into the shared head partial.
- **SPA with `index.html`**: inline the script in `index.html`, not in the bundle.
