# -*- coding: utf-8 -*-
"""Check every translated page against its English source.

    python scripts/check_language.py          # every non-English language
    python scripts/check_language.py pt nl    # just these

Exit status is 1 if anything failed, so this can gate a commit.

WHY THIS EXISTS. The site has no templating and no build step: a translated
page is a hand-edited copy of an English one. That makes it easy to translate
something that was never visible text - a form field name, an option value, a
canonical URL, a JSON-LD @id - and the result is a page that looks perfect and
is quietly wrong. Two such defects reached production before this script
existed:

  * **Bare `<option>` submitted its own label.** An option with no `value`
    attribute submits its visible text, so translating the label in place made
    each language send its own string and the CRM's Country and Water source
    picklists fragmented one value per language per answer. 277 options across
    22 pages were wrong, including `/ar/irrigation`, where the Egypt and Jordan
    campaigns land. `option_values` below is the check that would have caught it.

  * **A draft appeared as a language alternate.** hreflang must only be emitted
    for approved pages, or an unreviewed `noindex` draft is advertised to Google
    as the counterpart of a live page. `draft_state` and `hreflang` cover it.

The checks are deliberately structural rather than linguistic. Nothing here can
tell you whether the Portuguese reads well - that is what a native reviewer is
for, and why APPROVED in languages.py is a separate gate from IN_MENU. What this
can tell you is that the page is the same page, in another language.
"""
from __future__ import print_function

import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import languages as L  # noqa: E402

failures = []
checked = 0


def ck(ok, page, msg, extra=''):
    tag = '  OK   ' if ok else '  FAIL '
    print(tag + msg + (('  ' + str(extra)) if extra else ''))
    if not ok:
        failures.append('%s: %s' % (page, msg))


def path_of(lang, slug):
    """The file on disk backing a page, or None when the page does not exist."""
    if not L.exists(lang, slug):
        return None
    tail = L.PAGES[lang][slug]
    pre = L.PREFIX[lang].lstrip('/')
    name = (tail or 'index') + '.html'
    return os.path.join(pre, name) if pre else name


def read(rel):
    with io.open(os.path.join(ROOT, rel), encoding='utf-8') as fh:
        return fh.read()


# ─── structure ──────────────────────────────────────────────────────────────
TAGS = [('sections', r'<section\b'), ('articles', r'<article\b'),
        ('images', r'<img\b'), ('h1', r'<h1\b'), ('h2', r'<h2\b'),
        ('h3', r'<h3\b'), ('h4', r'<h4\b'), ('links', r'<a\b'),
        ('picture', r'<picture\b'), ('forms', r'<form\b'),
        ('inputs', r'<input\b'), ('tables', r'<table\b'), ('li', r'<li\b')]

# The precedence note - "in case of doubt the English version governs" - is one
# extra link on every translated privacy page, and is meant to be there.
STRUCTURE_EXCEPTIONS = {'privacy': {'links': 1}}


def structure(src):
    return dict((k, len(re.findall(p, src))) for k, p in TAGS)


# ─── leftover English ───────────────────────────────────────────────────────
# Words that cannot be a correct translation into any language here. Kept
# deliberately small: a false positive wastes more time than a missed word,
# and the structural checks below are what actually catch silent breakage.
ENGLISH = re.compile(
    r'\b(the|and|with|from|your|our|treatment|recovery|brine|groundwater|'
    r'about|home|send|request|more|where|which|that|this|have|been|they|'
    r'their|before|after|without|through|across|between|each|every|when|'
    r'while|these|those|other|than|into|under|required|requires|delivers|'
    r'removes|reduces|provides|download|select)\b', re.I)

# Words that ARE the correct word in a given language.
PER_LANG_OK = {
    # Dutch shares these with English; "download" is the ordinary Dutch word.
    'nl': set(['water', 'over', 'send', 'download']),
}

# Proper nouns, programme names and official titles that stay in English.
ALLOW = set([
    'water corporation', 'climate action program', 'european innovation council',
    'flanders', 'linkedin', 'facebook', 'hydrovolta', 'aquatech', 'watergroep',
    'farys', 'gstic', 'water europe', 'sonixed', 'salinbloc', 'de watergroep',
    'eic', 'horizon europe', 'technology &amp; service providers',
    'machines and plants', 'global prize for innovation', 'accadueo',
    'data privacy framework', 'innovation award',
    'guidelines for drinking-water quality', 'water europe innovation',
])


def visible(src):
    """Page text with the bits that are legitimately English stripped out."""
    s = re.sub(r'<(script|style)[^>]*>.*?</\1>', '', src, flags=re.S)
    s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    # the switcher lists every language in its own name, by design
    s = re.sub(r'<div class="lang" id="lang-menu">.*?</div>\s*</div>', '', s,
               flags=re.S)
    # an option's VALUE is deliberately English; only its label is shown
    s = re.sub(r'<option value="[^"]*"', '<option', s)
    return re.sub(r'<[^>]+>', ' ', s)


