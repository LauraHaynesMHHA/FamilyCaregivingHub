#!/usr/bin/env python3
"""Make a plain HTML page for each article, so search engines can find them.

index.html stays the one place to write articles (the ARTICLES list). After
adding or editing an article there, run this from the top of the repository:

    python3 tools/build_article_pages.py

It rewrites articles/ (one folder per article plus an articles list page) and
sitemap.xml. Commit the results along with index.html.

    python3 tools/build_article_pages.py --check

only reports whether those files are out of date. The deploy runs it this way
and shows a warning, without stopping the deploy, when they are.

If the site moves to its own domain, change BASE below and the address in the
<head> of index.html, then run the script again.
"""
import html
import json
import os
import re
import sys

BASE = "https://laurahaynesmhha.github.io/FamilyCaregivingHub/"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "Family Caregiver Hub"
PUBLISHER = "Michigan Foundation for Home Care"


def between(text, start, end, include=True):
    i = text.index(start)
    j = text.index(end, i) + len(end)
    return text[i:j] if include else text[i + len(start):j - len(end)]


def read_site():
    src = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    data = between(src, "const ARTICLES = ", "];")[len("const ARTICLES = "):-1]
    articles = json.loads(data)
    date = re.search(r'const ARTICLES_DATE = "([^"]*)"', src).group(1)
    return {
        "src": src,
        "articles": articles,
        "date": date,
        # fonts, the theme script that runs before paint, and all the styles
        "head": between(src, '<link rel="preconnect"', "</style>"),
        "header": between(src, '<header class="site-head">', "</header>"),
        "footer": between(src, '<footer class="site-foot">', "</footer>"),
        # theme switch and text reveal
        "script": between(src, "<script>\n(function(){\n  var root=document.documentElement", "</script>"),
    }


def fix_links(text, up, here="articles"):
    """Point the one-page app's #links at real addresses, `up` levels down."""
    home = "../" * up

    def sub(m):
        target = m.group(2)
        if target.startswith("read/"):
            slug = target[5:]
            url = ("../" + slug + "/") if here == "article" else (slug + "/")
            return m.group(1) + url + '"'
        if target in ("main",):
            return m.group(0)
        if target == "home":
            return m.group(1) + (home or "./") + '"'
        if target == "articles":
            return m.group(1) + ("../" if here == "article" else "./") + '"'
        return m.group(1) + home + "#" + target + '"'

    return re.sub(r'(href=")#([^"]*)"', sub, text)


def page(site, *, up, here, title, desc, url, og_type, ld, main):
    e = html.escape
    header = fix_links(site["header"], up, here).replace(
        f'href="{"../" if here == "article" else "./"}" data-nav="articles"',
        f'href="{"../" if here == "article" else "./"}" data-nav="articles" aria-current="page"')
    footer = fix_links(site["footer"], up, here)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="icon" href="{'../' * up}favicon.svg" type="image/svg+xml">
<link rel="canonical" href="{url}">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="{SITE}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="en_US">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#2F6A68">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
{site["head"]}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{header}
<main id="main">
{main}
</main>
{footer}
{site["script"]}
</body>
</html>
"""


def article_page(site, a):
    e = html.escape
    url = f"{BASE}articles/{a['slug']}/"
    rel = "".join(f'<li><a href="{href}">{e(label)}</a></li>' for label, href in a.get("related", []))
    body = f"""<div class="view">
  <div class="wrap narrow">
    <p class="back"><a class="back-link" href="#articles">All articles</a></p>
    <article class="article">
    <p class="art-meta" style="margin-bottom:.5rem">{e(a['topic'])} · {a['mins']} min read</p>
    <h1>{e(a['title'])}</h1>
    <p class="dek">{e(a['dek'])}</p>
    {a['body']}
    {f'<aside class="art-related"><h2>Keep reading</h2><ul>{rel}</ul></aside>' if rel else ''}
    <p class="art-note">Published {e(site['date'])} by the Family Caregiver Hub. This article offers general information, not medical, legal, or financial advice. Program rules change, so confirm details with the program, insurer, or provider.</p>
    </article>
  </div>
