# 네이버페이 적립함

매일 아침 새로 뜨는 네이버페이 클릭 적립 링크와 진행 중 결제 프로모션을 한 화면에 모아 둔 페이지입니다.
GitHub Pages로 서비스됩니다.

- 주소: https://grandaise.github.io/mypoint/
- 원본: `products/npay-point-board-src/template.html` → `python3 products/npay-point-board-src/build.py`가 두 파일을 만듭니다.
  (`products/npay-point-board/index.html` 피클 미니앱 판 · 이 폴더의 `index.html` GitHub Pages 판, 차이는 `prompt:` 링크 하나뿐입니다. Roboto Base64 폰트도 이 빌드가 넣습니다.)
- 디자인: apple.com 웹사이트 스타일(라이트 `#F5F5F7` / 다크 `#000000` 배경, 흰 둥근 타일 그리드, 그라데이션 하이라이트 숫자, 스티키 칩 필터, 알약 버튼, tabular-nums 숫자). 이 디자인은 `index.html`에 직접 적용했으므로 템플릿에도 옮겨야 다음 빌드에서 유지됩니다.
- **업데이트 방법**: 템플릿의 `DEFAULT_FEED`를 새 날짜 데이터로 고친 뒤 `build.py`를 돌리고, **`gh-pages` 브랜치로 push**하면 1분 안에 사이트에 반영됩니다.
  (GitHub Pages가 이 저장소의 `gh-pages` 브랜치 `/`를 바라보고 있습니다. 피클 앱 토큰에는 Pages 설정 변경 권한이 없어서, 소스 브랜치는 웹 화면에서만 바꿀 수 있습니다.)
- 이 작업장의 체크아웃은 푸시 설정이 `main`과 `gh-pages` 두 브랜치에 동시에 반영되도록 맞춰져 있습니다(두 브랜치 내용은 항상 같습니다). 그냥 `git push` 하면 됩니다.
- 상단 탭: `네이버페이`(기본) / `링크부`(`#linksboo`). 링크부는 틀만 있고, `LINKSBOO_FEED`의 `clicks`·`promos`를 `DEFAULT_FEED`와 같은 모양(id는 `lb_`로 시작)으로 채우면 목록이 나타납니다. 비어 있으면 linksboo.com으로 가는 안내 카드가 보입니다.
- `localStorage` 체크 표시는 보는 사람의 브라우저에만 저장됩니다.
