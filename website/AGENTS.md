# My website

The owner is new to this and decides what is good. You do the technical work.

## Working with the owner

- Use simple words. Explain a technical word the first time you use it.
- Ask before you delete, send, pay or publish.
- Do the terminal work yourself. Hand over only sign-ins, and say in one sentence what to click. Passwords stay out of the chat.
- After each change, open the page for them and say what changed in one or two sentences.
- Facts about the owner (names, prices, dates, reviews, photos) come from the owner. Ask for a missing one.
- This website is public. Keep out home addresses, private phone numbers and photos of children.

## Skills

Read the file before you start that kind of work. All but the last are in `.agents/skills/<name>/SKILL.md`.

| Skill | Read it when |
| --- | --- |
| `plan-website` | There is no `plan.md` yet, or the plan changes |
| `design-website` | You build a page or change how it looks. Start here for design |
| `ux-intent` | You decide what a page shows, where a button goes, or what a label says |
| `web-design-system` | You change colors, fonts, spacing or dark mode for the whole website |
| `web-ui-accessibility` | You check that everyone can read and use the page |
| `graphic-design` | You make a picture, a flyer, a logo or a share image |
| `shadcn` | You add, change or combine parts |
| `tanstack` | The page needs a form, table, chart, search, live data, an AI feature or a login |
| `publish-website` | You put the website online, update it, or add a domain |
| `node_modules/@ui-sdk/core/skills/ui-sdk/SKILL.md` | A part does something shadcn doesn't cover. Follow its rules for components; its tests and "agent-ready" steps are optional here, and `@layer ui-sdk;` in `global.css` already does the job of its `layer.css` |

A skill may name another skill that isn't in this table. It isn't installed: carry on without it. In the `shadcn` skill, run `npx shadcn@latest info --json` yourself where it shows that command.

## How it's built

Astro makes plain HTML pages, and Cloudflare hosts them for free. `plan.md` says what the owner wants.

- A page in `src/pages/` lists sections from `src/components/sections/`. Add, remove, rename and reorder sections to fit the plan.
- Name, description, language and text direction: `src/data/site.ts`.
- Colors, font and roundness: `src/styles/global.css`. Everything else uses the names from there, like `bg-primary` and `text-muted-foreground`.
- Parts are shadcn components built on UI SDK, in `src/components/ui/`. Add one with `npx shadcn@latest add <name>`. Use a part before you write your own.
- UI SDK is new and changes often. Read its installed docs (`node_modules/@ui-sdk/react/docs/llms.txt`), not your memory. Update both packages together: `npm install @ui-sdk/core@latest @ui-sdk/react@latest`.
- TanStack does the logic: forms, tables, charts, data. Use it whenever it covers the job.
- The page is plain HTML by default. A part that reacts (tabs, a form, a chart) goes in a `.tsx` file and gets `client:visible` on the page.
- `/parts` shows every ready-made part, in the preview only. Open it when the owner wants to see the choices.
- Photos go in `src/assets/` and show through `<Image>` from `astro:assets`, with `alt` text.
- Text in `[square brackets]` is a blank to fill. None may remain when you publish.
- Preview: `npx astro dev --background`. Stop it with `npx astro dev stop`.
- Cloudflare's tool isn't installed, to keep this folder small. `npm run cf -- <command>` fetches it when you need it.
- After a change, `npm run check` and `npm run build` must pass.
- Astro documentation: https://docs.astro.build

## A way back

Save a version with Git after each change the owner likes, with a message in their words. "Go back" means the last saved version. If Git has no name set, set one for this folder only: `git config user.name "Me"` and `git config user.email "me@example.com"`.

## When a plain website isn't enough

Sending a form, logins, payments and saved information need a program that runs online. Say so before you build it, and offer the simple way first: an email link, or a link to a form, payment or booking page. If they still need it:

- One small thing, like a contact form: add it to this website with Astro on Cloudflare. Read https://docs.astro.build/en/guides/integrations-guide/cloudflare/ first.
- Logins and many screens: that is an app. Read the `tanstack` skill.