# ─── one page ───────────────────────────────────────────────────────────────
def check_page(lang, slug):
    global checked
    rel = path_of(lang, slug)
    en_rel = path_of('en', slug)
    if rel is None or en_rel is None:
        return
    if not os.path.exists(os.path.join(ROOT, rel)):
        failures.append('%s: file missing' % rel)
        print('  FAIL file missing: ' + rel)
        return

    # One irrigation page per language, and it is that language's ad landing
    # page - written for its campaigns, not translated from /irrigation. Some
    # kept the English filename (/fr/irrigation, /ar/irrigation) and some did
    # not (/nl/irrigatie, /es/riego, /pt/irrigacao), so the filename cannot be
    # the test; the slug is. Comparing these against the English page is
    # meaningless. Everything that needs no English twin is still checked.
    standalone = (slug == 'irrigation' and lang != 'en')

    checked += 1
    s, en = read(rel), read(en_rel)
    print('\n--- %s%s' % (rel, '  (own landing page)' if standalone
                          else '  vs  ' + en_rel))

    if not standalone:
        allowed = STRUCTURE_EXCEPTIONS.get(slug, {})
        a, b = structure(en), structure(s)
        diffs = dict((k, (a[k], b[k])) for k in a
                     if b[k] - a[k] != allowed.get(k, 0))
        ck(not diffs, rel, 'structure identical', diffs)

    ck('lang="%s"' % lang in s, rel, 'html lang is %s' % lang)
    ck('dir="%s"' % L.DIR[lang] in s, rel, 'dir is %s' % L.DIR[lang])
    ck('og:locale" content="%s"' % L.LOCALE[lang] in s, rel,
       'og:locale %s' % L.LOCALE[lang])

    want = 'https://hydrovolta.com' + L.url(lang, slug)
    ck(('<link rel="canonical" href="%s"' % want) in s, rel,
       'canonical is %s' % want)

    # Two gates, one invariant: a page is noindex until it is APPROVED, and
    # only an approved page may advertise or carry hreflang.
    ok = L.approved(lang, slug)
    ck(('noindex' not in s) == ok, rel,
       'indexable' if ok else 'noindex (unapproved draft)')
    ck(('<link rel="alternate"' in s) <= ok, rel,
       'no hreflang on a draft' if not ok else 'hreflang allowed')

    # A landing page is a root-level sibling of nothing - it still sits under a
    # language prefix, so relative asset paths resolve one directory too deep.
    rel_assets = re.search(r'\b(src|href)="(images|css|js|fonts|downloads)/', s)
    ck(not rel_assets or standalone, rel, 'no relative asset paths',
       rel_assets.group(0) if rel_assets else '')
    ck(s.count('<h1') == 1, rel, 'exactly one h1')
    ck(re.search(r'<body data-page="[^"]+"', s) is not None, rel,
       'data-page present')

    if not standalone:
        cm = lambda t: re.findall(r'<!--.*?-->', t, re.S)
        ck(len(cm(s)) == len(cm(en)), rel,
           'comment count unchanged (%d)' % len(cm(en)),
           '%d vs %d' % (len(cm(en)), len(cm(s))))

        mk = lambda t: sorted(re.findall(r'<!--\s*(CLAIM:[^-]*|client:[^-]*)', t))
        ck(mk(s) == mk(en), rel,
           'every CLAIM / client marker survived (%d)' % len(mk(en)),
           [m for m in mk(en) if m not in mk(s)][:3])

    for block in re.findall(
            r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
        try:
            json.loads(block)
            ck(True, rel, 'JSON-LD parses')
        except Exception as exc:
            ck(False, rel, 'JSON-LD parses', str(exc)[:60])
            continue
        ids = re.findall(r'"@id":"(https://hydrovolta\.com[^"]*)"', block)
        pre = L.PREFIX[lang]
        ck(all((pre + '/') in u for u in ids) if pre else True, rel,
           'JSON-LD @id points into %s/' % (pre or ''), ids)

    # A renamed field puts the answer in a different CRM column, or nowhere.
    fn = lambda t: re.findall(
        r'<(?:input|select|textarea)[^>]*name="([^"]+)"', t)
    if not standalone:
        ck(fn(s) == fn(en), rel, 'form field names identical to English',
           set(fn(s)) ^ set(fn(en)))

    # The one that was live and wrong on four languages. A disabled separator
    # row carries no value on either side: it can never be submitted.
    sep = re.compile(r'^[─-╿\-]+$')
    bare = [o for o in re.findall(r'<option>([^<]*)</option>', s)
            if not sep.match(o)]
    ck(not bare, rel, 'no bare <option> (each would submit its own label)',
       bare[:4])
    if not standalone:
        en_opts = [o for o in re.findall(r'<option>([^<]+)</option>', en)
                   if not sep.match(o)]
        vals = [v for v in re.findall(r'<option value="([^"]+)"', s)
                if not sep.match(v)]
        ck(sorted(en_opts) == sorted(vals) or not en_opts, rel,
           'every option submits its English value (%d)' % len(en_opts),
           list(set(en_opts) ^ set(vals))[:4])

    txt = visible(s)
    skip = PER_LANG_OK.get(lang, set())
    bad = []
    for m in ENGLISH.finditer(txt):
        if m.group(0).lower() in skip:
            continue
        ctx = re.sub(r'\s+', ' ', txt[max(0, m.start() - 45):m.end() + 45]).strip()
        if any(w in ctx.lower() for w in ALLOW):
            continue
        bad.append(ctx)
    ck(not bad, rel, 'no English left in visible text', bad[:3])


def main(argv):
    langs = argv[1:] or [c for c in L.CODES if c != 'en']
    unknown = [c for c in langs if c not in L.CODES]
    if unknown:
        print('unknown language(s): %s   known: %s'
              % (', '.join(unknown), ', '.join(L.CODES)))
        return 2

    for lang in langs:
        slugs = sorted(L.PAGES.get(lang, {}))
        print('\n=== %s — %d page(s) ===' % (lang, len(slugs)))
        for slug in slugs:
            check_page(lang, slug)

    print('\n%d page(s) checked, %d failure(s)' % (checked, len(failures)))
    for f in failures:
        print('  ' + f)
    return 1 if failures else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
