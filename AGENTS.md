# 프로젝트 작업 AI 필수 지침

## 최우선: 분양 페이지 생성·페이지네이션 (2026-10-07)

사용자 제공 컨텍스트를 분양에 적용한 `SALE_PAGE_PRIORITY.md`를 작업 전에 가장 먼저 읽고 모든 페이지 생성·수정에 적용한다. 분양 단지 상세·입지·평면·비용·방문 안내·목록·목록 페이지네이션·01~10 버전이 대상이다. 원문은 `PAGE_CONTEXT_SOURCE.md`에 보존했다.

프로젝트 문서의 내용 작성 기준이 충돌하면 `SALE_PAGE_PRIORITY.md`를 우선한다. 사용자 후속 지시와 상위 지침은 그대로 따른다. 검색어·FAQ 수는 고정하지 않으며 기존 약 20개 후보는 검토 예시로 취급한다. 여행·공항·음식점·CPA 예시는 분양에 그대로 적용하지 않는다. 공개 승인·Git 보류·예약 및 개인정보 정책은 임의 변경하지 않는다.

페이지별 명세·공식 근거·검색어 조사·직접 답변 위치를 먼저 작성하고 원본·빌더·출력물에 적용해 검증한다. 자연스러운 한국어와 독자의 분양 의사결정에 필요한 사실·조건을 우선한다. MD 존재만으로 자동 적용·구현 완료라고 보고하지 않는다.


## 새 페이지 생성·수정 시

작업 전에 아래 문서를 읽고 해당 작업 범위에 적용한다.

1. `KOREAN_COPY_GUIDE.md` — 자연스러운 한국어, 독자에게 필요한 문구.
2. `KEYWORD_CONTENT_GUIDE.md` — 조사한 검색 표현을 의도별로 묶어 본문·페이지에 연결. 개수는 고정하지 않는다.
3. `SEO_AEO_GEO_CONTEXT.md` — 페이지별 사실·출처·SEO·직접 답변·GEO 입력 명세.
4. 대상 단지·버전의 프로젝트 문서. 호반은 `concepts/README.md`, `concepts/WEBSITE_CONTENT_DELIVERABLE.md`, `concepts/DESIGN_STANDARD.md`를 읽는다.
5. `concepts/copy-history/` — 해당 버전(`NN.md`) 또는 페이지(`<slug>.md`)의 글 생성·수정 의도 히스토리와 `concepts/copy-history/README.md` 양식. 신규 생성 시 반드시 기록하고, 기존 글 수정 시 먼저 읽고 대조한다.

공식 홈페이지의 해당 페이지와 지도·도면 이미지를 실제로 확인하고, 공식 강조 포인트·시설명·지역명·상품 특징을 추출해 제목·본문·FAQ에 적용한다. KEYWORD_CONTENT_GUIDE.md의 추출 표와 KOREAN_COPY_GUIDE.md의 고객용 문장 기준을 따른다. 현재 시설·예정 시설을 구분하고, 지도만으로 역세권·학군·거리·이동시간을 단정하지 않는다.

검색어 후보·적용 URL·본문 위치·확인 결과를 페이지 작업 기록에 남긴다. 확인하지 않은 검색량·순위·주소·가격은 만들지 않는다. 단어 순서만 바꾼 페이지를 양산하지 않는다. 사업지와 모델하우스 주소를 구분한다. 기존 기능·단지별 ctx·동의 정책·문의 연결을 보존한다.

## 공개·검색엔진 등록 시

`SEARCH_INDEXING_HANDOFF.md`와 `PARTNER_HANDOFF.md`를 먼저 읽는다. 실제 구매·소유한 도메인과 대표 공개 URL이 확인된 뒤 공개 설정을 적용한다. 검토용 noindex를 임의 해제하지 않는다. 생성 파일만 고치지 말고 빌더·원본·배포 설정에 반영한다. 실제 공개 응답의 noindex·canonical·robots·사이트맵을 검증한 뒤 구글·네이버 요청을 진행한다.

콘텐츠 구현, 수집 요청, 색인 결과, 노출·클릭, AI 인용을 별도 상태로 보고한다. 실행하지 않은 계정 등록이나 색인 확인을 완료라고 쓰지 않는다. 문서 자체는 실행 프로그램이 아니므로 작업 AI가 구현·검증·기록을 수행해야 한다.

