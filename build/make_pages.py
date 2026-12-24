# -*- coding: utf-8 -*-
"""다국어(EN·JA) 메인 페이지 · 카테고리/토픽/가이드/문의 서브페이지 · sitemap.xml 생성."""
import html
import json
import os

from i18n_content import EN, JA, FEATURED_EN, SEASON_EN, FEATURED_JA, SEASON_JA
from page_content import CAT_PAGES, TOPIC_PAGES, GUIDE_PAGES, CONTACT_PAGE

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
SITE = "https://kawawaimoji.vercel.app"
ADSENSE = "ca-pub-3376087818534224"
GA_TAG_ID = "G-L2M81LQZQ0"
GA_SNIPPET = '''<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id={GA_TAG_ID}"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', '{GA_TAG_ID}');
</script>'''.replace('{GA_TAG_ID}', GA_TAG_ID)
PUB = "카와와이모지"
BRAND_EN = "KAWAWAIMOJI"


def esc(s):
    return html.escape(str(s), quote=True)


def ld(obj):
    return '<script type="application/ld+json">\n' + json.dumps(obj, ensure_ascii=False, indent=1) + "\n</script>"


def lds(*objs):
    return "\n".join(ld(o) for o in objs)


def ad_slot(slot, lang="ko"):
    if lang == "ko":
        ph = "<strong>광고 영역</strong><span>Google AdSense 광고가 이 자리에 표시됩니다</span>"
        aria = "광고"
    elif lang == "en":
        ph = "<strong>Ad space</strong><span>Google AdSense ads appear here</span>"
        aria = "Advertisement"
    else:
        ph = "<strong>広告スペース</strong><span>ここに Google AdSense の広告が表示されます</span>"
        aria = "広告"
    return (
        '<aside class="ad-slot" data-slot="%s" aria-label="%s">\n'
        '  <span class="ad-slot__tag">AD</span>\n'
        '  <ins class="adsbygoogle" style="display:block;width:100%%" data-ad-client="%s" data-ad-format="auto" data-full-width-responsive="true"></ins>\n'
        '  <div class="ad-slot__ph">%s</div>\n'
        '</aside>' % (slot, aria, ADSENSE, ph)
    )


# ---------------------------------------------------------------------------
# EN / JA 메인 페이지
# ---------------------------------------------------------------------------

def curate_cards_lang(groups, table):
    out = []
    for g in groups:
        title, sub = table[g["id"]]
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
            '        </article>' % (g["id"], g["emoji"], esc(title), esc(g["badge"]), esc(sub), pills)
        )
    return "\n".join(out)


