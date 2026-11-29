#!/bin/sh
# Музыка из библиотеки вместо генерации ElevenLabs (29.11.2026).
# usage: sh tools/bgm_pick.sh <путь к треку из music-library/INDEX.md> <длина голоса, с> <папка проекта>
# Режет трек под длину голоса + 2,4 с, делает fade-in 0,05 с и fade-out 1,5 с, пишет <проект>/assets/bgm/music.mp3.
set -e
SRC="$1"; VOICE="$2"; PROJ="$3"
[ -f "$SRC" ] && [ -n "$VOICE" ] && [ -d "$PROJ" ] || { echo "usage: bgm_pick.sh <track> <voice_sec> <proj>"; exit 1; }
LEN=$(python3 -c "print(round($VOICE+2.4,2))")
SRCLEN=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$SRC")
mkdir -p "$PROJ/assets/bgm"; OUT="$PROJ/assets/bgm/music.mp3"
[ -f "$OUT" ] && mv "$OUT" "$PROJ/assets/bgm/music-prev.mp3"
FO=$(python3 -c "print(round($LEN-1.5,2))")
if python3 -c "import sys;sys.exit(0 if $SRCLEN>=$LEN else 1)"; then
  ffmpeg -hide_banner -loglevel error -y -i "$SRC" -t "$LEN" -af "afade=t=in:d=0.05,afade=t=out:st=$FO:d=1.5" -b:a 192k "$OUT"
else
  # трек короче: зациклить с кроссфейдом 2 с
  ffmpeg -hide_banner -loglevel error -y -i "$SRC" -i "$SRC" -filter_complex "[0][1]acrossfade=d=2,atrim=0:$LEN,afade=t=out:st=$FO:d=1.5" -b:a 192k "$OUT"
fi
echo "bgm: $SRC -> $OUT ($LEN s)"
