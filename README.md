# 카와와이모지 (KAWAWAIMOJI) · 카오모지 & 인스타 특수문자 원클릭 복사

> 카오모지(KAOMOJI) + 와와타로(WAWA_tarot)의 천사·악마 치와와 마스코트를 합친 이름입니다. 마스코트 이미지(`img/wawa-*.webp`, `img/*-icon.webp`, 파비콘·OG)는 `Yazii4362/WAWA_tarot`의 에셋을 그대로 사용했습니다.

일본 이모티콘(카오모지) 424개와 인스타그램 프로필 특수문자 194개를 검색하고 누르면 바로 클립보드에 복사되는 정적 웹사이트입니다. 빌드 과정 없이 그대로 Vercel에 배포됩니다.

- 라이브: https://kawawaimoji.vercel.app
- 다국어: `/` (한국어) · `/en` (English) · `/ja` (日本語) — 헤더 🌐 언어 버튼
- 서브페이지: `/category/*.html` (카테고리 14 + 토픽 4) · `/guide/*.html` (가이드 6) · `/about.html` · `/contact.html` · `/privacy.html` · `/terms.html`
- 구성: `index.html`(복사 도구·추천·시즌·가이드·FAQ), `data.js`, `app.js`, `page.js`, `i18n.js`, `styles.css`, `sitemap.xml`(31 URL), `robots.txt`, `ads.txt`, `site.webmanifest`

## 기능

- **원클릭 복사**: 카드·알약을 누르면 클립보드 복사 + 하단 토스트
- **⭐ 추천 이모지 · 🎄 지금 이 시즌!**: 천사·악마 와와(강아지)·호비아카·코케트·감성·기본 만능 / 크리스마스·겨울·연말·새해 큐레이션 카드
- **검색**: 한국어 키워드·감정·카테고리 검색 (`고양이`, `하트`, `화남`, `구분선` …), EN/JA 페이지는 현지어 카테고리·키워드 검색
- **카테고리**: 카오모지 14종 + 인기 + 전체, 특수문자 6종 (대표 카오모지가 붙은 칩)
- **모바일 3열 컴팩트 그리드**: 긴 카오모지는 2칸 자동 확장, 화면을 열면 바로 이모티콘 그리드가 보임
- **즐겨찾기·최근 복사**: 브라우저 `localStorage`에만 저장 (`kawawaimoji:*`)
- **인스타 줄바꿈**: 투명 공백(⠀, U+2800) 5종 원클릭 복사
- **프로필 바이오 꾸미기**: 입력한 문구에 특수문자 장식 18종 미리보기·복사
- **가이드 8편 + FAQ 6문항**, JSON-LD(`WebApplication`, `WebSite`, `FAQPage`), hreflang(ko/en/ja/x-default)
- **퍼플 & 블루 div 테두리 테마**: `#8B5CF6` / `#C4B5FD` · `#3B82F6` / `#93C5FD`, 배경은 순백

## 광고 (Google AdSense 3슬롯)

- 퍼블리셔 ID: `ca-pub-3376087818534224` (`ads.txt` 포함)
- 슬롯 자리: `top`(검색바 아래) · `mid`(카오모지↔특수문자 사이) · `bottom`(FAQ·가이드와 푸터 사이)
- 광고 단위 발급 전에는 각 자리에 “광고 영역” 안내만 표시됩니다. `ad-config.js`의 `slots`에 슬롯 ID(숫자 10자리)를 넣으면 해당 자리가 실제 광고로 바뀝니다.

## 수정·재생성

```bash
python3 build/make_data.py        # data.js (목록·추천/시즌 큐레이션 수정 후)
python3 build/make_site.py        # index.html + en/ ja/ + category/ guide/ contact.html + sitemap.xml
LD_LIBRARY_PATH=/workspace/.cache/libs/usr/lib/x86_64-linux-gnu python3 build/render_og.py   # img/og.png (1200×630)
python3 build/verify.py           # Playwright 메인 검증 (로컬 / 인자로 라이브 URL)
python3 build/verify_links.py     # 전 페이지 SEO·링크·sitemap 검증 (--live 로 라이브 확인)
```

모든 검색·복사 처리는 브라우저에서만 실행되며 입력값은 서버로 전송·저장되지 않습니다.

문의: image4362@gmail.com