2026-10-01: Read concepts/VARIANT_GUIDE.md and CONSULTATION_DATA_GUIDE.md. GitHub commit/push is on hold until explicitly requested.

## 2026-10-01 live reservation update

Read LIVE_RESERVATION_GUIDE.md. All variants 01-10 now use the same live reservation endpoint. Variant-specific preview overrides were removed. This supersedes previous preview-only notes. GitHub commit/push remains on hold.

TEN_VERSION_WORKFLOW.md and concepts/version-plan.json are required for 01-10 builds. Generate all PROJECT.md briefs; first/last menu items and live booking behavior are fixed.

2026-10-02: Cloudflare 배포 후 SEARCH_INDEXING_HANDOFF.md의 「01~10 배포 후 필수 색인 점검」을 각 실제 도메인에 실행하고 DEPLOYMENT_STATUS.md에 10행 결과·확인일·증거를 기록한다. HTTP 200·GSC 라이브 색인 가능·robots 허용·HTML/헤더 noindex 없음·선언 canonical·사이트맵 제출/처리·색인 요청 상태를 각각 확인한다. 문서에 항목이 있다는 이유로 실행 완료로 보고하지 않는다.


## 2026-10-02 제목·파비콘 필수 작업

TITLE_FAVICON_GUIDE.md를 읽고 01~10 각각의 홈페이지 title·H1·og:title을 본문에 맞게 검수한다. 사이트 아이콘(파비콘)은 번호별 실제 SVG 원본·PNG·ICO·apple-touch-icon 파일을 생성하고 빌더에서 복사 및 head 링크를 구현한다. 각 배포 폴더에 포함해 Cloudflare에 업로드하고 실제 도메인의 이미지 응답·브라우저 표시를 확인한다. 지침만 작성하거나 제목을 바꾼 것을 아이콘 생성·업로드 완료로 보고하지 않는다. DEPLOYMENT_STATUS.md에 버전별 결과를 기록한다.

## 2026-10-07 01~10 직렬 수정

사용자가 01~10 직렬 작업을 지정했다. 각 버전의 editorial/NN.json과 PROJECT.md를 작성하고 `python3 scripts/build_concepts.py --version NN` → `python3 scripts/verify_concepts.py --version NN` → 해당 화면 검수 순서로 진행한 후 다음 버전을 수정한다. 동시에 여러 버전을 수정하거나 하위 에이전트로 나누지 않는다. 버전별 질문·사실·출처·검색 표현은 concepts/editorial/NN.json에 보존되며 빌더가 실제로 읽는다. 조사 원문은 concepts/SEARCH_RESEARCH_20261007.md, 이번 결과는 concepts/SALE_REVISION_REPORT_20261007.md를 참고한다.

## 2026-10-07 전체 본문 수정 보완

사용자가 01~10 전면 수정을 요청하면 한 번호의 실제 본문·FAQ·소개·공식 근거를 작성하고 빌드·검수한 뒤 다음 번호로 진행한다. 메타·첫 답변만 바뀐 상태를 전체 본문 수정으로 보고하지 않는다. `SALE_PAGE_PRIORITY.md` 7절과 `FULL_BODY_REVISION_20261007.md`를 참고하며 `concepts/editorial/NN.json`의 7개 `sections` 모델을 유지한다.

## 2026-10-21 메뉴별 상세페이지 시안

최신 요청은 01에 먼저 메뉴별 페이지 분리를 적용해 로컬에서 확인하는 것이다. `MENU_PAGE_SPLIT_PILOT.md`와 `concepts/routes/01.json`을 읽는다. 01은 메인+7개 상세의 title·메타·H1·canonical·사이트맵을 빌더에서 생성하며 noindex를 유지한다. 02~10은 변경하지 않았다. 전체 확대 지시가 오면 번호별 빌드·검수 후 다음 번호를 진행한다. 참조 MD 원문은 `references/menu-pages-20261021/`에 축약 없이 보관했다. 원문 보관을 원래 프로젝트 전체 규칙의 이 저장소 적용이나 공개 승인으로 해석하지 않는다.

## 2026-10-21 사용자 승인: 01~10 메뉴별 페이지와 팝업 확대

