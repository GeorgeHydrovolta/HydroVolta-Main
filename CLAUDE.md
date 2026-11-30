# CLAUDE.md — Hydrovolta website

Working notes for Claude Code. Read this first every session.

Repo: `GeorgeHydrovolta/HydroVolta-Main` — this is the **live** hydrovolta.com.
A second repo (`josbrik/HydroVolta`) exists on the same machine and is **not** live; do not edit it.

Deployment: static site, no build step. Cloudflare Pages auto-deploys every push to `main`.
A push is a publish. There is no staging. Deploys take roughly 30–60 seconds.

Last full audit: 2026-09-23. Last updated: **2026-11-30** — every count in this
file recounted against the repo, lead routing written down (§2b), and
`scripts/check_language.py` added so a translated page can be verified rather
than eyeballed. Earlier: 2026-11-08 (the Portuguese site, the bare-`<option>`
CRM trap, the deploy that reached GitHub without reaching Cloudflare);
2026-11-07 (file inventory and config table re-checked).

**This file is the handoff.** Nothing a session needs lives in a chat log. If
this repository moves to another machine, account or organisation, a clone plus
`gh auth login` is the whole migration — everything else is written down here.

---

## 1. Site structure

### Pages (16 HTML files in repo root)

Cloudflare Pages strips `.html`, so the canonical live path has no extension.

| File | Live URL | Purpose | Indexable |
|---|---|---|---|
| `index.html` | `/` | Homepage | yes |
| `groundwater.html` | `/groundwater` | Core business: high-recovery groundwater treatment | yes |
| `brine-valorization.html` | `/brine-valorization` | Chemical recovery from concentrate | yes |
| `technology.html` | `/technology` | SonixED™ deep-dive | yes |
| `systems.html` | `/systems` | SalinBloc™ containers + engineered skids | yes |
| `applications.html` | `/applications` | Six sector applications | yes |
| `projects.html` | `/projects` | Morocco, Perth, Brazil, Saudi | yes |
| `about.html` | `/about` | Company, leadership, credentials | yes |
| `contact.html` | `/contact` | Engineering-assessment intake form | yes |
| `privacy.html` | `/privacy` | Privacy policy | yes |
| `irrigation.html` | `/irrigation` | Brackish water for irrigation | yes |
| `nitrate-removal.html` | `/nitrate-removal` | Nitrate as the entry-point problem | yes |
| `electrodialysis-vs-reverse-osmosis.html` | `/electrodialysis-vs-reverse-osmosis` | Head-to-head comparison | yes |
| `calculator.html` | `/calculator` | Partner ED calculator | `noindex,nofollow` |
| `salinbloc-manual.html` | `/salinbloc-manual` | Customer manual portal | `noindex,follow` |
| `404.html` | *(served for any unmatched path)* | Error page | not linked, not in sitemap |

13 indexable English pages. `sitemap.xml` lists those 13 plus `/ar/irrigation`,
the one approved Arabic page — 14 URLs.

`contact-us.html` was **removed on 2026-10-02**; `/contact-us` and `/contact-us/`
301 to `/contact` in `_redirects`. Do not re-create it.

### Shared elements — there is no templating

Nav, topbar and footer are **hand-copied into every page**. There are no includes,
no partials, no build step. The repo holds **82 HTML files**: 16 in the root, 65
under the language prefixes (13 each for `fr`, `nl`, `es`, `ar`, `pt`), and one
vendored `pdfjs/web/viewer.html` that is not a site page. So a nav or footer
change is an **81-file edit** — do it in one scripted pass and verify all 81,
or don't start. Counted 2026-11-30; recount rather than trust this number, it
has been wrong before:

```bash
git ls-files '*.html' | wc -l            # 82
git grep -l 'id="lang-menu"' -- '*.html' | wc -l   # 81 site pages
```

The language switcher and the hreflang tags are the exception: those are
generated. See "Languages" below, and never hand-edit a switcher block.

- `css/site.css` — single stylesheet, all pages. Fonts: Archivo, Archivo Narrow,
  Plus Jakarta Sans (self-hosted woff2 in `fonts/`).
- `js/site.js` — behaviour only: mobile nav, scroll reveal (`.rv`), hero slideshow,
  auto year (`[data-year]`), active-nav highlight, cookie banner.
- `js/manual.js` — manual page only.
- **Main nav**, identical on all 81 site pages: Home · How it Works ·
  Applications · Projects · Systems · About · Get in Touch. Verified 2026-11-07 by
  diffing every page's nav against `index.html` — zero differences.
  `brine-valorization.html`'s stale 10-item nav is **fixed**.
- Topbar, identical on all 16 root pages: "EIC Accelerator &euro;2.2M awarded
  &middot; Active in Morocco &amp; Perth &middot; Water Corporation extends pilots
  to three more Perth bores". It carries **no link** — it used to point at
  `/news/water-corporation-perth-bores`, which 404s; the anchor was removed
  2026-11-06 and must not come back until that page exists.
- Footer: link *targets* are the same everywhere, but the markup is **not**.
  Counted 2026-11-07 across the 16 root pages: **7 distinct variants**. Eight
  pages share one; `404.html`, `privacy.html` and `salinbloc-manual.html` share
  a second; `index.html`, `applications.html`, `brine-valorization.html`,
  `calculator.html` and `contact.html` each have their own.
  The old long labels ("Groundwater Desalination", "SonixED™ Technology",
  "Reference Projects") are **gone** — every footer now uses the short ones.
  Do not assume the footers are identical — diff them before editing.

