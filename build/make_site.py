#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""index.template.html에 데이터 개수·인기 카오모지 그리드·noscript 목록을 채워 index.html을 만든다."""
import html
import importlib.util
import os

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)


def load_data_module():
    spec = importlib.util.spec_from_file_location("make_data", os.path.join(BASE, "make_data.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def esc(s):
    return html.escape(str(s), quote=True)


def cell_html(item, type_):
    fav_btn = (
        '<button class="cell__fav" type="button" data-fav-btn data-type="%s" data-c="%s" data-text="%s" '
        'aria-pressed="false" aria-label="%s 즐겨찾기 추가" title="즐겨찾기">'
        '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 21.2c-.4 0-.8-.14-1.1-.4C6.2 16.6 2.6 13.3 2.6 9.2 2.6 6 5.1 3.6 8.1 3.6c1.6 0 3 .72 3.9 1.94.9-1.22 2.3-1.94 3.9-1.94 3 0 5.5 2.4 5.5 5.6 0 4.1-3.6 7.4-8.3 11.6-.3.26-.7.4-1.1.4z"/></svg></button>'
        % (type_, esc(item["c"]), esc(item["t"]), esc(item["t"]))
    )
    long_cls = " card--long" if len(item["t"]) > 22 else ""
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
    return '<div class="cell">%s%s</div>' % (card, fav_btn)


def main():
    m = load_data_module()
    cats = [cid for cid, _ in m.CATEGORIES]
    kaomoji = []
    for cid in cats:
        for t, k in m.KAOMOJI[cid]:
            kaomoji.append({"t": t.strip(), "k": k, "c": cid})
    for t, k, cid in m.EXTRA_POPULAR:
        if not any(x["t"] == t for x in kaomoji):
            kaomoji.append({"t": t, "k": k, "c": cid})

    symbols = []
    for cid, _ in m.SYM_CATEGORIES:
        for t, k in m.SYMBOLS[cid]:
            symbols.append({"t": t.strip(), "k": k, "c": cid})

    for x in kaomoji + symbols:
        if x["t"] in m.RARE:
            x["rare"] = 1

    pop = []
    for rank, t in enumerate(m.POPULAR):
        hit = next((x for x in kaomoji if x["t"] == t), None)
        if hit:
            pop.append(hit)

    popular_grid = "\n".join(cell_html(x, "k") for x in pop)

    # noscript용 전체 목록(카테고리별)
    lines = []
    labels = dict(m.CATEGORIES)
    for cid in cats:
        lines.append("[" + labels[cid] + "]")
        lines.extend(" ".join(t.strip() for t, _ in m.KAOMOJI[cid]).split("\n"))
    noscript = "\n".join(lines)
    # 너무 길지 않게 각 줄을 카오모지 8개씩 줄바꿈
    grouped = []
    for cid in cats:
        items = [t.strip() for t, _ in m.KAOMOJI[cid]]
        grouped.append("[" + labels[cid] + "]")
        for i in range(0, len(items), 8):
            grouped.append("  ".join(items[i : i + 8]))
    noscript = "\n".join(grouped)

    tpl = open(os.path.join(BASE, "index.template.html"), encoding="utf-8").read()
    repl = {
        "[[KAO_COUNT]]": str(len(kaomoji)),
        "[[SYM_COUNT]]": str(len(symbols)),
        "[[CAT_COUNT]]": str(len(cats)),
        "[[POP_COUNT]]": str(len(pop)),
        "[[POPULAR_GRID]]": popular_grid,
        "[[NOSCRIPT_LIST]]": esc(noscript),
    }
    for k, v in repl.items():
        tpl = tpl.replace(k, v)
    if "[[" in tpl:
        left = tpl[tpl.index("[[") : tpl.index("[[") + 60]
        raise SystemExit("unreplaced token: " + left)

    out = os.path.join(ROOT, "index.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(tpl)
    print("index.html written:", len(kaomoji), "kaomoji,", len(symbols), "symbols,", len(pop), "popular")


if __name__ == "__main__":
    main()
