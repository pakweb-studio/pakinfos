#!/usr/bin/env python3
"""
Pak Infos static site builder (standard library only, Python 3.6+).

Usage:   python3 build.py
Output:  ./dist   (this is the folder Cloudflare Pages publishes)

Reads:
  content/settings/site.json   site name, tagline, home texts, contact email
  content/articles/*.md        articles (written by hand or from the /admin panel)
  content/pages/*.md           About, Contact, Privacy, Terms, Disclaimer, Cookie, DMCA
  content/uploads/*            images uploaded from the admin panel
  static/*                     CSS, JS, favicon, robots helpers (copied as-is)
"""
import datetime
import html
import json
import math
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
STATIC = ROOT / "static"
DIST = ROOT / "dist"

CATEGORIES = [
    dict(slug="government-schemes", name="Government Schemes", menu="Government Schemes",
         desc="Eligibility, registration steps and payment checks for BISP, Ehsaas and other government programs in Pakistan.",
         intro="Clear, step-by-step guides to government programs in Pakistan: who can apply, which documents are needed, how to register and how to check your status. Always confirm final details on the official website of the program."),
    dict(slug="how-to-guides", name="How-To Guides", menu="How-To Guides",
         desc="Simple guides for everyday online tasks: bills, SIM checks, CNIC services and more.",
         intro="Practical how-to guides for everyday tasks that people in Pakistan search for every day, such as checking bills, SIMs and CNIC information, explained in plain steps."),
    dict(slug="education-results", name="Education & Results", menu="Education & Results",
         desc="Board results, roll number checks, date sheets and exam updates for students.",
         intro="Board results, date sheets, roll number checks and exam information for students and parents, written in easy words and based on official board notices."),
    dict(slug="mobile-prices", name="Mobile Prices", menu="Mobile Prices",
         desc="Mobile phone lists, features and buying guides for Pakistan.",
         intro="Mobile phone guides for Pakistan: which phones support which features, what to check before buying, and how to avoid problems with PTA approval."),
    dict(slug="jobs", name="Jobs", menu="Jobs",
         desc="Government and private job guides: how to find genuine jobs and apply online.",
         intro="Guides to finding genuine jobs in Pakistan, understanding job advertisements, applying online and avoiding fake job offers."),
    dict(slug="technology", name="Technology", menu="Technology",
         desc="Technology explained simply: online safety, apps, phones and the internet.",
         intro="Technology explained in simple English: staying safe online, using apps and services properly, and understanding the tools you use every day."),
    dict(slug="world-news", name="World News", menu="World News",
         desc="Global topics explained: visa rules, world events, new phone launches and international information.",
         intro="Global news and world topics explained in simple English: visa rules of other countries, big world events, international prices and new technology launches."),
    dict(slug="study-abroad", name="Study Abroad & Scholarships", menu="Study Abroad",
         desc="Foreign universities, fully funded scholarships and student visa guides.",
         intro="Guides for students who want to study in other countries: fully funded scholarships, how to apply, documents needed and student visa basics."),
    dict(slug="latest-news", name="Latest News", menu="Latest News",
         desc="Latest Pakistan and world news, viral topics and big updates explained in easy words.",
         intro="Latest news from Pakistan and around the world, viral topics people are searching for, and big updates explained in simple English with the important facts first."),
    dict(slug="rates-prices", name="Rates & Prices", menu="Rates & Prices",
         desc="Gold rate, dollar rate, Bitcoin price, petrol price and other daily rates in Pakistan and the world.",
         intro="Daily rates people search for every day: gold rate per tola in Pakistan, dollar to rupee rate, Bitcoin price, petrol and diesel prices, silver rate and other market prices, with the date clearly written on every update."),
    dict(slug="sports", name="Sports", menu="Sports",
         desc="Cricket matches, teams, players, PSL, World Cup and live score guides in easy words.",
         intro="Cricket and sports topics people search for most: Pakistan matches, T20 World Cup, PSL teams and players, live scores and how to watch matches, explained in simple English."),
]
CAT_BY_NAME = {c["name"]: c for c in CATEGORIES}

PAGES = [
    ("about", "About Us"),
    ("contact", "Contact"),
    ("privacy-policy", "Privacy Policy"),
    ("terms", "Terms and Conditions"),
    ("disclaimer", "Disclaimer"),
    ("cookie-policy", "Cookie Policy"),
    ("dmca-policy", "DMCA Policy"),
]

