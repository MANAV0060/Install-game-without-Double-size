@echo off
:: Run ONCE as Administrator to create 0-byte NTFS symlinks for all .bin files in D:\GameSetup
:: Edit GAME_FOLDER to match your game's folder name in Google Drive

set "GAME_FOLDER=Avatar - Frontiers of Pandora [FitGirl Repack]"
set "SETUP_DIR=D:\GameSetup"

net session >nul 2>&1
if %errorlevel% neq 0 (
    powershell -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
    exit /b
)

if not exist "%SETUP_DIR%" mkdir "%SETUP_DIR%"

:: Add/edit .bin filenames for your specific game repack
for %%F in (
    fg-01.bin
    fg-02.bin
    fg-03.bin
    fg-04.bin
    fg-05.bin
    fg-optional-bonus-content.bin
    fg-optional-brazilian-vo.bin
    fg-optional-french-vo.bin
    fg-optional-german-vo.bin
    fg-optional-spanish-vo.bin
) do (
    if exist "%SETUP_DIR%\%%F" del /f /q "%SETUP_DIR%\%%F"
    mklink "%SETUP_DIR%\%%F" "Z:\%GAME_FOLDER%\%%F"
)

echo.
echo All .bin symlinks created in %SETUP_DIR%!
pause
