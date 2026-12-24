# 카와와모지 (KAWAWAMOJI) · 카오모지 & 인스타 특수문자 원클릭 복사

> 카오모지(KAOMOJI) + 와와타로(WAWA_tarot)의 천사·악마 치와와 마스코트를 합친 이름입니다. 마스코트 이미지(`img/wawa-*.webp`, `img/*-icon.webp`, 파비콘·OG)는 `Yazii4362/WAWA_tarot`의 에셋을 그대로 사용했습니다.

일본 이모티콘(카오모지) 390개와 인스타그램 프로필 특수문자 194개를 검색하고 누르면 바로 클립보드에 복사되는 정적 웹사이트입니다. 빌드 과정 없이 그대로 Vercel에 배포됩니다.

- 라이브: https://kawawamoji.vercel.app
- 구성: `index.html`(복사 도구·가이드·FAQ), `about.html`, `privacy.html`, `terms.html`, `sitemap.xml`, `robots.txt`, `ads.txt`, `site.webmanifest`
- 데이터: `data.js` (`build/make_data.py`로 생성) · 화면 로직 `app.js` · 스타일 `styles.css`

## 기능

- **원클릭 복사**: 카드를 누르면 클립보드 복사 + 하단 토스트
- **검색**: 한국어 키워드·감정·카테고리 검색 (`고양이`, `하트`, `화남`, `구분선` …)
- **카테고리**: 카오모지 14종 + 인기 + 전체, 특수문자 6종
- **즐겨찾기·최근 복사**: 브라우저 `localStorage`에만 저장
- **인스타 줄바꿈**: 투명 공백(⠀) 5종 원클릭 복사
- **프로필 바이오 꾸미기**: 입력한 문구에 특수문자 장식 18종 미리보기·복사
- **가이드 8편 + FAQ 6문항**, JSON-LD(`WebApplication`, `WebSite`, `FAQPage`)

## 광고 (Google AdSense 3슬롯)

- 퍼블리셔 ID: `ca-pub-3376087818534224` (`ads.txt` 포함)
- 슬롯 자리: `top`(검색바 아래) · `mid`(카오모지↔특수문자 사이) · `bottom`(FAQ·가이드와 푸터 사이)
- 광고 단위 발급 전에는 각 자리에 “광고 영역” 안내만 표시됩니다. `ad-config.js`의 `slots`에 슬롯 ID(숫자 10자리)를 넣으면 해당 자리가 실제 광고로 바뀝니다.

## 수정·재생성

```bash
python3 build/make_data.py   # data.js 생성 (카오모지·특수문자 목록 수정 후)
python3 build/make_site.py   # index.html 생성 (인기 카오모지 그리드·개수 반영)
python3 build/verify.py      # 로컬 Playwright 검증 (콘솔 에러 0 · 복사·검색·즐겨찾기 등)
```

모든 검색·복사 처리는 브라우저에서만 실행되며 입력값은 서버로 전송·저장되지 않습니다.

문의: image4362@gmail.com