def lang_page(cfg, data, lang):
    c = cfg
    if lang == "en":
        f_table, s_table = FEATURED_EN, SEASON_EN
        more_k, more_s = "Show more", "Show more symbols"
        kaomoji_title = c["kaomoji_eyebrow"] and "Trending Kaomoji"
        sym_title = "Instagram Symbols & Bio Decor"
        search_ph = c["placeholder"]
        fav_empty = (c["fav_empty_t"], c["fav_empty_d"])
        kaomoji_empty = (c["kaomoji_empty_t"], c["kaomoji_empty_d"])
        fav_btn = c["fav_clear"]
        more_label = (c["more"], c["more_sym"])
        tools_h = c["tools_title"]
        guide_h = c["guide_title"]
    else:
        f_table, s_table = FEATURED_JA, SEASON_JA
        kaomoji_title = "よく使われる顔文字"
        sym_title = "インスタ特殊文字・プロフィールデコ"
        fav_empty = (c["fav_empty_t"], c["fav_empty_d"])
        kaomoji_empty = (c["kaomoji_empty_t"], c["kaomoji_empty_d"])
        fav_btn = c["fav_clear"]
        more_label = (c["more"], c["more_sym"])
        tools_h = c["tools_title"]
        guide_h = c["guide_title"]

    canonical = SITE + ("/en" if lang == "en" else "/ja")
    alt = (
        '<link rel="alternate" hreflang="ko" href="%s/">\n'
        '<link rel="alternate" hreflang="en" href="%s/en">\n'
        '<link rel="alternate" hreflang="ja" href="%s/ja">\n'
        '<link rel="alternate" hreflang="x-default" href="%s/">' % (SITE, SITE, SITE, SITE)
    )
    faq_ld = {
        "@context": "https://schema.org", "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": " ".join(a)}}
            for q, a in c["faqs"]
        ],
    }
    crumb_ld = {
        "@context": "https://schema.org", "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "KAWAWAIMOJI", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": ("English" if lang == "en" else "日本語"), "item": canonical},
        ],
    }
    app_ld = {
        "@context": "https://schema.org", "@type": "WebApplication",
        "name": "KAWAWAIMOJI (카와와이모지)",
        "url": canonical,
        "applicationCategory": "UtilitiesApplication",
        "operatingSystem": "All",
        "inLanguage": c["html_lang"],
        "description": c["desc"],
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "KRW" if lang == "ko" else "USD"},
    }
    site_ld = {
        "@context": "https://schema.org", "@type": "WebSite",
        "name": "KAWAWAIMOJI",
        "url": canonical,
        "inLanguage": c["html_lang"],
        "potentialAction": {"@type": "SearchAction", "target": canonical + "?q={search_term_string}", "query-input": "required name=search_term_string"},
    }

    nav_html = "\n".join('      <a href="#%s">%s</a>' % (aid, esc(label)) for aid, label in c["nav"])
    tags_html = "\n".join(
        '          <button class="tag-btn" type="button" data-tag="%s">%s</button>' % (esc(tag), esc(label))
        for tag, label in c["tags"]
    )
    lang_menu = "\n".join(
        '        <a href="%s" hreflang="%s" lang="%s"%s>%s</a>'
        % (href, hl, hl, ' aria-current="true"' if hl == lang else "", esc(label))
        for href, hl, label in c["langs"]
    )
    lang_cur = "KO" if lang == "ko" else ("EN" if lang == "en" else "JA")
    # featured / season cards
    featured_html = curate_cards_lang(data["featured"], f_table)
    season_html = curate_cards_lang(data["season"], s_table)

    # guides
    guides_html = []
    for i, (title, paras, exs) in enumerate(c["guides"], 1):
        ps = "\n".join("              <p>%s</p>" % esc(p) for p in paras)
        ex = "".join('<span class="guide__ex">%s</span>' % esc(e) for e in exs)
        guides_html.append(
            '        <article class="guide__item">\n'
            '          <span class="guide__no">%02d</span>\n'
            '          <div>\n'
            '            <h3 class="guide__h">%s</h3>\n'
            '            <div class="guide__body">\n%s\n              %s\n            </div>\n'
            '          </div>\n'
            '        </article>' % (i, esc(title), ps, ex)
        )
    guides_html = "\n".join(guides_html)

    # faqs
    faqs_html = []
    for i, (q, answers) in enumerate(c["faqs"]):
        ps = "\n".join("            <p>%s</p>" % esc(a) for a in answers)
        faqs_html.append(
            '        <details%s>\n'
            '          <summary>%s</summary>\n'
            '          <div class="faq__a">\n%s\n          </div>\n'
            '        </details>' % (" open" if i == 0 else "", esc(q), ps)
        )
    faqs_html = "\n".join(faqs_html)

    explore1 = "".join('<a class="explore__link" href="%s">%s</a>' % (h, esc(t)) for h, t in c["explore_links1"])
    explore2 = "".join('<a class="explore__link" href="%s">%s</a>' % (h, esc(t)) for h, t in c["explore_links2"])
    foot_links = "".join('          <li><a href="%s">%s</a></li>\n' % (h, esc(t)) for h, t in c["foot_links"])
    foot_about = "\n".join('          <li><a href="%s">%s</a></li>' % (h, esc(t)) for h, t in c["foot_about_links"])
    html_lang = c["html_lang"]

    page = f'''<!doctype html>
<html lang="{html_lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(c["title"])}</title>
<meta name="description" content="{esc(c["desc"])}">
<meta name="keywords" content="{esc(c["keywords"])}">
<link rel="canonical" href="{canonical}">
{alt}
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="author" content="{PUB} {BRAND_EN}">
<meta name="theme-color" content="#ffffff">

<meta property="og:type" content="website">
<meta property="og:site_name" content="{PUB} {BRAND_EN}">
<meta property="og:title" content="{esc(c["og_title"])}">
<meta property="og:description" content="{esc(c["og_desc"])}">
<meta property="og:url" content="{canonical}">
<meta property="og:locale" content="{c["locale"]}">
<meta property="og:image" content="{SITE}/img/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{esc(c["og_alt"])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(c["og_title"])}">
<meta name="twitter:description" content="{esc(c["og_desc"])}">
<meta name="twitter:image" content="{SITE}/img/og.png">

<link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png">
<link rel="icon" href="/favicon-48.png" sizes="48x48" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link rel="stylesheet" href="/styles.css">
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={ADSENSE}" crossorigin="anonymous"></script>
{GA_SNIPPET}
{ld(app_ld)}
{ld(site_ld)}
{ld(crumb_ld)}
{ld(faq_ld)}
</head>
<body>
<a class="skip" href="#kaomoji">{esc(c["skip"])}</a>

<header class="site-head">
  <div class="wrap site-head__row">
    <a class="brand" href="/" aria-label="{BRAND_EN} home">
      <img class="brand__mark" src="/apple-touch-icon.png" alt="" width="34" height="34">
      <span class="brand__text"><span class="brand__name">{PUB}</span></span>
      <span class="brand__en" aria-hidden="true">{BRAND_EN}</span>
    </a>
    <nav class="site-nav" aria-label="Main">
{nav_html}
    </nav>
    <details class="lang-switch">
      <summary aria-label="{esc(c["lang_aria"])}"><span class="lang-switch__globe" aria-hidden="true">🌐</span> {lang_cur} <i aria-hidden="true">▾</i></summary>
      <div class="lang-switch__menu">
{lang_menu}
      </div>
    </details>
    <button class="fav-jump" type="button" data-action="open-favorites" aria-label="{esc(c["fav_aria"])}">
      <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 21.2c-.4 0-.8-.14-1.1-.4C6.2 16.6 2.6 13.3 2.6 9.2 2.6 6 5.1 3.6 8.1 3.6c1.6 0 3 .72 3.9 1.94.9-1.22 2.3-1.94 3.9-1.94 3 0 5.5 2.4 5.5 5.6 0 4.1-3.6 7.4-8.3 11.6-.3.26-.7.4-1.1.4z"/></svg>
      <span class="fav-jump__label">{esc(c["fav_label"])}</span>
      <b id="favCount">0</b>
    </button>
  </div>
</header>

<main>
  <section class="hero" aria-label="{esc(c["quick_label"])}">
    <div class="wrap hero__inner">
      <h1 class="sr-only">{esc(c["og_alt"])}</h1>
      <div class="hero__copy">
        <div class="hero__quick" aria-label="{esc(c["quick_label"])}">
          <span>{esc(c["quick_label"])}</span>
{tags_html}
        </div>
      </div>
      <div class="hero__mascot">
        <span class="hero__bubble">{esc(c["bubble"])}</span>
        <img class="hero__wawa" src="/img/wawa-pair.webp" width="487" height="326" alt="{esc(c["mascot_alt"])}" fetchpriority="high">
        <p class="hero__cap">{esc(c["mascot_cap"])}</p>
      </div>
    </div>
  </section>

  <div class="filterbar" id="filterbar">
    <div class="wrap filterbar__inner">
      <div class="search">
        <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.6-3.6"/></svg>
        <input id="searchInput" type="search" placeholder="{esc(c["placeholder"])}" autocomplete="off" spellcheck="false" enterkeyhint="search" aria-label="{esc(c["search_aria"])}">
        <button class="search__clear" id="searchClear" type="button" aria-label="{esc(c["clear_aria"])}" hidden>×</button>
      </div>
      <div class="chips" id="catChips" role="group" aria-label="Category"></div>
    </div>
  </div>

  <div class="wrap">
    <section class="recent" id="recentBar" aria-label="{esc(c["recent_eyebrow"])}" hidden>
      <div class="recent__head">
        <span class="eyebrow">{esc(c["recent_eyebrow"])}</span>
        <button class="link-btn" id="recentClear" type="button">{esc(c["recent_clear"])}</button>
      </div>
      <div class="recent__list" id="recentList"></div>
    </section>
{ad_slot("top", html_lang)}
  </div>

  <!-- KAOMOJI -->
  <section class="section" id="kaomoji">
    <div class="wrap">
      <div class="section__head">
        <div>
          <p class="eyebrow">{esc(c["kaomoji_eyebrow"])}</p>
          <h2 class="section__title" id="kaomojiTitle">{esc(kaomoji_title)}</h2>
          <p class="section__desc">{esc(c["kaomoji_desc"])}</p>
        </div>
        <p class="section__count" id="kaomojiCount"></p>
      </div>
      <div class="grid" id="kaomojiGrid"></div>
      <div class="empty" id="kaomojiEmpty" hidden>
        <strong>{esc(kaomoji_empty[0])}</strong>
        {esc(kaomoji_empty[1])}
      </div>
      <div class="more-wrap" id="moreKaomojiWrap" hidden>
        <button class="btn" id="moreKaomoji" type="button">{esc(more_label[0])}</button>
      </div>
    </div>
  </section>

  <!-- FEATURED -->
  <section class="section section--curated" id="featured">
    <div class="wrap">
      <div class="section__head">
        <div>
          <p class="eyebrow">PICK</p>
          <h2 class="section__title">{esc(c["featured_title"])}</h2>
          <p class="section__desc">{esc(c["featured_desc"])}</p>
        </div>
      </div>
      <div class="curate">
{featured_html}
      </div>
    </div>
  </section>

  <!-- SEASON -->
  <section class="section" id="season">
    <div class="wrap">
      <div class="section__head">
        <div>
          <p class="eyebrow">SEASON</p>
          <h2 class="section__title">{esc(c["season_title"])}</h2>
          <p class="section__desc">{esc(c["season_desc"])}</p>
        </div>
      </div>
      <div class="curate">
{season_html}
      </div>
    </div>
  </section>

  <!-- MID AD -->
  <div class="wrap" id="adMidWrap">
{ad_slot("mid", html_lang)}
  </div>

  <!-- SYMBOLS -->
  <section class="section section--tint" id="symbols">
    <div class="wrap">
      <div class="section__head">
        <div>
          <p class="eyebrow">{esc(c["symbols_eyebrow"])}</p>
          <h2 class="section__title" id="symbolTitle">{esc(sym_title)}</h2>
          <p class="section__desc">{esc(c["symbols_desc"])}</p>
        </div>
        <p class="section__count" id="symbolCount"></p>
      </div>
      <div class="chips sym-chips" id="symChips" role="group" aria-label="Symbols"></div>
      <div class="grid grid--sym" id="symbolGrid"></div>
      <div class="more-wrap" id="moreSymWrap" hidden>
        <button class="btn" id="moreSym" type="button">{esc(more_label[1])}</button>
      </div>
    </div>
  </section>

  <!-- SEARCH RESULTS -->
  <section class="section" id="searchResults" aria-live="polite" hidden>
    <div class="wrap">
      <div class="section__head">
        <div>
          <p class="eyebrow">SEARCH</p>
          <h2 class="section__title" id="searchTitle"></h2>
        </div>
        <p class="section__count" id="searchCount"></p>
      </div>
      <div class="grid" id="searchGrid"></div>
      <div class="empty" id="searchEmpty" hidden>
        <img class="empty__icon" src="/img/angel-icon.webp" width="58" height="58" alt="" loading="lazy">
        <strong>{esc(c["kaomoji_empty_t"])}</strong>
        {esc(c["kaomoji_empty_d"])}
      </div>
    </div>
  </section>

  <!-- FAVORITES -->
  <section class="section" id="favSection" hidden>
    <div class="wrap">
      <div class="section__head">
        <div>
          <p class="eyebrow">{esc(c["fav_eyebrow"])}</p>
          <h2 class="section__title">{esc(c["fav_title"])}</h2>
          <p class="section__desc">{esc(c["fav_desc"])}</p>
        </div>
        <button class="btn" id="favClearAll" type="button" hidden>{esc(fav_btn)}</button>
      </div>
      <div class="grid" id="favGrid"></div>
      <div class="empty" id="favEmpty" hidden>
        <img class="empty__icon" src="/img/angel-icon.webp" width="58" height="58" alt="" loading="lazy">
        <strong>{esc(fav_empty[0])}</strong>
        {esc(fav_empty[1])}
      </div>
    </div>
  </section>

  <!-- TOOLS -->
  <section class="section" id="tools">
    <div class="wrap">
      <div class="section__head">
        <div>
          <p class="eyebrow">{esc(c["tools_eyebrow"])}</p>
          <h2 class="section__title">{esc(tools_h)}</h2>
          <p class="section__desc">{esc(c["tools_desc"])}</p>
        </div>
      </div>
      <div class="tools">
        <article class="tool" aria-labelledby="toolBlankTitle">
          <div class="tool__head">
            <span class="tool__no">01</span>
            <img class="tool__icon" src="/img/devil-icon.webp" width="46" height="46" alt="" loading="lazy">
          </div>
          <h3 class="tool__title" id="toolBlankTitle">{esc(c["tool1_title"])}</h3>
          <p class="tool__desc">{esc(c["tool1_desc"])}</p>
          <div class="blank-list" id="blankList"></div>
        </article>
        <article class="tool" aria-labelledby="toolBioTitle">
          <div class="tool__head">
            <span class="tool__no">02</span>
            <img class="tool__icon" src="/img/angel-icon.webp" width="46" height="46" alt="" loading="lazy">
          </div>
          <h3 class="tool__title" id="toolBioTitle">{esc(c["tool2_title"])}</h3>
          <p class="tool__desc">{esc(c["tool2_desc"])}</p>
          <label class="field" for="bioInput">
            <span class="field__label">{esc(c["field_label"])}</span>
            <input id="bioInput" type="text" maxlength="30" placeholder="{esc(c["field_ph"])}" autocomplete="off">
          </label>
          <div class="bio-list" id="bioList"></div>
        </article>
      </div>
    </div>
  </section>

  <!-- GUIDE -->
  <section class="section" id="guide">
    <div class="wrap wrap--narrow">
      <p class="eyebrow">{esc(c["guide_eyebrow"])}</p>
      <h2 class="section__title">{esc(guide_h)}</h2>
      <p class="section__desc">{esc(c["guide_desc"])}</p>
      <div class="guide">
{guides_html}
      </div>
    </div>
  </section>

  <!-- FAQ -->
  <section class="section" id="faq">
    <div class="wrap wrap--narrow">
      <p class="eyebrow">{esc(c["faq_eyebrow"])}</p>
      <h2 class="section__title">{esc(c["faq_title"])}</h2>
      <div class="faq">
{faqs_html}
      </div>
    </div>
  </section>

  <!-- EXPLORE -->
  <section class="section" id="explore">
    <div class="wrap">
      <div class="section__head">
        <div>
          <p class="eyebrow">{esc(c["explore_eyebrow"])}</p>
          <h2 class="section__title">{esc(c["explore_title"])}</h2>
          <p class="section__desc">{esc(c["explore_desc"])}</p>
        </div>
      </div>
      <div class="explore">
        <div class="explore__group">
          <h3 class="explore__h">{esc(c["explore_g1"])}</h3>
          <div class="explore__links">{explore1}</div>
        </div>
        <div class="explore__group">
          <h3 class="explore__h">{esc(c["explore_g2"])}</h3>
          <div class="explore__links">{explore2}</div>
        </div>
      </div>
    </div>
  </section>

  <div class="wrap">
{ad_slot("bottom", html_lang)}
  </div>
</main>

<footer class="site-foot">
  <div class="wrap">
    <div class="site-foot__grid">
      <div>
        <a class="brand" href="/" aria-label="{BRAND_EN} home">
          <img class="brand__mark" src="/apple-touch-icon.png" alt="" width="34" height="34" loading="lazy">
          <span class="brand__name">{PUB}</span>
          <span class="brand__en" aria-hidden="true">{BRAND_EN}</span>
        </a>
        <p class="site-foot__desc">{esc(c["foot_desc"])}</p>
      </div>
      <div>
        <h3>{esc(c["foot_site"])}</h3>
        <ul>
{foot_links}        </ul>
      </div>
      <div>
        <h3>{esc(c["foot_about"])}</h3>
        <ul>
{foot_about}
        </ul>
      </div>
    </div>
    <div class="site-foot__bottom">
      <span>{esc(c["foot_copy"])}</span>
      <span>image4362@gmail.com · {data["meta"]["kaoCount"]} kaomoji · {data["meta"]["symCount"]} symbols</span>
    </div>
  </div>
</footer>

<div class="toast" id="toast" role="status" aria-live="polite" aria-atomic="true">
  <span class="toast__check" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg></span>
  <span class="toast__label" id="toastLabel">{esc(c["toast"])}</span>
  <span class="toast__t" id="toastText"></span>
</div>

<button class="totop" id="toTop" type="button" aria-label="{esc(c["totop"])}" hidden>
  <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 19V5M5.5 11.5L12 5l6.5 6.5"/></svg>
</button>

<script src="/data.js"></script>
<script src="/i18n.js"></script>
<script src="/ad-config.js"></script>
<script src="/app.js"></script>
</body>
</html>
'''
    outdir = os.path.join(ROOT, lang)
    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, "index.html"), "w", encoding="utf-8") as f:
        f.write(page)
    print(lang + "/index.html written")