사용자가 GPT-6.1 Sol Medium 병렬 작업을 명시 승인했다. 이번 범위는 02~10의 메뉴별 페이지 분리와 모든 번호의 ‘오늘 하루 보지 않기’ 적용이다. 앞선 01만 시안·02~10 확대 보류 기록은 이 범위에서 해제한다. 각 concepts/routes/NN.json의 한국어 메타 정보를 읽어 홈+7개 상세를 생성한다. 기존 메뉴 상대 순서와 마지막 모하모아를 유지하고 분양가 상세 링크를 추가한다. 본문 신규 조사·전면 보강은 별도 후속 작업이며 이번 구조 분리 완료와 혼동하지 않는다. 로컬 noindex와 Git·배포 보류는 유지한다.

## 2026-10-21 분양계산기 공통 메뉴

01~10에는 ‘분양가’와 별도로 ‘분양계산기’ 메뉴를 제공한다. 분양가는 /price/의 공고 가격표·납부 조건 안내이며, 실제 입력·모의계산은 /calculator/다. 향후 버전도 ‘분양계산기’ 이름을 유지한다. 공통 계산 소개·질문은 concepts/calculator-page.json, 가격은 source-data.json, 계산식은 budget-math.js를 사용한다. 기존 공고 가격·비율·별도 비용 조건·동의/예약 정책은 바꾸지 않는다. 제목·H1·canonical·사이트맵·모바일 메뉴에도 반영한다.

## 2026-10-22 이번 회차: 본문·메타 자연화 병렬 승인

사용자의 최신 명시 지시로 이번 01~10 본문·FAQ·메타 자연화는 GPT-6.1 Sol Medium 담당을 나눠 병렬로 작성한다. 이 회차에는 앞선 직렬 작성 제한보다 이 지시가 우선한다. 번호별 editorial/route 원본을 분리해 담당하고, 공통 계산기/빌더는 중앙에서 수정한다. 최종 번호별 빌드·정적 검증·PC/모바일 확인은 중앙에서 순서대로 실행한다. KOREAN_COPY_GUIDE.md의 2026-10-22 항목과 시로코·경복궁 보관 원문을 전문으로 읽는다. 사실·조건·기존 음성/대본·예약·ctx·동의와 로컬 noindex를 보존한다. Git push·운영 배포·색인 요청은 이번 작업에 포함하지 않는다.

## 2026-10-22 01~10 메뉴별 상세·본문·메인 제목 전달

오늘 사용자 요청으로 이번 수정본의 Git push 보류를 해제했다. 서버 Secrets·Edge Functions·동의 정책·예약 설정은 변경하지 않는다. 기존 날짜·메타 검증(page_contract.py)을 유지하고 새 메뉴별 출력도 검증한다. 페이지 수정일은 2026-10-22이며 자료 발행일·확인일과 실제 배포일은 별도다.

우선 [2026-10-22 업데이트 적용 안내](PARTNER_UPDATE_20261022.md)를 읽는다. Python 의존성은 requirements.txt, 계산기 의존성은 package-lock.json으로 설치한다. 각 버전은 메인과 8개 상세 URL을 생성한다. 이번 빌드는 로컬 검토용 noindex를 유지하므로, 운영 공개 설정과 실제 도메인 응답 검증 없이 덮어 배포하지 않는다. Git push 자체는 Cloudflare 배포·색인 완료가 아니다.

## 2026-10-23 최신본 배포·IndexNow

도메인 배포와 Bing·네이버 IndexNow, 구글 사이트맵 제출은 [최신본 배포·IndexNow 안내](PARTNER_INDEXNOW_20261023.md)를 따른다. `scripts/indexnow_submit.py`는 실제 도메인이 최신 빌드와 일치하는 번호만 전송한다.

## 2026-10-31 번호별 독자·말투와 검수 (최신)

01~10은 번호마다 맡은 독자와 말투가 다르다. 독자는 BRIEF.md 표, 말투(soft 해요체 / formal 합니다체)는 `concepts/voice.json`이 정한다. 본문·FAQ·메타를 고칠 때는 `scripts/copy_data/BRIEF.md`와 `/Users/matowe/Desktop/ThaiLiveNow/한국어.md`(작성 원칙)를 먼저 읽고, `scripts/copy_data/NN.py`를 고친 뒤 `python3 scripts/apply_copy.py scripts/copy_data/NN.py`로 반영한다. editorial·routes JSON을 손으로 직접 고치지 않는다.

