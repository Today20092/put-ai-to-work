---
name: web-ui-accessibility
description: >-
  Accessibility for websites and web apps (WCAG 2.2 AA): colour contrast, links,
  keyboard and focus, forms, motion, and free automated checks. Use when
  building, changing or auditing web UI, and for designing reusable page
  sections and layouts.
---
# Web accessibility

Build interfaces that people can see, read, operate and understand with any input or assistive technology. Target **WCAG 2.2 AA** (the current W3C Recommendation; WCAG 3 is still a draft). The standard and its Understanding pages are the source of truth; this skill tells you where to look and what usually goes wrong. Judge each element **in context**: the same visual treatment can be right in one place and a defect in another. The project's own design system and instructions win where they conflict; record why.

## Where to look

| Need | Source |
| --- | --- |
| What a criterion requires, with sufficient techniques | [WCAG 2.2 Quick Reference](https://www.w3.org/WAI/WCAG22/quickref/) |
| Intent, edge cases and what passes or fails | [Understanding WCAG 2.2](https://www.w3.org/WAI/WCAG22/Understanding/) |
| Concrete techniques and known failures | [WCAG 2.2 Techniques](https://www.w3.org/WAI/WCAG22/Techniques/) |
| Keyboard and ARIA behaviour for widgets (menus, tabs, dialogs, comboboxes) | [ARIA Authoring Practices patterns](https://www.w3.org/WAI/ARIA/apg/patterns/) |
| Which ARIA is allowed on which HTML element | [ARIA in HTML](https://www.w3.org/TR/html-aria/) |
| How-to guides for images, forms, tables, menus, carousels | [WAI tutorials](https://www.w3.org/WAI/tutorials/), [MDN Accessibility](https://developer.mozilla.org/en-US/docs/Web/Accessibility) |
| A quick manual review, or a structured audit | [Easy Checks](https://www.w3.org/WAI/test-evaluate/preliminary/), [WCAG-EM](https://www.w3.org/TR/wcag-em-2/) |

Read the Understanding page before deciding a borderline case, and cite the criterion number in findings. For library or framework behaviour, read its current docs.

## Build it right first

- **Native HTML first.** Use `<a>` for destinations, `<button>` for actions, `<label>` for inputs, headings in order, landmarks, lists and tables for their real meaning. Add ARIA only where HTML has no equivalent, and then follow the APG pattern completely.
- **Every action is recognisable and reachable** by keyboard and touch without hover. Focus is visible (2.4.7) and not hidden behind sticky headers (2.4.11). Targets are at least 24×24 CSS px or spaced apart (2.5.8); links inside sentences are exempt. 44×44 is better for primary controls.
- **Text alternatives.** Meaningful images get alt text that says what the image conveys; decorative images get `alt=""`.
- **Forms** keep visible labels in the accessible name, say what went wrong and how to fix it (3.3.1–3.3.3), keep what was entered, and don't ask for it twice (3.3.7).
- **Layouts survive** 320 CSS px width without sideways scrolling (1.4.10), 200% text (1.4.4) and user text-spacing overrides (1.4.12).
- **Motion** respects `prefers-reduced-motion`; nothing flashes more than three times a second.
- **States** (current page, selected, expanded, error) show with more than colour and are exposed to assistive technology.

## Colour contrast

Use the WCAG 2 contrast ratio for compliance:

- Body text: **4.5:1**. Large text (24px, or about 18.7px bold): **3:1** (1.4.3).
- Meaningful non-text parts (input borders, focus rings, icons that carry meaning, chart marks): **3:1** against what's next to them (1.4.11).
- Check every state (rest, hover, focus, selected, disabled-but-readable, error) in every theme, using the rendered colours, including transparency and text over images or gradients.

APCA is not part of any W3C Recommendation, and the WCAG 3 draft leaves its contrast method undecided. Use APCA only as an extra readability hint, never as a pass. Check contrast **deterministically**: test design-token pairs with a script, and rendered pages with axe (see [testing](references/testing.md)).

## Links

The question is always: can someone tell this is a link without relying on colour alone (1.4.1)?

- **Links inside a sentence or paragraph:** underline them. That's the simplest reliable cue. The alternative is a link colour with at least 3:1 contrast against the surrounding text ([G183](https://www.w3.org/WAI/WCAG22/Techniques/general/G183)). Removing the underline so that only colour marks the link is a known failure ([F73](https://www.w3.org/WAI/WCAG22/Techniques/failures/F73)).
- **Standalone links** (navigation, menus, footer lists, a phone number or email under its own heading, social links, card titles, buttons) are recognisable by placement, grouping and styling. A permanent underline is optional; adding one on hover and focus is a good touch. Pick by what reads cleanly.
- Link text says where it goes (2.4.4). "Get directions in Google Maps" beats "click here".
- An automated "link without underline" warning is something to review in context, not an order to underline everything.

## Verify

Automated tools catch only part of the problems: a 2017 GOV.UK audit found the best tool caught about 40% of planted barriers. Combine tools with a short manual pass:

1. Run the project's existing accessibility checks. To add or choose tools, read [testing](references/testing.md), which covers free, open-source lint, browser-test, contrast and manual tools.
2. Tab through the changed screens: everything reachable, focus visible, order logical, and menus or dialogs close with Escape and return focus.
3. View at 320 px wide and at 200% zoom, in light and dark themes and with reduced motion.

Report what you ran and its results separately from what you only inspected. "WCAG 2.2 AA" is the target; claim conformance only after a full evaluation.

## Page sections and layouts

For new pages, reusable sections, calls to action or cross-page consistency, read [sections and layouts](references/sections-layouts.md) and, as needed, [consistency](references/consistency.md), [layout and data](references/layout-data.md), [registry starting points](references/registry-starting-points.md) and [research basis](references/research-basis.md).