# ---------------------------------------------------------------------------
# 서브페이지 공통 껍데기
# ---------------------------------------------------------------------------

def sub_head(title, desc, keywords, path, jsonld, og_title=None):
    url = SITE + path
    head = f'''<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="keywords" content="{esc(keywords)}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="ko" href="{url}">
<link rel="alternate" hreflang="x-default" href="{url}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="author" content="{PUB} {BRAND_EN}">
<meta name="theme-color" content="#ffffff">

<meta property="og:type" content="website">
<meta property="og:site_name" content="{PUB} {BRAND_EN}">
<meta property="og:title" content="{esc(og_title or title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="ko_KR">
<meta property="og:image" content="{SITE}/img/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{PUB} — 카오모지·인스타 특수문자 원클릭 복사">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{SITE}/img/og.png">

<link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png">
<link rel="icon" href="/favicon-48.png" sizes="48x48" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link rel="stylesheet" href="/styles.css">
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={ADSENSE}" crossorigin="anonymous"></script>
{GA_SNIPPET}
{jsonld}
</head>'''
    return head


def sub_header(lang="ko"):
    return f'''<body class="subpage" data-lang="ko">
<a class="skip" href="#content">본문으로 건너뛰기</a>
<header class="site-head">
  <div class="wrap site-head__row">
    <a class="brand" href="/" aria-label="{PUB} 홈">
      <img class="brand__mark" src="/apple-touch-icon.png" alt="" width="34" height="34">
      <span class="brand__text"><span class="brand__name">{PUB}</span></span>
      <span class="brand__en" aria-hidden="true">{BRAND_EN}</span>
    </a>
    <nav class="site-nav" aria-label="주요 메뉴">
      <a href="/#featured">추천</a>
      <a href="/#season">시즌</a>
      <a href="/#kaomoji">카오모지</a>
      <a href="/#symbols">인스타 특수문자</a>
      <a href="/#tools">줄바꿈·꾸미기</a>
      <a href="/#guide">가이드</a>
    </nav>
    <details class="lang-switch">
      <summary aria-label="언어 선택"><span class="lang-switch__globe" aria-hidden="true">🌐</span> KO <i aria-hidden="true">▾</i></summary>
      <div class="lang-switch__menu">
        <a href="/" hreflang="ko" lang="ko" aria-current="true">한국어</a>
        <a href="/en" hreflang="en" lang="en">English</a>
        <a href="/ja" hreflang="ja" lang="ja">日本語</a>
      </div>
    </details>
    <a class="fav-jump" href="/" aria-label="카와와이모지 홈으로">
      <span class="fav-jump__label">홈으로</span>
      <b aria-hidden="true">⌂</b>
    </a>
  </div>
</header>'''


