#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""카와와이모지 로컬 검증: 콘솔 에러·복사·검색·카테고리·즐겨찾기·최근 복사·도구·광고 슬롯·가로 스크롤 + 스크린샷."""
import http.server
import json
import os
import socketserver
import sys
import threading

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = os.path.join(ROOT, "shots")
os.makedirs(SHOTS, exist_ok=True)


def serve(directory):
    class Handler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *a, **kw):
            super().__init__(*a, directory=directory, **kw)

        def log_message(self, *a):
            pass

    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def clipboard(page):
    return page.evaluate("navigator.clipboard.readText()")


def run(base_url):
    report = {"url": base_url, "errors": [], "page_errors": [], "failed": [], "checks": {}, "shots": []}
    ok = True
    pref = "live" if "vercel.app" in base_url else "local"

    def check(name, cond, extra=""):
        nonlocal ok
        report["checks"][name] = {"ok": bool(cond), "extra": extra}
        if not cond:
            ok = False
            print("FAIL:", name, extra)
        else:
            print("PASS:", name, extra)

    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for label, vw, vh, mobile in (("mobile", 390, 844, True), ("desktop", 1440, 900, False)):
            ctx = browser.new_context(
                viewport={"width": vw, "height": vh},
                device_scale_factor=2 if mobile else 1,
                is_mobile=mobile,
                has_touch=mobile,
                locale="ko-KR",
                permissions=["clipboard-read", "clipboard-write"],
            )
            page = ctx.new_page()
            page.on("console", lambda m, l=label: report["errors"].append(f"{l}: {m.text[:200]}") if m.type == "error" else None)
            page.on("pageerror", lambda e, l=label: report["page_errors"].append(f"{l}: {str(e)[:200]}"))
            page.on("requestfailed", lambda r, l=label: report["failed"].append(f"{l}: {r.url[:140]} :: {r.failure}"))

            page.goto(base_url, wait_until="load", timeout=45000)
            page.wait_for_timeout(1200)

            # 1) 기본 렌더
            check(f"{label}:title", "카와와이모지" in page.title(), page.title())
            check(f"{label}:h1-sr", "카와와이모지" in (page.locator("h1").text_content() or ""), (page.locator("h1").text_content() or "")[:40])
            check(f"{label}:hero-removed", page.locator(".hero__eyebrow, .hero__title, .hero__sub, .hero__stats").count() == 0)
            hero_box = page.locator(".hero").bounding_box()
            check(f"{label}:hero-compact", hero_box and hero_box["height"] <= (200 if mobile else 260), f"h={round(hero_box['height']) if hero_box else None}")
            check(f"{label}:hero-quick=8", page.locator(".hero__quick .tag-btn").count() == 8, f"n={page.locator('.hero__quick .tag-btn').count()}")
            check(f"{label}:hero-mascot", page.locator(".hero__wawa").is_visible() and page.locator(".hero__bubble").is_visible())
            pop_cells = page.locator("#kaomojiGrid .cell").count()
            sym_cells = page.locator("#symbolGrid .cell").count()
            check(f"{label}:popular-initial", pop_cells == 36, f"cells={pop_cells}")
            check(f"{label}:symbols-initial", sym_cells == 36, f"cells={sym_cells}")
            cols = page.evaluate("getComputedStyle(document.querySelector('#kaomojiGrid')).gridTemplateColumns.split(' ').length")
            check(f"{label}:grid-cols", (cols == 3) if mobile else (cols >= 4), f"cols={cols}")
            if mobile:
                fc = page.locator("#kaomojiGrid .card").first.bounding_box()
                check(f"{label}:grid-above-fold", bool(fc and fc["y"] < 844), f"y={round(fc['y']) if fc else None}")
            check(f"{label}:featured-cards=4", page.locator("#featured .curate__card").count() == 4, f"n={page.locator('#featured .curate__card').count()}")
            check(f"{label}:season-cards=4", page.locator("#season .curate__card").count() == 4, f"n={page.locator('#season .curate__card').count()}")
            check(f"{label}:curate-pills=8", page.locator("#featured .curate__card").first.locator(".pill-copy").count() == 8)
            check(f"{label}:lang-switch", page.locator(".lang-switch__menu a").count() == 3 and "KO" in page.inner_text(".lang-switch summary"), page.inner_text(".lang-switch summary"))
            check(f"{label}:explore-links", page.locator("#explore .explore__link").count() >= 12, f"n={page.locator('#explore .explore__link').count()}")

            # 2) 광고 슬롯 3개
            ads = page.locator(".ad-slot")
            check(f"{label}:ad-slots=3", ads.count() == 3, f"count={ads.count()}")
            for key in ("top", "mid", "bottom"):
                box = page.locator(f'.ad-slot[data-slot="{key}"]').bounding_box()
                vis = page.locator(f'.ad-slot[data-slot="{key}"]').is_visible()
                check(f"{label}:ad-{key}-visible", vis and box and box["height"] >= (90 if mobile else 100), f"h={round(box['height']) if box else None}")
            check(f"{label}:ad-ins-client", page.locator('.ad-slot ins.adsbygoogle[data-ad-client="ca-pub-3376087818534224"]').count() == 3)

            # 앵커 이동 시 고정 바에 제목이 가리지 않는지
            page.evaluate("document.documentElement.style.scrollBehavior = 'auto'; location.hash = '#tools'")
            page.wait_for_timeout(700)
            tb = page.locator("#tools").bounding_box()
            fb = page.locator("#filterbar").bounding_box()
            check(f"{label}:anchor-not-covered", bool(tb and fb and tb["y"] >= fb["y"] + fb["height"] - 6), f"tools_y={round(tb['y']) if tb else None} bar_bottom={round(fb['y'] + fb['height']) if fb else None}")
            page.evaluate("history.replaceState(null, '', location.pathname); document.documentElement.style.scrollBehavior = ''; window.scrollTo(0, 0)")
            page.wait_for_timeout(400)

            # 첫 화면(인터랙션 전) 스크린샷
            p_top = os.path.join(SHOTS, f"{pref}-{label}-hero.png")
            page.screenshot(path=p_top)
            report["shots"].append(p_top)
            p_full = os.path.join(SHOTS, f"{pref}-{label}-full.png")
            page.screenshot(path=p_full, full_page=True)
            report["shots"].append(p_full)

            # 3) 첫 카드 클릭 → 복사 + 토스트 + 최근 복사
            first = page.locator("#kaomojiGrid .card").first
            first_text = first.get_attribute("data-copy")
            first.click()
            page.wait_for_timeout(250)
            check(f"{label}:copy-clipboard", clipboard(page) == first_text, f"clip={clipboard(page)[:30]!r}")
            check(f"{label}:toast-on", page.locator("#toast.is-on").count() == 1, page.inner_text("#toast"))
            check(f"{label}:toast-text", page.inner_text("#toastText") == first_text, page.inner_text("#toastText"))
            check(f"{label}:card-copied", first.evaluate("el => el.classList.contains('is-copied')"))
            check(f"{label}:recent-visible", page.locator("#recentBar").is_visible() and page.locator("#recentList .recent__item").count() == 1)

            # 4) 즐겨찾기
            page.locator("#kaomojiGrid .cell__fav").first.click()
            page.wait_for_timeout(150)
            check(f"{label}:fav-count", page.inner_text("#favCount") == "1", page.inner_text("#favCount"))
            check(f"{label}:fav-on", page.locator("#kaomojiGrid .cell__fav").first.evaluate("el => el.classList.contains('is-on')"))
            page.locator('#catChips [data-cat="fav"]').click()
            page.wait_for_timeout(200)
            check(f"{label}:fav-view", page.locator("#favSection").is_visible() and page.locator("#favGrid .cell").count() == 1 and page.locator("#kaomoji").is_hidden())
            fav_text = page.locator("#favGrid .card").first.get_attribute("data-copy")
            check(f"{label}:fav-text", fav_text == first_text, f"{fav_text!r}")
            page.screenshot(path=os.path.join(SHOTS, f"{pref}-{label}-favorites.png"))

            # 5) 카테고리: 고양이
            page.locator('#catChips [data-cat="cat"]').click()
            page.wait_for_timeout(200)
            check(f"{label}:cat-view", page.locator("#kaomoji").is_visible() and page.locator("#favSection").is_hidden())
            cat_cells = page.locator("#kaomojiGrid .cell").count()
            check(f"{label}:cat-count", cat_cells == 36, f"cells={cat_cells}")
            check(f"{label}:cat-title", "고양이" in page.inner_text("#kaomojiTitle"), page.inner_text("#kaomojiTitle"))

            # 6) 전체 + 더 보기
            page.locator('#catChips [data-cat="all"]').click()
            page.wait_for_timeout(200)
            all_cells = page.locator("#kaomojiGrid .cell").count()
            check(f"{label}:all-page1", all_cells == 48, f"cells={all_cells}")
            page.locator("#moreKaomoji").click()
            page.wait_for_timeout(200)
            check(f"{label}:all-more", page.locator("#kaomojiGrid .cell").count() == 96, f"cells={page.locator('#kaomojiGrid .cell').count()}")

            # 7) 특수문자 카테고리
            page.locator('#symChips [data-symcat="divider"]').click()
            page.wait_for_timeout(200)
            check(f"{label}:sym-divider", page.locator("#symbolGrid .cell").count() == 35, f"cells={page.locator('#symbolGrid .cell').count()}")
            check(f"{label}:sym-title", "구분선" in page.inner_text("#symbolTitle"), page.inner_text("#symbolTitle"))

            # 8) 검색
            page.fill("#searchInput", "고양이")
            page.wait_for_timeout(350)
            check(f"{label}:search-visible", page.locator("#searchResults").is_visible() and page.locator("#kaomoji").is_hidden())
            res_n = page.locator("#searchGrid .cell").count()
            check(f"{label}:search-cat-hits", res_n >= 36, f"hits={res_n}")
            page.fill("#searchInput", "구분선")
            page.wait_for_timeout(350)
            res2 = page.locator("#searchGrid .cell").count()
            check(f"{label}:search-symbol-hits", res2 >= 35, f"hits={res2}")
            page.fill("#searchInput", "zzzz없는말")
            page.wait_for_timeout(350)
            check(f"{label}:search-empty", page.locator("#searchEmpty").is_visible(), "")
            page.locator("#searchClear").click()
            page.wait_for_timeout(300)
            check(f"{label}:search-cleared", page.locator("#searchResults").is_hidden() and page.locator("#kaomoji").is_visible())

            # 9) 인기 검색어 칩
            page.locator('.tag-btn[data-tag="하트"]').click()
            page.wait_for_timeout(400)
            check(f"{label}:tag-search", page.locator("#searchResults").is_visible() and page.locator("#searchGrid .cell").count() > 20)
            page.locator("#searchGrid .card").first.click()
            page.wait_for_timeout(250)
            check(f"{label}:search-card-copy", page.inner_text("#toast.is-on #toastText") == page.locator("#searchGrid .card").first.get_attribute("data-copy"))
            page.locator("#searchClear").click()
            page.wait_for_timeout(250)

            # 9-2) 추천 카드 알약 복사
            pill = page.locator("#featured .pill-copy").first
            pill.scroll_into_view_if_needed()
            pill_val = pill.get_attribute("data-copy")
            pill.click()
            page.wait_for_timeout(250)
            check(f"{label}:pill-copy", clipboard(page) == pill_val and page.inner_text("#toastText") == pill_val, repr(clipboard(page))[:40])
            page.evaluate("window.scrollTo(0, 0)")
            page.wait_for_timeout(200)

            # 10) 도구: 투명 공백
            blank_btn = page.locator("#blankList .btn").first
            blank_btn.scroll_into_view_if_needed()
            blank_btn.click()
            page.wait_for_timeout(250)
            check(f"{label}:blank-copy", clipboard(page) == "\u2800", repr(clipboard(page)))
            check(f"{label}:blank-toast", page.inner_text("#toastText") == "투명 공백 한 글자", page.inner_text("#toastText"))
            check(f"{label}:blank-rows", page.locator("#blankList .blank").count() == 5)

            # 11) 바이오 꾸미기
            page.fill("#bioInput", "예지")
            page.wait_for_timeout(200)
            check(f"{label}:bio-count", page.locator("#bioList .bio-item").count() == 18, f"n={page.locator('#bioList .bio-item').count()}")
            bio_first = page.locator("#bioList .bio-item").first
            bio_text = bio_first.locator(".bio-item__t").inner_text()
            check(f"{label}:bio-preview", "예지" in bio_text and "✦" in bio_text, bio_text)
            bio_first.click()
            page.wait_for_timeout(250)
            check(f"{label}:bio-copy", clipboard(page) == bio_text, repr(clipboard(page)))

            # 12) 최근 복사 2개 이상
            check(f"{label}:recent-2", page.locator("#recentList .recent__item").count() >= 2, f"n={page.locator('#recentList .recent__item').count()}")

            # 13) FAQ 6개 · 가이드 8개 · JSON-LD
            check(f"{label}:faq=6", page.locator("#faq details").count() == 6)
            check(f"{label}:guide=8", page.locator("#guide .guide__item").count() == 8)
            ld = page.evaluate("Array.from(document.querySelectorAll('script[type=\"application/ld+json\"]')).map(s => JSON.parse(s.textContent)['@type'])")
            check(f"{label}:jsonld", ld == ["WebApplication", "WebSite", "FAQPage"], str(ld))
            faq_ld = page.evaluate("JSON.parse(document.querySelectorAll('script[type=\"application/ld+json\"]')[2].textContent).mainEntity.length")
            check(f"{label}:faq-ld=6", faq_ld == 6, str(faq_ld))

            # 14) 가로 스크롤 없음
            sw = page.evaluate("() => ({sw: document.documentElement.scrollWidth, iw: window.innerWidth})")
            check(f"{label}:no-h-overflow", sw["sw"] <= sw["iw"] + 1, str(sw))

            # 인터랙션 후 스크린샷
            page.evaluate("window.scrollTo(0, 0)")
            page.wait_for_timeout(300)
            p_after = os.path.join(SHOTS, f"{pref}-{label}-after.png")
            page.screenshot(path=p_after)
            report["shots"].append(p_after)

            # 섹션별(데스크탑만)
            if label == "desktop":
                for sel, nm in (("#kaomoji", "kaomoji"), ("#symbols", "symbols"), ("#tools", "tools"), ("#guide", "guide"), ("#faq", "faq")):
                    page.locator(sel).scroll_into_view_if_needed()
                    page.wait_for_timeout(250)
                    p = os.path.join(SHOTS, f"{pref}-desktop-{nm}.png")
                    page.screenshot(path=p)
                    report["shots"].append(p)

            ctx.close()
        browser.close()

    report["ok"] = ok
    return report


if __name__ == "__main__":
    httpd = serve(ROOT)
    port = httpd.server_address[1]
    url = sys.argv[1] if len(sys.argv) > 1 else f"http://127.0.0.1:{port}/"
    rep = run(url)
    httpd.shutdown()
    with open(os.path.join(ROOT, "build", "verify-report.json"), "w", encoding="utf-8") as f:
        json.dump(rep, f, ensure_ascii=False, indent=1)
    print("\nconsole errors:", len(rep["errors"]), rep["errors"][:6])
    print("page errors:", len(rep["page_errors"]), rep["page_errors"][:6])
    print("failed requests:", len(rep["failed"]), rep["failed"][:6])
    print("OK" if rep["ok"] else "SOME CHECKS FAILED")
    sys.exit(0 if rep["ok"] else 1)
