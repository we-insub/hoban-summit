# 동업자·작업 AI용 구글·빙·네이버 색인 등록 가이드

공식 지침 확인일: 2026-10-01. 등록 시 UI나 지침이 달라졌다면 최신 공식 문서를 다시 확인한다.

## 먼저 읽기

`AGENTS.md` → `KEYWORD_CONTENT_GUIDE.md` → 작성된 `SEO_AEO_GEO_CONTEXT.md` → 대상 프로젝트 문서 → 이 문서 순서로 읽는다. 한국어·디자인 기준도 적용한다. 검색어를 등록 화면에 입력하는 것으로 20개 검색어에 노출시키는 기능은 없다. 콘텐츠 개선 후 실제 공개 URL의 수집·색인을 요청하는 절차다.

## 01~10 배포 후 필수 색인 점검 — 2026-10-02

Cloudflare에 올렸거나 도메인이 열리는 것만으로 완료하지 않는다. **실제 운영 도메인 01~10 각각** 아래 항목을 점검하고 `DEPLOYMENT_STATUS.md`에 URL·확인일·결과·증거 위치를 기록한다. 1번이 정상이어도 2~10번의 정상 여부를 추정하지 않는다. 도메인을 확인하지 못하면 `확인 필요`, 계정 접근 없이 요청하지 못하면 `미실행`으로 남긴다.

### 배포 직후 확인할 7개 항목

1. **HTTP 200:** 대표 HTTPS URL의 최종 GET 응답이 200이고 정상 본문이 보인다. 로그인 화면·Cloudflare 인증/챌린지·오류 페이지가 200으로 반환되는 경우는 통과로 보지 않는다. 리다이렉트가 있다면 최종 URL이 의도한 대표 URL인지 확인한다.
2. **색인 생성 가능:** Search Console의 해당 도메인 속성 → URL 검사 → **실제 URL 테스트(라이브 테스트)**에서 페이지 가져오기 성공·크롤링 허용·색인 생성 허용 상태를 확인한다. 기존 URL 검사 결과는 과거 수집본일 수 있으므로 새 배포 상태와 구분한다. 핵심 본문이 Google에 렌더링되는지도 확인한다.
3. **robots 허용:** 실제 `/robots.txt`의 규칙이 Googlebot의 해당 페이지·필요 자산 수집을 막지 않는다. Cloudflare 방화벽/접근 인증도 확인한다. robots.txt의 유무만으로 통과 판정하지 않는다.
4. **noindex 없음:** 공개 HTML의 robots/googlebot meta와 실제 응답 헤더의 `X-Robots-Tag` 모두 검사한다. 한 곳이라도 적용되는 noindex가 남으면 실패다. 원본·빌더·Cloudflare 헤더 설정에 반영하고 재배포 후 재확인한다. 로컬 비교용 초안은 계속 noindex로 유지한다.
5. **canonical:** 독립 공개 페이지는 HTML에 선언한 canonical이 **그 페이지의 정확한 대표 HTTPS URL**과 일치하는지 확인한다. 다른 번호·도메인·로컬 주소가 남지 않아야 한다. 의도적으로 중복을 대표 페이지에 통합한 경우는 예외 이유와 대표 URL을 기록하고 독립 색인 대상에서 제외한다. Google이 선택한 canonical은 색인된 결과에서 별도로 확인하며, 아직 미표시라면 `미확인`으로 기록한다. 라이브 테스트만으로 Google의 canonical 선택을 확정하지 않는다.
6. **sitemap.xml 제출:** 실제 사이트맵이 접근 가능하고 해당 도메인의 200·색인 허용·대표 URL만 포함하는지 확인한다. Search Console 사이트맵 제출 후 표시되는 읽기/처리 상태도 기록한다. 제출과 처리 성공을 구분한다. `#섹션`은 별도 페이지 URL로 넣지 않는다.
7. **색인 생성 요청 완료:** 검수를 통과한 중요 공개 URL에 실제 요청을 실행하고 날짜·화면 결과를 기록한다. 이미 색인되어 변경이 없는 URL은 `이미 색인됨 / 재요청 불필요`로 기록할 수 있다. 할당량이나 계정 문제로 요청하지 못하면 완료로 표시하지 않는다.

