#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""전 페이지 SEO·링크 검증: 고유 title/description/canonical/OG/Twitter/JSON-LD, 내부 링크 200, sitemap 등록 여부.
사용법: python3 build/verify_links.py             (로컬 파일 + 로컬 서버)
        python3 build/verify_links.py --live      (라이브 https://kawawaimoji.vercel.app)
"""
import glob
import http.server
import json
import os
import re
import socketserver
import sys
import threading
import urllib.request

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
SITE = "https://kawawaimoji.vercel.app"


def find_pages():
    pages = []
    for p in ["index.html", "about.html", "privacy.html", "terms.html", "contact.html"]:
        if os.path.exists(os.path.join(ROOT, p)):
            pages.append(p)
    for p in ["en/index.html", "ja/index.html"]:
        if os.path.exists(os.path.join(ROOT, p)):
            pages.append(p)
    for d in ("category", "guide"):
        for fp in sorted(glob.glob(os.path.join(ROOT, d, "*.html"))):
            pages.append(os.path.relpath(fp, ROOT).replace(os.sep, "/"))
    return pages


def url_path_of(rel):
    if rel == "index.html":
        return "/"
    if rel.endswith("/index.html"):
        return "/" + rel[: -len("/index.html")]
    return "/" + rel


def file_of(url_path):
    path = url_path.split("#")[0].split("?")[0]
    if path in ("", "/"):
        return "index.html"
    if not path.startswith("/"):
        return None
    rel = path.lstrip("/")
    if rel.endswith("/"):
        rel += "index.html"
    cand = os.path.join(ROOT, rel)
    if os.path.isdir(cand):
        cand = os.path.join(cand, "index.html")
    if not os.path.exists(cand) and os.path.exists(cand + ".html"):
        cand += ".html"
    if not os.path.exists(cand) and os.path.exists(os.path.join(ROOT, rel, "index.html")):
        cand = os.path.join(ROOT, rel, "index.html")
    return os.path.relpath(cand, ROOT).replace(os.sep, "/") if os.path.exists(cand) else None


def attr(html_text, pattern):
    m = re.search(pattern, html_text, re.I | re.S)
    return m.group(1).strip() if m else ""


def check_page(rel):
    fp = os.path.join(ROOT, rel)
    t = open(fp, encoding="utf-8").read()
    url_path = url_path_of(rel)
    r = {"file": rel, "url": url_path, "issues": []}
    r["title"] = attr(t, r"<title>(.*?)</title>")
    r["desc"] = attr(t, r'<meta name="description" content="([^"]*)"')
    r["keywords"] = attr(t, r'<meta name="keywords" content="([^"]*)"')
    r["canonical"] = attr(t, r'<link rel="canonical" href="([^"]*)"')
    r["og_title"] = attr(t, r'<meta property="og:title" content="([^"]*)"')
    r["og_desc"] = attr(t, r'<meta property="og:description" content="([^"]*)"')
    r["og_url"] = attr(t, r'<meta property="og:url" content="([^"]*)"')
    r["og_image"] = attr(t, r'<meta property="og:image" content="([^"]*)"')
    r["twitter"] = attr(t, r'<meta name="twitter:card" content="([^"]*)"')
    lds = re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, re.S)
    r["jsonld_types"] = []
    for raw in lds:
        try:
            obj = json.loads(raw)
            r["jsonld_types"].append(obj.get("@type"))
        except Exception as e:
            r["issues"].append("JSON-LD parse error: " + str(e)[:80])
    r["h1"] = re.findall(r"<h1[^>]*>(.*?)</h1>", t, re.S)
    r["text_len"] = len(re.sub(r"<[^>]+>", "", t))

    for key in ("title", "desc", "keywords", "canonical", "og_title", "og_desc", "og_url", "og_image", "twitter"):
        if not r[key]:
            r["issues"].append("missing " + key)
    if r["canonical"] and r["canonical"] != SITE + url_path:
        r["issues"].append("canonical mismatch: " + r["canonical"])
    if r["og_url"] and r["og_url"] != SITE + url_path:
        r["issues"].append("og:url mismatch: " + r["og_url"])
    if r["og_image"] and not r["og_image"].startswith("http"):
        r["issues"].append("og:image not absolute")
    if len(r["h1"]) != 1:
        r["issues"].append("h1 count=%d" % len(r["h1"]))
    if rel != "index.html":
        if "BreadcrumbList" not in r["jsonld_types"]:
            r["issues"].append("no BreadcrumbList JSON-LD")
        if not any(x in r["jsonld_types"] for x in ("CollectionPage", "FAQPage", "HowTo", "WebApplication", "AboutPage", "WebPage", "ContactPage")):
            r["issues"].append("no page-type JSON-LD")
    if rel in ("en/index.html", "ja/index.html"):
        for hl in ("ko", "en", "ja", "x-default"):
            if ('hreflang="%s"' % hl) not in t:
                r["issues"].append("missing hreflang " + hl)
    if rel == "index.html":
        for hl in ("ko", "en", "ja", "x-default"):
            if ('hreflang="%s"' % hl) not in t:
                r["issues"].append("missing hreflang " + hl)

    # internal links
    links = []
    for m in re.finditer(r'(?:href|src)="([^"]+)"', t):
        h = m.group(1)
        if h.startswith("#") or h.startswith("mailto:") or h.startswith("tel:") or h.startswith("javascript:"):
            continue
        if h.startswith("http"):
            if h.startswith(SITE):
                h = h[len(SITE):] or "/"
            else:
                continue
        links.append(h)
    r["internal_links"] = sorted(set(links))
    for h in r["internal_links"]:
        if file_of(h) is None:
            r["issues"].append("broken internal link: " + h)
    return r


def main():
    live = "--live" in sys.argv
    base = "http://127.0.0.1:0"
    httpd = None
    if not live:
        class H(http.server.SimpleHTTPRequestHandler):
            def __init__(self, *a, **kw):
                super().__init__(*a, directory=ROOT, **kw)

            def log_message(self, *a):
                pass

        socketserver.TCPServer.allow_reuse_address = True
        httpd = socketserver.TCPServer(("127.0.0.1", 0), H)
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        base = "http://127.0.0.1:%d" % httpd.server_address[1]

    pages = find_pages()
    reports = [check_page(p) for p in pages]

    # uniqueness
    titles = {}
    descs = {}
    for r in reports:
        titles.setdefault(r["title"], []).append(r["file"])
        descs.setdefault(r["desc"], []).append(r["file"])
    for t, fs in titles.items():
        if len(fs) > 1:
            for r in reports:
                if r["file"] in fs:
                    r["issues"].append("duplicate title: " + ", ".join(fs))
    for d, fs in descs.items():
        if len(fs) > 1:
            for r in reports:
                if r["file"] in fs:
                    r["issues"].append("duplicate description: " + ", ".join(fs))

    # sitemap coverage
    sm = open(os.path.join(ROOT, "sitemap.xml"), encoding="utf-8").read()
    sm_locs = re.findall(r"<loc>([^<]+)</loc>", sm)
    sm_paths = set(u.replace(SITE, "") or "/" for u in sm_locs)
    for r in reports:
        if r["url"] not in sm_paths:
            r["issues"].append("not in sitemap")
    for p in sm_paths:
        if file_of(p) is None:
            reports.append({"file": "(sitemap)", "url": p, "issues": ["sitemap URL has no file"]})

    # HTTP status for all pages & sitemap URLs
    http_results = {}
    urls = sorted(set([r["url"] for r in reports if r["file"] != "(sitemap)"] + list(sm_paths)))
    for u in urls:
        full = (SITE if live else base) + u
        if live:
            full = full + ("/" if u == "/" else "")
        try:
            req = urllib.request.Request(full, method="GET", headers={"User-Agent": "kawawaimoji-verify"})
            with urllib.request.urlopen(req, timeout=25) as resp:
                http_results[u] = resp.status
        except Exception as e:
            http_results[u] = getattr(e, "code", str(e)[:60])

    failed = 0
    for r in reports:
        if r["issues"]:
            failed += 1
            print("ISSUE", r["file"], "->", "; ".join(r["issues"][:5]))
    bad_http = {u: s for u, s in http_results.items() if s != 200}
    for u, s in bad_http.items():
        print("HTTP", s, u)
    print("\npages:", len([r for r in reports if r["file"] != "(sitemap)"]), "| sitemap urls:", len(sm_locs), "| http checked:", len(http_results), "| bad http:", len(bad_http), "| pages with issues:", failed)
    rep = {"mode": "live" if live else "local", "pages": len(pages), "sitemap_urls": len(sm_locs), "http": http_results, "issues": {r["file"]: r["issues"] for r in reports if r["issues"]}, "details": reports}
    with open(os.path.join(BASE, "verify-links-report.json"), "w", encoding="utf-8") as f:
        json.dump(rep, f, ensure_ascii=False, indent=1)
    if httpd:
        httpd.shutdown()
    ok = failed == 0 and not bad_http
    print("OK" if ok else "LINK/SEO CHECKS FAILED")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