def sub_footer():
    return f'''<footer class="site-foot">
  <div class="wrap">
    <div class="site-foot__grid">
      <div>
        <a class="brand" href="/" aria-label="{PUB} 홈">
          <img class="brand__mark" src="/apple-touch-icon.png" alt="" width="34" height="34" loading="lazy">
          <span class="brand__name">{PUB}</span>
          <span class="brand__en" aria-hidden="true">{BRAND_EN}</span>
        </a>
        <p class="site-foot__desc">카오모지와 인스타 특수문자를 검색하고 눌러서 바로 복사하는 무료 도구. 즐겨찾기와 최근 복사 기록은 내 브라우저에만 저장돼요.</p>
      </div>
      <div>
        <h3>SITE</h3>
        <ul>
          <li><a href="/">카와와이모지 홈</a></li>
          <li><a href="/#featured">⭐ 추천 이모지</a></li>
          <li><a href="/#season">🎄 지금 이 시즌!</a></li>
          <li><a href="/category/insta-symbols.html">인스타 특수문자</a></li>
          <li><a href="/category/line-break.html">인스타 줄바꿈</a></li>
        </ul>
      </div>
      <div>
        <h3>ABOUT</h3>
        <ul>
          <li><a href="/about.html">서비스 소개</a></li>
          <li><a href="/contact.html">문의하기</a></li>
          <li><a href="/privacy.html">개인정보처리방침</a></li>
          <li><a href="/terms.html">이용약관</a></li>
        </ul>
      </div>
    </div>
    <div class="site-foot__bottom">
      <span>© 2026 {PUB} ({BRAND_EN}). All rights reserved.</span>
      <span>문의: image4362@gmail.com</span>
    </div>
  </div>
</footer>

<div class="copy-toast" id="copyToast" role="status" aria-live="polite" aria-atomic="true">
  <span aria-hidden="true">✓</span><span>복사했어요!</span><b id="copyToastText"></b>
</div>

<script src="/data.js"></script>
<script src="/ad-config.js"></script>
<script src="/page.js"></script>
</body>
</html>
'''


