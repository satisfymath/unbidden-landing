#!/bin/zsh
# draft.zsh — una ronda de borradores de la película v4: todos los tramos de un storyboard a baja resolución (Turbo 8),
# QC automático por clip, película borrador concatenada e informe. Uso: scripts/v4/draft.zsh <ronda> [full|reduced] [tramos…]
#   (sin tramos = todos; si un clip ya existe en la ronda, se reutiliza)
#   → production/v4/draft/<ronda>/{<A>-<B>/{clip.mp4,qc.json,sheet.jpg},film.mp4,REPORT.md}
set -u
ROOT=${0:A:h:h:h}; V4=$ROOT/production/v4; R=$1; SB=${2:-full}; shift; [ $# -gt 0 ] && shift
D=$V4/draft/$R; mkdir -p $D; PY=~/AI-Video-Lab/environments/metrics/bin/python
KF=${KF:-$ROOT/production/v5/keyframes}   # keyframes definitivos (calidad máxima)
SEGS=(${(f)"$(python3 -c "import json;[print(s['src'],s['dst'],s['frames']) for s in json.load(open('$V4/storyboard.json'))['storyboards']['$SB']]")"})
ONLY=("$@")
for seg in $SEGS; do
  set -- ${=seg}; A=$1 B=$2 FR=$3; ID=$A-$B
  [ ${#ONLY} -gt 0 ] && (( ${ONLY[(Ie)$ID]} == 0 )) && continue
  O=$D/$ID; mkdir -p $O
  if [ ! -f $O/clip.mp4 ]; then
    echo "$(date +%H:%M) $ID f$FR start" | tee -a $D/log.txt
    H3OUT=$O/_run H3W=672 H3H=384 H3STEPS=8 H3TURBO=1 zsh $ROOT/scripts/h3/fl2va.zsh d $KF/$A.png $KF/$B.png $FR 1 $V4/prompts/$ID.txt >> $D/log.txt 2>&1 \
      || { echo "$(date +%H:%M) $ID FAILED" | tee -a $D/log.txt; continue; }
    cp $O/_run/clip-d/s1/master.mp4 $O/clip.mp4; cp $V4/prompts/$ID.txt $O/prompt.txt
  fi
  $PY $ROOT/scripts/v4/qc.py $O/clip.mp4 $KF/$A.png $KF/$B.png $O 2>/dev/null | tail -1 | sed "s/^/$(date +%H:%M) $ID /" | tee -a $D/log.txt
done
# película borrador (orden del storyboard) + informe
: > $D/concat.txt; { echo "# Ronda $R ($SB) — $(date '+%Y-%m-%d %H:%M')"; echo; echo "| Tramo | Estado | Detalle |"; echo "|---|---|---|"; } > $D/REPORT.md
for seg in $SEGS; do set -- ${=seg}; ID=$1-$2; O=$D/$ID
  [ -f $O/clip.mp4 ] && echo "file '$O/clip.mp4'" >> $D/concat.txt
  [ -f $O/qc.json ] && python3 -c "import json;q=json.load(open('$O/qc.json'));print(f\"| $ID | {'✅' if q['ok'] else '❌'} | {'; '.join(q['issues']) or 'sin errores'} |\")" >> $D/REPORT.md
done
ffmpeg -loglevel error -y -f concat -safe 0 -i $D/concat.txt -c:v libx264 -crf 20 -pix_fmt yuv420p -movflags +faststart $D/film.mp4
echo "$(date +%H:%M) ronda $R lista: $D/film.mp4" | tee -a $D/log.txt
