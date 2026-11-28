"""
Google Colab Helper 2: Download direct HTTPS links to Colab's local SSD (/content/temp_dl)
and stream them straight to Google Drive via rclone (avoids DriveFS FUSE 85-second freezes
and lost_and_found cache bloat).

Note: Google Colab's free tier disallows BitTorrent/P2P traffic—use direct HTTPS links only.
"""
import os, subprocess

# 1. Install aria2 and rclone
subprocess.run("apt-get update -qq && apt-get install -y -qq aria2 rclone", shell=True, check=True)

# 2. Paste your rclone.conf [gdrive] block here (from D:\rclone\rclone.conf on your PC)
os.makedirs("/root/.config/rclone", exist_ok=True)
rclone_conf = """[gdrive]
type = drive
client_id = 
client_secret = 
token = PASTE_YOUR_RCLONE_TOKEN_JSON_HERE
team_drive = 
"""
with open("/root/.config/rclone/rclone.conf", "w") as f:
    f.write(rclone_conf)

# 3. Download direct HTTPS file(s) to Colab's local SSD (no DriveFS FUSE overhead)
os.makedirs("/content/temp_dl", exist_ok=True)
DIRECT_URL = "https://example.com/your_direct_game_file.bin"
subprocess.run([
    "aria2c", "-x", "16", "-s", "16", "--file-allocation=none",
    "--dir=/content/temp_dl", DIRECT_URL
], check=True)

# 4. Stream straight to Google Drive via rclone (0 extra DriveFS cache, 60-150 MB/s)
DEST_REMOTE = "gdrive:Games_Repacks/Your_Game_Folder"
subprocess.run([
    "rclone", "move", "/content/temp_dl", DEST_REMOTE,
    "--transfers=4", "--drive-chunk-size=128M", "--stats=10s", "-v"
], check=True)

print("Uploaded to Google Drive and cleaned local Colab SSD!")
