---
name: web-design-system
description: >-
  Token-based design system for websites: semantic color tokens, light and dark
  themes, layout primitives and their guardrails. Use when setting up or
  auditing one, adding dark mode or a theme toggle, unifying colors or tokens,
  or removing hard-coded colors.
---

# Web design system

Make a site **themeable**: every color a component uses is a semantic token, and a theme is a complete set of values for those token names. Changing a theme becomes a token swap, never a component edit. Guardrails then keep humans and agents on the tokens.

Neighbouring work belongs to sibling skills: [web-ui-accessibility](../web-ui-accessibility/SKILL.md) owns accessibility test workflows and page/section design; [project-tool-fit](../project-tool-fit/SKILL.md) owns choosing linters and toolchain; `frontend-quality` owns screenshot and CI test infrastructure. Link to them and keep this skill to tokens, themes, layout primitives and their guardrails.

## 1. Audit

Read the project's agent instructions and UI docs, then detect the stack (framework, CSS approach, Tailwind version, component library, `components.json`). Inventory, each with `file:line` and counts:

- Token files and how they are wired (`:root`, `.dark`, `[data-theme]`, `@theme`), including duplicate or competing token systems.
- **Raw colors** outside token files: hex, `rgb()`/`hsl()`/raw `oklch()` literals, Tailwind palette classes (`bg-white`, `text-gray-500`), arbitrary `[#…]` values.
- Dark styling: `dark:` utilities, `.dark` selector overrides, forced `class="light"` or pinned `color-scheme`, and existing theme scripts or toggles (when do they run?).
- Layout primitives, shared header/footer/layouts, and repeated container or section markup.
- Existing lint/validate scripts and accessibility or visual tests, and whether their dark runs actually render dark (see [guardrails](references/guardrails.md#the-false-pass-trap)).

Exclude generated data and vendored code from counts, listing them separately. Done when every category has a count or "none found" and the report names what blocks theming today.

For an audit-only request, stop here and report findings ranked by what blocks theming.

## 2. Plan the rollout

Follow this order, skipping phases that are already done. Each phase leaves the site shippable, and earlier phases give later ones a working gate:

1. **Fix tests** so dark runs fail unless dark mode is really applied.
2. **Unify tokens** into one tiered system (primitive → semantic → optional component).
3. **Ban raw colors** in lint/validate on a [baseline that only shrinks](references/guardrails.md#raw-color-check), with explicit commented exceptions.
4. **Add status colors** (`success`, `warning`, `info` pairs).
5. **Move dark styling into tokens**, retiring `.dark .x {}` overrides and `dark:` in feature code.
6. **Theme switch**: System/Light/Dark, no flash.
7. **Layout primitives** for repeated containers and sections.
8. **Docs and enforcement** for agents.

Present the plan with affected files before large edits. Done when each phase is mapped to files or marked not needed.

## 3. Implement

Read each reference when its phase begins:

- Tokens, tiers, OKLCH vs OKLab, the shadcn token set, Tailwind v4 `@theme inline`, `color-scheme`, `theme-color`: [tokens](references/tokens.md).
- Boot script, toggle, persistence, CSP nonces, Astro view transitions: [theme switching](references/theme-switching.md).
- Container, Section, PageHeader, Stack, Cluster and shared layouts: [layout primitives](references/layout-primitives.md).
- Raw-color lint, dark-mode assertion, token-pair contrast, forced colors, visual regression: [guardrails](references/guardrails.md).

Reuse the project's existing primitives (shadcn/Base UI `ui/` components, its validator scripts, its test runner) before adding new ones. Components consume only semantic or component tokens; primitives appear only in token files.

Done when every phase in the plan is implemented or deferred with a reason, and the audit counts for raw colors and dark overrides have reached their allowed exceptions.

## 4. Document for agents

Write `docs/design-system.md` (or extend the project's existing UI doc) and link it from `AGENTS.md` with a one-line pointer naming when to read it. Use the [doc template](references/agent-docs.md). Done when the doc's token table matches the token files and its forbidden list quotes the real lint messages.

## 5. Verify

Run the raw-color check, the dark-mode assertion, the contrast check for every token pair in both themes, and the project's accessibility tests as [web-ui-accessibility](../web-ui-accessibility/SKILL.md) directs. Load each theme in a browser without system emulation, by stored preference, and confirm no flash on reload. Report checks run and results separately from items verified by inspection only; a passing automated scan is bounded evidence.

Done when the raw-colour check, the dark assertion and the contrast check pass in both themes, and a reload with each stored preference shows no flash.

## Skip until needed

- A DTCG JSON + Style Dictionary pipeline: plain CSS custom properties are the token format for one website. Add it when tokens must feed Figma, native apps or several codebases.
- Named brand themes beyond light/dark, a private shadcn registry, Storybook: add on a real request.

Primary sources and further reading: [sources](references/sources.md).
