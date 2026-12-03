# 오늘도 퇴마 중: 요괴실록 — 전투씬 프로토 (PWA)

세로 화면 전투씬 프로토타입을 설치형 웹앱(PWA)으로 묶은 폴더입니다.

## 파일
- `index.html` — 게임 본체 (전투씬 프로토 + PWA 설정)
- `manifest.json` — 앱 이름, 아이콘, 전체화면·세로 고정
- `sw.js` — 서비스워커 (오프라인 실행, 폰트 캐시)
- `icons/` — 앱 아이콘
- `git-push.bat` — 더블클릭하면 GitHub에 커밋·푸시

## 폰에 설치하기
PWA는 https 주소에서만 설치됩니다. GitHub Pages를 켜면 됩니다.
1. GitHub 저장소 → Settings → Pages
2. Source: `Deploy from a branch`, Branch: `main` / `/ (root)` → Save
3. 1~2분 뒤 `https://recoba00-avatye.github.io/Exorcist-Log/` 접속
4. 안드로이드 크롬: 메뉴 → "홈 화면에 추가" / 아이폰 사파리: 공유 → "홈 화면에 추가"

홈 화면 아이콘으로 실행하면 주소창 없이 전체화면으로 열립니다.

## PC에서 미리 보기
`index.html`을 더블클릭해도 게임은 돌아가지만, 설치·오프라인 기능은 https(또는 localhost)에서만 켜집니다.
