"""
Colab Step 2: Upload from /content/Avatar_Temp directly to Google Drive via Drive API v3.

Why this is the fastest & safest method on Colab:
- Uses 100 MB resumable HTTP chunks (MediaFileUpload) straight to Google Drive API.
- Completely bypasses Google DriveFS FUSE cache (zero 85s freezes, zero lost_and_found).
- Automatically skips files already uploaded with matching byte size.
"""
import os
from google.colab import auth
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

# Edit this to match the folder name you want inside Google Drive
DRIVE_FOLDER_NAME = "Games_Repacks"
LOCAL_TEMP_DIR = "/content/Avatar_Temp"

auth.authenticate_user()
service = build("drive", "v3")

# 1. Check Google Drive free space
q = service.about().get(fields="storageQuota").execute().get("storageQuota", {})
if "limit" in q:
    free_gb = (int(q["limit"]) - int(q["usage"])) / (1024**3)
    print(f"Google Drive Free Space: {free_gb:.2f} GB")


def get_or_create_folder(name, parent_id=None):
    safe_name = name.replace("'", "\\'")
    query = f"name='{safe_name}' and mimeType='application/vnd.google-apps.folder' and trashed=false"
    if parent_id:
        query += f" and '{parent_id}' in parents"
    files = service.files().list(q=query, fields="files(id, name)").execute().get("files", [])
    if files:
        return files[0]["id"]
    meta = {"name": name, "mimeType": "application/vnd.google-apps.folder"}
    if parent_id:
        meta["parents"] = [parent_id]
    return service.files().create(body=meta, fields="id").execute()["id"]


def upload_dir(local_dir, drive_parent_id):
    for item in sorted(os.listdir(local_dir)):
        if item.endswith(".aria2"):
            continue
        local_path = os.path.join(local_dir, item)
        if os.path.isdir(local_path):
            sub_id = get_or_create_folder(item, drive_parent_id)
            upload_dir(local_path, sub_id)
        else:
            size = os.path.getsize(local_path)
            safe_name = item.replace("'", "\\'")
            existing = service.files().list(
                q=f"name='{safe_name}' and '{drive_parent_id}' in parents and trashed=false",
                fields="files(id, size)"
            ).execute().get("files", [])
            if existing and int(existing[0].get("size", -1)) == size:
                print(f"Skipping (already uploaded): {item}")
                continue
            print(f"Uploading {item} ({size / (1024**3):.2f} GB)...")
            media = MediaFileUpload(
                local_path,
                mimetype="application/octet-stream",
                chunksize=100 * 1024 * 1024,
                resumable=True,
            )
            req = service.files().create(
                body={"name": item, "parents": [drive_parent_id]},
                media_body=media,
                fields="id",
            )
            resp = None
            last_pct = -1
            while resp is None:
                status, resp = req.next_chunk()
                if status:
                    pct = int(status.progress() * 100)
                    if pct >= last_pct + 5:
                        print(f"  {item}: {pct}%")
                        last_pct = pct
            print(f"Done: {item}")


root_folder_id = get_or_create_folder(DRIVE_FOLDER_NAME)
upload_dir(LOCAL_TEMP_DIR, root_folder_id)
print("ALL FILES UPLOADED TO GOOGLE DRIVE!")