DEFAULT_SETTINGS = {
    "site_name": "Pak Infos",
    "tagline": "Every Information, In Easy Words",
    "hero_line": "The most-searched topics from Pakistan and around the world — explained in easy words.",
    "latest_heading": "Latest Articles",
    "most_searched_heading": "Most Searched",
    "categories_heading": "Browse by Category",
    "why_heading": "Why Pak Infos?",
    "why_items": [],
    "contact_email": "",
    "site_url": "https://pakinfos.pages.dev",
    "adsense_publisher_id": "",
}


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------
def esc(s):
    return html.escape(str(s), quote=True)


def slugify(text):
    s = re.sub(r"<[^>]+>", "", text).lower()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s or "section"


def fmt_date(d):
    return "%d %s %d" % (d.day, d.strftime("%B"), d.year)


def parse_date(v):
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", str(v or ""))
    if m:
        try:
            return datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        except ValueError:
            pass
    return datetime.date.today()


def unquote(val):
    val = val.strip()
    if len(val) >= 2 and val[0] == '"' and val[-1] == '"':
        try:
            return json.loads(val)
        except ValueError:
            return val[1:-1]
    if len(val) >= 2 and val[0] == "'" and val[-1] == "'":
        return val[1:-1].replace("''", "'")
    low = val.lower()
    if low in ("true", "yes", "on"):
        return True
    if low in ("false", "no", "off"):
        return False
    return val


def parse_front(text):
    m = re.match(r"^﻿?---\s*\n(.*?)\n---\s*\n?(.*)$", text, re.S)
    if not m:
        return {}, text
    fm, body = m.groups()
    lines = fm.split("\n")
    data = {}
    i = 0
    while i < len(lines):
        mm = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", lines[i])
        if not mm:
            i += 1
            continue
        key, val = mm.group(1), mm.group(2).strip()
        if val in (">", ">-", "|", "|-", ">+", "|+"):
            block = []
            i += 1
            while i < len(lines) and (lines[i].startswith(" ") or lines[i].strip() == ""):
                block.append(lines[i].strip())
                i += 1
            data[key] = ((" " if val.startswith(">") else "\n").join(block)).strip()
            continue
        j = i + 1
        cont = []
        while j < len(lines) and lines[j].startswith(" "):
            cont.append(lines[j].strip())
            j += 1
        if cont:
            val = (val + " " + " ".join(cont)).strip()
        data[key] = unquote(val)
        i = j
    return data, body


# --------------------------------------------------------------------------
# tiny markdown converter (headings, paragraphs, lists, tables, quotes, images)
# --------------------------------------------------------------------------
def inline(s):
    codes = []

    def keep(m):
        codes.append(m.group(1))
        return "\x00%d\x00" % (len(codes) - 1)

    s = re.sub(r"`([^`]+)`", keep, s)
    s = esc(s)
    s = re.sub(r"!\[([^\]]*)\]\(([^)\s]+)\)",
               lambda m: '<img src="%s" alt="%s" loading="lazy">' % (m.group(2), m.group(1)), s)

    def link(m):
        text, url = m.group(1), m.group(2)
        extra = ' target="_blank" rel="noopener nofollow"' if url.startswith("http") else ""
        return '<a href="%s"%s>%s</a>' % (url, extra, text)

    s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\*\w])\*(?!\s)(.+?)(?<!\s)\*(?![\*\w])", r"<em>\1</em>", s)
    s = re.sub(r"(?<![\w])_(?!\s)(.+?)(?<!\s)_(?![\w])", r"<em>\1</em>", s)
    s = re.sub(r"\x00(\d+)\x00", lambda m: "<code>%s</code>" % esc(codes[int(m.group(1))]), s)
    return s


