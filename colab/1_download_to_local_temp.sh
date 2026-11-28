#!/bin/bash
# Colab Step 1: Download directly to local Colab SSD (/content/Avatar_Temp)
# NEVER download directly into a mounted Google Drive (/content/drive) FUSE folder—
# DriveFS buffers large files locally and causes 70-96s stalls and lost_and_found dumps.
#
# Note: Google Colab's free tier disallows BitTorrent/P2P traffic; use direct HTTPS links.

mkdir -p /content/Avatar_Temp
apt-get update -qq && apt-get install -y -qq aria2

# Download direct HTTPS file(s) to fast local SSD
aria2c -x 16 -s 16 --file-allocation=none --dir="/content/Avatar_Temp" "https://example.com/your_game_part1.bin"

# --- Recovery Tip ---
# If you accidentally downloaded into /content/drive/MyDrive/<Folder> BEFORE mounting Drive,
# move it out and remove /content/drive before calling drive.mount('/content/drive'):
#   mv "/content/drive/MyDrive/Your_Game_Folder" "/content/Avatar_Temp"
#   rm -rf "/content/drive"
