/* ==========================================================================
   카와와이모지 광고 설정
   --------------------------------------------------------------------------
   Google AdSense 광고 단위를 만들면 아래 slots 값에 슬롯 ID(숫자 10자리)를 넣어 주세요.
   값이 비어 있는 동안에는 페이지의 3개 광고 자리에 깔끔한 "광고 영역" 안내가 보입니다.
   값이 들어가는 순간 해당 자리가 실제 광고 단위로 바뀝니다.
   ========================================================================== */
window.KAWAWA_AD_CONFIG = {
  enabled: true,
  adsense: {
    client: "ca-pub-3376087818534224",
    slots: {
      top: "",     /* 히어로·검색바 바로 아래 (상단 가로형) */
      mid: "",     /* 카오모지 섹션과 인스타 특수문자 섹션 사이 (인피드형) */
      bottom: ""   /* FAQ·가이드와 푸터 사이 (하단 가로형) */
    }
  }
};

(function () {
  var cfg = window.KAWAWA_AD_CONFIG || {};
  if (!cfg.enabled) return;
  var slots = Array.prototype.slice.call(document.querySelectorAll(".ad-slot"));
  slots.forEach(function (el) {
    var key = el.getAttribute("data-slot") || "";
    var slotId = (cfg.adsense.slots || {})[key];
    var ins = el.querySelector("ins.adsbygoogle");
    if (!slotId || !ins) return;
    ins.setAttribute("data-ad-slot", slotId);
    el.classList.add("is-live");
    el.setAttribute("data-ad-state", "adsense");
    try { (window.adsbygoogle = window.adsbygoogle || []).push({}); } catch (e) {}
  });
})();
