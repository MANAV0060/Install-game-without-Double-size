# Installs portable rclone to D:\rclone and WinFsp via winget, then authorizes Google Drive
$ProgressPreference = 'SilentlyContinue'

Write-Host "1. Installing portable rclone to D:\rclone..." -ForegroundColor Cyan
New-Item -ItemType Directory -Force -Path "D:\rclone" | Out-Null
Invoke-WebRequest -Uri "https://downloads.rclone.org/rclone-current-windows-amd64.zip" -OutFile "D:\rclone\rclone.zip"
Expand-Archive -Path "D:\rclone\rclone.zip" -DestinationPath "D:\rclone" -Force
$exe = Get-ChildItem -Path "D:\rclone" -Filter "rclone.exe" -Recurse | Select-Object -First 1
Move-Item -Path $exe.FullName -Destination "D:\rclone\rclone.exe" -Force
Remove-Item "D:\rclone\rclone.zip" -Force

Write-Host "2. Installing WinFsp (required for mounting Z:\)..." -ForegroundColor Cyan
winget install --id WinFsp.WinFsp -e --silent --accept-package-agreements --accept-source-agreements

Write-Host "3. Authorizing Google Drive in rclone (complete login in your browser)..." -ForegroundColor Cyan
& "D:\rclone\rclone.exe" config create gdrive drive --config "D:\rclone\rclone.conf"

Write-Host "Setup complete! Config saved to D:\rclone\rclone.conf" -ForegroundColor Green