def breadcrumb_ld(items):
    return {
        "@context": "https://schema.org", "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": name, "item": SITE + path}
            for i, (name, path) in enumerate(items)
        ],
    }


def collection_ld(name, desc, path):
    return {
        "@context": "https://schema.org", "@type": "CollectionPage",
        "name": name, "description": desc, "url": SITE + path, "inLanguage": "ko",
        "isPartOf": {"@type": "WebSite", "name": PUB + " (" + BRAND_EN + ")", "url": SITE + "/"},
    }


def faq_ld_ko(faq):
    return {
        "@context": "https://schema.org", "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in faq
        ],
    }


def crumbs_html(items):
    lis = []
    for i, (name, path) in enumerate(items):
        if i == len(items) - 1:
            lis.append('<li aria-current="page">%s</li>' % esc(name))
        else:
            lis.append('<li><a href="%s">%s</a></li>' % (path, esc(name)))
    return '<nav aria-label="breadcrumb"><ol class="breadcrumb">' + ' <li aria-hidden="true">›</li> '.join(lis) + "</ol></nav>"


def body_paras(paras):
    return "\n".join("      <p>%s</p>" % esc(p) for p in paras)


def tips_html(tips):
    if not tips:
        return ""
    lis = "\n".join("        <li>%s</li>" % esc(t) for t in tips)
    return '<div class="guide__body page-tips">\n      <h2>이럴 때 이렇게 써요</h2>\n      <ul>\n%s\n      </ul>\n    </div>' % lis


def faq_html(faq):
    if not faq:
        return ""
    blocks = []
    for q, a in faq:
        blocks.append(
            '      <details>\n        <summary>%s</summary>\n        <div class="faq__a"><p>%s</p></div>\n      </details>' % (esc(q), esc(a))
        )
    return '<div class="faq page-faq">\n' + "\n".join(blocks) + "\n    </div>"


