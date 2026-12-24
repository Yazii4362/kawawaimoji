/* ==========================================================================
   카와와모지 (KAWAWAMOJI) — 원클릭 복사 · 검색 · 즐겨찾기 · 최근 복사 · 꾸미기 도구
   ========================================================================== */
(function () {
  "use strict";

  var D = window.KAWAWA_DATA || { categories: [], symCategories: [], kaomoji: [], symbols: [], templates: [], blanks: [] };

  var KAO_PAGE = 48;
  var SYM_PAGE = 36;
  var RECENT_MAX = 10;
  var KEY_FAV = "kawawamoji:favorites";
  var KEY_RECENT = "kawawamoji:recent";

  var $ = function (sel, el) { return (el || document).querySelector(sel); };
  var $$ = function (sel, el) { return Array.prototype.slice.call((el || document).querySelectorAll(sel)); };

  /* ---------- 라벨 맵 ---------- */
  var CAT_LABEL = {};
  D.categories.forEach(function (c) { CAT_LABEL[c.id] = c.label; });
  D.symCategories.forEach(function (c) { CAT_LABEL[c.id] = c.label; });

  /* ---------- 상태 ---------- */
  var state = { q: "", cat: "pop", symCat: "all", kPage: 1, sPage: 1 };
  var favorites = readStore(KEY_FAV, []);
  var recent = readStore(KEY_RECENT, []);

  var HEART_SVG =
    '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 21.2c-.4 0-.8-.14-1.1-.4C6.2 16.6 2.6 13.3 2.6 9.2 2.6 6 5.1 3.6 8.1 3.6c1.6 0 3 .72 3.9 1.94.9-1.22 2.3-1.94 3.9-1.94 3 0 5.5 2.4 5.5 5.6 0 4.1-3.6 7.4-8.3 11.6-.3.26-.7.4-1.1.4z"/></svg>';

  /* ---------- 저장소 ---------- */
  function readStore(key, fallback) {
    try {
      var raw = localStorage.getItem(key);
      if (!raw) return fallback;
      var v = JSON.parse(raw);
      return Array.isArray(v) ? v : fallback;
    } catch (e) { return fallback; }
  }
  function writeStore(key, value) {
    try { localStorage.setItem(key, JSON.stringify(value)); } catch (e) { /* 저장 불가 환경 무시 */ }
  }

  /* ---------- 유틸 ---------- */
  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (ch) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[ch];
    });
  }
  function debounce(fn, ms) {
    var t;
    return function () {
      var args = arguments, ctx = this;
      clearTimeout(t);
      t = setTimeout(function () { fn.apply(ctx, args); }, ms);
    };
  }
  function isFav(type, text) {
    return favorites.some(function (f) { return f.type === type && f.t === text; });
  }
  function slug(type, text) { return type + "|" + text; }

  /* ---------- DOM ---------- */
  var els = {
    catChips: $("#catChips"),
    symChips: $("#symChips"),
    searchInput: $("#searchInput"),
    searchClear: $("#searchClear"),
    recentBar: $("#recentBar"),
    recentList: $("#recentList"),
    recentClear: $("#recentClear"),
    searchResults: $("#searchResults"),
    searchTitle: $("#searchTitle"),
    searchCount: $("#searchCount"),
    searchGrid: $("#searchGrid"),
    searchEmpty: $("#searchEmpty"),
    kaomoji: $("#kaomoji"),
    kaomojiTitle: $("#kaomojiTitle"),
    kaomojiCount: $("#kaomojiCount"),
    kaomojiGrid: $("#kaomojiGrid"),
    kaomojiEmpty: $("#kaomojiEmpty"),
    moreKaomojiWrap: $("#moreKaomojiWrap"),
    moreKaomoji: $("#moreKaomoji"),
    symbols: $("#symbols"),
    symbolTitle: $("#symbolTitle"),
    symbolCount: $("#symbolCount"),
    symbolGrid: $("#symbolGrid"),
    moreSymWrap: $("#moreSymWrap"),
    moreSym: $("#moreSym"),
    favSection: $("#favSection"),
    favGrid: $("#favGrid"),
    favEmpty: $("#favEmpty"),
    favClearAll: $("#favClearAll"),
    blankList: $("#blankList"),
    bioList: $("#bioList"),
    bioInput: $("#bioInput"),
    toast: $("#toast"),
    toastLabel: $("#toastLabel"),
    toastText: $("#toastText"),
    toTop: $("#toTop"),
    favCount: $("#favCount"),
    favChipCount: $("#favChipCount"),
    adMidWrap: $("#adMidWrap")
  };

  /* ---------- 카드 HTML ---------- */
  function cellHTML(item, type, opts) {
    opts = opts || {};
    var fav = isFav(type, item.t);
    var long = item.t.length > 22 ? " card--long" : "";
    var cls = "card" + long + (type === "s" ? " card--sym" : "");
    var tag = opts.tag ? '<span class="card__tag">' + esc(CAT_LABEL[item.c] || "") + "</span>" : "";
    var rare = item.rare ? '<span class="card__rare" title="일부 기기에서 네모(□)로 보일 수 있어요">일부 기기</span>' : "";
    return (
      '<div class="cell">' +
        '<button class="' + cls + '" type="button" data-copy="' + esc(item.t) + '" data-type="' + type + '" data-c="' + esc(item.c) + '"' +
        ' aria-label="' + esc(item.t) + ' 복사하기" title="눌러서 복사">' +
          '<span class="card__t">' + esc(item.t) + "</span>" + tag + rare +
        "</button>" +
        '<button class="cell__fav' + (fav ? " is-on" : "") + '" type="button" data-fav-btn data-type="' + type + '" data-c="' + esc(item.c) + '"' +
        ' data-text="' + esc(item.t) + '" aria-pressed="' + (fav ? "true" : "false") + '"' +
        ' aria-label="' + esc(item.t) + " 즐겨찾기 " + (fav ? "해제" : "추가") + '" title="즐겨찾기">' + HEART_SVG + "</button>" +
      "</div>"
    );
  }

  /* ---------- 카테고리 칩 ---------- */
  function buildChips() {
    var favChip =
      '<button class="chip chip--fav" type="button" data-cat="fav" aria-pressed="' + (state.cat === "fav") + '">' +
      HEART_SVG + '<span>즐겨찾기</span><b id="favChipCount">' + favorites.length + "</b></button>";

    var ordered = D.categories.slice().sort(function (a, b) {
      var rank = { pop: 0, all: 1 };
      var ra = rank[a.id] === undefined ? 2 : rank[a.id];
      var rb = rank[b.id] === undefined ? 2 : rank[b.id];
      return ra - rb;
    });

    els.catChips.innerHTML = favChip + ordered.map(function (c) {
      return '<button class="chip" type="button" data-cat="' + c.id + '" aria-pressed="' + (state.cat === c.id) + '">' + esc(c.label) + "</button>";
    }).join("");
    els.favChipCount = $("#favChipCount");

    els.symChips.innerHTML =
      '<button class="chip" type="button" data-symcat="all" aria-pressed="' + (state.symCat === "all") + '">전체</button>' +
      D.symCategories.map(function (c) {
        return '<button class="chip" type="button" data-symcat="' + c.id + '" aria-pressed="' + (state.symCat === c.id) + '">' + esc(c.label) + "</button>";
      }).join("");
  }

  function syncChipPressed() {
    $$("[data-cat]", els.catChips).forEach(function (b) {
      b.setAttribute("aria-pressed", String(!state.q.trim() && b.getAttribute("data-cat") === state.cat));
    });
    $$("[data-symcat]", els.symChips).forEach(function (b) {
      b.setAttribute("aria-pressed", String(b.getAttribute("data-symcat") === state.symCat));
    });
  }

  /* ---------- 목록 ---------- */
  function kaomojiList() {
    var all = D.kaomoji;
    if (state.cat === "all") return all;
    if (state.cat === "pop") {
      return all.filter(function (x) { return x.p; }).sort(function (a, b) { return a.p - b.p; });
    }
    return all.filter(function (x) { return x.c === state.cat; });
  }

  function symbolList() {
    if (state.symCat === "all") return D.symbols;
    return D.symbols.filter(function (x) { return x.c === state.symCat; });
  }

  function searchAll(query) {
    var tokens = query.toLowerCase().split(/\s+/).filter(Boolean);
    if (!tokens.length) return [];
    var out = [];
    function match(item, type) {
      var cat = CAT_LABEL[item.c] || "";
      var hay = (item.t + " " + item.k + " " + cat + " " +
        (type === "k" ? "카오모지 이모티콘 얼굴 표정 일본" : "인스타 인스타그램 특수문자 기호 장식 프로필")).toLowerCase();
      return tokens.every(function (tk) { return hay.indexOf(tk) !== -1; });
    }
    D.kaomoji.forEach(function (x) { if (match(x, "k")) { out.push({ item: x, type: "k" }); } });
    D.symbols.forEach(function (x) { if (match(x, "s")) { out.push({ item: x, type: "s" }); } });
    return out;
  }

  /* ---------- 렌더 ---------- */
  function render() {
    var q = state.q.trim();
    syncChipPressed();

    if (q) {
      els.kaomoji.hidden = true;
      els.symbols.hidden = true;
      els.favSection.hidden = true;
      if (els.adMidWrap) els.adMidWrap.hidden = true;
      els.searchResults.hidden = false;
      renderSearch(q);
      return;
    }

    els.searchResults.hidden = true;

    if (state.cat === "fav") {
      els.kaomoji.hidden = true;
      els.symbols.hidden = true;
      if (els.adMidWrap) els.adMidWrap.hidden = true;
      els.favSection.hidden = false;
      renderFavorites();
      return;
    }

    els.favSection.hidden = true;
    els.kaomoji.hidden = false;
    els.symbols.hidden = false;
    if (els.adMidWrap) els.adMidWrap.hidden = false;
    renderKaomoji();
    renderSymbols();
  }

  function renderKaomoji() {
    var items = kaomojiList();
    var shown = items.slice(0, state.kPage * KAO_PAGE);
    els.kaomojiGrid.innerHTML = shown.map(function (x) { return cellHTML(x, "k"); }).join("");
    els.kaomojiCount.innerHTML = "<b>" + items.length + "</b>개";

    var label = CAT_LABEL[state.cat] || "인기";
    if (state.cat === "pop") els.kaomojiTitle.textContent = "지금 많이 찾는 카오모지";
    else if (state.cat === "all") els.kaomojiTitle.textContent = "모든 카오모지";
    else els.kaomojiTitle.textContent = label + " 카오모지";

    els.kaomojiGrid.hidden = items.length === 0;
    els.kaomojiEmpty.hidden = items.length !== 0;
    els.moreKaomojiWrap.hidden = shown.length >= items.length;
  }

  function renderSymbols() {
    var items = symbolList();
    var shown = items.slice(0, state.sPage * SYM_PAGE);
    els.symbolGrid.innerHTML = shown.map(function (x) { return cellHTML(x, "s"); }).join("");
    els.symbolCount.innerHTML = "<b>" + items.length + "</b>개";
    els.symbolTitle.textContent = state.symCat === "all" ? "인스타 특수문자 전체" : (CAT_LABEL[state.symCat] || "특수문자") + " 특수문자";
    els.moreSymWrap.hidden = shown.length >= items.length;
  }

  function renderSearch(q) {
    var res = searchAll(q);
    var k = res.filter(function (r) { return r.type === "k"; }).length;
    var s = res.length - k;
    els.searchTitle.textContent = "‘" + q + "’ 검색 결과";
    els.searchCount.innerHTML = "<b>" + res.length + "</b>개 <span class='search-mix'>카오모지 " + k + " · 특수문자 " + s + "</span>";
    els.searchGrid.innerHTML = res.map(function (r) { return cellHTML(r.item, r.type, { tag: true }); }).join("");
    els.searchGrid.hidden = res.length === 0;
    els.searchEmpty.hidden = res.length !== 0;
  }

  function renderFavorites() {
    els.favGrid.innerHTML = favorites.map(function (f) {
      return cellHTML({ t: f.t, c: f.c }, f.type, { tag: true });
    }).join("");
    var has = favorites.length > 0;
    els.favGrid.hidden = !has;
    els.favEmpty.hidden = has;
    els.favClearAll.hidden = !has;
  }

  function updateFavCount() {
    if (els.favCount) els.favCount.textContent = String(favorites.length);
    if (els.favChipCount) els.favChipCount.textContent = String(favorites.length);
  }

  function refreshFavButtons() {
    $$("[data-fav-btn]").forEach(function (b) {
      var on = isFav(b.getAttribute("data-type"), b.getAttribute("data-text"));
      b.classList.toggle("is-on", on);
      b.setAttribute("aria-pressed", String(on));
      var label = b.getAttribute("data-text") + " 즐겨찾기 " + (on ? "해제" : "추가");
      b.setAttribute("aria-label", label);
    });
  }

  /* ---------- 최근 복사 ---------- */
  function addRecent(text, type) {
    recent = recent.filter(function (r) { return !(r.t === text && r.type === type); });
    recent.unshift({ t: text, type: type });
    if (recent.length > RECENT_MAX) recent.length = RECENT_MAX;
    writeStore(KEY_RECENT, recent);
    renderRecent();
  }

  function renderRecent() {
    if (!recent.length) {
      els.recentBar.hidden = true;
      els.recentList.innerHTML = "";
      return;
    }
    els.recentBar.hidden = false;
    els.recentList.innerHTML = recent.map(function (r) {
      var long = r.t.length > 22 ? " recent__item--long" : "";
      return '<button class="recent__item' + long + '" type="button" data-copy="' + esc(r.t) + '" data-type="' + r.type + '" aria-label="' + esc(r.t) + ' 다시 복사">' + esc(r.t) + "</button>";
    }).join("");
  }

  /* ---------- 즐겨찾기 토글 ---------- */
  function toggleFav(type, c, text) {
    var idx = -1;
    for (var i = 0; i < favorites.length; i++) {
      if (favorites[i].type === type && favorites[i].t === text) { idx = i; break; }
    }
    if (idx >= 0) favorites.splice(idx, 1);
    else favorites.unshift({ t: text, c: c, type: type });
    writeStore(KEY_FAV, favorites);
    updateFavCount();
    refreshFavButtons();
    if (state.cat === "fav" && !state.q.trim()) renderFavorites();
  }

  /* ---------- 복사 ---------- */
  function legacyCopy(text) {
    var ta = document.createElement("textarea");
    ta.value = text;
    ta.setAttribute("readonly", "");
    ta.style.position = "fixed";
    ta.style.top = "-1000px";
    ta.style.opacity = "0";
    document.body.appendChild(ta);
    ta.select();
    var ok = false;
    try { ok = document.execCommand("copy"); } catch (e) { ok = false; }
    document.body.removeChild(ta);
    return ok;
  }

  function doCopy(text, meta) {
    meta = meta || {};
    var done = function (ok) {
      if (!ok) {
        showToast(text, "복사 권한이 없어요. 길게 눌러 직접 복사해 주세요.");
        return;
      }
      if (meta.cell) {
        meta.cell.classList.add("is-copied");
        setTimeout(function () { meta.cell.classList.remove("is-copied"); }, 650);
      }
      if (meta.type === "k" || meta.type === "s") addRecent(text, meta.type);
      showToast(text, meta.label);
    };

    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(function () { done(true); }, function () { done(legacyCopy(text)); });
    } else {
      done(legacyCopy(text));
    }
  }

  var toastTimer;
  function showToast(text, label) {
    els.toastLabel.textContent = "복사했어요!";
    if (label) {
      els.toastText.textContent = label;
    } else {
      var disp = text.replace(/\n/g, " ⏎ ").replace(/[ ]{2,}/g, " ");
      els.toastText.textContent = disp;
    }
    els.toastText.hidden = !els.toastText.textContent;
    els.toast.classList.add("is-on");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { els.toast.classList.remove("is-on"); }, 1800);
  }

  /* ---------- 도구: 투명 공백 ---------- */
  function renderBlanks() {
    els.blankList.innerHTML = D.blanks.map(function (b, i) {
      return (
        '<div class="blank">' +
          '<div class="blank__info"><strong>' + esc(b.label) + "</strong><span>" + esc(b.desc) + "</span></div>" +
          '<div class="blank__row">' +
            '<code class="blank__preview">' + esc(b.value) + "</code>" +
            '<button class="btn btn--sky" type="button" data-copy="' + esc(b.value) + '" data-label="' + esc(b.label) + '">복사</button>' +
          "</div>" +
        "</div>"
      );
    }).join("");
  }

  /* ---------- 도구: 바이오 꾸미기 ---------- */
  function renderBio() {
    var raw = (els.bioInput.value || "").trim() || "카와와모지";
    els.bioList.innerHTML = D.templates.map(function (t) {
      var text = t.tpl.replace("{t}", raw);
      return (
        '<button class="bio-item" type="button" data-copy="' + esc(text) + '" data-label="' + esc(t.label) + ' 꾸미기">' +
          '<span class="bio-item__t">' + esc(text) + "</span>" +
          '<span class="bio-item__c">복사</span>' +
        "</button>"
      );
    }).join("");
  }

  /* ---------- 이벤트 ---------- */
  els.catChips.addEventListener("click", function (e) {
    var btn = e.target.closest("[data-cat]");
    if (!btn) return;
    state.cat = btn.getAttribute("data-cat");
    state.kPage = 1;
    if (state.q) {
      state.q = "";
      els.searchInput.value = "";
      els.searchClear.hidden = true;
    }
    render();
  });

  els.symChips.addEventListener("click", function (e) {
    var btn = e.target.closest("[data-symcat]");
    if (!btn) return;
    state.symCat = btn.getAttribute("data-symcat");
    state.sPage = 1;
    render();
  });

  function onSearchInput() {
    state.q = els.searchInput.value;
    state.kPage = 1;
    state.sPage = 1;
    els.searchClear.hidden = !state.q;
    render();
  }
  els.searchInput.addEventListener("input", debounce(onSearchInput, 80));
  els.searchInput.addEventListener("keydown", function (e) {
    if (e.key === "Escape") {
      els.searchInput.value = "";
      onSearchInput();
    }
    if (e.key === "Enter") {
      onSearchInput();
      var target = $("#searchResults");
      if (target && !target.hidden) target.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  });
  els.searchClear.addEventListener("click", function () {
    els.searchInput.value = "";
    state.q = "";
    els.searchClear.hidden = true;
    render();
    els.searchInput.focus();
  });

  els.moreKaomoji.addEventListener("click", function () {
    state.kPage += 1;
    renderKaomoji();
  });
  els.moreSym.addEventListener("click", function () {
    state.sPage += 1;
    renderSymbols();
  });

  els.recentClear.addEventListener("click", function () {
    recent = [];
    writeStore(KEY_RECENT, recent);
    renderRecent();
  });

  els.favClearAll.addEventListener("click", function () {
    favorites = [];
    writeStore(KEY_FAV, favorites);
    updateFavCount();
    renderFavorites();
    refreshFavButtons();
  });

  els.bioInput.addEventListener("input", renderBio);

  $$("[data-tag]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var tag = btn.getAttribute("data-tag");
      els.searchInput.value = tag;
      state.q = tag;
      state.kPage = 1;
      els.searchClear.hidden = false;
      render();
      var target = $("#searchResults");
      if (target && !target.hidden) target.scrollIntoView({ behavior: "smooth", block: "start" });
    });
  });

  $$("[data-action='open-favorites']").forEach(function (btn) {
    btn.addEventListener("click", function () {
      state.cat = "fav";
      state.kPage = 1;
      if (state.q) {
        state.q = "";
        els.searchInput.value = "";
        els.searchClear.hidden = true;
      }
      render();
      var bar = $("#filterbar");
      if (bar) window.scrollTo({ top: Math.max(0, bar.offsetTop - 1), behavior: "smooth" });
    });
  });

  document.addEventListener("click", function (e) {
    var favBtn = e.target.closest("[data-fav-btn]");
    if (favBtn) {
      toggleFav(favBtn.getAttribute("data-type"), favBtn.getAttribute("data-c"), favBtn.getAttribute("data-text"));
      return;
    }
    var copyBtn = e.target.closest("[data-copy]");
    if (copyBtn) {
      doCopy(copyBtn.getAttribute("data-copy"), {
        type: copyBtn.getAttribute("data-type"),
        label: copyBtn.getAttribute("data-label"),
        cell: copyBtn.classList.contains("card") ? copyBtn : null
      });
    }
  });

  var lastScrollY = 0;
  window.addEventListener("scroll", function () {
    lastScrollY = window.scrollY || window.pageYOffset || 0;
    els.toTop.hidden = lastScrollY < 900;
  }, { passive: true });

  els.toTop.addEventListener("click", function () {
    window.scrollTo({ top: 0, behavior: "smooth" });
  });

  /* ---------- 시작 ---------- */
  try {
    var q0 = new URLSearchParams(location.search).get("q");
    if (q0) {
      els.searchInput.value = q0;
      state.q = q0;
      els.searchClear.hidden = false;
    }
  } catch (e) { /* 구형 브라우저 무시 */ }
  buildChips();
  renderBlanks();
  renderBio();
  renderRecent();
  updateFavCount();
  render();
})();
