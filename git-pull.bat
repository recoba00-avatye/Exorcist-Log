@echo off
chcp 65001 >nul
setlocal EnableExtensions

rem 실행 중인 배치가 pull 로 덮어써지면 깨지므로, 임시 폴더 사본으로 다시 실행
if /i not "%~1"=="--copy" (
  copy /y "%~f0" "%TEMP%\yogoe-git-pull.bat" >nul
  call "%TEMP%\yogoe-git-pull.bat" --copy
  exit /b
)

set "DIR=C:\Users\user\Desktop\my\Exorcist Log"
set "REMOTE=https://github.com/recoba00-avatye/exorcist-log.git"
set "BRANCH=main"

echo ============================================
echo   요괴실록 - GitHub 최신본 받기
echo   폴더: %DIR%
echo ============================================

where git >nul 2>&1
if errorlevel 1 (
  echo [오류] git이 설치되어 있지 않습니다. https://git-scm.com/download/win 에서 설치 후 다시 실행하세요.
  goto :end
)
git config --global core.quotepath false >nul 2>&1

rem 1) 폴더가 없거나 비어 있으면 clone
if not exist "%DIR%\" goto :clone
dir /b /a "%DIR%" 2>nul | findstr "^" >nul || goto :clone

cd /d "%DIR%"

rem 2) 파일은 있는데 git 저장소가 아니면 연결
if not exist ".git" (
  echo [1] 기존 폴더를 GitHub 저장소에 연결합니다.
  git init -q
  git remote add origin "%REMOTE%"
) else (
  git remote get-url origin >nul 2>&1 || git remote add origin "%REMOTE%"
  git remote set-url origin "%REMOTE%"
)

echo [2] GitHub에서 최신 정보를 받는 중...
git fetch origin %BRANCH%
if errorlevel 1 (
  echo [오류] GitHub에 접속하지 못했습니다. 인터넷 연결을 확인하세요.
  goto :end
)

rem 처음 연결한 폴더면 파일은 그대로 두고 기록만 맞춤
git rev-parse --verify -q HEAD >nul 2>&1
if errorlevel 1 (
  git reset -q origin/%BRANCH%
  git checkout -q -B %BRANCH% 2>nul
)
git checkout -q %BRANCH% 2>nul || git checkout -q -B %BRANCH% origin/%BRANCH%
git branch -q -u origin/%BRANCH% >nul 2>&1

rem 3) 로컬에서 고친 파일이 있으면 안내
set "DIRTY="
for /f "delims=" %%A in ('git status --porcelain --untracked-files^=no') do set "DIRTY=1"
if defined DIRTY (
  echo.
  echo [주의] 이 폴더에서 직접 고친 파일이 있습니다:
  git status --short --untracked-files=no
  echo.
  echo  Y = 내 수정은 백업^(git stash^)해 두고 GitHub 최신본으로 덮어쓰기
  echo  N = 아무것도 바꾸지 않고 종료
  choice /c YN /n /m "선택 (Y/N): "
  if errorlevel 2 goto :end
  git stash push -q -m "git-pull.bat 백업 %DATE% %TIME%"
  echo    백업했습니다. 되돌리려면: git stash pop
)

echo [3] 최신본으로 맞추는 중...
git merge -q --ff-only origin/%BRANCH%
if errorlevel 1 (
  echo.
  echo [주의] 이 폴더에만 있는 커밋이 있어 자동으로 합칠 수 없습니다.
  echo  Y = 현재 상태를 backup 브랜치로 남기고 GitHub 최신본으로 맞추기
  echo  N = 종료
  choice /c YN /n /m "선택 (Y/N): "
  if errorlevel 2 goto :end
  git branch -f backup-local HEAD
  git reset -q --hard origin/%BRANCH%
  echo    이전 상태는 backup-local 브랜치에 남겨 두었습니다.
)
goto :done

:clone
echo [1] 저장소를 새로 받습니다.
git clone -b %BRANCH% "%REMOTE%" "%DIR%"
if errorlevel 1 (
  echo [오류] clone 에 실패했습니다.
  goto :end
)
cd /d "%DIR%"

:done
echo.
echo 완료! 현재 버전:
git log -1 --format="  %%h  %%s  (%%cd)" --date=format:"%%Y-%%m-%%d %%H:%%M"

:end
echo.
pause
