#!/bin/zsh
# try.zsh — prompt/seed exploration before the max-quality render.
#   lo = 672x384 Turbo 8 (prompt screening: does it orbit, does a moon appear, does the helmet morph) — a different
#        latent grid, so a low-res seed does NOT predict the hi-res video; use it to judge the PROMPT, never to pick a seed.
#   hi = 1344x768 Turbo 8 (seed choice: same grid and seed as the final; camera path and composition carry over to the
#        20-step final, fine texture does not — measured on V2 5-6A).
# Usage: RES=lo|hi TAG=v2 SEEDS="1 2 3" scripts/v3/try.zsh <from> <to> <frames>
#   FROMIMG/TOIMG override the keyframes (to test candidates before promoting them)
#   prompt: production/v3/prompts/<from>-<to>.txt (snapshotted next to each run)
#   → production/v3/try/<from>-<to>/<TAG>-<RES>/s<seed>/{master.mp4,sheet.jpg,helmet.jpg,jumps.txt,preview.mp4}
ROOT=${0:A:h:h:h}; F=$1 T=$2 FR=$3 ID=$1-$2; RES=${RES:-lo}; TAG=${TAG:-v1}; SEEDS=(${=SEEDS:-1})
[ $RES = hi ] && { W=1344 H=768 } || { W=672 H=384 }
PL=$ROOT/production/v3/frames; P=$ROOT/production/v3/prompts/$ID.txt; BASE=$ROOT/production/v3/try/$ID; LOG=$ROOT/production/v3/try/QC.log
PY=~/AI-Video-Lab/environments/metrics/bin/python; mkdir -p $BASE
for S in $SEEDS; do
  echo "$(date +%H:%M) try $ID $TAG-$RES s$S start ${W}x${H} f$FR" | tee -a $LOG
  H3OUT=$BASE/_runs H3W=$W H3H=$H H3STEPS=8 H3TURBO=1 zsh $ROOT/scripts/h3/fl2va.zsh $TAG-$RES ${FROMIMG:-$PL/$F.png} ${TOIMG:-$PL/$T.png} $FR $S $P \
    || { echo "$(date +%H:%M) try $ID $TAG-$RES s$S FAILED" | tee -a $LOG; continue; }
  R=$BASE/_runs/clip-$TAG-$RES/s$S; D=$BASE/$TAG-$RES/s$S; mkdir -p $D; M=$R/master.mp4
  N=$(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 $M)
  ffmpeg -loglevel error -y -i $M -vf "select='not(mod(n,$(( (N-1)/11 ))))',scale=512:-2,tile=4x3:padding=4:color=black" -frames:v 1 $D/sheet.jpg
  ffmpeg -loglevel error -y -i $M -vf "select='not(mod(n,$(( (N-1)/5 ))))',crop=iw*0.6:ih*0.85:iw*0.2:0,scale=400:-2,tile=6x1:padding=4" -frames:v 1 $D/helmet.jpg
  ffmpeg -loglevel error -y -i $M -vf "scale=960:-2" -c:v libx264 -crf 20 -pix_fmt yuv420p -movflags +faststart $D/preview-$ID-$TAG-$RES-s$S.mp4
  $PY $ROOT/scripts/v3/jumpscan.py $M > $D/jumps.txt 2>&1; cp $P $D/prompt.txt
  echo "$(date +%H:%M) try $ID $TAG-$RES s$S done: $N frames, $(python3 -c "import json;d=json.load(open('$R/run.json'));print(d['elapsed_s']//60,'min')") · $(tail -1 $D/jumps.txt)" | tee -a $LOG
done