LIST_RE = re.compile(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$")


def parse_list(lines, i):
    first = LIST_RE.match(lines[i])
    base = len(first.group(1))
    ordered = bool(re.match(r"\d", first.group(2)))
    items = []
    n = len(lines)
    while i < n:
        m = LIST_RE.match(lines[i])
        if not m:
            if lines[i].strip() == "":
                j = i + 1
                while j < n and lines[j].strip() == "":
                    j += 1
                nm = LIST_RE.match(lines[j]) if j < n else None
                if nm and len(nm.group(1)) >= base:
                    i = j
                    continue
                break
            if lines[i].startswith(" ") and items:
                items[-1][0] += " " + lines[i].strip()
                i += 1
                continue
            break
        ind = len(m.group(1))
        if ind < base:
            break
        if ind > base and items:
            sub, i = parse_list(lines, i)
            items[-1][1] += sub
            continue
        if bool(re.match(r"\d", m.group(2))) != ordered:
            break
        items.append([m.group(3), ""])
        i += 1
    tag = "ol" if ordered else "ul"
    out = "<%s>" % tag + "".join("<li>%s%s</li>" % (inline(t), sub) for t, sub in items) + "</%s>" % tag
    return out, i


def split_row(line):
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    return [c.strip() for c in line.split("|")]


def md_to_html(md):
    """Returns (html, headings) where headings = [(level, text, id)]."""
    lines = md.replace("\r\n", "\n").split("\n")
    out, headings, used = [], [], set()
    i, n = 0, len(lines)

    def starts_block(line):
        return bool(re.match(r"^(#{1,4}\s|>|\s*([-*+]|\d+[.)])\s|\s*\||\s*([-*_])\3{2,}\s*$|\s*<)", line))

    while i < n:
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        if re.match(r"^\s*</?[a-zA-Z]", line):
            raw = []
            while i < n and lines[i].strip():
                raw.append(lines[i])
                i += 1
            out.append("\n".join(raw))
            continue
        m = re.match(r"^(#{1,4})\s+(.*?)\s*#*\s*$", line)
        if m:
            level = max(2, len(m.group(1)))
            text = m.group(2)
            hid = slugify(text)
            base_id, k = hid, 2
            while hid in used:
                hid = "%s-%d" % (base_id, k)
                k += 1
            used.add(hid)
            headings.append((level, re.sub(r"[*_`]", "", text), hid))
            out.append('<h%d id="%s">%s</h%d>' % (level, hid, inline(text), level))
            i += 1
            continue
        if re.match(r"^\s*([-*_])\1{2,}\s*$", line):
            out.append("<hr>")
            i += 1
            continue
        if line.startswith(">"):
            buf = []
            while i < n and lines[i].startswith(">"):
                buf.append(lines[i].lstrip("> ").rstrip())
                i += 1
            out.append("<blockquote><p>%s</p></blockquote>" % inline(" ".join(buf)))
            continue
        if line.lstrip().startswith("|") and i + 1 < n and re.match(r"^\s*\|?\s*:?-{2,}", lines[i + 1]):
            head = split_row(line)
            i += 2
            rows = []
            while i < n and lines[i].lstrip().startswith("|"):
                rows.append(split_row(lines[i]))
                i += 1
            t = '<div class="table-wrap"><table><thead><tr>%s</tr></thead><tbody>' % "".join(
                "<th>%s</th>" % inline(c) for c in head)
            for r in rows:
                t += "<tr>%s</tr>" % "".join("<td>%s</td>" % inline(c) for c in r)
            out.append(t + "</tbody></table></div>")
            continue
        if LIST_RE.match(line):
            h, i = parse_list(lines, i)
            out.append(h)
            continue
        buf = []
        while i < n and lines[i].strip() and (not buf or not starts_block(lines[i])):
            buf.append(lines[i].strip())
            i += 1
        text = " ".join(buf)
        im = re.match(r"^!\[([^\]]*)\]\(([^)\s]+)\)$", text)
        if im:
            out.append('<figure><img src="%s" alt="%s" loading="lazy"></figure>' % (im.group(2), esc(im.group(1))))
        else:
            out.append("<p>%s</p>" % inline(text))
    return "\n".join(out), headings


def plain(md):
    s = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", md)
    s = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", s)
    s = re.sub(r"[*_`>#]", "", s)
    s = re.sub(r"^\s*([-+]|\d+[.)])\s+", "", s, flags=re.M)
    return re.sub(r"\s+", " ", s).strip()


def extract_faq(md):
    """Find '## ...Frequently Asked...' section; '### question' headings become Q&A pairs."""
    lines = md.replace("\r\n", "\n").split("\n")
    in_faq, faqs, q, ans = False, [], None, []
    for line in lines:
        if re.match(r"^##\s+", line):
            if q and ans:
                faqs.append((q, plain(" ".join(ans))))
            q, ans = None, []
            in_faq = bool(re.search(r"frequently asked|faq", line, re.I))
            continue
        if not in_faq:
            continue
        m = re.match(r"^###\s+(.*)$", line)
        if m:
            if q and ans:
                faqs.append((q, plain(" ".join(ans))))
            q, ans = plain(m.group(1)), []
        elif q is not None:
            ans.append(line)
    if q and ans:
        faqs.append((q, plain(" ".join(ans))))
    return [(a, b) for a, b in faqs if a and b]


# --------------------------------------------------------------------------
# data loading
# --------------------------------------------------------------------------
def load_settings():
    s = dict(DEFAULT_SETTINGS)
    p = CONTENT / "settings" / "site.json"
    if p.exists():
        try:
            s.update({k: v for k, v in json.loads(p.read_text(encoding="utf-8")).items() if v is not None})
        except ValueError as e:
            print("WARNING: settings/site.json is not valid JSON:", e)
    s["site_url"] = (s.get("site_url") or DEFAULT_SETTINGS["site_url"]).rstrip("/")
    s["contact_email"] = (s.get("contact_email") or "").strip()
    return s


def load_articles():
    arts = []
    for p in sorted((CONTENT / "articles").glob("*.md")):
        fm, body = parse_front(p.read_text(encoding="utf-8"))
        title = str(fm.get("title", "")).strip()
        cat = CAT_BY_NAME.get(str(fm.get("category", "")).strip())
        if not title or not cat:
            print("WARNING: skipped %s (missing title or unknown category)" % p.name)
            continue
        body_html, heads = md_to_html(body)
        words = len(re.findall(r"\w+", plain(body)))
        desc = str(fm.get("description", "")).strip()
        arts.append(dict(
            slug=p.stem, title=title, cat=cat, date=parse_date(fm.get("date")),
            image=str(fm.get("image", "") or "/assets/default-cover.svg"),
            description=desc,
            seo_title=str(fm.get("seo_title", "") or "").strip() or title,
            seo_description=str(fm.get("seo_description", "") or "").strip() or desc,
            most=bool(fm.get("most_searched", False)),
            keywords=str(fm.get("keywords", "") or "").strip(),
            html=body_html, toc=[h for h in heads if h[0] == 2],
            faq=extract_faq(body), minutes=max(1, int(math.ceil(words / 200.0))),
            url="/articles/%s/" % p.stem,
        ))
    arts.sort(key=lambda a: (a["date"], a["slug"]), reverse=True)
    return arts


# --------------------------------------------------------------------------
# HTML building blocks
# --------------------------------------------------------------------------
class Site:
    def __init__(self):
        self.s = load_settings()
        self.articles = load_articles()
        self.year = datetime.date.today().year
        self.today = datetime.date.today()

    # ----- absolute URLs -----
    def abs(self, path):
        if path.startswith("http"):
            return path
        return self.s["site_url"] + path

    # ----- layout -----
    def header(self, active=""):
        s = self.s
        items = [("Home", "/", "home")]
        items += [(c["menu"], "/category/%s/" % c["slug"], c["slug"]) for c in CATEGORIES]
        items += [("About", "/about/", "about"), ("Contact", "/contact/", "contact")]
        nav = "".join('<li><a href="%s"%s>%s</a></li>' % (
            u, ' aria-current="page"' if k == active else "", esc(t)) for t, u, k in items)
        return (
            '<a class="skip" href="#main">Skip to content</a>'
            '<header class="site-header"><div class="top"><div class="wrap top-row">'
            '<a class="brand" href="/"><img src="/assets/logo.svg" width="42" height="42" alt="">'
            '<span class="brand-text"><strong>%s</strong><small>%s</small></span></a>'
            '<form class="search" action="/search/" method="get" role="search">'
            '<input type="search" name="q" placeholder="Search articles" aria-label="Search articles" autocomplete="off">'
            '<button type="submit" aria-label="Search"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" '
            'stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><circle cx="11" cy="11" r="7"/>'
            '<path d="M20 20l-3.5-3.5"/></svg></button><div class="suggest" hidden></div></form>'
            '</div></div><nav class="main-nav" aria-label="Main menu"><div class="wrap"><ul>%s</ul></div></nav></header>'
        ) % (esc(s["site_name"]), esc(s["tagline"]), nav)

    def footer(self):
        s = self.s
        cats = "".join('<li><a href="/category/%s/">%s</a></li>' % (c["slug"], esc(c["name"])) for c in CATEGORIES)
        info = "".join('<li><a href="/%s/">%s</a></li>' % (k, esc(t)) for k, t in PAGES)
        return (
            '<footer class="site-footer"><div class="wrap foot-grid">'
            '<div><a class="brand light" href="/"><img src="/assets/logo.svg" width="42" height="42" alt="">'
            '<span class="brand-text"><strong>%s</strong><small>%s</small></span></a>'
            '<p class="foot-about">Original, easy-to-read articles on the topics people search for most in Pakistan and around the world. '
            '%s is an independent information website and is not connected with any government department.</p></div>'
            '<div><h3>Categories</h3><ul>%s</ul></div><div><h3>Information</h3><ul>%s</ul></div></div>'
            '<div class="copyright"><div class="wrap">&copy; %d %s. All rights reserved. '
            'Information is for general guidance only — always confirm from the official source.</div></div></footer>'
        ) % (esc(s["site_name"]), esc(s["tagline"]), esc(s["site_name"]), cats, info, self.year, esc(s["site_name"]))

    def page(self, title, desc, path, body, active="", og_image=None, og_type="website",
             schema=None, noindex=False, keywords=""):
        s = self.s
        canonical = self.abs(path)
        img = self.abs(og_image or "/assets/default-cover.svg")
        ads = ""
        pub = re.sub(r"[^a-z0-9-]", "", str(s.get("adsense_publisher_id", "")).strip().lower())
        if pub.startswith("ca-"):
            pub = pub[3:]
        if pub.startswith("pub-") and not noindex:
            ads = ('<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-%s" '
                   'crossorigin="anonymous"></script>' % pub)
        ld = ads
        for block in (schema or []):
            ld += '<script type="application/ld+json">%s</script>\n' % json.dumps(
                block, ensure_ascii=False).replace("</", "<\\/")
        return (
            '<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            '<meta name="google-site-verification" content="aN85jF856H3LJnb4HxjMnkh8Og-Mqv5ECd1m7Z1QiVU">'
            '<title>%s</title><meta name="description" content="%s">'
            + ('<meta name="keywords" content="%s">' % esc(keywords) if keywords else '')
            + '%s<link rel="canonical" href="%s">'
            '<meta name="theme-color" content="#0b2a5b">'
            '<link rel="icon" href="/favicon.svg" type="image/svg+xml">'
            '<meta property="og:site_name" content="%s"><meta property="og:type" content="%s">'
            '<meta property="og:title" content="%s"><meta property="og:description" content="%s">'
            '<meta property="og:url" content="%s"><meta property="og:image" content="%s">'
            '<meta name="twitter:card" content="summary_large_image">'
            '<meta name="twitter:title" content="%s"><meta name="twitter:description" content="%s">'
            '<meta name="twitter:image" content="%s">'
            '<link rel="stylesheet" href="/assets/style.css">%s</head><body>%s'
            '<main id="main">%s</main>%s<script src="/assets/site.js" defer></script></body></html>'
        ) % (esc(title), esc(desc),
             '<meta name="robots" content="noindex,follow">' if noindex else
             '<meta name="robots" content="index,follow,max-image-preview:large">',
             esc(canonical), esc(s["site_name"]), og_type, esc(title), esc(desc), esc(canonical), esc(img),
             esc(title), esc(desc), esc(img), ld, self.header(active), body, self.footer())

    # ----- components -----
    def card(self, a, lazy=True):
        return (
            '<article class="card"><a class="card-img" href="%s" tabindex="-1" aria-hidden="true">'
            '<img src="%s" alt="" width="600" height="315"%s decoding="async"></a>'
            '<div class="card-body"><a class="tag" href="/category/%s/">%s</a>'
            '<h3><a href="%s">%s</a></h3><p class="meta">%d min read</p>'
            '<p class="excerpt">%s</p></div></article>'
        ) % (a["url"], esc(a["image"]+"?v=11"), ' loading="lazy"' if lazy else "", a["cat"]["slug"], esc(a["cat"]["name"]),
             a["url"], esc(a["title"]), a["minutes"], esc(a["description"]))

    def tags(self, a):
        ks = [k.strip() for k in a.get("keywords", "").split(",") if k.strip()]
        if not ks:
            return ""
        pills = "".join('<span class="tag">%s</span> ' % esc(k) for k in ks)
        return '<div class="article-tags"><strong>Tags:</strong> %s</div>' % pills

    def grid(self, arts):
        return '<div class="grid">%s</div>' % "".join(self.card(a, lazy=(i > 2)) for i, a in enumerate(arts))

    def share(self, a):
        url = self.abs(a["url"])
        from urllib.parse import quote
        wa = "https://wa.me/?text=" + quote("%s %s" % (a["title"], url))
        fb = "https://www.facebook.com/sharer/sharer.php?u=" + quote(url, safe="")
        return (
            '<div class="share"><span>Share:</span>'
            '<a class="btn wa" href="%s" target="_blank" rel="noopener">WhatsApp</a>'
            '<a class="btn fb" href="%s" target="_blank" rel="noopener">Facebook</a></div>'
        ) % (esc(wa), esc(fb))

    # ----- pages -----
    def home(self):
        s = self.s
        latest = self.articles[:9]
        most = [a for a in self.articles if a["most"]][:6] or self.articles[:6]
        counts = {c["name"]: 0 for c in CATEGORIES}
        for a in self.articles:
            counts[a["cat"]["name"]] += 1
        cats = "".join(
            '<a class="cat-card" href="/category/%s/"><h3>%s</h3><p>%s</p><span>%d article%s &rarr;</span></a>' % (
                c["slug"], esc(c["name"]), esc(c["desc"]), counts[c["name"]], "" if counts[c["name"]] == 1 else "s")
            for c in CATEGORIES)
        why = "".join('<div class="why-item"><h3>%s</h3><p>%s</p></div>' % (esc(w.get("title", "")), esc(w.get("text", "")))
                      for w in s.get("why_items", []) if isinstance(w, dict))
        body = (
            '<section class="hero"><div class="wrap"><h1>%s</h1><p class="tagline">%s</p><p class="hero-line">%s</p></div></section>'
            '<section class="wrap block"><h2 class="section-title">%s</h2>%s</section>'
            '<section class="band"><div class="wrap block"><h2 class="section-title">%s</h2>%s</div></section>'
            '<section class="wrap block"><h2 class="section-title">%s</h2><div class="cat-grid">%s</div></section>'
            '<section class="why"><div class="wrap block"><h2 class="section-title light">%s</h2><div class="why-grid">%s</div></div></section>'
        ) % (esc(s["site_name"]), esc(s["tagline"]), esc(s["hero_line"]),
             esc(s["latest_heading"]), self.grid(latest),
             esc(s["most_searched_heading"]), self.grid(most),
             esc(s["categories_heading"]), cats, esc(s["why_heading"]), why)
        title = "%s – %s" % (s["site_name"], s["tagline"])
        desc = "%s Guides on government schemes, how-to tips, results, jobs, technology, world news and scholarships." % s["hero_line"]
        schema = [{"@context": "https://schema.org", "@type": "WebSite", "name": s["site_name"],
                   "url": self.abs("/"),
                   "potentialAction": {"@type": "SearchAction", "target": self.abs("/search/") + "?q={search_term_string}",
                                       "query-input": "required name=search_term_string"}},
                  {"@context": "https://schema.org", "@type": "Organization", "name": s["site_name"],
                   "url": self.abs("/"), "logo": self.abs("/assets/logo.svg")}]
        return self.page(title, desc, "/", body, active="home", schema=schema)

    def category_page(self, c):
        arts = [a for a in self.articles if a["cat"]["name"] == c["name"]]
        body = (
            '<section class="page-head"><div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> &rsaquo; %s</nav>'
            '<h1>%s</h1><p>%s</p></div></section><section class="wrap block">%s</section>'
        ) % (esc(c["name"]), esc(c["name"]), esc(c["intro"]), self.grid(arts))
        title = "%s – %s" % (c["name"], self.s["site_name"])
        schema = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": c["name"],
                   "description": c["desc"], "url": self.abs("/category/%s/" % c["slug"])}]
        return self.page(title, c["desc"], "/category/%s/" % c["slug"], body, active=c["slug"], schema=schema)

    def article_page(self, a):
        s = self.s
        c = a["cat"]
        toc = ""
        if len(a["toc"]) >= 3:
            toc = ('<nav class="toc" aria-label="Table of contents"><details open><summary>Table of Contents</summary><ol>%s</ol></details></nav>'
                   % "".join('<li><a href="#%s">%s</a></li>' % (h[2], esc(h[1])) for h in a["toc"]))
        related = [x for x in self.articles if x["cat"]["name"] == c["name"] and x["slug"] != a["slug"]][:3]
        if len(related) < 3:
            extra = [x for x in self.articles if x["slug"] != a["slug"] and x not in related
                     and x["cat"]["name"] != c["name"]]
            extra.sort(key=lambda x: (not x["most"], -x["date"].toordinal()))
            related += extra[:3 - len(related)]
        side = "".join('<li><a href="%s">%s</a></li>' % (x["url"], esc(x["title"]))
                       for x in [m for m in self.articles if m["most"] and m["slug"] != a["slug"]][:6])
        catlinks = "".join('<li><a href="/category/%s/">%s</a></li>' % (k["slug"], esc(k["name"])) for k in CATEGORIES)
        body = (
            '<div class="wrap article-layout"><article class="article">'
            '<nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> &rsaquo; <a href="/category/%s/">%s</a></nav>'
            '<a class="tag" href="/category/%s/">%s</a><h1>%s</h1>'
            '<p class="meta">%d min read</p>%s'
            '<figure class="hero-img"><img src="%s" alt="%s" width="1200" height="630" fetchpriority="high"></figure>'
            '%s<div class="article-body">%s</div>%s%s'
            '<section class="related"><h2>Related Articles</h2>%s</section></article>'
            '<aside class="sidebar"><div class="side-box"><h2>Most Searched</h2><ul>%s</ul></div>'
            '<div class="side-box"><h2>Categories</h2><ul>%s</ul></div></aside></div>'
        ) % (c["slug"], esc(c["name"]), c["slug"], esc(c["name"]), esc(a["title"]),
             a["minutes"], self.share(a),
             esc(a["image"]+"?v=11"), esc(a["title"]), toc, a["html"], self.tags(a), self.share(a), self.grid(related), side, catlinks)
        url = self.abs(a["url"])
        img = self.abs(a["image"])
        schema = [
            {"@context": "https://schema.org", "@type": "Article", "headline": a["title"][:110],
             "description": a["seo_description"], "image": [img],
             "datePublished": a["date"].isoformat(), "dateModified": a["date"].isoformat(),
             "author": {"@type": "Organization", "name": s["site_name"], "url": self.abs("/")},
             "publisher": {"@type": "Organization", "name": s["site_name"],
                           "logo": {"@type": "ImageObject", "url": self.abs("/assets/logo.svg")}},
             "mainEntityOfPage": {"@type": "WebPage", "@id": url}, "articleSection": c["name"], "inLanguage": "en"},
            {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": self.abs("/")},
                {"@type": "ListItem", "position": 2, "name": c["name"], "item": self.abs("/category/%s/" % c["slug"])},
                {"@type": "ListItem", "position": 3, "name": a["title"], "item": url}]},
        ]
        if a["faq"]:
            schema.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": ans}}
                for q, ans in a["faq"]]})
        title = a["seo_title"]
        if s["site_name"].lower() not in title.lower() and len(title) < 50:
            title = "%s | %s" % (title, s["site_name"])
        return self.page(title, a["seo_description"], a["url"], body, active=c["slug"], og_image=a["image"],
                         og_type="article", schema=schema, keywords=a["keywords"])

    def static_page(self, key, title):
        p = CONTENT / "pages" / ("%s.md" % key)
        fm, md = parse_front(p.read_text(encoding="utf-8"))
        email = self.s["contact_email"]
        block = ("You can also write to us at **%s**." % email) if email else ""
        md = md.replace("{{contact_block}}", block)
        content, _ = md_to_html(md)
        heading = fm.get("title", title)
        body = ('<section class="page-head"><div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> &rsaquo; %s</nav>'
                '<h1>%s</h1></div></section><div class="wrap prose-wrap"><div class="article-body prose">%s</div></div>'
                % (esc(title), esc(heading), content))
        desc = fm.get("description", "") or ("%s – %s" % (title, self.s["site_name"]))
        return self.page("%s – %s" % (heading, self.s["site_name"]), desc, "/%s/" % key, body, active=key if key in ("about", "contact") else "")

    def search_page(self):
        body = ('<section class="page-head"><div class="wrap"><h1>Search</h1><p id="search-status">Type a word in the search box to find articles.</p></div></section>'
                '<section class="wrap block"><div class="grid" id="search-results"></div></section>')
        return self.page("Search – %s" % self.s["site_name"], "Search articles on %s." % self.s["site_name"],
                         "/search/", body, noindex=True)

    def not_found(self):
        body = ('<section class="page-head"><div class="wrap"><h1>Page not found</h1>'
                '<p>Sorry, the page you are looking for does not exist or has moved. You can go back to the '
                '<a href="/">home page</a> or read one of our latest articles below.</p>'
                '<p><a class="btn primary" href="/">Back to Home</a></p></div></section>'
                '<section class="wrap block"><h2 class="section-title">Latest Articles</h2>%s</section>') % self.grid(self.articles[:6])
        return self.page("Page not found – %s" % self.s["site_name"], "The page you requested could not be found.",
                         "/404.html", body, noindex=True)

    # ----- output -----
    def write(self, rel, content):
        p = DIST / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")

    def build(self):
        if DIST.exists():
            shutil.rmtree(DIST)
        DIST.mkdir()
        if STATIC.exists():
            for item in STATIC.iterdir():
                if item.is_dir():
                    shutil.copytree(item, DIST / item.name)
                else:
                    shutil.copy2(item, DIST / item.name)
        if (CONTENT / "uploads").exists():
            shutil.copytree(CONTENT / "uploads", DIST / "uploads")
        if (ROOT / "admin").exists():
            shutil.copytree(ROOT / "admin", DIST / "admin")

        urls = [("/", self.today)]
        self.write("index.html", self.home())
        for c in CATEGORIES:
            self.write("category/%s/index.html" % c["slug"], self.category_page(c))
            arts = [a for a in self.articles if a["cat"]["name"] == c["name"]]
            urls.append(("/category/%s/" % c["slug"], max([a["date"] for a in arts]) if arts else self.today))
        for a in self.articles:
            self.write("articles/%s/index.html" % a["slug"], self.article_page(a))
            urls.append((a["url"], a["date"]))
        for key, title in PAGES:
            self.write("%s/index.html" % key, self.static_page(key, title))
            urls.append(("/%s/" % key, self.today))
        self.write("search/index.html", self.search_page())
        self.write("404.html", self.not_found())

        index = [dict(t=a["title"], u=a["url"], c=a["cat"]["name"], d=a["description"], i=a["image"],
                      m=a["minutes"]) for a in self.articles]
        self.write("search-index.json", json.dumps(index, ensure_ascii=False, separators=(",", ":")))

        sm = ['<?xml version="1.0" encoding="UTF-8"?>',
              '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
        for path, d in urls:
            sm.append("<url><loc>%s</loc><lastmod>%s</lastmod></url>" % (esc(self.abs(path)), d.isoformat()))
        sm.append("</urlset>")
        self.write("sitemap.xml", "\n".join(sm) + "\n")
        pub = re.sub(r"[^a-z0-9-]", "", str(self.s.get("adsense_publisher_id", "")).strip().lower())
        if pub.startswith("ca-"):
            pub = pub[3:]
        if pub.startswith("pub-"):
            self.write("ads.txt", "google.com, %s, DIRECT, f08c47fec0942fa0\n" % pub)
        self.write("robots.txt", "User-agent: *\nAllow: /\nDisallow: /admin/\nDisallow: /search/\n\nSitemap: %s/sitemap.xml\n" % self.s["site_url"])
        print("Built %d articles, %d category pages, %d info pages -> %s" % (
            len(self.articles), len(CATEGORIES), len(PAGES), DIST))


if __name__ == "__main__":
    try:
        Site().build()
    except Exception as exc:  # make failures obvious in the Cloudflare build log
        print("BUILD FAILED:", exc)
        raise
