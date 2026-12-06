#!/bin/bash
# Usage: pixabay_get.sh <video|photo> "<query>" <n> <outdir>
# Searches Pixabay (needs $PIXABAY_API_KEY), prints id | duration | tags, downloads the top <n> slowly.
# Downloads need a browser User-Agent + Referer (else 403); the CDN returns 429 if you pull many at once.
kind=$1; q=$2; n=${3:-3}; out=${4:-.}; mkdir -p "$out"
qq=$(echo "$q" | sed 's/ /+/g')
if [ "$kind" = video ]; then
  curl -s "https://pixabay.com/api/videos/?key=$PIXABAY_API_KEY&q=$qq&per_page=10" | python3 -c "
import sys,json
for h in json.load(sys.stdin)['hits'][:$n]: print(h['id'],h['duration'],h['tags'][:60],h['videos']['medium']['url'])" > "$out/_hits.txt"
else
  curl -s "https://pixabay.com/api/?key=$PIXABAY_API_KEY&q=$qq&per_page=10&image_type=photo&orientation=vertical" | python3 -c "
import sys,json
for h in json.load(sys.stdin)['hits'][:$n]: print(h['id'],0,h['tags'][:60],h['largeImageURL'])" > "$out/_hits.txt"
fi
cat "$out/_hits.txt" | cut -d' ' -f1-3
ext=mp4; [ "$kind" = photo ] && ext=jpg
while read -r id dur rest; do
  u=${rest##* }
  curl -s -o "$out/$id.$ext" -w "$id %{http_code}\n" -A "Mozilla/5.0" -e "https://pixabay.com/" "$u"
  sleep 3
done < "$out/_hits.txt"
