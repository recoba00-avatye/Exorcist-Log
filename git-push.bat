@echo off
chcp 65001 >nul
setlocal EnableExtensions
cd /d "%~dp0"

set "REMOTE=https://github.com/recoba00-avatye/Exorcist-Log.git"
set "BRANCH=main"

echo ============================================
echo   요괴실록 - GitHub 업로드
echo   폴더: %CD%
echo ============================================

where git >nul 2>&1
if errorlevel 1 (
  echo [오류] git이 설치되어 있지 않습니다. https://git-scm.com/download/win 에서 설치 후 다시 실행하세요.
  goto :end
)

rem 한글 파일명이 깨지지 않게
git config --global core.quotepath false >nul 2>&1
git config --global i18n.commitEncoding utf-8 >nul 2>&1
git config --global i18n.logOutputEncoding utf-8 >nul 2>&1

if not exist ".git" (
  echo [1] git 저장소를 새로 만듭니다.
  git init
)
git symbolic-ref HEAD refs/heads/%BRANCH% >nul 2>&1

rem 커밋 작성자 정보가 없으면 한 번만 입력받아 이 저장소에 저장
for /f "delims=" %%a in ('git config user.name') do set "GUN=%%a"
if not defined GUN (
  set /p "GUN=GitHub 이름(커밋 작성자)을 입력하세요: "
  call git config user.name "%%GUN%%"
)
for /f "delims=" %%a in ('git config user.email') do set "GUE=%%a"
if not defined GUE (
  set /p "GUE=GitHub 이메일을 입력하세요: "
  call git config user.email "%%GUE%%"
)

git remote get-url origin >nul 2>&1
if errorlevel 1 (
  echo [2] 원격 저장소 연결: %REMOTE%
  git remote add origin "%REMOTE%"
) else (
  git remote set-url origin "%REMOTE%"
)

echo [3] 변경 파일 추가
git add -A

git diff --cached --quiet
if errorlevel 1 (
  set "MSG="
  set /p "MSG=커밋 메시지 (그냥 엔터 = 자동): "
  if not defined MSG set "MSG=update %DATE% %TIME:~0,8%"
  call git commit -m "%%MSG%%"
) else (
  echo     새로 커밋할 변경이 없습니다.
)

echo [4] GitHub로 푸시
git push -u origin %BRANCH%
if errorlevel 1 (
  echo     푸시가 거절되어 원격 내용을 먼저 받아 합칩니다...
  git pull --rebase --allow-unrelated-histories origin %BRANCH%
  if errorlevel 1 (
    echo [오류] 합치는 중 충돌이 났습니다. 충돌 파일을 정리한 뒤 다시 실행하세요.
    goto :end
  )
  git push -u origin %BRANCH%
)
if errorlevel 1 (
  echo [오류] 푸시 실패. 위 메시지를 확인하세요. 처음이면 GitHub 로그인 창이 뜰 수 있습니다.
) else (
  echo.
  echo 완료! https://github.com/recoba00-avatye/Exorcist-Log
)

:end
echo.
pause
endlocal
