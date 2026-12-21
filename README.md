# 네이버페이 적립함

매일 아침 새로 뜨는 네이버페이 클릭 적립 링크와 진행 중 결제 프로모션을 한 화면에 모아 둔 페이지입니다.
GitHub Pages로 서비스됩니다.

- 주소: https://grandaise.github.io/mypoint/
- 원본: `products/npay-point-board-src/template.html` → `python3 products/npay-point-board-src/build.py`가 두 파일을 만듭니다.
  (`products/npay-point-board/index.html` 피클 미니앱 판 · 이 폴더의 `index.html` GitHub Pages 판, 차이는 `prompt:` 링크 하나뿐입니다.)
- 디자인: My Dashboard(grandaise.github.io/news-feed)와 같은 스타일(글래스 헤더, 왼쪽 위 시스템 메뉴, 알약 탭, 흰 카드·KPI 카드, 다크 모드). 본문 Pretendard, 제목 로고 S-Core Dream Bold(둘 다 jsDelivr CDN). 이 디자인은 `index.html`에 직접 적용했으므로 템플릿에도 옮겨야 다음 빌드에서 유지됩니다.
- 왼쪽 위 메뉴: My Dashboard · WBS · Portfolio · My Point. 항목을 바꾸면 news-feed의 `index.html`, `wbs/index.html`, `portfolio/index.html`과 이 파일을 함께 고칩니다.
- **업데이트 방법**: 템플릿의 `DEFAULT_FEED`를 새 날짜 데이터로 고친 뒤 `build.py`를 돌리고, **`gh-pages` 브랜치로 push**하면 1분 안에 사이트에 반영됩니다.
  (GitHub Pages가 이 저장소의 `gh-pages` 브랜치 `/`를 바라보고 있습니다. 피클 앱 토큰에는 Pages 설정 변경 권한이 없어서, 소스 브랜치는 웹 화면에서만 바꿀 수 있습니다.)
- 이 작업장의 체크아웃은 푸시 설정이 `main`과 `gh-pages` 두 브랜치에 동시에 반영되도록 맞춰져 있습니다(두 브랜치 내용은 항상 같습니다). 그냥 `git push` 하면 됩니다.
- 상단 탭: `네이버페이`(기본) / `링크부`(`#linksboo`) / `패널파워`(`#panelpower`) / `패널나우`(`#panelnow`) / `에이아이웍스`(`#aiworks`) — 2026-12-16에 `설문·부업`(`#survey`) 탭을 빼고 패널나우·에이아이웍스 탭으로 나눴습니다. `#survey` 로 들어오면 `#panelnow` 로 바꿔 줍니다. 링크부 탭은 2026-12-21 포인트 개편(운영정책 v1.29, 링크 방문 적립 `+30 P`/`+20 P` 폐지)에 맞춰 2026-12-22에 **퀴즈·리워드 참여 리스트**로 바뀌었습니다.
  - `LINKSBOO_FEED` 모양: `{ updated_date, source, notice, quizzes:[{id,kind,question,hint,reward,url,answerUrl}], missions:[], lounge:[{id,title,reward,note,url,cta}], loungeNote }`. 상시 1회 리워드 미션 2건(`lb_once_start4`, `lb_once_referral`)은 2026-12-22에 빼서 `missions`는 빈 배열이고, 비어 있으면 상시 미션 섹션은 그려지지 않습니다. 필터는 `전체` / `퀴즈(RP)` / `라운지(LP)` 3개, 상단 요약은 `오늘 확인 N / 전체`(퀴즈 1 + 라운지 5 = 6건, `라운지 LP 5건`). 체크는 `mp_checks`의 `lb_` 키(기기 간 동기화 동일).
  - id 규칙: 오늘의 퀴즈·광고 퀴즈 `lb_quiz_*`와 라운지 LP `lb_lp_*`는 하루 단위 항목이라 KST 자정에 체크가 초기화됩니다(`isStaleLink`/`purgeStaleLinks`).
  - 매일 갱신: `https://linksboo.com/lounge/`에서 로그인 없이 보이는 오늘의 퀴즈 카드(광고/AI 퀴즈, 질문·힌트·보상·정답 확인 링크)를 `LINKSBOO_FEED.quizzes`에 넣습니다(오늘 공개된 카드가 여러 개면 모두). 라운지 LP 항목은 정책 v1.29 표(출석 100·글 300·댓글 100·좋아요 20·이웃 수조 돌봄 300 LP) 그대로입니다.
