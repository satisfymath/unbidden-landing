#!/bin/zsh
# campaign.zsh — videos finales v5: cada tramo del storyboard "lean" a 1344x768, 20 pasos sin Turbo, semilla 1, 90 frames,
# keyframes de production/v5/keyframes. Uno a la vez (memoria). QC automático (scripts/v4/qc.py); si hay CORTE o CARA se
# reintenta una vez con semilla 2. Si el guardián de memoria corta, se reintenta tras 2 min; si vuelve a cortar, se difiere.
# Uso: scripts/v4/campaign.zsh [tramos…]   → production/v5/clips/<A>-<B>/{clip.mp4,qc.json,sheet.jpg}, production/v5/clips/log.txt
set -u
ROOT=${0:A:h:h:h}; V5=$ROOT/production/v5; KF=$V5/keyframes; P=$ROOT/production/v4/prompts; D=$V5/clips; mkdir -p $D
PY=~/AI-Video-Lab/environments/metrics/bin/python; LOG=$D/log.txt
SEGS=(${(f)"$(python3 -c "import json;[print(s['src'],s['dst'],s['frames']) for s in json.load(open('$ROOT/production/v4/storyboard.json'))['storyboards']['lean']]")"})
ONLY=("$@")
for seg in $SEGS; do
  set -- ${=seg}; A=$1 B=$2 FR=$3; ID=$A-$B
  [ ${#ONLY} -gt 0 ] && (( ${ONLY[(Ie)$ID]} == 0 )) && continue
  O=$D/$ID; mkdir -p $O; [ -f $O/clip.mp4 ] && { echo "$(date +%H:%M) $ID ya existe" >> $LOG; continue; }
  for SEED in 1 2; do
    for TRY in 1 2; do
      echo "$(date +%H:%M) $ID s$SEED intento $TRY start (1344x768, 20 pasos, f$FR)" | tee -a $LOG
      H3OUT=$O/_run H3W=1344 H3H=768 H3STEPS=20 H3TURBO=0 zsh $ROOT/scripts/h3/fl2va.zsh f $KF/$A.png $KF/$B.png $FR $SEED $P/$ID.txt >> $LOG 2>&1 && break
      rm -rf $O/_run/clip-f/s$SEED; echo "$(date +%H:%M) $ID s$SEED falló (memoria?)" | tee -a $LOG; sleep 120
    done
    M=$O/_run/clip-f/s$SEED/master.mp4; [ -f $M ] || continue
    Q=$O/qc-s$SEED; R=$($PY $ROOT/scripts/v4/qc.py $M $KF/$A.png $KF/$B.png $Q 2>/dev/null | tail -1); echo "$(date +%H:%M) $ID s$SEED $R" | tee -a $LOG
    if ! echo "$R" | grep -qE "CORTE|CARA"; then cp $M $O/clip.mp4; cp $Q/qc.json $Q/sheet.jpg $O/; cp $P/$ID.txt $O/prompt.txt; break; fi
  done
  [ -f $O/clip.mp4 ] || echo "$(date +%H:%M) $ID SIN CLIP APROBADO (revisar)" | tee -a $LOG
done
echo "$(date +%H:%M) campaña terminada" | tee -a $LOG