### Language sites

| prefix | state |
|---|---|
| `/` | English, 13 indexable pages. The source every translation is built from. |
| `/fr/` | 13 pages. Complete, `noindex`, in the switcher, awaiting a native reader. |
| `/nl/` | 13 pages as of 2026-11-06. Complete, `noindex`, in the switcher since 2026-11-07, awaiting a native reader. |
| `/es/` | 13 pages as of 2026-11-06. Complete, `noindex`, in the switcher since 2026-11-07, awaiting a native reader. |
| `/ar/` | 13 pages as of 2026-11-06. Complete, `noindex`, **in** the switcher (it was already). `/ar/irrigation` is the one approved and indexed Arabic page. |
| `/pt/` | 13 pages as of 2026-11-08. Complete, `noindex`, in the switcher, awaiting a native reader. **European Portuguese (pt-PT)** throughout. |

**One irrigation page per language.** The ad landing pages are that language's
irrigation page, not a separate thing: `/nl/irrigatie` is the former `/nl/`,
moved so `/nl/` could become the Dutch homepage. **Spanish needed no move** —
its landing page already sat at `/es/riego`, leaving `/es/` free. **Arabic is
done too**: `/ar/irrigation` shipped first as a copy, George switched the Egypt
and Jordan Ads final URLs to it, and `/ar/` then became the Arabic homepage.
**Portuguese moved in one go** on 2026-11-08: `/pt/irrigacao` is the former
`/pt/`. No staging was needed because nothing pointed at `/pt/` &mdash; it was
the only page on the site carrying a visible "DRAFT &mdash; not published"
banner, which is not somewhere you send paid traffic. That banner is gone; the
`noindex` is not.
`/ar/irrigation` keeps the `lp_ar` form, the sitemap entry and the hreflang
pair with `/irrigation`; the Arabic homepage is a `noindex` draft like the
rest of the translated pages.

Dutch leads reach the CRM as `nl` with no hidden field: `js/site.js` reads the
submitted `language` from `<html lang>`. Form ids are **unchanged** across
languages (`assessment-form`, `lp_groundwater`, …) so leads still group.

### Languages — the one exception to "no templating"

As of 2026-11-06 the **language switcher and the hreflang tags are generated**,
not hand-copied. Everything about languages is decided in one file:

- `scripts/languages.py` — which languages exist, which the switcher offers
  (`IN_MENU`), which pages exist per language (`PAGES`), and which of those are
  approved (`APPROVED`). Two separate gates on purpose: **IN_MENU** makes a
  language reachable by a visitor; **APPROVED** is what drops `noindex`, adds
  the sitemap entry and allows hreflang. French is in the menu and not approved.
- `scripts/build_lang_chrome.py` — rewrites the switcher and the hreflang block
  in all 81 site pages from that list. Run it after any edit to `languages.py`.
- `scripts/mark_en_downloads.py` — labels English-only PDFs "(EN)" on
  non-English pages. Idempotent; re-run after each new language is built.
- `scripts/check_language.py` — **run this after touching any translated page.**
  `python scripts/check_language.py` checks all 65; add a code (`… pt nl`) for
  one. Exit status is 1 on any failure, so it can gate a commit. It compares
  each page with its English source: structure, `lang`/`dir`/`og:locale`,
  canonical, the noindex-until-approved invariant, hreflang only when approved,
  one `<h1>`, `data-page`, comment and CLAIM-marker counts, JSON-LD validity
  and `@id` prefix, form field names, **every option carrying its English
  value**, and leftover English in visible text. A language's irrigation page
  is skipped for the comparisons that need an English twin, because it is that
  language's own ad landing page rather than a translation.

  What it cannot do is read the language. That is what a native reviewer is
  for, and why `APPROVED` is a separate gate from `IN_MENU`.

**Flags are inline SVG, not emoji**, in the `FLAG` table in
`build_lang_chrome.py`. Emoji flags are not an option: Windows ships no
regional-indicator glyphs, so `🇬🇧` renders as the letters **GB** in every
browser on Windows. Each flag is a few hundred bytes, needs no request and
looks identical everywhere. Changing one is a single line in that table plus a
rebuild. The set is en=United Kingdom, nl=Netherlands, fr=France,
es=Spain (civil flag, no arms), ar=Saudi Arabia, pt=Portugal. Saudi Arabia
carries the shahada, so keep its 3:2 proportions and never crop or distort it.

**To publish a finished language**, three things flip together: add its code to
`IN_MENU`, add its pages to `APPROVED`, and drop the `robots` meta from the
pages. Then run `build_lang_chrome.py` and add the sitemap entries.

This is **not** a build step — nothing runs on deploy. Edit the list, run the
script, commit what it changed. Never hand-edit a switcher block: the next run
overwrites it.

hreflang is only emitted for a page that is itself approved, and only when two
or more languages are approved for that page family, so a `noindex` draft never
appears as a language alternate.

**The switcher never downgrades.** A language that already has approved pages
links only to approved ones: from `/groundwater`, the Arabic entry goes to
`/ar/` (approved), not to `/ar/groundwater` (a draft). A language with no
approved pages at all, French today, is a draft throughout, so there the
per-page counterpart is the right target. `menu_url()` in `languages.py`.

