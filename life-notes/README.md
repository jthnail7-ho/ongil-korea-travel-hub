# 오늘의 실속노트 — GitHub Pages SEO 블로그

- 라이브: https://jthnail7-ho.github.io/ongil-korea-travel-hub/life-notes/
- 저장소: `jthnail7-ho/ongil-korea-travel-hub` 의 `life-notes/` 서브디렉터리 (루트의 ONGIL 앱 파일은 건드리지 않음)
- 운영: 금나와 (조병호) · 매일 08:30 자동 발행

## 구조

```
life-notes/
  index.html            홈 (카테고리 필터: 전체/겨울·리빙/데스크·업무/정리·수납/트렌드·절약)
  about.html            운영 원칙·제휴 고지·채널 안내
  404.html              하위 경로 404 안내
  assets/style.css      공통 스타일 (외부 폰트·라이브러리 없음)
  assets/app.js         홈 카테고리 필터 + 카운트 자동 계산
  assets/favicon.svg    파비콘
  assets/og-default.png OG 기본 이미지 (1200×630)
  posts/YYYY-MM-DD-slug.html   개별 글
  sitemap.xml           사이트맵
  robots.txt            하위 폴더용 robots 안내
  rss.xml               RSS
  templates/post-template.html 새 글 템플릿
  scripts/new_post.py   새 글 발행 도우미 (글 HTML 생성 + 홈 카드 + sitemap + rss 갱신)
```

## 새 글 발행 방법 (매일 08:30)

1. 작업 폴더는 로컬 클론 `work/ongil-korea-travel-hub` (또는 새로 클론) 의 `life-notes/` 이다.
   ```bash
   cd work/ongil-korea-travel-hub/life-notes
   git pull --rebase
   ```
   (루트 파일은 절대 수정·삭제하지 않는다. `git status` 로 `life-notes/` 밖에 변경이 없는지 확인 후 커밋.)
2. 트렌드 모니터링(`scheduled-actions/📈-트렌드-모니터링-및-블로그-연계-초안/action.md`)이 만든 초안 `pipeline/trend-blog/{YYYY-MM-DD}.md` 를 바탕으로 `post.json` 을 작성한다.
   - 필수 항목과 형식은 `scripts/new_post.py` 상단 주석 참조.
   - 실제 뉴스·데이터랩 URL 과 실제 판매 중인 상품·가격만 적는다. 가짜 후기·과대광고·타사 상표 도용 금지.
   - 쿠팡 상품 URL 은 확인된 실제 상품 URL 이 있을 때만 넣고, 없으면
     `https://www.coupang.com/np/search?q=<상품명 URL 인코딩>` 검색 링크 + "판매자 금나와 확인" 문구를 쓴다.
   - 스마트스토어: `https://smartstore.naver.com/eunnaon/products/<상품번호>`, `https://smartstore.naver.com/keemnawa/products/<상품번호>`
   - 크몽: 판매중인 서비스만 `https://kmong.com/gig/<번호>` (현재 #938077). 심사 중인 서비스는 링크 없이 "승인 검토 중"으로만 언급.
3. 발행:
   ```bash
   python3 scripts/new_post.py /tmp/post.json
   ```
   → `posts/{date}-{slug}.html` 생성, `index.html` 카드 추가, `sitemap.xml`·`rss.xml` 갱신.
4. 확인: `git status` (life-notes 밖 변경 없음), 새 파일 접속 확인 후
   ```bash
   git add life-notes && git commit -m "life-notes: {제목}" && git push origin main
   ```
5. GitHub Pages(legacy, main 브랜치 루트)는 push 후 보통 20초~1분 안에 반영된다.
   `https://jthnail7-ho.github.io/ongil-korea-travel-hub/life-notes/...` HTTP 200 확인.

## 주의

- `ongil-korea-travel-hub` 루트 파일(`index.html`, `404.html`, `robots.txt`, `manifest.webmanifest`, `sw.js`, 아이콘, `menu-sample/`)은 ONGIL 앱 소유다. 수정·삭제 금지.
- 모든 절대 URL(canonical, og:url, og:image, JSON-LD, sitemap, rss)은 `https://jthnail7-ho.github.io/ongil-korea-travel-hub/life-notes/` 기준이다.
- 페이지 간 상대 경로: 홈→`assets/...`, `posts/...`; 글→`../assets/...`, `../index.html`, `../about.html`.
- 판매 중이 아닌 상품(품절·판매중지)은 글에 싣지 않는다. 판매 상태는 각 채널의 공개 페이지에서 확인한다.
- 공급사·제조사 상호는 상품 문구에 쓰지 않는다. 상품명·모델명·고시 정보만 사용한다.