</div>"""
    ld = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": a["title"],
        "description": a["dek"],
        "articleSection": a["topic"],
        "url": url,
        "mainEntityOfPage": url,
        "image": BASE + "og-image.png",
        "inLanguage": "en-US",
        "author": {"@type": "Organization", "name": PUBLISHER},
        "publisher": {"@type": "Organization", "name": PUBLISHER},
        "isPartOf": {"@type": "WebSite", "name": SITE, "url": BASE},
    }
    return page(site, up=2, here="article", title=f"{a['title']} | {SITE}", desc=a["dek"],
                url=url, og_type="article", ld=ld, main=fix_links(body, 2, "article"))


def list_page(site):
    e = html.escape
    cards = "".join(
        f'<a class="art-card" href="{a["slug"]}/"><p class="art-meta">{e(a["topic"])} · {a["mins"]} min read</p>'
        f'<h3>{e(a["title"])}</h3><p class="dek">{e(a["dek"])}</p></a>'
        for a in site["articles"])
    desc = "Practical, plain-language reading for families caring for someone at home in Michigan."
    body = f"""<div class="view">
  <div class="wrap">
    <h1>Articles for families</h1>
    <p class="lede">{desc}</p>
    <div class="art-list">{cards}</div>
  </div>
</div>"""
    ld = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": "Articles for families",
        "description": desc,
        "url": BASE + "articles/",
        "isPartOf": {"@type": "WebSite", "name": SITE, "url": BASE},
        "publisher": {"@type": "Organization", "name": PUBLISHER},
    }
    return page(site, up=1, here="articles", title=f"Articles for Michigan family caregivers | {SITE}",
                desc=desc, url=BASE + "articles/", og_type="website", ld=ld, main=fix_links(body, 1, "articles"))


def sitemap(site):
    urls = [BASE, BASE + "articles/"]
    urls += [f"{BASE}articles/{a['slug']}/" for a in site["articles"]]
    pdfs = sorted(f for f in os.listdir(os.path.join(ROOT, "pdfs")) if f.lower().endswith(".pdf"))
    urls += [BASE + "pdfs/" + f for f in pdfs]
    rows = "".join(f"  <url><loc>{html.escape(u)}</loc></url>\n" for u in urls)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + rows + "</urlset>\n")


def wanted(site):
    files = {"articles/index.html": list_page(site), "sitemap.xml": sitemap(site)}
    for a in site["articles"]:
        files[f"articles/{a['slug']}/index.html"] = article_page(site, a)
    return files


def main():
    check = "--check" in sys.argv[1:]
    site = read_site()
    files = wanted(site)
    adir = os.path.join(ROOT, "articles")
    existing = set()
    if os.path.isdir(adir):
        for d, _, names in os.walk(adir):
            for n in names:
                existing.add(os.path.relpath(os.path.join(d, n), ROOT).replace(os.sep, "/"))
    stale = sorted(f for f in existing if f not in files)
    changed = []
    for rel, text in files.items():
        path = os.path.join(ROOT, rel)
        old = open(path, encoding="utf-8").read() if os.path.exists(path) else None
        if old != text:
            changed.append(rel)
            if not check:
                os.makedirs(os.path.dirname(path) or ROOT, exist_ok=True)
                with open(path, "w", encoding="utf-8") as f:
                    f.write(text)
    if not check:
        for rel in stale:
            os.remove(os.path.join(ROOT, rel))
            try:
                os.rmdir(os.path.dirname(os.path.join(ROOT, rel)))
            except OSError:
                pass
    todo = changed + [f + " (no longer an article)" for f in stale]
    if check:
        if todo:
            print("Out of date: " + ", ".join(todo))
            sys.exit(1)
        print("Article pages are up to date.")
    else:
        print(f"Wrote {len(changed)} file(s), removed {len(stale)}." if todo else "Nothing to change.")


if __name__ == "__main__":
    main()
