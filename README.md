# 아스트라: 어둠의 불꽃 — 전투씬 프로토 (PWA)

세로 화면 전투씬 프로토타입을 설치형 웹앱(PWA)으로 묶은 폴더입니다.

## 파일
- `index.html` — 게임 본체 (전투씬 프로토 + PWA 설정)
- `manifest.json` — 앱 이름, 아이콘, 전체화면·세로 고정
- `sw.js` — 서비스워커 (오프라인 실행, 폰트 캐시)
- `icons/` — 앱 아이콘
- `assets/lpc_astra/` — 셀레네·보스 LPC 스프라이트 시트와 크레딧 (`tools/lpc_astra/`로 다시 합성)
- `assets/icons/` — 장비·스킬북 아이콘 아틀라스 (임시, 교체 예정)
- `assets/audio/` — 배경음(사냥·보스, 게임이 직접 불러옴)과 효과음 원본·크레딧 (`tools/audio/build_audio.py`로 가공, 효과음은 index.html 안에 들어 있음)
- `assets/vfx/superpowers/` — 몬스터 공격·보스 장판 도트 이펙트 시트 원본과 크레딧 (CC0)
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

## 프로토 → PWA 빌드
프로토타입 원본(`프로토타입/전투씬_프로토.html`)이 바뀌면 아래로 `index.html`을 다시 만든 뒤 main에 푸시합니다.

```
python3 tools/build_pwa.py <전투씬_프로토.html> index.html
```
PWA 전용 처리: 매니페스트·아이콘 메타, iOS 상태바(black), 화면 전체 고정(#app fixed), 하단 safe-area 절반, 전투 영역 높이 42% 상한, 서비스워커 등록(새 버전이 올라오면 화면 위에 '업데이트됐어요 [새로고침]' 안내, 열려 있는 동안 5분마다·앱 복귀 시 확인). 스크립트가 `sw.js` 캐시 이름을 빌드 해시로 자동 갱신합니다.

빌드할 때 `tools/optimize_assets.py`가 자동으로 이미지를 줄입니다: 몬스터·보스 스프라이트 시트의 칸 여백을 잘라 내고(화면에선 원래 칸 크기·위치에 픽셀 그대로 그림), PNG는 무손실 WebP로 바꿉니다. 프로토에 새 그림을 원본 그대로 넣어도 됩니다. 프로토 자체를 줄이려면 `python3 tools/optimize_assets.py <전투씬_프로토.html>`.
GitHub Pages: https://recoba00-avatye.github.io/exorcist-log/
