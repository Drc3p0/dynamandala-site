# dynamandala.com (static site)

Static rebuild of [dynamandala.com](https://dynamandala.com), migrated off WordPress/Divi after the Hetzner lockdown of 2026-12-03. Plain HTML, CSS and a little JS; no build server, no PHP, no plugins. Hosts on GitHub Pages.

## Layout

```
index.html            home: hero video, about copy, YouTube embed, DynaController gallery
events/index.html     exhibition history, grouped by year
events/<slug>/        one page per exhibition (17)
upcoming/             upcoming events
team/                 the four team bios + behind-the-scenes gallery
contact/              contact page (form once configured, see below)
css/style.css         all styles; tokens at the top mirror the old Divi theme settings
js/site.js            mobile menu and the lightbox (images and self-hosted video)
img/                  optimized JPEGs (max 1800 px "full", 640 px "thumb", video posters)
video/                H.264 MP4s re-encoded at 1280 px max for the web
content/              source data: pages.json and galleries.json (extracted from the WP database export),
                      assets.json (asset manifest written by tools/assets.py), site.json (settings)
tools/assets.py       regenerates img/ and video/ from the salvaged WordPress uploads
tools/build.py        regenerates every HTML page from content/
```

## Editing

- Site settings (contact form id, email, Instagram, description): `content/site.json`, then run `python3 tools/build.py`.
- Text of a page: edit the matching entry in `content/pages.json` (the `html` of its text modules), then rebuild. Event order and menu labels are the `EVENTS` list near the top of `tools/build.py`.
- Adding an exhibition: add a page entry to `content/pages.json` (copy an existing event), a gallery entry to `content/galleries.json`, drop the photos where `tools/assets.py` can find them, rerun `tools/assets.py` then `tools/build.py`. Or skip the tooling and copy an existing `events/<slug>/index.html` by hand; the HTML is plain.
- Styles: `css/style.css` only. Colors and fonts are CSS variables at the top.

All links are relative, so the site works at `https://dynamandala.com/` and at a GitHub Pages project URL (`https://<user>.github.io/<repo>/`) without changes.

## Contact form

The old site used a Divi contact form. `contact/` renders a [Formspree](https://formspree.io) form as soon as `formspreeId` is set in `content/site.json` (same approach as darcyneal.com). Until then it shows the `email` from `site.json`, or just the Instagram link if that is empty too. Add a Cloudflare Turnstile widget in Formspree's settings if spam shows up.

## Deploying to GitHub Pages

1. Create a repo, copy this folder's contents in, commit, push.
2. Repo Settings > Pages > Source: Deploy from a branch, branch `main`, folder `/ (root)`.
3. Add a `CNAME` file containing `dynamandala.com`, set the custom domain in Pages settings, and point the domain's DNS at GitHub Pages (same as emfexplorer.space).

`video/` is about 150 MB total; GitHub's per-file limit is 100 MB and no file here is near it.

## What was recovered

Content came from the WordPress database export (`wp_posts`, `wp_postmeta`, `wp_options`). Media came from the partial `wp-content.zip` download, the Smush originals in `uploads/backup/`, and the Hetzner konsoleH file backup of 2026-11-24 (restored 2026-12-07). Every gallery image and all 47 gallery videos are present. Everything was magic-byte checked; no PHP, theme or plugin code was carried over.

Video totals about 340 MB after re-encoding; the largest file is well under GitHub's 100 MB per-file limit.
