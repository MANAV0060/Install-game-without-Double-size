@echo off
:: Auto-elevates so rclone (Z:\) and setup.exe run in the SAME Admin session.
:: Edit REMOTE_PATH and GAME_FOLDER to match your Google Drive path.

set "REMOTE_PATH=gdrive:Games_Repacks"
set "GAME_FOLDER=Avatar - Frontiers of Pandora [FitGirl Repack]"
set "SETUP_DIR=D:\GameSetup"

net session >nul 2>&1
if %errorlevel% neq 0 (
    powershell -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
    exit /b
)

taskkill /F /IM rclone.exe >nul 2>&1
if exist "D:\rclone\rclone.log" del /f /q "D:\rclone\rclone.log"
if not exist "%SETUP_DIR%" mkdir "%SETUP_DIR%"

if not exist "%SETUP_DIR%\setup.exe" (
    echo Restoring setup.exe from Google Drive...
    D:\rclone\rclone.exe copy "%REMOTE_PATH%/%GAME_FOLDER%/setup.exe" "%SETUP_DIR%" --config D:\rclone\rclone.conf --drive-acknowledge-abuse
)

echo Starting Google Drive mount (Z:\) - Optimized 512MB buffer + auto-retry...
start "Rclone Mount - DO NOT CLOSE" D:\rclone\rclone.exe mount "%REMOTE_PATH%" Z: --config D:\rclone\rclone.conf --drive-acknowledge-abuse --vfs-cache-mode off --buffer-size 512M --vfs-read-chunk-size 128M --vfs-read-chunk-size-limit 1G --retries 100 --low-level-retries 10000 --retries-sleep 5s --timeout 10m --contimeout 60s --file-perms=0777 --dir-perms=0777 --volname "Game_Installer" --log-file="D:\rclone\rclone.log" --log-level INFO

echo Waiting for Z:\ to connect...
:waitloop
if exist "Z:\%GAME_FOLDER%\fg-01.bin" goto launch
timeout /t 2 /nobreak >nul
goto waitloop

:launch
echo Z:\ is ready! Launching setup.exe...
start "" "%SETUP_DIR%\setup.exe"