- 검수 기준: `python3 scripts/audit_copy.py`(번호별 말투·지시문 밀도·독자 표현·메타·기록 문서 일치), `python3 scripts/check_facts.py NN`(새 글의 숫자가 공고 원본에 있는지), 기존 `verify_concepts.py`·`verify_natural_copy.py`. 모두 통과해야 하지만 이는 최소 기준이므로 글을 처음부터 끝까지 읽는 검수(scripts/copy_data/REVIEW.md)를 함께 한다.
- 번호의 말투를 섞거나 한 말투로 통일하지 않는다. 빌더에 박힌 공통 문장은 `concepts/voice-strings.json`으로 번호의 말투를 따른다.
- 사실·숫자·조건은 바꾸지 않는다. 계산값은 근거를 주석으로 남긴다. 공개 승인·Git 보류·예약·동의 정책·ctx는 임의로 바꾸지 않는다.
- 모하모아 링크는 `rel="nofollow"`가 기본이고 본문 속 리포트 링크 10개만 dofollow다. 늘리지 않는다. 음성 안내는 `concepts/audio-placement.json`대로 섹션마다 2개 번호에만 둔다.
- 수정 전 상태는 태그 `before-persona-rewrite-20261031`(ROLLBACK_20261031.md). 이 시점의 병렬 작성·검수 에이전트 사용은 사용자가 승인했다. 이전의 직렬 작업 지침(2026-10-07)과 충돌하면 이 항목을 따른다.
- 계산기 표·계약금 같은 숫자 표를 바꿀 때는 표의 모든 만원 값을 `concepts/source-data.json`과 대조한다(2026-10-31에 계약금 표 오류를 고쳤다).

## 2026-11-26 구글·네이버 통합 메타·구조화 데이터·한국어 STE80·검증 기준 보강

기존 `SALE_PAGE_PRIORITY.md` 최우선 규칙, 번호별 독자·말투 분리(`concepts/voice.json`: 해요체 5 / 합니다체 5), 호반 `ctx`(`호반써밋첨단3지구`), 동의·예약 정책, 모하모아 링크 `rel="nofollow"` 기본, 로컬 검토 `noindex` 및 Git push 보류 원칙을 보존한 채 아래 기준을 함께 적용한다.

