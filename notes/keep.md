# 지킬 기능 체크리스트

기준: 2022년 원본(태그 `legacy-start`, `.venv`, `bakerydemodb`)이 실제로 낸 결과. 2026-12-14 원본 서버(`:8040`)와 DB 복사본에서 확인했다.
한 줄은 「유저가 하는 일 → 보이는 결과」이고, 한 줄이 테스트 하나다. 줄 끝 「값:」은 테스트 데이터에 빠짐없이 넣는다.
「원본 특이」 · 「원본 버그」는 옳은 동작이 아니어도 지금 동작이라 지킨다(`notes/decisions.md`).
요청서(`notes/request.md`)의 여덟 줄 → 메뉴 K1–K2 · 블로그 K3–K6 · 빵 K7–K8 · 매장 K9–K12 · 검색 K13–K14 · 문의 K15–K18 · API K21–K25 · 데이터 K26.

## 메뉴
- [ ] K1 홈에서 위 메뉴 항목을 누르면 → 그 화면이 열린다. 로고를 누르면 → 홈으로 간다 — 값: 메뉴 순서 Breads · Locations · Blog · Gallery · Contact Us · About (모두 200), 홈 제목 「Welcome to the Wagtail Bakery!」
- [ ] K2 좁은 창에서 ☰를 누르면 → 메뉴가 열리고, 다시 누르면 → 닫힌다. 넓은 창에서는 → ☰ 없이 메뉴가 보인다 — 값: 폭 385 처음 닫힘 → 누름 열림(링크 6개) → 다시 누름 닫힘 / 폭 1280 ☰ 안 보임 · 메뉴 6개 (브라우저 테스트)