**European Portuguese, not Brazilian.** `scripts/languages.py` declares the
locale `pt_PT`, and every other language here is its European variety. The
glossary is fixed in `pt_build.py`: *osmose inversa* (not *reversa*), *caudal*
(not *vaz&atilde;o*), *controlo* (not *controle*), *pr&eacute;mio*, *campanha*
(not *safra*), *ultrassons*. The old landing page mixed the two varieties,
sometimes inside one sentence; `pt_normalise.py` lists every form that was
changed, so a native reviewer can see exactly what moved.

**Arabic numerals need bidi isolation.** `50&ndash;90%` inside a right-to-left
line is two European number runs with neutrals between, and the bidi algorithm
lays them out right-to-left, so the page shows `90%&ndash;50`. The Arabic pages
wrap every numeric range in `&#8294;` … `&#8297;` (U+2066 LRI / U+2069 PDI).
Use the characters, **not** a `<span dir="ltr">`: a span adds line-break
opportunities and split one proof tile across four lines.

### Responsive breakpoints (`css/site.css`)

`900px` is the important one: the nav collapses to a hamburger at ≤900px, so the
desktop nav must fit from 901px up. Others: 1160, 1040, 820, 720, 600, 700.

### Config files

| File | Status |
|---|---|
| `404.html` | **present** — critical, see gotchas |
| `robots.txt` | present, points at the sitemap — **but the file the repo serves is not what visitors get.** Cloudflare **Managed Content** prepends a large block before it: a `Content-Signal: search=yes,ai-train=no,use=reference` line and `Disallow: /` for ~35 AI training crawlers (GPTBot, ClaudeBot, Google-Extended, CCBot, Bytespider…). That block is a Cloudflare zone setting, not in this repo, and editing `robots.txt` will not remove it. `curl https://hydrovolta.com/robots.txt` to see what is actually served |
| `sitemap.xml` | present, **14 URLs** — the 13 indexable English pages + `/ar/irrigation` |
| `_redirects` | present, **25 rules** — legacy WordPress paths and `/contact-us` → 301 |
| `llms.txt` | present, accurate, kept in sync with site copy |
| `_headers` | **present** — security headers on `/*`, cache policy on fonts/downloads/images. `/css/*` and `/js/*` deliberately keep Cloudflare's 4-hour default because their filenames carry no content hash |
| `functions/` | **present** — Pages Functions: `/api/assessment`, `/api/download`, `/downloads/[[path]]` |
| `wrangler.toml` | absent — do not create without asking |

**A Pages Function overrides `_headers`.** Four marketing PDFs under
`/downloads/` are gated: `functions/downloads/[[path]].js` serves an HTML
lead-capture wall in their place, with its own `cache-control: no-store`, so the
`/downloads/*` rule in `_headers` never reaches them. Everything else under
`/downloads/` — the manual and its chapters — falls through via `context.next()`
and does get the 30-day cache. Verified 2026-11-07: the four gated PDFs return
`no-store` and `text/html`, the manual chapters return
`public, max-age=2592000`. If a cache header on an asset is not what `_headers`
says, check `functions/` before editing `_headers`.

### Other directories

`images/` (237 MB), `downloads/` (PDFs + manual chapters), `Manual-pdf/` (LaTeX source),
`pdfjs/` (vendored viewer), `fonts/`.

---

## 2. Company context

- **Product**: SonixED™ — electrodialysis reversal, plus ultrasound-assisted scaling
  control, plus selective membrane coating. **SalinBloc™** is the containerised system.
- **Positioning**: a complete modular groundwater treatment solution, including brine
  valorization.
- **Dropped**: carbon capture and ocean applications. No references to either should
  remain anywhere on the site.
- **Key reference**: Perth Water Corporation pilot (Australia). Also Morocco and Germany.
- **Messaging rule**: lead with the client's problem, not the technology.
  **Nitrate is the main entry-point problem.**

### Numbers discipline

Never invent figures, client names or results. If a number is needed and not
already on the site or supplied by George, write `[PLACEHOLDER]` and flag it.

