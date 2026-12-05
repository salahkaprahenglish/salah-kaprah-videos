#!/bin/bash
# Contact sheet for QA: tools/sheet.sh video.mp4 out.jpg [N]  (frame 0 + N-1 evenly spaced frames, side by side)
# usage: sheet.sh file.mp4 out.jpg N
f=$1; out=$2; n=${3:-8}
d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f")
tmp=$(mktemp -d)
ffmpeg -loglevel error -y -ss 0 -i "$f" -frames:v 1 -vf scale=360:-1 $tmp/f00.png
for i in $(seq 1 $((n-1))); do t=$(python3 -c "print($d*$i/$n+0.3)"); ffmpeg -loglevel error -y -ss $t -i "$f" -frames:v 1 -vf scale=360:-1 $tmp/f$(printf %02d $i).png; done
ffmpeg -loglevel error -y -pattern_type glob -i "$tmp/f*.png" -vf tile=${n}x1 $out
echo "$f dur=$d size=$(stat -c %s $f)"
