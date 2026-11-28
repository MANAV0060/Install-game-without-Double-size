# Install Large Games Without Double Disk Space (Google Drive + rclone)

A complete, battle-tested guide and toolkit to install massive repacks/games (e.g., 80–150 GB) on a PC that **does not have 2× free disk space**—using Google Drive as a virtual installer drive (`Z:\`) with **0 GB** of installer `.bin` files stored locally.

---

## Why This Works (The Core Idea)

Normally, installing a compressed 87 GB repack into a 130 GB game requires **~217 GB** of free space at the same time (`87 GB installer + 130 GB installed game`).

Instead, we:
1. Keep the repack files in **Google Drive**.
2. Mount Google Drive on Windows as virtual drive **`Z:\`** using **`rclone` + `WinFsp`** with `--vfs-cache-mode off` (**0 bytes** cached on `C:\` or `D:\`).
3. Keep *only* `setup.exe` (~8 MB) + **0-byte NTFS symlinks** (`mklink`) to `Z:\...\*.bin` in `D:\GameSetup\`.
4. Run `setup.exe` to stream-unpack directly from Google Drive into `D:\Games\<GameName>\`.

Your local drive only ever holds the final installed game!

---

## Step-by-Step Guide (Works for Any Game)

### Step 1: Prepare Your Repack in Google Drive
Upload or store your game repack folder in Google Drive, for example:
`My Drive / Games_Repacks / <Game Folder Name> /`

If you are using **Google Colab** to download and upload files into Google Drive, run the scripts in [`colab/`](colab/) **in this exact order**:
1. [`colab/1_download_to_local_temp.sh`](colab/1_download_to_local_temp.sh): Downloads to Colab's fast local SSD (`/content/Avatar_Temp`) instead of a mounted DriveFS FUSE folder—avoiding 70–96 second write freezes and `lost_and_found` bloat. *(Also shows how to `mv` files out of `/content/drive` and `rm -rf /content/drive` if you downloaded there before mounting. Note: Google Colab's free tier disallows BitTorrent/P2P traffic.)*
2. [`colab/2_upload_to_gdrive_api.py`](colab/2_upload_to_gdrive_api.py): Authenticates with `google.colab.auth` and uploads `/content/Avatar_Temp` straight to Google Drive API v3 using **100 MB resumable chunks** (`MediaFileUpload`), skipping files that are already uploaded and bypassing DriveFS FUSE completely.
3. [`colab/1_mount_and_verify_drive.py`](colab/1_mount_and_verify_drive.py): *(Optional)* Mounts Drive to verify file sizes and calls `drive.flush_and_unmount()`.

Verify that **all** `.bin` files and `setup.exe` are completely uploaded to Google Drive before starting installation.

---

### Step 2: Install `rclone` & `WinFsp` on Windows (`D:\rclone`)
Run [`scripts/1_Install_Rclone_and_WinFsp.ps1`](scripts/1_Install_Rclone_and_WinFsp.ps1) in PowerShell:
- Installs portable `rclone` into `D:\rclone\` (keeps `C:\` clean).
- Installs **WinFsp** (`winget install WinFsp.WinFsp`), which allows Windows to mount virtual drives.
- Opens your browser to authorize Google Drive and saves `D:\rclone\rclone.conf`.

Verify your files in Google Drive (replace the folder path with your game's folder):
```powershell
D:\rclone\rclone.exe ls "gdrive:Games_Repacks/<Game Folder Name>" --config D:\rclone\rclone.conf
```

---

### Step 3: Copy `setup.exe` & Link `.bin` Files (0 Bytes Used)
1. Copy **only `setup.exe`** (~8 MB) into `D:\GameSetup\setup.exe`:
   ```powershell
   New-Item -ItemType Directory -Force -Path "D:\GameSetup" | Out-Null
   D:\rclone\rclone.exe copy "gdrive:Games_Repacks/<Game Folder Name>/setup.exe" "D:\GameSetup" --config D:\rclone\rclone.conf --drive-acknowledge-abuse -v
   ```
2. Edit [`scripts/2_Link_Bins.bat`](scripts/2_Link_Bins.bat) to set your `GAME_FOLDER` name, then **Right-click → Run as administrator** once.
   - This creates 0-byte NTFS symbolic links (`mklink`) inside `D:\GameSetup\` pointing to `Z:\<Game Folder Name>\*.bin`.
3. **Important:** Add `D:\GameSetup` and your target install folder (`D:\Games\<GameName>`) to **Windows Security → Virus & threat protection → Exclusions** so Windows Defender does not silently delete `setup.exe`.

---

### Step 4: Mount `Z:\` & Install
1. Edit [`scripts/3_Start_Install.bat`](scripts/3_Start_Install.bat) to set your `DRIVE_PATH` (e.g. `gdrive:Games_Repacks`) and `GAME_FOLDER`.
2. Double-click **`3_Start_Install.bat`** and click **Yes** on the UAC prompt.
3. Inside `setup.exe`:
   - **CHECK** `"Limit installer to 2GB RAM"` (prevents memory crashes during decompression).
   - Set destination to **`D:\Games\<GameName>`** (never `C:\` if `C:\` is low on space).
   - **Uncheck** unused optional foreign voice packs / bonus files to save both internet data and disk space.
   - **Skip** `Verify BIN files before installation.bat` (verifying over `Z:\` downloads all ~80 GB twice—use `rclone ls` to verify exact byte sizes instead).
4. Keep your PC **plugged in** with **Sleep = Never** while installing, and do not close the `Rclone Mount - DO NOT CLOSE` window until installation finishes.

---

### Step 5: Post-Install Cleanup
Once installation finishes and the game launches properly:
1. Close the `Rclone Mount - DO NOT CLOSE` window.
2. Delete `D:\GameSetup\` (~8 MB).
3. *(Optional)* Delete the repack folder from Google Drive if you want to reclaim cloud storage.

---

## Every Mistake We Hit & Exact Fixes

During setup, we hit almost every Windows + Google Drive + `rclone` + FitGirl edge case. Here is each mistake and the exact fix:

### 1. Google Colab / Cloud-VM Pitfalls
* **Mistake:** Writing directly to `/content/drive/MyDrive/...` (`google.colab.drive.mount` / DriveFS FUSE) with `aria2c --file-allocation=falloc` and `--max-overall-upload-limit=1K`.
  * **What happened:** `falloc` preallocated a 77 GB dummy file on DriveFS, filling the VM's local cache, triggering `lost_and_found` dumps, 70–96 second FUSE write freezes, and `1K` upload caused BitTorrent peers to choke download speeds to near zero.
  * **Additional note:** Google Colab's free tier also explicitly disallows BitTorrent/P2P traffic and disconnects runtimes for disallowed usage.
  * **Fix:** Never write random-access torrent chunks directly to DriveFS FUSE. Always verify final byte sizes in Google Drive using `rclone ls` before closing any cloud session.

### 2. `rclone mount` Mistakes on Windows
* **Mistake:** Using `--network-mode` on Windows 11.
  * **Error:** `Windows cannot access \\server\...\setup.exe — You do not have permission to access...`
  * **Fix:** Remove `--network-mode` so WinFsp mounts `Z:` as a standard local drive letter.
* **Mistake:** Default `rclone` file permissions (`0666`).
  * **Error:** `Windows cannot access the specified device, path, or file. You may not have the appropriate permissions...`
  * **Fix:** Add `--file-perms=0777 --dir-perms=0777`.
* **Mistake:** Downloading/opening repack `setup.exe` without abuse acknowledgement.
  * **Error:** `googleapi: Error 403: This file has been identified as malware or spam and cannot be downloaded., cannotDownloadAbusiveFile`
  * **Fix:** Add `--drive-acknowledge-abuse` to both `rclone copy` and `rclone mount`.

### 3. Installer (`setup.exe` / `ISDone.dll` / `Unarc.dll`) Mistakes
* **Mistake:** Trying to launch `setup.exe` directly from `Z:\` (`FUSE-rclone`).
  * **Error:** `ShellExecuteEx failed; code 1005. The volume does not contain a recognized file system.`
  * **Fix:** Copy *only* `setup.exe` (~8 MB) onto real local NTFS (`D:\GameSetup\setup.exe`).
* **Mistake:** Putting `setup.exe` in `D:\GameSetup\` without the `.bin` files in the same folder.
  * **Error:** `ISDone.dll: It is not found any file specified for ISArcExtract D:\GameSetup\fg-01.bin`
  * **Fix:** Create 0-byte NTFS symlinks (`mklink`) in `D:\GameSetup\` pointing to `Z:\<GameFolder>\*.bin` (`2_Link_Bins.bat` run once as Admin).
* **Mistake:** Running `rclone mount Z:` as Non-Admin while `setup.exe` elevates to Admin.
  * **Error:** `Unarc.dll returned an error code: -6 — ERROR: can't open file D:\GameSetup\fg-01.bin` (`rclone.log` shows zero open attempts).
  * **Cause:** Even with `__COMPAT_LAYER=RunAsInvoker`, FitGirl's `setup.exe` re-launches `setup.tmp` as **Administrator**, and Windows isolates drive letters between Non-Admin and Admin sessions.
  * **Fix:** Auto-elevate `3_Start_Install.bat` so **both `rclone (Z:\)` and `D:\GameSetup\setup.exe` run in the same Admin session**.
* **Mistake:** Windows Defender silently deleting `D:\GameSetup\setup.exe`.
  * **Error:** `Windows cannot find 'D:\GameSetup\setup.exe'`
  * **Fix:** Add `D:\GameSetup` to Windows Security Exclusions, and auto-restore `setup.exe` in `3_Start_Install.bat` if missing.

### 4. Internet Dropouts & Slow Streaming Speeds
* **Mistake:** Default `rclone` retry & buffer settings (`--buffer-size 128M`, `--low-level-retries 50`).
  * **Error:** `Unarc.dll error code: -6 — ERROR: file read operation failed` when Wi-Fi blips or laptop sleeps (`low-level-retries` burned through 50 retries in <1 second on `no such host`).
  * **Fix:** Use:
    * `--vfs-cache-mode off` (keeps `C:\` and `D:\` free of cache)
    * `--buffer-size 512M` + `--vfs-read-chunk-size 128M` + `--vfs-read-chunk-size-limit 1G` (smooths out decompression pauses and maximizes internet throughput)
    * `--retries 100 --low-level-retries 10000 --retries-sleep 5s --timeout 10m --contimeout 60s` (survives multi-minute network blips without crashing `setup.exe`)
    * Keep laptop **plugged in** with **Sleep = Never**.