- 설문·부업 탭은 없앴습니다. 엠브레인 출금·소멸 조건은 패널파워 탭 목록의 footer 안내로, 패널나우·에이아이웍스의 출금·정산 조건은 각 탭의 목록 위 한 줄과 footer 안내로 옮겼습니다.
- 패널파워 탭(`#panelpower`, 2026-12-16 추가): 엠브레인 패널파워(`panel.co.kr`) 공개 목록을 정적 데이터로 보여 줍니다.
  - 좌담회 참여: `https://panel.co.kr/api/main/survey-offline/slices` — `resPayTpCd`가 `D`면 `100,000원~`(최소 금액), `E`면 `400,000원`(정액). 마감일은 API에 없습니다.
  - 조사참여: `https://panel.co.kr/api/main/survey-online/public-list?webAppGb=web` — `payTpCd`가 `1`이고 `srvPaySta`≠`srvPay`면 `500원~700원`, 아니면 `1,600원`. 기간은 `srvStaDt`~`srvEndDt`.
  - **갱신 방법**: 저장소 루트에서 `python3 tools/build-panelpower.py` — 두 API를 페이지 끝까지 받아 `index.html`의 `PANELPOWER_FEED` 블록(자동 생성 구역, 손으로 고치지 않음)을 다시 채우고 `panelpower-state.json`을 남깁니다.
  - `NEW` 배지: `panelpower-state.json`에 없던 `srvNo`/`surveyId`가 새로 들어오면 `isNew: true`. 첫 수집(2026-12-16)은 상태 파일이 없어 조사참여 중 `srvStaDt`가 12/15·12/16인 것을 NEW로 봤고, 좌담회는 날짜 필드가 없어 모두 false입니다.
  - 테스트·0원 항목(`테스트`가 들어간 이름, `srvPay` 0, 이미 끝난 조사)은 목록에서 빼고 건수만 footer에 표시합니다.
  - 확인 체크는 `mp_checks`의 `pp_<번호>`(기기 간 동기화 동일), `참여`는 `https://panel.co.kr/` 새 탭. 필터는 `전체`/`좌담회`/`조사참여`/`NEW만 보기` + 완료 숨기기.
- 패널나우 탭(`#panelnow`, 2026-12-16 추가): 패널나우 공개 목록 두 가지를 함께 보여 줍니다.
  - 퀵폴: `https://www.panelnow.co.kr/quickpoll/live` 와 같은 진행 중 퀵폴 5건(제목·포인트·참여 기간·투표수). 오늘 시작했거나 직전 상태 파일에 없던 항목에 `NEW`, 오늘 끝나는 항목에 `오늘 마감` 배지.
  - 설문조사: `https://www.panelnow.co.kr/survey` 에서 로그인 없이 보이는 6건(기본 p022·일반 r42345/r23710·보너스 b36835/b33291·제휴 a34038)을 번호·분류·응답시간·적립일정·포인트로 보여 줍니다. 개인 맞춤 설문은 로그인 후에 더 열린다는 안내를 목록 아래에 붙였습니다.
  - 확인 체크는 `mp_checks`의 `pn_<id>`(기기 간 동기화 동일), `투표`·`참여`는 패널나우 새 탭. 필터는 `전체`/`설문조사`/`퀵폴`/`NEW만 보기` + 완료 숨기기, 넓은 화면에서는 `설문조사 | 퀵폴` 두 칸.
  - **갱신 방법**: 저장소 루트에서 `python3 tools/build-panelnow.py` — 퀵폴은 앱과 같은 서명 헤더로 `api.panelnow.co.kr`의 `shared/today-quickpoll`·`shared/quickpolls`를 부르고, 설문은 `/survey` HTML의 `ng-state` 번역표(`survey_visitors_*`)를 읽어 `PANELNOW_FEED` 블록(자동 생성 구역)을 다시 채우고 `panelnow-state.json`을 남깁니다.
  - 이 작업장 네트워크에서는 퀵폴 API가 403으로 막혀서, 그럴 때는 직전 퀵폴 목록을 유지하고 경고만 출력합니다. 브라우저로 확인한 목록을 넣으려면 `python3 tools/build-panelnow.py --quickpolls-json 파일.json`(형식 `[{"title","point","sta","end","votes"}]`)을 쓰면 됩니다. 설문은 API 없이도 매번 새로 읽습니다.
- 에이아이웍스 탭(`#aiworks`, 2026-12-16 추가): `aiworksplus.com`(구 aiworks.co.kr) 공개 목록을 확인해 채운 정적 목록입니다.
  - 포인트 프로젝트: 2026-12-16 기준 274건 모두 마감이거나 0P 내부 점검 항목이라 열린 포인트 프로젝트가 없습니다. 그래서 목록 자리에 “지금은 참여할 수 있는 포인트 프로젝트가 없어요” 안내 카드(5,000P부터 현금 정산·1P=1원·3.3% 원천징수, 상시 일감 아님)를 둡니다. 프로젝트가 열리면 `AIWORKS_FEED.projects`에 `{id,title,label,pay,note,url,isNew}`를 넣으면 그대로 목록으로 나옵니다(체크 `aw_<id>`).
  - 재택 모집: 모집지원 목록(`https://aiworksplus.com/join/recruitment/list`)의 `#재택` 30건 중 열려 있는 1건(AI 안전 파수꾼단)을 보여 주고, 하루 1회 “오늘 확인” 체크(`aw_day_<YYYY-MM-DD>`)를 함께 둡니다. 공고 상세·지원은 로그인 후에 열립니다.
- 체크 상태: 체크 원을 누를 때마다 안 함 → 완료 → 적립 실패 → 안 함. 적립 실패는 적립액·완료 수·전체 수에서 빠집니다.
- 기기 간 동기화: My Dashboard(news-feed)가 같은 기기에 저장해 둔 GitHub 토큰(`localStorage`의 `token`)으로 비공개 저장소 `grandaise/my-data`의 `mypoint.json`을 읽고 씁니다. 항목마다 바꾼 시각을 기억해 더 늦게 바꾼 쪽을 따르고, 90일 지난 기록은 정리합니다. 토큰이 없는 기기는 그 기기에만 저장됩니다(오른쪽 위 '이 기기만').
