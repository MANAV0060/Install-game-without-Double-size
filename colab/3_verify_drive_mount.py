"""
Google Colab Helper (Optional Step 3): Mount Google Drive after uploading
to verify all files and exact sizes are present in My Drive.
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