각 항목이 정상이고 추가 오류가 없다면 **당일에는 색인만 빨리 시키려는 반복 수정·반복 요청을 하지 않는다.** 이후 결과를 확인하고 오류나 실제 콘텐츠 변경이 있을 때 수정·요청한다. 실제 색인 여부·Google 선택 canonical·노출은 후속 확인 항목이며, 기술 점검 통과나 요청 완료를 색인 완료로 보고하지 않는다. 이 표는 등록 절차의 완료 기준이며 SEO·AEO·GEO 콘텐츠 검수를 대체하지 않는다.

### 버전별 결과 표 — 실제 검사 후 작성

| 버전 | 실제 대표 URL | HTTP 200/정상 본문 | GSC 라이브 색인 가능 | robots 허용 | HTML·헤더 noindex 없음 | 선언 canonical 일치 | 사이트맵 제출/처리 | 색인 요청/날짜 | 실제 색인/Google canonical | 검수일·증거 |
|---|---|---|---|---|---|---|---|---|---|---|
| 01 | 확인 필요 | 미확인 | 미확인 | 미확인 | 미확인 | 미확인 | 미실행 / 미확인 | 미실행 | 미확인 | 확인 필요 |
| 02 | 확인 필요 | 미확인 | 미확인 | 미확인 | 미확인 | 미확인 | 미실행 / 미확인 | 미실행 | 미확인 | 확인 필요 |
| 03 | 확인 필요 | 미확인 | 미확인 | 미확인 | 미확인 | 미확인 | 미실행 / 미확인 | 미실행 | 미확인 | 확인 필요 |
| 04 | 확인 필요 | 미확인 | 미확인 | 미확인 | 미확인 | 미확인 | 미실행 / 미확인 | 미실행 | 미확인 | 확인 필요 |
| 05 | 확인 필요 | 미확인 | 미확인 | 미확인 | 미확인 | 미확인 | 미실행 / 미확인 | 미실행 | 미확인 | 확인 필요 |
| 06 | 확인 필요 | 미확인 | 미확인 | 미확인 | 미확인 | 미확인 | 미실행 / 미확인 | 미실행 | 미확인 | 확인 필요 |
| 07 | 확인 필요 | 미확인 | 미확인 | 미확인 | 미확인 | 미확인 | 미실행 / 미확인 | 미실행 | 미확인 | 확인 필요 |
| 08 | 확인 필요 | 미확인 | 미확인 | 미확인 | 미확인 | 미확인 | 미실행 / 미확인 | 미실행 | 미확인 | 확인 필요 |
| 09 | 확인 필요 | 미확인 | 미확인 | 미확인 | 미확인 | 미확인 | 미실행 / 미확인 | 미실행 | 미확인 | 확인 필요 |
| 10 | 확인 필요 | 미확인 | 미확인 | 미확인 | 미확인 | 미확인 | 미실행 / 미확인 | 미실행 | 미확인 | 확인 필요 |

이 표의 기본값은 체크리스트이며 운영 결과가 아니다. 이미 배포한 버전도 실제 확인한 값으로 갱신한다. 한 페이지 사이트는 대표 URL을, 별도 상세 페이지가 있다면 중요한 실제 상세 URL도 검사한다. Bing과 네이버도 이 문서의 각 절차대로 도메인별 소유확인·사이트맵 제출·수집 요청·결과를 따로 기록한다.

