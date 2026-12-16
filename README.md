# 네이버페이 적립함

매일 아침 새로 뜨는 네이버페이 클릭 적립 링크와 진행 중 결제 프로모션을 한 화면에 모아 둔 페이지입니다.
GitHub Pages로 서비스됩니다.

- 주소: https://grandaise.github.io/mypoint/
- 원본: `products/npay-point-board/index.html` (피클 미니앱)
- **업데이트 방법**: `index.html`의 `DEFAULT_FEED`를 새 날짜 데이터로 고친 뒤 **`gh-pages` 브랜치로 push**하면 1분 안에 사이트에 반영됩니다.
  (GitHub Pages가 이 저장소의 `gh-pages` 브랜치 `/`를 바라보고 있습니다. 피클 앱 토큰에는 Pages 설정 변경 권한이 없어서, 소스 브랜치는 웹 화면에서만 바꿀 수 있습니다.)
- 이 작업장의 체크아웃은 푸시 설정이 `main`과 `gh-pages` 두 브랜치에 동시에 반영되도록 맞춰져 있습니다(두 브랜치 내용은 항상 같습니다). 그냥 `git push` 하면 됩니다.
- `localStorage` 체크 표시는 보는 사람의 브라우저에만 저장됩니다.