- **한국어 원고·STE80 자급자족 정본:** 외부 Mac 경로(`/Users/matowe/Desktop/ThaiLiveNow/한국어.md`) 대신 저장소 내부의 `KOREAN_COPY_GUIDE.md`(2026-11-26 STE80 보강 포함)와 `scripts/copy_data/BRIEF.md`·`REVIEW.md`를 정본으로 사용한다(01~10 번호별 말투 분리 유지).
- **한국어 기본 폰트 (01~10 공통):** 한국어 웹폰트는 Google·Adobe 공동 개발 오픈소스 폰트 **Noto Sans KR** (Source Han Sans K / 본고딕, SIL Open Font License 1.1, 상업적 이용 무료)을 1순위 기본 글꼴(`font-family: "Noto Sans KR", "Apple SD Gothic Neo", "Malgun Gothic", sans-serif`)로 명시하고 `https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@300..900&display=swap`을 전 페이지 `<head>`에 포함한다.
- **제목·설명 금지·보존:** 한글 `<title>` `28~40자`(기존 홈 `38자` 이내 호환), `<meta name="description">` `80~120자`(핵심 직답 앞 `60~80자`, 기존 상한 `150자` 이내 유지), `title`=`description` 동일 금지, 동일 키워드 2회 이상 반복 금지, 메인(`/`) `title`·`description` 검색 노출 목적 빈번 변경 금지, `"~정리했습니다"` 기계 반복 금지, `<meta name="keywords">` 미사용, 소유확인 메타(`naver-site-verification`, `msvalidate.01`, `google-site-verification`) 보존을 적용한다.
- **Open Graph · Twitter:** `og:title`·`og:description`·`og:url`(=`canonical` 절대 URL)·`og:site_name`을 일관 출력하고, `og:image`·`twitter:image`는 래스터(`.jpg`/`.png`/`.webp`, `.svg` 금지), `150×150px` 초과, `5,000 byte` 이상, 가로:세로 `3:1` 이내, 절대 URL 및 페이지·버전별 고유 대표 이미지를 우선 적용한다.
- **파비콘 교집합 규격 (`TITLE_FAVICON_GUIDE.md` 2026-11-26 갱신):** ICO/PNG 1:1 `96×96px` 이상이면서 `48`의 배수(또는 `16·32·48` 다중 프레임 ICO + `96×96px` PNG), 운영 공개 빌드에서는 `<link>` `href` 절대 경로와 동일 `rel` 속성값 1개만 선언(`rel="icon"` 2개 중복 금지), `Googlebot`·`Googlebot-Image`·`Yeti` 수집 허용 및 URL 고정을 유지한다.
- **`robots`·`robots.txt`·숨김 금지·404:** 운영 공개 페이지에는 `googleBot` 스니펫 옵션(`max-image-preview:large, max-snippet:-1, max-video-preview:-1`)을 유지하고 네이버 `nosourceinfo`는 쓰지 않는다. 일반 비색인 경로는 봇이 `noindex`를 읽을 수 있도록 `robots.txt`로 막지 않고 `noindex` 메타로 제외한다. 검색·AI 인용 봇과 CSS·JS·이미지·파비콘 수집을 허용하고 무단 스크래퍼 12종을 차단한다. 핵심 본문·분양가·생활권·FAQ를 초기 HTML에서 `hidden`(`display:none`)으로 숨기지 않으며, 404 페이지는 단일 `<title>`과 단일 `noindex, nofollow`만 출력한다.
- **단일 호스트·HTTPS·RSS:** `http://`→`https://` 및 `www`→non-www HTTP 301/308 리다이렉트를 유지하고 HTTPS 페이지 내 `http://` 혼합을 금지한다. RSS 피드를 운영할 경우 `<head>`에 `<link rel="alternate" type="application/rss+xml" ...>`을 선언한다.
- **구조화 데이터:** `BreadcrumbList` 1단계 `name`은 `'홈'`·`'top'` 대신 사이트·단지 식별명을 사용하고, 루트 `WebSite` 1개 블록, 단지 고유 주소 `PostalAddress` 권장(공통 주소 복제 금지), `FAQPage` 질문에 공식 단지명 포함 및 가시 본문 1:1 일치를 지킨다(독립 안내 사이트로서 공식 홈페이지 사칭 금지 및 Google FAQ 리치 결과 종료 주의 유지).
- **검증 및 배포 후 공식 외부 도구:** 일반 브라우저·`Googlebot`·**Naver `Yeti`** 3종 UA 검증을 수행하고, 운영 배포 후에는 `SEARCH_INDEXING_HANDOFF.md`에 따라 Google URL 검사(실제 URL 테스트)·리치 결과 테스트·Schema Markup Validator·직접 조치·보안·Core Web Vitals 및 네이버 웹 페이지 최적화 간단 체크·URL 검사·`robots.txt` 수집·검증·`site:` 중복 점검을 단계별로 분리 기록한다. MD 업데이트만으로 빌더·HTML·운영 사이트가 자동 갱신되지는 않는다.

## 2026-12-01 글 생성·수정 의도 히스토리 및 제목–본문 매칭 보존

문장을 자연스럽게 다듬는 과정에서 초기 기획 의도·핵심 의미가 변색되거나, 문장은 매끄럽지만 `<title>`·`H1`·소제목과 본문 내용이 어긋나는 문제를 막기 위해 아래 절차를 필수로 적용한다.

- **히스토리 저장 위치 및 양식:** `concepts/copy-history/NN.md`(01~10 버전별, 신규 페이지·단지는 `concepts/copy-history/<slug>.md`)에 `concepts/copy-history/README.md` 표준 양식으로 누적 기록한다.
- **글 생성 시 필수 기록:**
  1. **초기 생성 의도(Original Intent):** 페이지·섹션별 대상 독자와 상황, 독자에게 전달할 핵심 의미, 절대 흐려지면 안 되는 핵심 논지·조건을 기록한다.
  2. **제목–본문 매칭 기준(Title–Body Contract):** `<title>`, `H1`, `description`, 카드·블록 소제목이 약속하는 질문·주제와 본문이 답하는 핵심 내용의 1:1 대응을 명시한다.