def related_html(title, links):
    chips = "".join('<a href="%s">%s</a>' % (h, esc(t)) for h, t in links)
    return '<div class="related">\n      <h2 class="related__h">%s</h2>\n      <div class="related__links">%s</div>\n    </div>' % (esc(title), chips)


RELATED_CATS = [
    ("/category/cat.html", "🐱 고양이"),
    ("/category/dog.html", "🐶 강아지"),
    ("/category/love.html", "💘 사랑·하트"),
    ("/category/happy.html", "😆 행복·신남"),
    ("/category/cute.html", "🎀 귀여움·애교"),
    ("/category/greet.html", "👋 인사·감사"),
    ("/category/angry.html", "💢 화남·분노"),
    ("/category/sad.html", "😢 슬픔·눈물"),
    ("/category/fluster.html", "😳 당황·놀람"),
    ("/category/cheer.html", "💪 응원·동작"),
    ("/category/sleep.html", "😴 잠·휴식"),
    ("/category/eat.html", "🍙 먹방·배고픔"),
    ("/category/bear.html", "🐻 곰"),
    ("/category/rabbit.html", "🐰 토끼"),
    ("/category/featured.html", "⭐ 추천 이모지"),
    ("/category/season.html", "🎄 지금 이 시즌!"),
    ("/category/insta-symbols.html", "✨ 인스타 특수문자"),
    ("/category/line-break.html", "↵ 인스타 줄바꿈"),
]
RELATED_GUIDES = [
    ("/guide/what-is-kaomoji.html", "📖 카오모지란? 정의와 유래"),
    ("/guide/emoji-vs-kaomoji.html", "😀 이모지와 카오모지의 차이"),
    ("/guide/instagram-line-break.html", "↵ 인스타 투명 공백(U+2800) 원리"),
    ("/guide/instagram-bio.html", "✨ 인스타 바이오 꾸미기"),
    ("/guide/font-compatibility.html", "🔤 폰트 안 깨지는 특수문자 팁"),
    ("/guide/iphone-text-replacement.html", "📱 아이폰·갤럭시 텍스트 대치 등록법"),
]


