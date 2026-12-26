---
name: odoo-user-guides
description: Use this skill when writing, updating or publishing the end-user guide of a customer's Odoo as a documentation site (docs site) - step-by-step articles per department for staff, a process map per section, numbered screenshots from sample data, sign-in protection, a changelog for staff, the customer's logo and themes, and corrections after a go-live or upgrade changed what users see. Do not use it for a single swimlane map or video chapter cards, developer or API documentation, an addon README, a functional design, or pages of the customer's public Odoo website.
license: MIT
compatibility: Hermes Agent and Agent Skills compatible clients. The procedure is version-independent; it was worked out on Odoo 20.0 Community. Screenshots need a browser automation tool such as Playwright, and publishing needs a static host that can require sign-in.
metadata:
  version: "0.4.0"
  author: OCloud
  status: experimental
  risk: advisory
  odoo:
    versions: []
    editions: []
  hermes:
    tags: [odoo, documentation, user-guide, training, screenshots]
---

# Odoo User Guides

## Purpose

Give the customer's staff a guide that matches the Odoo they open every day: one task per article, buttons named as on their screen, pictures numbered like the steps, and readable only by the people who should read it.

## Use when

- staff need working instructions for their own Odoo, per department;
- an existing guide must be brought up to date after a go-live, an upgrade, a new module or a changed address;
- a guide needs process maps, numbered screenshots or a sign-in.

## Do not use when

- one process map or cards for a video are enough: `odoo-process-flowchart`;
- the process itself is not agreed: `odoo-solution-design` or the matching `odoo-functional-*` skill;
- the page belongs to the customer's own website or portal: `odoo-website-portal`;
- a sign-in addon or another module must be built or deployed: `odoo-addon-development`, `odoo-deployment-operations`.

## Required inputs

- Odoo version, edition and installed modules (`odoo-context-discovery`), and which address staff use for production.
- Who reads the guide: departments, portal users, outside parties with an internal account.
- The existing guide, if any: repository, branch that is live, open pull requests, how readers sign in.
- A sample database, or permission to use a neutralized copy, for screenshots.
- Host, account and domain, chosen by the customer or owner.

## Preconditions

- The repository of an existing guide is clean and nobody else is working in it.
- Refreshing a shared development database from production replaces its data: that needs the owner's yes, a backup and neutralization, and is a separate procedure (`odoo-deployment-operations`).

## Workflow

1. **Look for what exists.** Check the repository, the live site and earlier decisions before starting from a template. Start from the site template the organisation already has (OCloud: `ocloud-docs-template`, follow its README); an existing guide gets the missing parts, not a rewrite.
2. **Compare the text with production.** Search the guide for addresses, "not yet live", "being prepared" and dates, and check each claim against the running system by looking only. Try steps that create, confirm, send or delete something on the sample database, never on production. Name buttons, menus and icons from the screen in the language staff use, not from memory or Odoo's own manual: themes and translations change them.
3. **Outline by department, one task per article.** Numbered steps, then the exceptions people really meet, then what happens next. Say plainly when a feature is not in use yet or a decision is open.
4. **Draw the maps from the articles.** One map per section, seven steps or fewer, lanes by role (or by phase when one role does everything), each box linked to its article. One map on the home page shows how the sections connect. Do not add a step that no article or source supports.
5. **Take the screenshots.** Follow `references/screenshots.md`. A click on a picture in an article opens it large in a modal; add this when the site does not have it yet.
6. **Keep a changelog for staff.** One page, newest date first: new, changed, fixed, good to know. Only what changes how staff work, only once it runs in production, in plain words, each with a link to its guide where there is one. Leave out cosmetic changes, removed menus nobody used, and server, security or internal details. When a change makes a notice in an article outdated, correct the article in the same change.
7. **Brand it.** Use the customer's own logo and favicon from their website or brand files. Look at the logo on both themes: black letters disappear on a dark page, so add a variant with white letters. Keep the dark theme neutral grey with soft text, muted callouts and slightly dimmed screenshots; a saturated brand color as background is tiring to read. Colors set for the dark theme must not reach the light one: run the contrast check on both.
8. **Protect the site.** Follow `references/access-and-publishing.md`. Keep an access method the owner already chose; propose a change, do not make it.
9. **Check, then publish** with the owner's approval, and test the live address again. Then make the guide reachable from Odoo itself, for example with the documentation link in the profile menu (OCloud: addon `oc_whitelabel`): check where the link goes in production, and show the way in the sign-in article.
10. **Hand over.** List what the customer must review, which screens have no guide yet, and who updates the guide and its changelog after the next upgrade.

## Decision rules

- Standard Odoo help first: link to the official documentation for a standard task the customer has not changed, unless staff need it in their own language.
- A guide for the customer's modules, rules and exceptions is worth more than one more article about standard screens.
- Moved or renamed articles keep a redirect from the old address.
- For readers in a second language, keep one source language. The translation has the same articles, steps and images, checked by a test, and explains local terms such as tax and social security names. Its addresses are in that language too, section and page names included: see "Move addresses" in `references/access-and-publishing.md`.
- When the guide and the screen disagree, the screen wins. When the screen and the agreed process disagree, report it as a finding; do not document a workaround as the rule.
- Text you could not test is marked as not tested in the handover.

## Safety rules

- Never take screenshots from production, and never press buttons on a copy that is not neutralized.
- No real names, identity numbers, phone numbers, bank accounts, purchase prices, margins, recipes or company totals. Every reader sees every page, so hide what Odoo hides from some of them.
- Passwords and shared secrets go from file or prompt to the host's secret store. They never appear in the repository, the output or a pull request.
- Publishing, DNS changes, database refreshes and production deploys each need approval.

## Required output

- the guide in its repository, with maps, images and tests;
- the published address, or a pull request when publishing is not approved;
- a short report: what changed, exact check results, corrections to outdated text, findings about the ERP, what is not covered or not tested.

## Verification

- Links, build and unit tests pass; the site is checked in a browser on a laptop and a phone width, in light and dark.
- Every image was looked at after the last capture, and its numbers equal the steps of its article.
- A picture opens large and closes again with mouse and keyboard, and is readable at a phone width.
- Without signing in, every published file is refused, including images, the search index, old addresses and preview addresses. Only a guide the owner approved as public is exempt; then the whole content was checked for customer data before publishing.
- The published version equals the tested commit on the branch the project publishes from.

## References to load

- `references/screenshots.md` before the first capture.
- `references/access-and-publishing.md` before choosing the sign-in, moving addresses or publishing.

## Failure and escalation

- No safe database for screenshots: publish the text without images and say so.
- The guide turns out to be publicly readable: stop publishing, tell the owner at once what is open and since when, and propose the exact change that closes it. Make that change only with the owner's yes or an emergency procedure already approved.
- A step in the guide does not work in Odoo: stop documenting it and report it with the exact screen and message.
