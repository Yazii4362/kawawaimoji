/* ==========================================================================
   카와와이모지 (KAWAWAIMOJI) — 서브페이지(카테고리 · 가이드 · 문의) 스크립트
   데이터 그리드 렌더 · 투명 공백 도구 · 원클릭 복사 + 토스트
   ========================================================================== */
(function () {
  "use strict";

  var D = window.KAWAWA_DATA || { kaomoji: [], symbols: [], symCategories: [], blanks: [] };
  var grid = document.getElementById("pageGrid");
  var countEl = document.getElementById("gridCount");
  var chipsEl = document.getElementById("pageChips");
  var state = { symCat: (grid && grid.getAttribute("data-symcat")) || "all" };

  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (ch) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[ch];
    });
  }

  function cardHTML(item, type) {
    var t = item.t;
    var long = t.length > 22 ? " card--long" : "";
    var wide = t.length >= 13 ? " cell--wide" : "";
    var sym = type === "s" ? " card--sym" : "";
    var rare = item.rare ? '<span class="card__rare" title="일부 기기에서 네모(□)로 보일 수 있어요">일부 기기</span>' : "";
    return (
      '<div class="cell' + wide + '">' +
        '<button class="card' + long + sym + '" type="button" data-copy="' + esc(t) + '" data-type="' + type + '" data-c="' + esc(item.c || "") + '"' +
        ' aria-label="' + esc(t) + ' 복사하기" title="눌러서 복사">' +
          '<span class="card__t">' + esc(t) + "</span>" + rare +
        "</button>" +
      "</div>"
    );
  }

  function renderGrid() {
    if (!grid) return;
    var mode = grid.getAttribute("data-grid");
    var items = [];
    if (mode === "kaomoji") {
      var idsRaw = grid.getAttribute("data-ids");
      if (idsRaw) {
        var ids = JSON.parse(idsRaw);
        items = D.kaomoji.filter(function (x) { return ids.indexOf(x.t) !== -1; });
        items.sort(function (a, b) { return ids.indexOf(a.t) - ids.indexOf(b.t); });
        // 목록에 없는 카오모지(추천 큐레이션 전용)도 카드로 보여 주기
        ids.forEach(function (t) {
          if (!D.kaomoji.some(function (x) { return x.t === t; })) items.push({ t: t, c: "featured" });
        });
      } else {
        var cat = grid.getAttribute("data-cat");
        items = D.kaomoji.filter(function (x) { return x.c === cat; });
      }
      grid.innerHTML = items.map(function (x) { return cardHTML(x, "k"); }).join("");
    } else if (mode === "symbols") {
      items = state.symCat === "all" ? D.symbols : D.symbols.filter(function (x) { return x.c === state.symCat; });
      grid.innerHTML = items.map(function (x) { return cardHTML(x, "s"); }).join("");
    } else if (mode === "custom") {
      var list = JSON.parse(grid.getAttribute("data-ids") || "[]");
      items = list.map(function (t) { return { t: t, c: "season" }; });
      grid.innerHTML = items.map(function (x) { return cardHTML(x, "k"); }).join("");
    }
    if (countEl) countEl.innerHTML = "<b>" + items.length + "</b>개";
  }

  function buildChips() {
    if (!chipsEl) return;
    chipsEl.innerHTML =
      '<button class="chip" type="button" data-symcat="all" aria-pressed="' + (state.symCat === "all") + '">전체</button>' +
      D.symCategories.map(function (c) {
        return '<button class="chip" type="button" data-symcat="' + c.id + '" aria-pressed="' + (state.symCat === c.id) + '">' + esc(c.label) + "</button>";
      }).join("");
  }
  if (chipsEl) {
    buildChips();
    chipsEl.addEventListener("click", function (e) {
      var btn = e.target.closest("[data-symcat]");
      if (!btn) return;
      state.symCat = btn.getAttribute("data-symcat");
      buildChips();
      renderGrid();
    });
  }

  function renderBlanks() {
    var box = document.getElementById("blankList");
    if (!box) return;
    box.innerHTML = D.blanks.map(function (b) {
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

  /* ---------- 복사 + 토스트 ---------- */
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

  var toastTimer;
  function showToast(text, label) {
    var toast = document.getElementById("copyToast");
    var tb = document.getElementById("copyToastText");
    if (!toast) return;
    tb.textContent = label || text.replace(/\n/g, " ⏎ ").replace(/[ ]{2,}/g, " ");
    toast.classList.add("is-on");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { toast.classList.remove("is-on"); }, 1800);
  }

  document.addEventListener("click", function (e) {
    var btn = e.target.closest("[data-copy]");
    if (!btn) return;
    var text = btn.getAttribute("data-copy");
    var label = btn.getAttribute("data-label");
    var done = function (ok) {
      if (!ok) {
        showToast(text, "복사 권한이 없어요. 길게 눌러 직접 복사해 주세요.");
        return;
      }
      if (btn.classList.contains("card") || btn.classList.contains("pill-copy")) {
        btn.classList.add("is-copied");
        setTimeout(function () { btn.classList.remove("is-copied"); }, 650);
      }
      showToast(text, label);
    };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(function () { done(true); }, function () { done(legacyCopy(text)); });
    } else {
      done(legacyCopy(text));
    }
  });

  renderBlanks();
  renderGrid();
})();
