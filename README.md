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
- 상단 탭: `네이버페이`(기본) / `링크부`(`#linksboo`) / `설문·부업`(`#survey`). 링크부 탭에는 2026-12-16 기준 linksboo.com의 `+30 P`·`+20 P` 링크 36건(YouTube 표시 제외)과 하루 최대 30회 적립 안내가 들어 있고, 네이버페이 탭과 같은 방식으로 완료 체크(`localStorage`의 `done_lb_*`)·필터(`+30 P` / `+20 P`)·완료 숨기기·남은 링크 수를 씁니다.
  매일 갱신할 때는 `LINKSBOO_FEED.clicks`를 `DEFAULT_FEED.clicks`와 같은 모양(id는 `lb_`로 시작)으로 새로 채우면 됩니다.
- 설문·부업 탭: 엠브레인 패널파워(`panel.co.kr`)·패널나우(`panelnow.co.kr`)·에이아이웍스(`aiworks.co.kr`) 3곳의 바로가기, 출금 조건·소멸 기준·실전 팁 카드. 각 카드는 오늘 확인 체크(`mp_checks`의 `survey_<key>_<YYYY-MM-DD>` — 날짜가 바뀌면 새로 시작, 기기 간 동기화도 기존 탭과 같음)와 `사이트 열기`(`target="_blank" rel="noopener noreferrer"`) 버튼을 가집니다.
- 체크 상태: 체크 원을 누를 때마다 안 함 → 완료 → 적립 실패 → 안 함. 적립 실패는 적립액·완료 수·전체 수에서 빠집니다.
- 기기 간 동기화: My Dashboard(news-feed)가 같은 기기에 저장해 둔 GitHub 토큰(`localStorage`의 `token`)으로 비공개 저장소 `grandaise/my-data`의 `mypoint.json`을 읽고 씁니다. 항목마다 바꾼 시각을 기억해 더 늦게 바꾼 쪽을 따르고, 90일 지난 기록은 정리합니다. 토큰이 없는 기기는 그 기기에만 저장됩니다(오른쪽 위 '이 기기만').