def write_page(rel_path, html_text):
    full = os.path.join(ROOT, rel_path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(html_text)
    print("written", rel_path)


def doc_page(path, title, desc, keywords, h1, lead, body_html, jsonld_extra, crumbs, related, eyebrow):
    url = SITE + path
    head = sub_head(title, desc, keywords, path, jsonld_extra)
    crumb = crumbs_html([("홈", "/")] + crumbs)
    page = f'''{head}
{sub_header()}
<main class="doc" id="content">
  <div class="wrap wrap--narrow">
    <a class="doc__back" href="/">← 카와와이모지 홈으로</a>
    {crumb}
    <p class="eyebrow doc__eyebrow">{esc(eyebrow)}</p>
    <h1 class="doc__title">{esc(h1)}</h1>
    <p class="doc__lead">{esc(lead)}</p>
    <div class="doc__body">
{body_html}
    </div>
    {related}
  </div>
  <div class="wrap">
{ad_slot("bottom")}
  </div>
</main>
{sub_footer()}'''
    write_page(path.lstrip("/"), page)


# ---------------------------------------------------------------------------
# 카테고리 페이지
# ---------------------------------------------------------------------------

def build_category(data, cid, c):
    path = "/category/%s.html" % cid
    crumbs = [("카테고리", "/category/featured.html"), (c["h1"], path)]
    related = related_html("다른 카테고리·가이드", RELATED_CATS[:6] + RELATED_GUIDES[:3])
    body = "\n".join("      <p>%s</p>" % esc(p) for p in c["body"])
    body += "\n" + tips_html(c["tips"])
    body += "\n" + faq_html(c.get("faq", []))
    body += f'''
    <div class="section__head" style="margin-top:30px">
      <div>
        <h2 class="section__title" style="font-size:clamp(20px,3vw,28px)">{esc(c["h1"])} 전체 목록</h2>
      </div>
      <p class="section__count" id="gridCount"></p>
    </div>
    <div class="grid page-grid" id="pageGrid" data-grid="kaomoji" data-cat="{cid}"></div>
    <div class="wrap" style="padding:0">
{ad_slot("mid")}
    </div>
    <p style="margin-top:8px"><a class="doc__back" href="/#kaomoji">← 메인에서 검색·즐겨찾기와 함께 보기</a></p>
'''
    extra_ld = lds(breadcrumb_ld(crumbs), collection_ld(c["h1"], c["desc"], path), faq_ld_ko(c.get("faq", [])))
    doc_page(path, c["title"], c["desc"], c["keywords"], c["h1"], c["lead"], body, extra_ld, crumbs, related, "CATEGORY")


# ---------------------------------------------------------------------------
# 토픽 페이지 (추천·시즌·인스타 특수문자·줄바꿈)
# ---------------------------------------------------------------------------

def build_topic(data, tid, c, ko_html):
    path = "/category/%s.html" % tid
    crumbs = [("주제별 모음", "/category/featured.html"), (c["h1"], path)]
    if tid == "line-break":
        related = related_html("함께 보면 좋은 페이지", RELATED_GUIDES[:3] + [("/", "카와와이모지 홈"), ("/category/insta-symbols.html", "인스타 특수문자 전체")])
    elif tid == "insta-symbols":
        related = related_html("함께 보면 좋은 페이지", RELATED_GUIDES[:4] + [("/category/season.html", "🎄 지금 이 시즌!"), ("/category/featured.html", "⭐ 추천 이모지")])
    else:
        related = related_html("함께 보면 좋은 페이지", RELATED_GUIDES[:3] + [("/category/featured.html", "⭐ 추천 이모지"), ("/category/season.html", "🎄 지금 이 시즌!"), ("/", "카와와이모지 홈")])

    body = "\n".join("      <p>%s</p>" % esc(p) for p in c["body"])
    body += "\n" + tips_html(c["tips"])
    body += "\n" + faq_html(c.get("faq", []))

    if tid == "line-break":
        body += '''
    <div class="page-tools" id="lineBreakTools">
      <h2 style="margin:0 0 6px;font-size:20px;font-weight:800">인스타 줄바꿈 도구 — 눌러서 복사</h2>
      <p style="margin:0;font-size:13.5px;color:var(--muted)">투명 공백(⠀)을 복사해 인스타그램 캡션의 빈 줄에 붙여 넣으세요.</p>
      <div class="blank-list" id="blankList"></div>
    </div>
'''
        howto = {
            "@context": "https://schema.org", "@type": "HowTo",
            "name": "인스타그램에서 줄바꿈을 유지하는 방법 (투명 공백 U+2800)",
            "inLanguage": "ko",
            "step": [
                {"@type": "HowToStep", "name": "투명 공백 복사", "text": "인스타 줄바꿈 도구에서 ‘투명 공백 한 글자(⠀)’를 눌러 복사합니다."},
                {"@type": "HowToStep", "name": "빈 줄에 붙여 넣기", "text": "인스타그램 캡션에서 줄을 띄우고 싶은 빈 줄에 복사한 투명 공백을 붙여 넣습니다."},
                {"@type": "HowToStep", "name": "미리보기 확인", "text": "비공개 게시물로 먼저 게시해 줄바꿈이 유지되는지 확인합니다."},
            ],
        }
        extra_ld = lds(breadcrumb_ld(crumbs), collection_ld(c["h1"], c["desc"], path), howto, faq_ld_ko(c.get("faq", [])))
        doc_page(path, c["title"], c["desc"], c["keywords"], c["h1"], c["lead"], body, extra_ld, crumbs, related, "TOPIC")
        return

    if tid == "insta-symbols":
        body += '''
    <div class="section__head" style="margin-top:30px">
      <div><h2 class="section__title" style="font-size:clamp(20px,3vw,28px)">인스타 특수문자 194개 전체</h2></div>
      <p class="section__count" id="gridCount"></p>
    </div>
    <div class="chips sym-chips" id="pageChips" role="group" aria-label="특수문자 종류"></div>
    <div class="grid grid--sym page-grid" id="pageGrid" data-grid="symbols" data-symcat="all"></div>
    <div class="wrap" style="padding:0">
''' + ad_slot("mid") + '''
    </div>
'''
        extra_ld = lds(breadcrumb_ld(crumbs), collection_ld(c["h1"], c["desc"], path), faq_ld_ko(c.get("faq", [])))
        doc_page(path, c["title"], c["desc"], c["keywords"], c["h1"], c["lead"], body, extra_ld, crumbs, related, "TOPIC")
        return

    # featured / season: curate cards rendered server-side
    groups = data["featured"] if tid == "featured" else data["season"]
    cards = []
    for g in groups:
        pills = "".join(
            '<button class="pill-copy" type="button" data-copy="%s" data-label="%s">%s</button>' % (esc(it), esc(it), esc(it))
            for it in g["items"]
        )
        cards.append(
            '      <article class="curate__card" id="curate-%s">\n'
            '        <div class="curate__head">\n'
            '          <span class="curate__emoji" aria-hidden="true">%s</span>\n'
            '          <div>\n'
            '            <h3 class="curate__title">%s <span class="curate__badge">%s</span></h3>\n'
            '            <p class="curate__sub">%s</p>\n'
            '          </div>\n'
            '        </div>\n'
            '        <div class="curate__pills">%s</div>\n'
            '      </article>' % (g["id"], g["emoji"], esc(g["title"]), esc(g["badge"]), esc(g["sub"]), pills)
        )
    body += '\n    <div class="curate" style="margin-top:26px">\n' + "\n".join(cards) + "\n    </div>\n"
    # 전체 목록 grid too
    if tid == "featured":
        ids = []
        for g in data["featured"]:
            for it in g["items"]:
                if it not in ids:
                    ids.append(it)
        klist = [x for x in data["kaomoji"] if x["t"] in ids]
        js_ids = json.dumps(ids, ensure_ascii=False)
        body += '''
    <div class="section__head" style="margin-top:30px">
      <div><h2 class="section__title" style="font-size:clamp(20px,3vw,28px)">추천 이모지 전체 카드</h2></div>
    </div>
    <div class="grid page-grid" id="pageGrid" data-grid="kaomoji" data-ids="%s"></div>
''' % esc(js_ids)
    else:
        ids = []
        for g in data["season"]:
            for it in g["items"]:
                if it not in ids:
                    ids.append(it)
        js_ids = json.dumps(ids, ensure_ascii=False)
        body += '''
    <div class="section__head" style="margin-top:30px">
      <div><h2 class="section__title" style="font-size:clamp(20px,3vw,28px)">시즌 이모티콘 전체 카드</h2></div>
    </div>
    <div class="grid page-grid" id="pageGrid" data-grid="custom" data-ids="%s"></div>
    <div class="wrap" style="padding:0">
''' % esc(js_ids) + ad_slot("mid") + '''
    </div>
'''
    extra_ld = lds(breadcrumb_ld(crumbs), collection_ld(c["h1"], c["desc"], path), faq_ld_ko(c.get("faq", [])))
    doc_page(path, c["title"], c["desc"], c["keywords"], c["h1"], c["lead"], body, extra_ld, crumbs, related, "TOPIC")


# ---------------------------------------------------------------------------
# 가이드 페이지
# ---------------------------------------------------------------------------

def build_guide(gid, c):
    path = "/guide/%s.html" % gid
    crumbs = [("가이드", "/#guide"), (c["h1"], path)]
    related = related_html("함께 보면 좋은 페이지", [(h, t) for h, t in RELATED_GUIDES if not h.endswith(gid + ".html")] + [("/", "카와와이모지 홈")])
    body = "\n".join("      <p>%s</p>" % esc(p) for p in c["paras"])
    body += "\n" + tips_html(c["tips"])
    body += "\n" + f'''
    <div class="page-tools">
      <h2 style="margin:0 0 10px;font-size:20px;font-weight:800">바로 복사해 보기</h2>
      <div class="curate__pills">
'''
    # copy pills: first tips' example or from examples; use examples parsed lightly
    examples = []
    for t in c["tips"]:
        if ":" in t:
            tail = t.split(":", 1)[1]
            for part in tail.split(","):
                part = part.strip()
                if part and len(part) <= 28 and any(ord(ch) > 127 or ch in "()[]{}<>^_^" for ch in part) and "→" not in part and "설정" not in part:
                    examples.append(part)
    seen = set()
    ex_html = []
    for e in examples[:10]:
        if e in seen:
            continue
        seen.add(e)
        ex_html.append('<button class="pill-copy" type="button" data-copy="%s" data-label="%s">%s</button>' % (esc(e), esc(e), esc(e)))
    body += "\n".join(ex_html) + "\n      </div>\n    </div>\n"
    if gid in ("instagram-line-break",):
        body += '''
    <div class="page-tools" id="lineBreakTools">
      <h2 style="margin:0 0 6px;font-size:20px;font-weight:800">인스타 줄바꿈 도구 — 투명 공백 복사</h2>
      <div class="blank-list" id="blankList"></div>
    </div>
'''
    body += "\n" + faq_html(c.get("faq", []))
    extra_ld = lds(breadcrumb_ld(crumbs), collection_ld(c["h1"], c["desc"], path), faq_ld_ko(c.get("faq", [])))
    if gid == "iphone-text-replacement":
        extra_ld += "\n" + ld({
            "@context": "https://schema.org", "@type": "HowTo",
            "name": "아이폰·갤럭시 텍스트 대치로 카오모지 등록하기", "inLanguage": "ko",
            "step": [
                {"@type": "HowToStep", "name": "설정 열기", "text": "아이폰은 설정 → 일반 → 키보드 → 텍스트 대치, 갤럭시는 설정 → 일반 관리 → 삼성 키보드 설정 → 텍스트 단축어를 엽니다."},
                {"@type": "HowToStep", "name": "구문 입력", "text": "구문(확장 텍스트) 칸에 자주 쓰는 카오모지나 특수문자를 붙여 넣습니다."},
                {"@type": "HowToStep", "name": "단축키 저장", "text": "kk1, hb처럼 기억하기 쉬운 영문·숫자 단축키를 입력하고 저장합니다."},
            ],
        })
    doc_page(path, c["title"], c["desc"], c["keywords"], c["h1"], c["lead"], body, extra_ld, crumbs, related, "GUIDE")


# ---------------------------------------------------------------------------
# 문의 페이지
# ---------------------------------------------------------------------------

def build_contact():
    c = CONTACT_PAGE
    path = "/contact.html"
    crumbs = [("문의하기", path)]
    related = related_html("도움이 되는 페이지", [("/about.html", "서비스 소개"), ("/privacy.html", "개인정보처리방침"), ("/terms.html", "이용약관"), ("/#faq", "자주 묻는 질문"), ("/", "카와와이모지 홈")])
    body = "\n".join("      <p>%s</p>" % esc(p) for p in c["paras"])
    body += "\n" + faq_html(c.get("faq", []))
    extra_ld = lds(breadcrumb_ld(crumbs), collection_ld(c["h1"], c["desc"], path), faq_ld_ko(c.get("faq", [])))
    doc_page(path, c["title"], c["desc"], c["keywords"], c["h1"], c["lead"], body, extra_ld, crumbs, related, "CONTACT")


# ---------------------------------------------------------------------------
# sitemap
# ---------------------------------------------------------------------------

def build_sitemap(data):
    urls = [("/", "1.0", "weekly"), ("/en", "0.9", "weekly"), ("/ja", "0.9", "weekly")]
    for cid in CAT_PAGES:
        urls.append(("/category/%s.html" % cid, "0.8", "monthly"))
    for tid in TOPIC_PAGES:
        urls.append(("/category/%s.html" % tid, "0.8", "weekly"))
    for gid in GUIDE_PAGES:
        urls.append(("/guide/%s.html" % gid, "0.7", "monthly"))
    for p in ("/about.html", "/contact.html", "/privacy.html", "/terms.html"):
        urls.append((p, "0.4", "yearly"))
    rows = []
    for path, prio, freq in urls:
        rows.append(
            '  <url>\n    <loc>%s%s</loc>\n    <lastmod>2026-12-25</lastmod>\n    <changefreq>%s</changefreq>\n    <priority>%s</priority>\n  </url>'
            % (SITE, path, freq, prio)
        )
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(rows) + "\n</urlset>\n"
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(sm)
    print("sitemap.xml written:", len(urls), "urls")


# ---------------------------------------------------------------------------

def build_all(data, m, ko_html):
    lang_page(EN, data, "en")
    lang_page(JA, data, "ja")
    for cid, c in CAT_PAGES.items():
        build_category(data, cid, c)
    for tid, c in TOPIC_PAGES.items():
        build_topic(data, tid, c, ko_html)
    for gid, c in GUIDE_PAGES.items():
        build_guide(gid, c)
    build_contact()
    build_sitemap(data)
