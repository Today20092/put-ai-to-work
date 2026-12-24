---
name: design-website
description: Build the pages from plan.md and make them look like the owner, not like a template. Use when building a page, changing colors, fonts, photos or layout, or when the owner says something looks wrong.
---

# Design the website

The starting look is a blank. Two people with different plans should end with websites that look nothing alike.

## First build

1. Read `plan.md`. Say what a visitor should see first, second and third (`ux-intent` helps).
2. Offer two different directions in words: colors, font, layout, and why each fits the plan. Let the owner choose.
3. Set the choice in `src/styles/global.css`: the raw colors, `--radius` and `--font-sans`. For another font, install its `@fontsource` package and import it in `src/layouts/BaseLayout.astro`. If the background changes, change `ThemeBoot.astro` too.
4. Rebuild the sections to fit the content. A menu, a timeline and a photo wall need different layouts. Use the parts in `src/components/ui/`, and keep cards for things that stand on their own.
5. Change `public/favicon.svg` to match.
6. Check it (below), then open it for the owner and ask what they like and don't like.

## Changes

Owners describe a feeling. Name the design idea behind it in one sentence, so they learn the word, then change it.

| They say | It's usually |
| --- | --- |
| "Make it pop" | Contrast: one thing much bigger, bolder or brighter |
| "It feels crowded" | White space: more room between groups, less inside them |
| "I don't know where to look" | Hierarchy: one clear first thing |
| "Something is off" | Alignment: edges that nearly line up |
| "It looks like every website" | Their own photos, words and colors are missing |

Fix one idea at a time, so the owner can judge it.

## Check

Look at the page yourself, at 360 and 1280 pixels wide, in light and dark mode:

- Nothing scrolls sideways or overlaps, and all text is easy to read (contrast at least 4.5 to 1).
- Every link and button works with the keyboard, and you can see which one is selected.
- Headings go in order. Photos have `alt` text.
- `npm run check` and `npm run build` pass. The check also measures the contrast of your colors.

If you have no way to see the page, say so, and ask the owner to look at it on their phone and tell you what they see.
