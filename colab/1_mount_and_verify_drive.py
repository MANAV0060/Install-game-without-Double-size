"""
Google Colab Helper 1: Safely verify files in mounted Google Drive and flush pending writes.
Note: Never close or reset a Colab runtime while DriveFS is still uploading large files—
always run drive.flush_and_unmount() and wait for it to finish.
"""
import os
from google.colab import drive

# 1. Mount Google Drive
drive.mount('/content/drive')

# 2. Check target folder contents & exact sizes
target_dir = "/content/drive/MyDrive/Games_Repacks/Your_Game_Folder"
if os.path.exists(target_dir):
    os.system(f'ls -lh "{target_dir}"')
else:
    print(f"Folder not found: {target_dir}")

# 3. Check if any orphaned files got moved to DriveFS lost_and_found
os.system('ls -lh /root/.config/Google/DriveFS/lost_and_found/*/ 2>/dev/null || echo "No lost_and_found files"')

# 4. Force DriveFS to finish uploading all buffered writes before closing Colab
drive.flush_and_unmount()
print("All DriveFS writes flushed and unmounted safely!")
