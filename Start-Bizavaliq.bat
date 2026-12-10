@echo off
setlocal
title Bizavaliq Launcher
set "PROJECT=bizavaliq-final"

pushd "%~dp0"
if errorlevel 1 (
    echo Could not open the project folder.
    pause
    exit /b 1
)

if not exist "compose.yaml" (
    echo Keep this launcher in the folder containing compose.yaml.
    goto failed
)
if not exist ".env" (
    echo First-time setup required. Follow docs\local-installation.md.
    goto failed
)

docker info >nul 2>&1
if errorlevel 1 (
    echo Start Docker Desktop and run this launcher again.
    goto failed
)

echo Starting Bizavaliq...
docker compose -p "%PROJECT%" up -d --no-build
if errorlevel 1 goto failed

echo Checking application readiness...
powershell.exe -NoProfile -Command "$ok=$false; for($i=0;$i -lt 60;$i++){try{if((Invoke-WebRequest -UseBasicParsing -Uri 'http://127.0.0.1:8000/health/ready' -TimeoutSec 3).StatusCode -eq 200){$ok=$true;break}}catch{};Start-Sleep -Seconds 2};if(-not $ok){exit 1}"
if errorlevel 1 (
    echo Readiness check failed. Check the app and migration logs.
    goto failed
)

start "" "http://127.0.0.1:8000"
popd
exit /b 0

:failed
echo See docs\local-installation.md for troubleshooting.
pause
popd
exit /b 1
