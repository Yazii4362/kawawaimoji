#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""index.template.html에 데이터·큐레이션 카드·hreflang을 채워 index.html을 만든다.
(다국어 페이지·카테고리·가이드 페이지 생성은 make_pages.py에서 이어서 처리한다.)"""
import html
import importlib.util
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
SITE = "https://kawawaimoji.vercel.app"


def load_data_module():
    spec = importlib.util.spec_from_file_location("make_data", os.path.join(BASE, "make_data.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def esc(s):
    return html.escape(str(s), quote=True)


def read_data_js():
    txt = open(os.path.join(ROOT, "data.js"), encoding="utf-8").read()
    body = txt[txt.index("{"): txt.rindex("}") + 1]
    return json.loads(body)


def cell_html(item, type_):
    fav_btn = (
        '<button class="cell__fav" type="button" data-fav-btn data-type="%s" data-c="%s" data-text="%s" '
        'aria-pressed="false" aria-label="%s 즐겨찾기 추가" title="즐겨찾기">'
        '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 21.2c-.4 0-.8-.14-1.1-.4C6.2 16.6 2.6 13.3 2.6 9.2 2.6 6 5.1 3.6 8.1 3.6c1.6 0 3 .72 3.9 1.94.9-1.22 2.3-1.94 3.9-1.94 3 0 5.5 2.4 5.5 5.6 0 4.1-3.6 7.4-8.3 11.6-.3.26-.7.4-1.1.4z"/></svg></button>'
        % (type_, esc(item["c"]), esc(item["t"]), esc(item["t"]))
    )
    long_cls = " card--long" if len(item["t"]) > 22 else ""
    wide_cls = " cell--wide" if len(item["t"]) >= 13 else ""
    sym_cls = " card--sym" if type_ == "s" else ""
    rare = (
        '<span class="card__rare" title="일부 기기에서 네모(□)로 보일 수 있어요">일부 기기</span>'
        if item.get("rare")
        else ""
    )
    card = (
        '<button class="card%s%s" type="button" data-copy="%s" data-type="%s" data-c="%s" '
        'aria-label="%s 복사하기" title="눌러서 복사">'
        '<span class="card__t">%s</span>%s</button>'
        % (long_cls, sym_cls, esc(item["t"]), type_, esc(item["c"]), esc(item["t"]), esc(item["t"]), rare)
    )
    return '<div class="cell%s">%s%s</div>' % (wide_cls, card, fav_btn)


def curate_cards(groups):
    out = []
    for g in groups:
        pills = "".join(
            '<button class="pill-copy" type="button" data-copy="%s" data-type="k" data-label="%s">%s</button>'
            % (esc(it), esc(it), esc(it))
            for it in g["items"]
        )
        out.append(
            '        <article class="curate__card" id="curate-%s">\n'
            '          <div class="curate__head">\n'
            '            <span class="curate__emoji" aria-hidden="true">%s</span>\n'
            '            <div>\n'
            '              <h3 class="curate__title">%s <span class="curate__badge">%s</span></h3>\n'
            '              <p class="curate__sub">%s</p>\n'
            '            </div>\n'
            '          </div>\n'
            '          <div class="curate__pills">%s</div>\n'
            '        </article>' % (g["id"], g["emoji"], esc(g["title"]), esc(g["badge"]), esc(g["sub"]), pills)
        )
    return "\n".join(out)


def hreflang_links(lang):
    ko = SITE + "/"
    en = SITE + "/en"
    ja = SITE + "/ja"
    rows = [
        ('ko', ko), ('en', en), ('ja', ja), ('x-default', ko),
    ]
    return "\n".join('<link rel="alternate" hreflang="%s" href="%s">' % (k, u) for k, u in rows)


def build_main_ko(data, m):
    cats = [cid for cid, _ in m.CATEGORIES]
    kaomoji = data["kaomoji"]
    symbols = data["symbols"]
    pop = [x for x in kaomoji if x.get("p")]
    pop.sort(key=lambda x: x["p"])
    popular_grid = "\n".join(cell_html(x, "k") for x in pop)

    labels = dict(m.CATEGORIES)
    grouped = []
    for cid in cats:
        items = [t.strip() for t, _ in m.KAOMOJI[cid]]
        grouped.append("[" + labels[cid] + "]")
        for i in range(0, len(items), 8):
            grouped.append("  ".join(items[i: i + 8]))
    noscript = "\n".join(grouped)

    tpl = open(os.path.join(BASE, "index.template.html"), encoding="utf-8").read()
    repl = {
        "[[HREFLANG]]": hreflang_links("ko"),
        "[[KAO_COUNT]]": str(len(kaomoji)),
        "[[SYM_COUNT]]": str(len(symbols)),
        "[[CAT_COUNT]]": str(len(cats)),
        "[[POP_COUNT]]": str(len(pop)),
        "[[POPULAR_GRID]]": popular_grid,
        "[[FEATURED_CARDS]]": curate_cards(data["featured"]),
        "[[SEASON_CARDS]]": curate_cards(data["season"]),
        "[[NOSCRIPT_LIST]]": esc(noscript),
    }
    for k, v in repl.items():
        tpl = tpl.replace(k, v)
    if "[[" in tpl:
        left = tpl[tpl.index("[[") : tpl.index("[[") + 60]
        raise SystemExit("unreplaced token: " + left)
    with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as f:
        f.write(tpl)
    print("index.html written:", len(kaomoji), "kaomoji,", len(symbols), "symbols,", len(pop), "popular")
    return tpl


def main():
    m = load_data_module()
    m.main()  # data.js 재생성
    data = read_data_js()
    ko_html = build_main_ko(data, m)
    try:
        import make_pages
        make_pages.build_all(data, m, ko_html)
    except ImportError:
        print("make_pages not found - skip sub pages")


if __name__ == "__main__":
    main()