- **글 수정(자연화·보강) 시 필수 절차:**
  1. **수정 전 선독 및 기준선 확보:** 해당 히스토리를 먼저 읽어 원래 의도와 제목–본문 대응을 확인한다. 기존 글에 히스토리가 없다면, 수정 전에 현재 원고의 의도와 제목–본문 매칭을 역추적해 **기준선(Baseline)**으로 먼저 기록한 뒤 수정한다.
  2. **의미 변색 금지:** 자연스러운 한국어로 고친다는 이유로 초기 의도·강조점·조건·독자 각도를 희석하거나 다른 주제로 옮기지 않는다. 문장이 매끄러워도 원래 의도에서 벗어나면 수정 실패로 본다.
  3. **제목–본문 매칭 대조 및 동시 동기화:** 수정 후 `<title>`·`H1`·`description`·소제목과 본문 내용이 정확히 맞는지 대조한다. 사용자 요청이나 사실 변경으로 본문의 초점을 의도적으로 바꾼 경우에만 제목·H1·소제목·메타를 함께 갱신하고 변경 사유를 히스토리에 남긴다.
  4. **수정 후 누적 기록:** 수정일, 수정 유형, 변경 요약, 초기 의도 유지 여부, 제목–본문 매칭 확인 결과를 히스토리에 덧붙인다. 히스토리 문서 작성만으로 원고 수정 완료로 보고하지 않는다.

## 2026-12-06 SEOmator 기술·접근성 보조 검수 (`seomator.toml`)

- 페이지 생성·수정 후 커밋 또는 운영 배포 전에 1차로 저장소 자체 검증(`verify_concepts.py`, `audit_copy.py`, `check_facts.py`, `verify_natural_copy.py`)을 모두 통과한 뒤, 2차 보조 검수로 `python3 scripts/run_seomator_audit.py --all --cwv`를 실행한다.
- 한국어·네이버 기준(`title` 28~40자, `description` 80~120자)과 프로젝트 정책(로컬 `noindex`, 모하모아 `rel="nofollow"`, 예약 폼 해시 불변, `01~10` 말투 분리)에 반하는 영문 중심 규칙은 `seomator.toml`에서 비활성화하며, 점수 상승을 위해 `AGENTS.md` 정책을 훼손하지 않는다.
- 운영 도메인 배포 직후에는 `python3 scripts/run_seomator_audit.py --url https://<도메인>/`으로 `--staging` 없이 실도메인 HTTP/HTTPS·`noindex` 잔존 여부를 최종 확인한다.

---

## 보강·신규 생성 시 이미지 처리 & CPA 어쏘 공통 규칙

1. **기존 이미지 존재 시 패스 (재생성 금지):** 기존 페이지 보강(`SAFE_MERGE`·`META_FIX`)·수정 시 대상 페이지의 기존 이미지(로컬/R2) 존재 여부를 먼저 확인해 정상 존재(누락 `0건`)하면 재생성하지 않고 그대로 유지한다.
2. **기존 이미지 미존재·누락 시 프로젝트 규칙대로 생성:** 기존 페이지에 이미지가 없거나 누락된 경우에는 반드시 이 프로젝트에 고정된 기존 이미지 생성 로직·스크립트(Vertex AI 50% 배치 등 `AGENTS.md` 및 `scripts/` 규격)대로 이미지를 생성해 반영한다.
3. **신규 페이지 생성(`CREATE`) 시 기존 프로젝트 규칙대로 이미지 생성 필수:** 새 페이지를 생성할 때는 임의 플레이스홀더나 이미지 생략 없이, 반드시 이 프로젝트에 고정된 기존 이미지 생성 규칙·스크립트대로 신규 이미지를 생성·반영한다.
4. **CPA 페이지 제휴 링크(어쏘) 매칭:** 대상 페이지가 CPA 수익화 페이지이면 보강·신규 생성 시 키워드에 맞는 검증된 제휴 링크를 `FAQPage` JSON-LD 외부(`<aside data-nosnippet="true">` 등)에 함께 매칭한다(미검증 URL·가격 창작 금지).