## 블로그
- [ ] K3 블로그를 열면 → 글이 최신 순으로 날짜 · 글쓴이와 함께 보인다 — 값: The Great Icelandic Baking Show(March 21, 2019 · Lightnin' Hopkins) → Desserts with Benefits(Feb. 24, 2019 · Olivia Ava) → Bread and Circuses(Feb. 14, 2019 · Olivia Ava) → The Joy of (Baking) Soda(Feb. 8, 2019 · Lightnin' Hopkins, Roberta Johnson) → The Greatest Thing Since Sliced Bread(Feb. 2, 2019 · Roberta Johnson, Lightnin' Hopkins) → Tracking Wild Yeast(Jan. 12, 2019 · Roberta Johnson)
- [ ] K4 블로그를 열면 → 태그 단추가 보인다 — 값: baking · dessert · fermentation · fire · grain · sandwich · soda · yeast
- [ ] K5 태그 yeast를 누르면 → 그 태그의 글만 남는다 — 값: 「Viewing all blog posts by yeast」, Tracking Wild Yeast · Bread and Circuses · The Joy of (Baking) Soda 순 (원본 특이: 날짜순이 아님)
- [ ] K6 글 제목을 누르면 → 글이 열린다 — 값: wild-yeast · bread-circuses · icelandic-baking · joy-baking-soda · sliced-bread · desserts-benefits 6개 모두 200

## 빵
- [ ] K7 빵 목록을 열면 → 빵마다 원산지와 종류가 같은 순서로 보인다 — 값: Bolani(Afghanistan · Flatbread), Black bread(Scandinavia · Rye bread), Bhakri(India, Pakistan · Unleavened Flatbread), Bazin(Libya · Unleavened bread), Bammy(Jamaica · Flatbread), Baguette(France · Yeast bread), Bagel(Polish/Ashkenazi Jewish · Yeast bread), Arepa(South America (Northern) · Cornbread), Appam(India (Kerala), Sri Lanka · Varies widely), Anpan(Japan · Sweet bun), Anadama(United States (New England) · Yeast bread)
- [ ] K8 빵을 누르면 → 상세 화면에 원산지와 종류가 보인다 — 값: Bagel → Polish/Ashkenazi Jewish · Yeast bread

## 매장
- [ ] K9 매장 목록을 열면 → 매장과 주소가 같은 순서로 보인다 — 값: Akranes · Hof · Höfn · Reykjavik · Selfoss · Vik
- [ ] K10 매장을 누르면 → 요일별 영업시간이 보인다 — 값: Reykjavik → MON 9 a.m.-6 p.m. · TUES 9 a.m.-8 p.m. · WED 6 a.m.-6 p.m. · THUR 9 a.m.-10 p.m. · FRI 9 a.m.-6 p.m. · SAT 9 a.m.-1 p.m. · SUN Closed / Hof → MON 8 a.m.-6 p.m. · TUES 8 a.m.-8 p.m. · WED 8 a.m.-8 p.m. · THUR 8 a.m.-5 p.m. · FRI 8 a.m.-5 p.m. · SAT Closed · SUN Closed
- [ ] K11 매장을 열면 → 지금 시각에 맞는 영업 상태 문구가 보인다 (시각 고정) — 값: 「This location is currently open」 / 「Sorry, this location is currently closed」. Reykjavik: 월 10:00 open · 월 07:00 closed · 월 19:00 closed · 수 10:00 open · 금 10:00 open · 토 10:00 open · 일 10:00 closed / Hof: 토 10:00 closed
- [ ] K11-1 화 · 목에 매장을 열면 → 영업시간 안이어도 closed가 보인다 — 값: 화 10:00 · 목 10:00 → Reykjavik · Hof 모두 「Sorry, this location is currently closed」 (원본 버그: `locations/models.py:188`이 TUE · THU를 만들고 DB에는 TUES · THUR. 올리기가 끝난 뒤 고친다 — decisions.md)
- [ ] K12 매장 주소로 들어가면 → 지금 이름이 보인다 — 값: `/locations/new-york/` → Hof, `/locations/london/` → Vik, `/locations/wellington/` → Selfoss (원본 특이)

## 검색
- [ ] K13 검색하면 → 맞는 빵 · 글 · 매장이 같은 순서로 나온다 — 값: `bread` → Bagel · Black bread · Bread and Circuses · The Great Icelandic Baking Show · The Joy of (Baking) Soda · The Greatest Thing Since Sliced Bread / `reykjavik` → Reykjavik
- [ ] K14 맞는 것이 없는 말로 검색하면 → 안내 문구가 나온다 — 값: `zzzz` → 「No results found」

## 문의
- [ ] K15 문의 화면을 열면 → 입력 항목이 보인다 — 값: Subject · Your Name · Your Email · Purpose(Comment / Question / Feedback) · Body, 모두 필수
- [ ] K16 문의를 채워 보내면 → 감사 화면이 뜬다 — 값: 「Thanks!」 「We've received your message and will get back to you shortly.」
- [ ] K17 문의를 보내면 → 문의 기록이 저장되고 알림 메일이 만들어진다 (화면에 안 보이는 결과) — 값: 기록 1건 증가, 저장 항목 subject · your_name · your_email · purpose · body, 메일 제목 「Contact message from Wagtail Demo site」 · From you@example.com · To us@example.com
- [ ] K18 필수 항목을 비우거나 이메일을 틀리게 보내면 → 감사 화면 대신 폼이 다시 나오고 기록이 늘지 않는다 — 값: 빈 폼 → 「This field is required.」, `not-an-email` → 감사 화면 없음, 기록 0건 증가

## 갤러리 · 소개
- [ ] K19 갤러리를 열면 → 그림이 같은 순서로 보인다 — 값: Breads 1 · Breads 2 · Breads 3 · Breads 4 · Breads 5 · Breads 6 · Yeast · Bedouins · Ølandshvedebrød · Soda Bread · Sandwich Bread
- [ ] K20 About을 열면 → 소개 글이 보인다 — 값: 「Welcome to the Wagtail Demo Site!」

## 외부 연동 API
- [ ] K21 외부 시스템이 `/api/v2/pages/`를 부르면 → 개수와 항목 이름이 같다 — 값: `total_count` 30, 기본 20개씩, `limit` 최대 20(넘으면 400 「limit cannot be higher than 20」), 항목 `id` · `title` · `meta.type` · `meta.detail_url` · `meta.html_url` · `meta.slug` · `meta.first_published_at` · `meta.locale`
- [ ] K22 외부 시스템이 페이지 목록을 끝까지 받으면 → 30개의 id · 종류 · slug · 제목 · 순서가 같다 — 값: 60 base.HomePage home 「Welcome to the Wagtail Bakery!」 · 3 breads.BreadsIndexPage · 34 anadama-bread · 35 anpan · 36 appam-hoppers · 37 arepa · 39 bagel · 40 baguette-french-stick-french-bread · 42 bammy · 49 bazin · 53 bhakri · 57 black-bread · 59 bolani · 63 locations.LocationsIndexPage · 64 new-york「Hof」 · 65 reykjavik · 66 london「Vik」 · 67 wellington「Selfoss」 · 78 hofn「Höfn」 · 79 akranes · 61 blog.BlogIndexPage · 62 wild-yeast · 68 bread-circuses · 72 icelandic-baking · 73 joy-baking-soda · 74 sliced-bread · 77 desserts-benefits · 70 base.GalleryPage · 69 base.FormPage · 76 base.StandardPage (전체 응답은 기대값 파일로)
- [ ] K23 외부 시스템이 받은 주소는 → 지금과 같은 호스트다 — 값: `http://127.0.0.1:8000/...` (원본 특이: 요청 포트가 아니라 DB의 사이트 주소)
- [ ] K24 외부 시스템이 `fields=*`로 부르면 → 같은 항목만 온다 — 값: HomePage · BreadPage · LocationPage · BlogPage 모두 최상위 `id` · `meta` · `title`, meta `alias_of` · `detail_url` · `first_published_at` · `html_url` · `locale` · `search_description` · `seo_title` · `show_in_menus` · `slug` · `type` (원본 특이: 빵 원산지 · 매장 영업시간은 없음)
- [ ] K25 외부 시스템이 `/api/v2/images/`를 부르면 → 그림 목록이 온다 — 값: 200, `total_count` 37

## 데이터
- [ ] K26 올린 뒤 DB를 세면 → 페이지와 이미지 수가 같다 — 값: 페이지 31 · 이미지 37 (문의 기록 1 · 검색 기록은 `notes/gap.md` 데이터 줄 참고)
