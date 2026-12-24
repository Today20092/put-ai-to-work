# Website template

A one-page website, ready to change and put online for free. From the [Put AI to Work](https://events.ourjamaah.org) workshop.

## Start

You need Node.js and Git ([set up your laptop](https://events.ourjamaah.org/setup/)). You don't need a GitHub account.

Say this to your agent:

```text
Start my website from go.ourjamaah.org/ai-website. Then tell me what's in it, in simple words.
```

Then open the new `my-website` folder as its own project in T3 Code. Your agent finds the rules and skills there.

### For the agent

1. In the folder where the owner keeps their projects, run:

   ```sh
   npm create astro@latest --yes -- my-website --template Today20092/put-ai-to-work/website --install --git --skip-houston
   ```

   If `my-website` exists, choose another name. Leave the old folder alone.
2. If the owner already wrote a plan for the website, copy it to `my-website/plan.md`.
3. Read `my-website/AGENTS.md` and follow it from now on.
4. Run `git log` in the new folder. If there is no saved version, Git has no name yet: `AGENTS.md` says how to set one. Then save the first version.
5. Run `npm run check`, `npm run build` and `npx astro dev --background` in the new folder, and open the page for the owner.
6. Tell the owner what is in the folder, and ask them to add `my-website` as its own project.

## What's in it

| Part | What it does |
| --- | --- |
| [Astro](https://astro.build) | Turns your words and pictures into fast pages |
| [shadcn/ui](https://ui.shadcn.com) on [UI SDK](https://ui-sdk.dev) | Ready-made parts: buttons, cards, tabs, windows, forms. The code is yours to change |
| [Tailwind CSS](https://tailwindcss.com) | Colors, sizes and spacing. All of your colors live in one file |
| [TanStack](https://tanstack.com) | The logic for forms, tables, charts, data and apps |
| [Cloudflare](https://developers.cloudflare.com/workers/static-assets/) | Puts it online |
| `AGENTS.md` | The rules your agent follows. Add your own |

To see the parts, ask your agent: "Show me the parts page."

## The skills

| Skill | What it does |
| --- | --- |
| `plan-website` | Interviews you and writes the plan |
| `design-website` | Makes it look like you, and teaches you the design words |
| `publish-website` | Checks it, asks you, then puts it online |
| `tanstack` | Picks the right TanStack library for the job |
| `ux-intent`, `web-design-system`, `web-ui-accessibility` | Clear pages, one set of colors, and easy to use for everyone. From [Today20092/skills](https://github.com/Today20092/skills) |
| `graphic-design` | Layout for pictures, flyers and logos |
| `shadcn` | How to use the ready-made parts. From [shadcn/ui](https://github.com/shadcn-ui/ui) |

UI SDK and TanStack also bring their own instructions, which stay up to date with the version you have.

Text in `[square brackets]` is a blank. Your agent fills it with your words.