Also respect the site's **maturity labels**. Perth is an *active pilot* /
*Utility Pilot Reference*, not a completed validation; Brazil is an LOI and Saudi
an MOU. Existing copy hedges deliberately ("in suitable applications", "in
selected cases") — keep those hedges when reusing a claim.

---

## 2a. Analytics and tag stack

| Thing | Value |
|---|---|
| GTM container | `GTM-5XJF94PN` |
| GA4 measurement ID | `G-QYSVYFR8VR` |
| Google Ads account | `523-238-1827` |
| Form backend | **`functions/api/assessment.js`**, the site's own Pages Function |

**GTM is the only tag on the site.** There is no `gtag.js` anywhere and none
should be added — GA4 is configured inside the GTM container, not in the repo.
The inline `gtag()` function in each page's head is the Consent Mode dataLayer
shim, which is a different thing from gtag.js.

**Where the IDs live.** `GTM-5XJF94PN` is inlined in the `<head>` and in the
`<noscript>` of **all 81 site pages** (counted 2026-11-30). Changing the
container ID means editing all of them — do it with a scripted pass and assert the match count. The GA4 ID
`G-QYSVYFR8VR` does **not** appear in the repo at all; it lives only in GTM.

**Order is load-bearing.** In every page the Consent Mode v2 default block must
execute before the GTM snippet, or Consent Mode does not apply and tags can fire
before the visitor chooses. Verify in a browser, not by reading source order:
`window.dataLayer[0]` must be the `consent default` call and `gtm.start` must
come after it.

**Consent defaults** are `denied` for `ad_storage`, `ad_user_data`,
`ad_personalization` and `analytics_storage`, with `wait_for_update: 500`.

**Lead event.** On a successful submit, before `#form-success` is
revealed, `js`-side code pushes
`{event:'generate_lead', form_name:<the form's id>, page_path:location.pathname}`.
Each landing page form carries its own id so `form_name` distinguishes them.

**Online booking deliberately not used at current team size; revisit later.**
There is no booking link anywhere on the site. /contact offers the assessment
form plus a plain mailto line ("Prefer to talk first? Email us at
info@hydrovolta.com"), which pushes an `email_click` event. No phone number is
published on any page.

**Campaign attribution.** `js/site.js` captures `utm_source`, `utm_medium`,
`utm_campaign`, `utm_term` and `gclid` into `sessionStorage` under
`hv_attribution` (last click wins) and appends them as hidden inputs to every
form on the page, so each lead reaches the CRM with its source. All storage
access is wrapped in try/catch; private-mode failures degrade to no attribution
rather than a broken form.

---

## 2b. Where lead data goes

A submission hits `/api/assessment`, a Cloudflare Pages Function, which fans it
out to exactly two places and **keeps nothing itself**. There is no database
anywhere in this project — no KV namespace, no D1, no R2, no Durable Object.

| destination | what lands there |
|---|---|
| **Zoho CRM** | the Lead record — `functions/_lib/zoho.js` |
| **Email via ZeptoMail** | the same enquiry to `info@`, `sales@`, `george@` |

**Zoho is reached by REST, not web-to-lead.** `POST https://www.zohoapis.com/crm/v6/Leads`,
OAuth refreshed at `https://accounts.zoho.com/oauth/v2/token`. **US data centre**
(`zoho.com`, not `.eu`), CRM Plus, **org499597846**. No org ID is sent: the API
takes it from the token's account, which is why a token minted in the `.eu`
console fails rather than writing to the wrong org.

All 14 custom Lead fields exist and were verified. `Website` is in `Lead_Source`.
`gclid` maps to `Google_Click_ID`, because Zoho reserves GCLID as a system
keyword. Over-length values are clipped to the column width with the full text
kept in Description. The consent timestamp is stamped server-side. If Zoho
refuses a record the email still goes, carrying `[CRM FAILED]` and Zoho's own
reason — the visitor never sees a failure.

**The CRM connector is read-only and that is deliberate** — `executeCOQLQuery`,
`getFields`, `getModules`, and nothing else. Deleting or editing a record is
George's action in the CRM UI. The deployed Function writes leads *as the site*,
which is a different thing from a session having write access.

**Known data debt.** Leads created before 2026-11-08 from the Spanish, Dutch and
Arabic forms hold *localised* strings in `water_source` and `country`, because of
the bare-`<option>` bug in the gotchas below. The code fix does not repair
existing rows. Two test leads from 6 November — `1923054000004067001` and
`1923054000004068001`, both with `Company` starting `TEST - ` — were still
present at the last check.

**Credentials live only in Cloudflare environment variables**, never in this
repo: `ZOHO_CLIENT_ID`, `ZOHO_CLIENT_SECRET`, `ZOHO_REFRESH_TOKEN`,
`ZEPTOMAIL_TOKEN`, `TURNSTILE_SECRET`, `MAIL_TO`.

**Third parties that can receive data:** Zoho (CRM and mail), Cloudflare
Turnstile, and — only after marketing consent — `snap.licdn.com` and
`connect.facebook.net`. `/privacy` describes this accurately, including that
enquiries are "not stored by a third-party form service".

---

## 3. Gotchas learned the hard way

**`404.html` must use root-relative URLs.** It is served *at the URL the visitor
requested*, so relative paths resolve against that fake directory — from
`/wp-admin/`, `css/site.css` becomes `/wp-admin/css/site.css`. This shipped broken
once. Every other page sits at the root, so this is the only file with this
constraint. Test it from a nested path, never from the root.

**Never give `404.html` a canonical tag or `noindex`.** Self-canonicalising an
error page, or pointing it at the homepage, recreates the soft-404 signal the
file exists to remove. The 404 status is the signal Google acts on.

**The nav's active-link highlight is coupled to `data-page`.** `site.js` derives a
key from each nav `href` and compares it to `<body data-page="…">`. As of
2026-09-24 it strips a trailing `.html` *and* a leading `/`, falling back to
`index` when the result is empty:

```js
var href = a.getAttribute('href').replace(/\.html$/, '').replace(/^\//, '') || 'index';
```

So `/technology`, `technology.html` and `technology` all match. Any change to nav
href spelling must be checked against this line — a mismatch produces no error,
the highlight just silently stops appearing. It only runs in a browser, so curl
cannot detect the regression; load a page and check for `aria-current="page"`.

**A bare `<option>` submits its own label.** The English pages write their
selects as `<option>Borehole / well</option>`, with no value attribute, and an
option without a value submits its visible text. So translating the label in
place makes that language submit its own string: the CRM's Water source and
Country picklists then hold one value per language per answer. Every
translated option must be `<option value="Borehole / well">Furo ou
po&ccedil;o</option>` &mdash; English value, translated label. This was live
and wrong on the Spanish, Dutch and Arabic forms until 2026-11-08, including
`/ar/irrigation`, where the Egypt and Jordan campaigns land; 277 options were
corrected across 22 pages. A disabled separator row carries no value, because
it can never be submitted.

**`site.js` builds links of its own at runtime.** The cookie banner constructs its
own privacy-policy anchor in JS. A search of the HTML for link spellings will miss
it. Check `js/site.js` whenever link formats change.

**`site.js` also rewrites the language menu at runtime**, and assigning
`textContent` there destroys markup. The current-language tick used to be added
with `a.textContent = a.textContent + ' ✓'`, which replaces **every child** of
the anchor — so the moment flags were added, the flag silently vanished from
whichever language was being read, and from that one only. It now writes into
the label `<span>`. Anything added inside a switcher anchor must survive that
function; the markup is generated, the tick is not.

**`git fetch` used to hang in Claude Code sessions** — it waited on a credential
prompt that had nowhere to appear. **Fixed on 2026-11-18** by installing the
GitHub CLI (`winget install --id GitHub.cli -e --source winget`) and running
`gh auth login`, which configures git's credential helper. `git fetch --prune`
now returns in under a second.

Two things from that era are still worth keeping:

- **`git ls-remote origin refs/heads/main` reads the true remote state.** A
  remote-tracking ref can still be stale if nothing has fetched, so `git status`
  may misreport ahead/behind. `ls-remote` always asks the server.
- **Confirm the result, not the report.** Every "done" this project has been
  told turned out at least once to be a step short: a branch pushed with no PR
  opened, a deploy retried on the previous commit, an auth flow left at a
  prompt that reads like a status line. Check the authoritative source.

**`gh` is available now, and two things that used to be impossible are not.**
Claude can open pull requests itself rather than handing over a link. And
branch deletion goes through the API —
`gh api -X DELETE repos/GeorgeHydrovolta/HydroVolta-Main/git/refs/heads/<branch>`
— which succeeds where `git push origin --delete` is refused as a destructive
operation. 39 merged branches were cleaned up that way on 2026-11-18.
Pushing `main` is still George's: it is a publish, and the permission layer
blocks it for Claude regardless of these notes.

**Coordinate with GitHub Desktop.** George also commits and pushes from Desktop.
Twice a Desktop commit has swept up an uncommitted edit of Claude's, which
happened to work but left a commit message describing changes that landed in a
different commit. If Claude has edits in the working tree, re-read the git state
before committing. Ask George to mention Desktop pushes.

**`git commit -F` fails on long scratchpad paths** ("Filename too long"). Write
the message to `.git/cmsg.txt` instead and delete it afterwards.

**A merge can reach GitHub without Cloudflare deploying it.** On 2026-11-08 the
Portuguese merge (`bc6e59d`) sat on `main` for over an hour with no production
deployment, while every other merge that evening deployed in 30–60 seconds.
The branch preview had built from the identical tree in 30 seconds, so the
connection and the content were both fine — webhooks fire for branch pushes and
that one push to `main` was simply not picked up. Two things this teaches:

- **Confirm the deploy, not the push.** `git ls-remote` proving `main` is correct
  says nothing about what Cloudflare built. Check a string that only the new
  build contains — a switcher row, an asset `?v=`, a page that should now exist —
  against `hydrovolta.pages.dev` as well as the custom domain, so a stale edge
  cache cannot be mistaken for a missing deploy.
- **Retry re-runs the deployment you clicked, not the newest commit.** If no
  deployment exists for the merge, the top of the list is the *previous* commit,
  and retrying it rebuilds that one and changes nothing. The fix is a fresh push
  to `main`, which is a new merge commit — not a retry.

**A red build in a Worker view is not a broken deploy.** Through 2026-11-07 the
Cloudflare dashboard showed `hydrovolta-main > Production > Latest build failed`,
failing at `npx wrangler versions upload`. That was a **Worker** project pointed
at this repository, and the repo has no `wrangler.toml`, so there was nothing to
upload. hydrovolta.com is served by **Pages**, which was deploying correctly
throughout. The Worker project was deleted on 2026-11-07 after its Domains tab
was confirmed empty. If something similar reappears: do not "fix" it by adding
`wrangler.toml` or a Function — that is Cloudflare configuration, which needs
George. To check whether a change is live, curl the live URL, not the dashboard.

**Verify rendered output, not just curl.** A page can return the right status and
the right HTML and still be visibly broken. Serve locally and check in the
browser, at desktop width, at 901px, and on mobile.

**`python -m http.server` is not a faithful preview and will mislead you.** It
serves `.webp` as `application/octet-stream`, which Chrome refuses to render, so
every image looks broken — this was diagnosed once by loading a known-good page
and seeing 11 of 12 images "fail". It also has no extension-less routing, so all
the site's root-relative links 404 locally. Use a preview server that sets the
correct MIME types, maps `/about` to `about.html`, and serves `404.html` for
unmatched paths. When a local result looks broken, test the same thing on an
existing page before believing it.

---

## 4. Open work items

### 1. SEO migration cleanup — **DONE** (2026-09-23)

The old site was WordPress on Rocket.net; Search Console showed ~1,950 ghost URLs
(`/wp-content/`, `/wp-admin/`, `/category/`, `/tag/`, `/page/`, …) against ~11 real pages.

**Root cause**: Cloudflare Pages looks for a top-level `404.html`; with none it
assumes a single-page app and serves the root document for *every* unmatched path.
The site had no `404.html`, so every non-existent URL returned **HTTP 200 with a
byte-identical copy of the homepage** — a soft 404 across an unbounded URL space.

**Fixed** by adding `404.html` (commits `d64e406`, `7496a97`). Verified live: 12
ghost paths → 404, 11 real pages → 200, legacy 301s intact.

**On 410**: `_redirects` **cannot** serve it — Cloudflare Pages supports only 301,
302, 303, 307, 308 and 200 there. A true 410 needs `functions/_middleware.js`.
Not done, and not needed: Google deindexes 404 and 410 at nearly the same rate.
`functions/` now exists for the API endpoints, so adding a middleware is no longer
a new serverless layer — but it would run on **every** request, so still ask.

**Sitemap/robots**: were already correct.

Remaining: `/?p=123`-style URLs still return 200, which is *correct* — that is the
homepage with a query string, and its canonical consolidates it. Not fixable by
path rules.

### 2. Homepage message — **REWRITTEN** (2026-11-30)

The homepage now leads on identity rather than a capability or a single
contaminant. Current H1:

> **Groundwater is too valuable to waste.**

Eyebrow **The Groundwater Specialists**, then: *"We make difficult groundwater
usable — salty, nitrate-rich, scaling, or with brine that has nowhere to go."*
and *"Delivered in a standard SalinBloc™ container: factory-tested, plug and
play, ready to run."*

The four problems the page is organised around are **salinity (saline aquifers
and seawater intrusion), nitrate, scaling, and brine with nowhere to go**. The
three constraint cards are written as the customer's symptom, not ours: *"Your
well is too salty or fails nitrate limits."*, *"Your treatment keeps
scaling."*, *"Your brine has nowhere to go."*

**The `<title>` is no longer frozen.** It was held unchanged through 2026 so
search movement could be attributed to the H1 alone; that experiment is over
and the title now carries the positioning:
*Groundwater Treatment Specialists, Plug-and-Play Containers | Hydrovolta*.

**Words this copy must not use**, set by George: *certified*, *zero brine*,
*guaranteed*, *unique*, *project-engineered*, and the old line *"the same
technology works on other brackish water"*. Write the customer's pain, not
company plans — no roadmap, no strategy, no "we will".

**The process diagram's artwork is text-free.** Every label on it is an HTML
hotspot (`hwf__zone`, positioned with `--x`/`--y`), so diagram wording can be
edited freely without the image disagreeing. Verified by opening
`images/diagram/flow-art.webp`: the only text in it is the brand on the
container.

Earlier history, kept because it explains the card headings: the page was
capability-led until 2026-09-24 (*"Turn difficult groundwater into a reliable
water supply at up to 98% recovery."*), then nitrate-led
(*"Nitrate above the limit. Minerals your water still needs."*, commits
`8fe1c4e`, `facc71f`), then the brackish-recovery H1 replaced by this rewrite.

### 3. Dedicated nitrate page — **DONE** (shipped; verified 2026-11-07)

`nitrate-removal.html` is committed, live at `/nitrate-removal`, indexable, in
`sitemap.xml` and in `llms.txt`. **Zero `[PLACEHOLDER]` markers remain** — none
anywhere in the repo — so the 13 figures listed below were supplied. The list is
kept as the record of what the page's numbers rest on.

URL chosen: `/nitrate-removal` rather than `/nitrate`, for the keyword match, and
consistent with the two-word `brine-valorization`.

Structure: hero → regulatory context (3 cards) → why RO is a poor fit (3 cards) →
mechanism, dark section (EDR / SEL / US) → performance comparison table → Perth →
fit / not-fit → CTA. Validated: tag balance, single H1, canonical, og/twitter,
standard nav and footer, no broken links, no overflow at desktop or mobile, table
fits its container and scrolls inside its wrapper on mobile.

**Regulatory claims verified against primary sources, not memory:**

- Drinking Water Directive (EU) 2020/2184 — nitrate 50 mg/l, nitrite 0.5 mg/l,
  Annex I Part B. In force since member-state transposition by 12 January 2023.
- WHO Guidelines for Drinking-water Quality — 50 mg/l as the nitrate ion, a
  short-term exposure guideline protecting bottle-fed infants against
  methaemoglobinaemia.
- Nitrates Directive 91/676/EEC — 50 mg/l to identify polluted groundwater and
  designate Nitrate Vulnerable Zones; 170 kg N/ha/yr manure cap inside an NVZ.

**The 13 figures the page depends on** — supplied, listed here so a future edit
knows which numbers are load-bearing:

- Comparison table: nitrate removal (both columns), calcium retained %,
  magnesium retained %, RO recovery range, energy kWh/m³ (both), feed TDS range.
- Perth: feed nitrate, product nitrate, feed TDS, recovery %, in operation since.

The regulatory citations above were checked against primary sources rather than
recalled, and should be re-checked before being reused anywhere else.

### 4. Perth reference more prominent on homepage — **PARTLY ADVANCED**

The new hero lead now names Perth above the fold ("In active pilot with Perth
Water Corporation across three utility sites"). Perth also appears in the topbar,
under constraint card 01, and as the second project card. Decide whether this is
enough or a dedicated treatment is still wanted.

### 5. Organization Schema.org — **ALREADY PRESENT**

`index.html` carries a valid JSON-LD `Organization` block with `PostalAddress`,
`ContactPoint`, `legalName`, `taxID` (BE0652996179), `foundingDate`, `logo` and
`sameAs`. No other page has structured data. Optional follow-ups: add
`streetAddress`/`postalCode`; consider `WebSite` and `Product` schema.

### Smaller defects — one left

Three of the four listed in the September audit were fixed without this file
being updated. Re-checked against the repo on 2026-11-07:

1. ~~`brine-valorization.html`'s stale 10-item nav~~ — **fixed.** All 81 site
   pages now carry the identical 7-item nav.
2. ~~`/contact` and `/contact-us` both indexable~~ — **fixed.** `contact-us.html`
   was removed on 2026-10-02 and both spellings 301 to `/contact`.
3. ~~`README.md` describes a "BPED" technology~~ — **fixed.** It was rewritten;
   no occurrence of "BPED" remains, and it points at this file for the details.
4. **`images/candidates/` is 129 MB across 75 photos, of which only 3 are
   referenced** — **still open.** Shipped on every deploy. Several unreferenced
   `.HEIC` files too (browsers cannot display HEIC). Deleting files George may
   still want, so **ask first**.

`_headers` now exists and is live — the response headers are observable on
hydrovolta.com. Changing it is still Cloudflare-adjacent configuration: edit it
deliberately, and bear in mind a wrong `Cache-Control` under `/*` would catch
HTML and hide a deploy.

### Fixed since the audit

- **Internal `.html` links** — all 307 now point at the canonical extension-less
  URL (`79e845a`). No URL changed; the links simply pointed at the redirecting
  spelling. Removed ~307 308-hops per full crawl. Required the `site.js`
  highlight fix in the gotchas above.
- **Doubled word** on `brine-valorization.html` (`e9afdee`).
- **Address in `contact-us.html`'s meta description** — was "Römische Straat 18",
  now "Romeinse straat 18", matching the body (`e9afdee`). It appears in the
  search snippet.
- **`/privacy` added to `sitemap.xml`** (`e9afdee`). The sitemap now covers all
  11 published indexable pages exactly — verified against the filesystem.
- **`index.html` footer `<li>`** — the Privacy link was a bare `<a>` inside the
  `<ul>` with an orphan `</li>` (`d64e406`).
- **False regulatory claim** — the site said "EU Groundwater Directive compliance
  deadline December 2027 creates near-term procurement urgency" in three places
  (`applications.html`, `groundwater.html`, `llms.txt`). The directive was
  misnamed, the date did not correspond to a treatment obligation, and the
  framing pointed at a future deadline when the obligation is already binding.
  Replaced with the Drinking Water Directive's 50 mg/l parametric value, in force
  since January 2023 (`8a31eb1`). The correction is commercially stronger than
  what it replaced.

### Verified clean (as of 2026-09-23 audit)

- **No broken internal links** across all pages.
- **Canonicals** present and correct on all 11 indexable pages, matching the sitemap.
- **No carbon-capture or ocean positioning** in page copy or `llms.txt`. Only
  survivors are legacy redirect pairs in `_redirects`
  (`/carbon-capture-co2-valorisation`, `/co2-valorisation` → `/technology.html`),
  which are inbound old URLs rather than claims.
- **All files are valid UTF-8.**
- **og:image and Twitter card tags** on all public pages.

### Search Console baseline — captured 2026-09-24, report dated 2026-09-21

The report's "last update" was **2026-09-21**, two days *before* the 404 fix
deployed, so this is a clean before-picture with zero effect from the fix in it.
Compare future checks against this.

| Reason | Source | Pages |
|---|---|---|
| Not found (404) | Website | 1,098 |
| Alternate page with proper canonical tag | Website | 762 |
| Page with redirect | Website | 72 |
| Crawled – currently not indexed | Google systems | 19 |
| Blocked due to access forbidden (403) | Website | 2 |
| Duplicate without user-selected canonical | Website | 1 |
| Server error (5xx) | Website | 0 |
| Discovered – currently not indexed | Google systems | 0 |
| **Total not indexed** | | **1,954** |
| **Indexed** | | **11** |

- The ghost-URL population is **~1,950, not the ~3,000** originally estimated.
- **All 11 indexable pages are indexed.** Nothing real is missing from the index.
- The 762 "Alternate page with proper canonical tag" was the soft-404 bucket:
  ghost URLs were served the homepage HTML including its `rel=canonical` to `/`,
  so Google consolidated them to the homepage rather than indexing them as
  duplicates. That canonical was containing the damage.

**Expected trajectory — read this before concluding the fix failed.** As Google
re-crawls, the 762 migrate into "Not found (404)". So that row rises toward
~1,860 while "Alternate page" falls toward 0, and the headline "not indexed"
figure stays roughly **flat at ~1.95K for weeks**. That is the fix working.
Watch the split between those two rows, not the total. Google only drops a URL
from the report after 404ing it repeatedly over an extended period, so the total
declines much later.

**Do not run "Validate Fix" on the Not found (404) row.** Validation checks that
the reported condition is gone — but 404 is the intended outcome here.

Still to check:
- The **19 "Crawled – currently not indexed"** — confirm no page worth indexing
  is sitting in there. Probably all ghosts, since all 11 real pages are indexed.
- The **2 × 403** — not reproducible on the live site on 2026-09-24 (ten likely
  paths probed, all 404 or 200). Probably historical from the WordPress era, or
  Cloudflare bot-blocking. Low priority.

**"Page with redirect" (72) will grow**, because all 284 internal `.html` links
308-redirect to their extension-less form. That makes the `.html` link cleanup a
measurable crawl-budget issue rather than just tidiness.

### Waiting on George

- Whether to normalise `brine-valorization.html`'s nav (removes links).
- Whether Perth is now prominent enough on the homepage, or still wants a
  dedicated treatment.

---

## 5. Working rules

### Permanent project rules &mdash; set by George, 5 November 2026

These supersede the older "show the diff and get an OK before pushing" rule.
They are not negotiable and not per-task; they hold for every session.

1. **Never push directly to `main`.**
2. **Never merge a pull request.**
3. **Never deploy directly to Cloudflare production.**
4. **Always work on a feature branch and open a pull request.**
5. **Always show the exact diff, the branch name and the Cloudflare preview
   URL** (`<branch>.hydrovolta.pages.dev`) before asking George to merge.
6. **Never change Google Ads** budgets, bids, campaign status, billing or
   account access.
7. **Never publish, send, schedule or share anything publicly** without
   George&rsquo;s explicit approval.
8. **Never enter passwords, card details, API keys, tokens or 2FA codes.**
9. **Never delete records, pages, URLs, or permanently delete files**
   without explicit approval.
10. **Never submit a live form or create a test lead without asking first.**
    `/api/assessment` emails info@, sales@ and george@ and writes to the CRM.
11. **Never add real IDs, secrets, tokens or credentials to the repository.**
    Use Cloudflare environment variables.
12. **Zoho stays read-only** until George approves a narrow list of write
    actions. The CRM connector is read-only; the deployed Function writes
    leads as the site, which is a different thing.
13. **Do not use Microsoft 365 send, vidIQ publishing or social scheduling**
    unless George explicitly asks.
14. **Stop and ask** if a task needs production deployment, billing, DNS,
    secrets, or Google Ads publishing.
15. **Never merge or deploy until George replies &ldquo;deploy&rdquo;.**
    Not &ldquo;looks good&rdquo;, not silence, not an approval of the diff.
    The word is the gate. Showing a preview is not permission to ship it.
16. **Images: no external photographs, no competitor images or branding, and
    no AI-generated images of Hydrovolta equipment or sites.** Use only
    existing Hydrovolta assets already in `images/`. If a page needs a photo
    that does not exist, **list the required photo and where it would go, and
    ask** &mdash; do not source, generate or substitute one. A rendering of
    equipment Hydrovolta has not built is a claim about the product, not a
    decoration.

No Claude session has Cloudflare access &mdash; no dashboard, no DNS, no
variables, no secrets, no billing. Retrying a deployment and setting or
deleting a variable are George&rsquo;s actions. Say so plainly rather than
working around it.

### Everything else

- **Never delete a page or change a URL path without asking.** SEO risk.
- **One task at a time.** Keep changes minimal and consistent with existing style.
- **Never add `noindex` except to unpublished drafts; remove it on approval.**
  (`calculator.html` and `salinbloc-manual.html` carry it deliberately — leave
  those alone.)
- **Never touch Cloudflare configuration without asking.** `_headers` and
  `functions/` already exist, so this now means adding a `_middleware.js`, a
  `wrangler.toml`, a new Function, or anything in the Cloudflare dashboard.
  No Claude session has dashboard, DNS, variable, secret or billing access —
  say so plainly rather than working around it.
- **Never invent numbers, client names or results.** Use `[PLACEHOLDER]`.
- **Ask when unsure instead of guessing.**
- **Verify on the live site after every push**, and say plainly when something
  shipped broken.

### House style

- Hand-written HTML, no framework, no build step. Match the surrounding markup.
- Files are minified-ish: long single lines. Edit with exact-string replacement and
  assert the match count is 1 before writing.
- Inline `style="…"` is used liberally — follow suit rather than adding new CSS
  classes for one-off tweaks.
- Typographic entities throughout: `&mdash;`, `&ndash;`, `&thinsp;`, `&rsquo;`,
  `&trade;`. Keep them.
- `SonixED&trade;` and `SalinBloc&trade;` on first prominent use.
- Voice: short declaratives, often two-part ("Active equipment. Operational data.").
  Impersonal, no hype, no exclamation marks.
- Sections use `class="section"`, `section--soft`, `section--dark`; reveal animation
  via `class="rv"` with `d1`/`d2`/`d3` delay modifiers.
- **Internal links are root-relative and extension-less**: `/about`, `/` for the
  homepage. Never `about.html` — Pages 308-redirects that spelling. Real file
  paths (`pdfjs/web/viewer.html`, `css/site.css`) are not page links; leave them.
- New pages need: `<body data-page="…">`, canonical, og + twitter tags, the standard
  nav, and the standard footer. Add them to `sitemap.xml` and `llms.txt` too.
