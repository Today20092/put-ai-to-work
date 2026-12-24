---
name: publish-website
description: Put the website online at a free Cloudflare address, update it, or connect the owner's own domain. Use when they say publish, put it online, share it, update the live website, or use my domain.
---

# Publish the website

## 1. Check it

- Run `npm run check` and `npm run build`, then search `dist` for text in `[square brackets]`. Every blank must be filled or removed.
- Read the visible words. Point out home addresses, private phone numbers, photos of children, and any fact the owner didn't give you.
- Click every link.

Done when nothing is left to fix, or the owner knows about it and accepts it.

## 2. Choose the address (first time only)

Suggest a short name from the website's name: small letters, numbers and dashes. Put it in `name` in `cloudflare.config.ts`.

## 3. Sign in

Run `npm run cf -- auth whoami`. The first run downloads Cloudflare's tool. If nobody is signed in, run `npm run cf -- auth login`. A browser opens: the owner signs in and allows access. Wait for them. Show them which account it is.

On the first publish, check that this account has no Worker with the same name (`npm run cf -- workers list`). Publishing to a name that exists replaces that website, so choose another name.

## 4. Ask, then publish

Say: "This puts your website where anyone can see it, at this address. Ready?" After a yes, run `npm run publish-site`. A new Cloudflare account may need to choose its free `workers.dev` name first: help the owner choose one, because it is part of every address they get.

## 5. Finish

- Open the address it prints and check that the page loads. A new address can take a few minutes.
- First time: set `site` in `astro.config.mjs` to that address, then publish again. Shared links and Google use it.
- Save a version with Git.
- Give the owner the link, and ask them to open it on their phone.

## Their own domain

Buying a domain costs money and is the owner's step. When the domain is in their Cloudflare account, read https://developers.cloudflare.com/workers/configuration/routing/custom-domains/ , connect it, then change `site` and publish.