Google 최소 기술 요구사항은 Googlebot 접근 가능, HTTP 200, 색인 가능한 콘텐츠다. canonical 지정·사이트맵 제출·색인 요청은 위 세 가지 최소 요구사항과 별개의 운영 점검/발견 지원 절차이며 반드시 색인시키는 조건이 아니다. 공식 확인일: 2026-10-02. [최소 기술 요구사항](https://developers.google.com/search/docs/essentials/technical), [URL 검사·라이브 테스트의 범위](https://support.google.com/webmasters/answer/9012289?hl=ko).

## 현재 프로젝트 상태

- 호반 01~10: `concepts/01/`~`concepts/10/`. 독립 배포 폴더: `dist/hoban/01`~`dist/hoban/10`.
- HTML은 `noindex,follow`, 배포 `_headers`는 `X-Robots-Tag: noindex`다. 두 곳 모두 공개 전 확인해야 한다.
- 실제 도메인과 canonical·사이트맵은 미확정이다. `scripts/build_concepts.py`는 현재 검토용 빌더이며 공개 모드를 제공하지 않는다. 빌더가 noindex를 다시 생성하므로 생성된 HTML만 수동 수정하고 끝내지 않는다.
- 챔피언스시티 `scripts/build_projects.py`의 설정을 호반에 그대로 적용하지 않는다. 단지별 ctx·문의 번호·사업지·동의 문구를 확인한다.
- 도메인 구매, DNS, 계정 소유확인과 등록은 실행 여부를 기록한다. 가이드 작성만으로 등록 완료라고 보고하지 않는다.

## 1. 콘텐츠 준비

- [ ] 약 20개 검색어 후보를 의도별로 묶고 실제 본문·페이지에 연결했다.
- [ ] 후보를 확인된 검색량·순위라고 표현하지 않았다.
- [ ] 공식 사실·출처·확인일, 제목·H1·메타 설명, 자연스러운 본문을 확인했다.
- [ ] 사실상 같은 시안은 대표 공개 버전·중복 처리 방식을 정했다.
- [ ] FAQ 구조화 데이터와 화면의 질문·답변이 일치한다.

## 2. 도메인과 공개 파일 준비

| 항목 | 기록 |
|---|---|
| 단지 / 선택한 버전 | 확인 필요 |
| 구매·소유한 도메인 | 확인 필요 |
| 대표 HTTPS URL / www 사용 여부 | 확인 필요 |
| 배포 프로젝트 / 출력 폴더 | 확인 필요 |
| 대표 URL과 다른 주소의 리다이렉트 | 확인 필요 |
| Google / 네이버 소유확인 방식 | 확인 필요 |
| sitemap.xml URL | 확인 필요 |
| 등록 담당자 / 확인일 | 확인 필요 |

- [ ] 실제 구매한 도메인에 HTTPS로 접근된다.
- [ ] 공개 모드에서 HTML·HTTP 헤더의 noindex를 모두 제거하도록 원본 빌더와 배포 설정을 수정했다. 검토용 버전은 계속 noindex로 둔다.
- [ ] 공개 페이지의 canonical은 선택한 대표 HTTPS URL과 일치한다. 독립된 내용이 있는 상세 페이지는 그 페이지의 대표 URL을 사용한다.
- [ ] robots.txt가 공개 본문·필요 자산의 수집을 막지 않는다. robots 허용만으로 noindex가 해제되지는 않는다.
- [ ] 사이트맵에는 실제 접근 가능한 대표 공개 URL만 넣는다. 초안·noindex·리다이렉트 URL과 URL의 `#섹션`은 제외한다.
- [ ] 메인 페이지에서 상세 페이지로 일반 HTML 링크를 제공한다.
- [ ] Cloudflare 등의 방화벽·접근 인증이 검색로봇의 본문 접근을 막지 않는지 확인한다.

브라우저뿐 아니라 `curl -sL '실제 공개 URL'`로 제목·직접 답변·출처·canonical·robots meta를 확인하고, `curl -sIL '실제 공개 URL'`로 상태 코드·리다이렉트·X-Robots-Tag를 확인한다. robots.txt와 sitemap.xml의 실제 응답도 확인한다. 검토 예시 주소를 실제 URL로 착각해 제출하지 않는다.

## 3. Google Search Console

1. 해당 도메인의 속성을 추가하고 소유권을 확인한다. 가능하면 도메인 속성과 DNS 확인을 사용하며, 실제 계정이 제공하는 확인 값을 적용한다. [Google 주요 작업 안내](https://support.google.com/webmasters/answer/10351509?hl=ko)
2. 사이트맵 보고서에서 실제 공개 사이트맵을 제출하고 읽기 상태를 확인한다.
3. URL 검사에서 대표 페이지와 중요한 상세 페이지의 실제 URL을 검사한다. 라이브 테스트로 현재 접근·색인 허용 상태를 확인한다.
4. 콘텐츠와 공개 상태가 정상인 중요 URL에 ‘색인 생성 요청’을 실행한다. 페이지가 많은 경우 사이트맵으로 발견을 돕는다. 요청했다고 색인된 것으로 기록하지 않는다. [URL 검사](https://support.google.com/webmasters/answer/9012289?hl=ko), [재수집 요청 안내](https://developers.google.com/search/docs/crawling-indexing/ask-google-to-recrawl)
5. 이후 페이지 색인 보고서와 URL 검사에서 결과·제외 이유·선택된 canonical을 확인한다.

## 4. Bing Webmaster Tools

1. 도메인별 사이트를 추가하고 DNS·XML 파일·메타태그 등 계정에 표시되는 방식으로 소유권을 확인합니다. 소유권이 확인된 Google Search Console 사이트를 가져오는 방법도 있습니다.
2. 공개 canonical URL을 담은 sitemap.xml을 제출하고 사이트맵 처리 결과를 확인합니다. robots.txt에도 사이트맵 주소를 넣습니다.
3. URL 검사와 제출 도구로 실제 페이지 상태를 확인하고 필요한 URL의 수집을 요청합니다. 요청과 실제 색인을 구분합니다.
4. 이후 색인 상태와 검색 노출·클릭·유입 검색어를 기록합니다. Bing 등록만으로 다른 AI 서비스의 인용을 보장하지 않습니다.

공식 확인일 2026-10-01. [사이트 추가·소유권 확인](https://www2.bing.com/webmasters/help/add-and-verify-site-12184f8b), [사이트맵 제출](https://www.bing.com/webmasters/help/sitemaps-3b5cf6ed). 로그인·계정 권한이 필요한 단계는 실제 실행 여부를 기록합니다.

## 5. 네이버 서치어드바이저

1. 웹마스터 도구에 대표 사이트 주소를 등록하고 HTML 파일이나 메타태그 등 제공된 방법으로 소유확인을 완료한다. 확인 값은 해당 계정에서 발급된 실제 값만 사용한다.
2. robots와 웹페이지 최적화 진단으로 접근, 제목·설명 등 기본 상태를 확인한다.
3. ‘요청 → 사이트맵 제출’에서 공개 사이트맵 URL을 제출한다. [네이버 검색 최적화 안내](https://searchadvisor.naver.com/guide/seo-basic-intro)
4. ‘요청 → 웹페이지 수집’에서 중요한 실제 공개 URL을 수집 요청한다. 수집 요청은 수집·색인·노출 보장이 아니다. [네이버 수집 요청 지침](https://searchadvisor.naver.com/guide/request-crawl)
5. 수집 결과와 진단 보고서를 확인한다. 미노출 시 접근 차단·noindex·콘텐츠·내부 링크를 검토한다. [네이버 미노출 안내](https://searchadvisor.naver.com/guide/faq-serpmissing)

## 6. 요청·결과·검색어 측정 기록

| URL | 검색 의도 / 담당 검색어 묶음 | 콘텐츠·기술 검수일 | Google 요청일 / 색인 결과 | 네이버 요청일 / 수집·노출 결과 | 후속 조치 |
|---|---|---|---|---|---|
| 확인 필요 | 확인 필요 | 확인 필요 | 미실행 / 확인 필요 | 미실행 / 확인 필요 | 확인 필요 |

발행일에 기준선을 기록하고 7·14·28일 뒤 확인을 작업 일정으로 잡는다. 이 문서는 알림이나 자동 점검을 생성하지 않는다. 보고서 데이터가 없으면 `데이터 없음`으로 기록하며 0회로 추측하지 않는다.

| 검색어 / 기간 | 대상 URL | Google 노출·클릭·평균 게재순위 | 네이버 제공 지표의 노출·클릭 | AI 출처 채택 관찰 | 보강할 답변 |
|---|---|---|---|---|---|
| 확인 필요 | 확인 필요 | 데이터 없음 | 데이터 없음 | 미확인 | 확인 필요 |

검색어 후보 표와 실제 보고서의 검색어를 비교하고, 노출되지만 클릭이 적은 페이지의 제목·설명, 답변이 부족한 페이지의 본문을 보강한다. 보고서에서 제공하지 않는 지표를 만들어 넣지 않는다. AI 인용 여부는 검색 색인과 별도로, 서비스·질문·확인일·인용 URL을 기록한다. [네이버 노출·클릭 지표](https://searchadvisor.naver.com/guide/report-expose-ctr)

## 동업자가 작업 AI에 전달할 문장

> 저장소의 AGENTS.md와 KEYWORD_CONTENT_GUIDE.md, SEO_AEO_GEO_CONTEXT.md, SEARCH_INDEXING_HANDOFF.md를 먼저 읽어 주세요. 대상 단지와 실제 도메인을 확인하고 검색어 후보 약 20개를 의도별로 묶어 현재 페이지에 적용해 주세요. 확인되지 않은 검색량·지역·가격은 만들지 마세요. 공개 원본 설정에서 canonical·사이트맵·robots·HTML 및 HTTP 헤더의 noindex를 점검하고, 배포된 실제 URL을 검증한 뒤 구글 서치콘솔과 네이버 서치어드바이저 등록·수집 요청을 진행해 주세요. 계정 접근이 필요한 단계는 실행하지 않은 것으로 구분하고, 적용 표와 요청·결과 기록을 남겨 주세요. 등록만으로 검색 순위나 색인 완료를 주장하지 마세요.
# 01~10 작업 시 추가 필수 문서

TEN_VERSION_WORKFLOW.md, LIVE_RESERVATION_GUIDE.md, concepts/version-plan.json 및 배포할 번호의 PROJECT.md를 읽습니다. 10개 모두 실제 접수 모드지만 도메인별 색인·검색 유입·AI 인용은 미확인입니다. 메뉴·문장 순서만으로 중복 문제를 해결했다고 판단하지 않습니다. 후보 검색어와 실제 답변 위치를 확인한 후 공개 URL·canonical·noindex·사이트맵·소유권 등록을 검증합니다.


## 2026-10-02 제목·파비콘 필수 작업

TITLE_FAVICON_GUIDE.md를 읽고 01~10 각각의 홈페이지 title·H1·og:title을 본문에 맞게 검수한다. 사이트 아이콘(파비콘)은 번호별 실제 SVG 원본·PNG·ICO·apple-touch-icon 파일을 생성하고 빌더에서 복사 및 head 링크를 구현한다. 각 배포 폴더에 포함해 Cloudflare에 업로드하고 실제 도메인의 이미지 응답·브라우저 표시를 확인한다. 지침만 작성하거나 제목을 바꾼 것을 아이콘 생성·업로드 완료로 보고하지 않는다. DEPLOYMENT_STATUS.md에 버전별 결과를 기록한다.

## IndexNow (Bing·네이버) — 2026-10-23

키는 `concepts/indexnow.json`에 있고 빌더가 각 `dist/hoban/NN/<키>.txt`로 복사한다. 배포 후 `python3 scripts/indexnow_submit.py`로 실제 도메인이 최신 빌드와 같은지(HTTP 200, title·H1·canonical·robots 일치, noindex 없음, 키 파일 응답) 확인하고, 모두 통과한 번호만 `--submit`으로 Bing·네이버에 보낸다. 결과는 `concepts/indexnow-log.jsonl`에 남는다. Google은 IndexNow를 지원하지 않으므로 Search Console에서 사이트맵을 다시 제출한다. 2026-10-23 점검 결과 01~10 실제 도메인은 이전 단일 페이지 버전이고 최신 빌드는 로컬 noindex 상태라 전송하지 않았다.

## 2026-11-26 구글·네이버 통합 기술 검수·봇 정책·공식 외부 도구 보강

1. **3종 UA · 초기 HTML · 404 검증:** 일반 브라우저·`Googlebot`·**Naver `Yeti`** UA로 각각 초기 HTML `<head>` 메타(`title`·`description`·`robots`·`canonical`·`og:*`·`twitter:*`·파비콘 `rel` 단일성 및 절대 URL)를 확인한다. 핵심 본문·분양가·생활권·FAQ는 초기 HTML에서 `hidden`(`display:none`)으로 숨기지 않으며, 404 페이지는 단일 `<title>`과 단일 `noindex, nofollow`만 출력한다(`index, follow` 충돌 금지).
2. **`robots` 메타 · `robots.txt` · 봇 정책:** 운영 공개 페이지에는 `googleBot` 스니펫 옵션(`max-image-preview:large, max-snippet:-1, max-video-preview:-1`)을 유지하고 네이버 전용 `nosourceinfo`는 쓰지 않는다. 일반 비색인 URL은 봇이 `noindex`를 읽을 수 있도록 `robots.txt`로 막지 않는다. `robots.txt`는 검색(`Googlebot`, `Googlebot-Image`, `Yeti`, `Daumoa`, `Bingbot`, `Applebot`)·AI 인용(`OAI-SearchBot`, `ChatGPT-User`, `PerplexityBot`, `Perplexity-User`, `Claude-SearchBot`, `Claude-User`, `Google-Extended`) 봇 및 CSS·JS·이미지·파비콘 수집을 허용하고, 무단 학습·스크래퍼 12종(`Bytespider`, `CCBot`, `GPTBot`, `ClaudeBot`, `meta-externalagent`, `Amazonbot`, `AhrefsBot`, `SemrushBot`, `MJ12bot`, `DotBot`, `BLEXBot`, `DataForSeoBot`)을 차단한다.
3. **단일 호스트·HTTPS·OG·파비콘·RSS:** `http://`→`https://` 및 `www`→non-www는 HTTP 301/308 리다이렉트로 단일화하고 HTTPS 페이지 내 `http://` 혼합을 금지한다. `og:image`는 래스터(`.jpg`/`.png`/`.webp`, `.svg` 금지)·`150×150px` 초과·`5,000 byte` 이상·`3:1` 이내·절대 URL을 사용하고, 파비콘은 ICO/PNG 1:1 `96×96px+` & `48`배수·동일 `rel` 1개·절대 경로를 유지한다. RSS 피드를 제공하면 `/rss.xml` `HTTP 200`·동일 도메인·`<head>` `<link rel="alternate" type="application/rss+xml">`을 확인한다.
4. **구조화 데이터 기준:** `BreadcrumbList` 1단계 `name`은 `'홈'`·`'top'` 대신 사이트·단지 식별명을 쓰고, 루트 `WebSite` 1개 블록, 단지 고유 주소 `PostalAddress` 권장, `FAQPage` 질문 공식 단지명 포함 및 가시 본문 1:1 일치를 점검한다.
5. **배포 후 공식 외부 도구 점검 (`answer/9128668#additional_tools`·네이버 웹마스터 도구):**
   - **Google:** Search Console URL 검사 도구(**실제 URL 테스트**), **리치 결과 테스트(Rich Results Test)**, **Schema Markup Validator**, **직접 조치·보안 문제·Core Web Vitals** 확인(도메인 속성에서 보이지 않는 추가/레거시 도구는 URL 접두어 속성 병행 확인).
   - **네이버:** 서치어드바이저 **웹 페이지 최적화(사이트 간단 체크)**, **URL 검사**, **`robots.txt` 수집·검증**, 네이버 검색 `site:<실제도메인>` 질의로 제목·설명 중복/잘림 점검.
   - 문서 수정·빌더 코드 반영·로컬 검증·운영 배포·공식 외부 도구 점검·수집 요청·실제 색인·검색 성과는 반드시 구분해 `DEPLOYMENT_STATUS.md`에 기록한다.
