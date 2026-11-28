!mkdir -p "/content/drive/MyDrive/Avatar_FG_New"
!apt-get update && apt-get install -y aria2

!aria2c --file-allocation=none \
  --enable-dht=true \
  --enable-peer-exchange=true \
  --seed-time=0 \
  --max-overall-upload-limit=5M \
  --bt-max-peers=200 \
  --summary-interval=10 \
  --dir="/content/drive/MyDrive/Avatar_FG_New" \
  "YOUR_MAGNET_LINK_HERE"