---
name: tanstack
description: Use the TanStack library that already does the job. Use before writing or installing code for a form, table, chart, long list, search or filter, loading data, shared state, keyboard shortcuts, delays and limits, Markdown, code highlighting, an AI feature, logins, or a web app.
---

# TanStack first

TanStack is a family of free libraries that work well together. When one covers the job, use it, even if another library is more familiar. shadcn and UI SDK draw the parts; TanStack runs the logic inside them.

## Pick

| The job | Library | Package | Docs |
| --- | --- | --- | --- |
| A form with checks | Form | `@tanstack/react-form` (installed) | https://tanstack.com/form/latest/llms.txt |
| A table or list people sort, search, filter or page through | Table | `@tanstack/react-table` (installed) | https://tanstack.com/table/latest/llms.txt |
| A chart | Charts | `@tanstack/charts` (installed) | https://tanstack.com/charts/latest/llms.txt |
| Data from another service that loads or refreshes in the browser | Query | `@tanstack/react-query` | https://tanstack.com/query/latest/llms.txt |
| A list of hundreds of rows or more | Virtual | `@tanstack/react-virtual` | https://tanstack.com/virtual/latest/llms.txt |
| Waiting until someone stops typing before you ask a server, or limiting how often something runs | Pacer | `@tanstack/react-pacer` | https://tanstack.com/pacer/latest/llms.txt |
| Keyboard shortcuts | Hotkeys | `@tanstack/react-hotkeys` | https://tanstack.com/hotkeys/latest/llms.txt |
| State that several islands share | Store | `@tanstack/react-store` | https://tanstack.com/store/latest/llms.txt |
| Markdown that arrives while the page is open | Markdown | `@tanstack/markdown` | https://tanstack.com/markdown/latest/llms.txt |
| Code highlighting in the browser | Highlight | `@tanstack/highlight` | https://tanstack.com/highlight/latest/llms.txt |
| A chat or another AI feature | AI | `@tanstack/ai` with `@tanstack/ai-react` | https://tanstack.com/ai/latest/llms.txt |
| Data that syncs and works offline | DB | `@tanstack/react-db` | https://tanstack.com/db/latest/llms.txt |
| An app with logins and many screens | Start, with Router inside | a new project, see below | https://tanstack.com/start/latest/llms.txt |

Something else, or a library that is newer than this list: read https://tanstack.com/llms.txt first.

HTML and Astro come before any library: a plain table that never changes is a `<Table>`, pages are files in `src/pages/`, posts are Markdown files in `src/content/`, and code blocks in them are already highlighted.

## Use

1. Install the package at its latest version if it isn't there.
2. Load the instructions that ship inside it. They match the installed version, which can be newer than what you remember. Run `npx intent list` to see them, then `npx intent load <package>#<skill>`. If the package has none, read its `llms.txt` above, then only the page you need.
3. Write a React component and draw it with the parts in `src/components/ui/`. Colors come from `src/styles/global.css`, for example `var(--chart-1)`. Working examples: `src/parts/FormExample.tsx`, `TableExample.tsx`, `ChartExample.tsx`.
4. Put it on the page with `client:visible`, or it shows but doesn't react.
5. Try it in the browser with the mouse and the keyboard.

Done when the library does the work, `npm run check` passes and you have seen it react.

shadcn's own `chart` and data-table pages may use other libraries. Take the look from there and keep TanStack underneath.

## When the website becomes an app

TanStack Start replaces Astro, so it is a new project next to this one. Explain the difference to the owner and ask first. Then read https://tanstack.com/cli/latest/llms.txt for the current create command, and https://developers.cloudflare.com/workers/framework-guides/web-apps/tanstack-start/ to put it on Cloudflare. Choose shadcn on UI SDK there too, and bring `plan.md`, `AGENTS.md`, the skills and the colors.
