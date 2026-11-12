#!/bin/zsh
# preview.zsh — fast prompt previews: same resolution (1344x768), same frames and seed as the final, but Turbo LoRA 8 steps
# (~2.3x faster). Composition and camera path carry over to the 20-step final; fine detail (visor, texture) does not.
# Always starts from the masters. Output: production/v3/preview/clips/clip-<id>/s1, sheets in production/v3/preview/vframes/<id>.
# Usage: scripts/v3/preview.zsh "5 5B 56" "5B 6A 56" ...
ROOT=${0:A:h:h:h}; PV=$ROOT/production/v3/preview; PL=$ROOT/production/v3/frames; LOG=$PV/QC.log; mkdir -p $PV/clips $PV/vframes
for q in "$@"; do
  set -- ${=q}; F=$1 T=$2 FR=$3 ID=$1-$2
  echo "$(date +%H:%M) preview $ID start frames=$FR turbo8" | tee -a $LOG
  H3OUT=$PV/clips H3W=1344 H3H=768 H3STEPS=8 H3TURBO=1 zsh $ROOT/scripts/h3/fl2va.zsh $ID $PL/$F.png $PL/$T.png $FR 1 $ROOT/production/v3/prompts/$ID.txt \
    || { echo "$(date +%H:%M) preview $ID FAILED" | tee -a $LOG; continue; }
  M=$PV/clips/clip-$ID/s1/master.mp4; D=$PV/vframes/$ID; mkdir -p $D
  N=$(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 $M)
  ffmpeg -loglevel error -y -i $M -vf "select='not(mod(n,$(( (N-1)/11 ))))',scale=512:-1,tile=4x3:padding=4:color=black" -frames:v 1 $D/sheet.jpg
  ffmpeg -loglevel error -y -i $M -vf "scale=960:-2" -c:v libx264 -crf 20 -pix_fmt yuv420p -movflags +faststart $D/preview-$ID.mp4
  /Users/david/AI-Video-Lab/environments/metrics/bin/python $ROOT/scripts/v3/jumpscan.py $M > $D/jumps.txt 2>&1
  echo "$(date +%H:%M) preview $ID done: $N frames, $(python3 -c "import json;d=json.load(open('$PV/clips/clip-$ID/s1/run.json'));print(d['elapsed_s']//60,'min peak',d.get('peak_gib'),'GiB')") · $(tail -1 $D/jumps.txt)" | tee -a $LOG
done
echo "preview queue done" | tee -a $LOG
