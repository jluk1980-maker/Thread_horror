#!/usr/bin/env bash
# Assemble les parties d'une voix off en une seule piste, au volume YouTube.
#
#   bash outils/assembler_voix.sh voix/chalet
#
# Prend voix/<histoire>/partie*.mp3 dans l'ordre, met 0,6 s de silence entre
# deux parties, règle le volume à -16 LUFS (pic à -1,5 dB) et écrit
# voix/<histoire>/voiceover.mp3. Écrit aussi voix/<histoire>/decalages.json :
# l'heure de début de chaque partie dans la piste finale, en secondes, pour
# recaler les sous-titres (outils/mots_vers_captions.py).
set -euo pipefail

dossier="${1:?Usage : bash outils/assembler_voix.sh voix/<histoire>}"
silence=0.6
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

mapfile -t parties < <(ls "$dossier"/partie*.mp3 | sort -V)
[ "${#parties[@]}" -gt 0 ] || { echo "Aucun partie*.mp3 dans $dossier" >&2; exit 1; }

# Entrées et graphe de concaténation : partie, silence, partie, silence, partie…
entrees=()
graphe=""
n=0
decalages="["
debut=0
for i in "${!parties[@]}"; do
  p="${parties[$i]}"
  entrees+=(-i "$p")
  graphe+="[$n]"
  n=$((n + 1))
  duree="$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$p")"
  decalages+="$debut"
  debut="$(python3 -c "print(round($debut + $duree + $silence, 3))")"
  if [ "$i" -lt $((${#parties[@]} - 1)) ]; then
    entrees+=(-f lavfi -t "$silence" -i "anullsrc=r=44100:cl=mono")
    graphe+="[$n]"
    n=$((n + 1))
    decalages+=", "
  fi
done
decalages+="]"
graphe+="concat=n=$n:v=0:a=1[a]"

ffmpeg -hide_banner -loglevel error -y "${entrees[@]}" -filter_complex "$graphe" \
  -map "[a]" -ar 44100 -ac 1 -c:a pcm_s16le "$tmp/brut.wav"

# Volume en deux passes : mesure, puis correction linéaire (sans compresser la voix).
mesure="$(ffmpeg -hide_banner -nostats -i "$tmp/brut.wav" \
  -af loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/{/,/}/p')"
val() { echo "$mesure" | python3 -c "import json,sys; print(json.load(sys.stdin)['$1'])"; }

ffmpeg -hide_banner -loglevel error -y -i "$tmp/brut.wav" \
  -af "loudnorm=I=-16:TP=-1.5:LRA=11:measured_I=$(val input_i):measured_TP=$(val input_tp):measured_LRA=$(val input_lra):measured_thresh=$(val input_thresh):offset=$(val target_offset):linear=true" \
  -ar 44100 -ac 1 -c:a libmp3lame -b:a 160k "$dossier/voiceover.mp3"

echo "$decalages" > "$dossier/decalages.json"
echo "Écrit : $dossier/voiceover.mp3 ($(ffprobe -v error -show_entries format=duration -of csv=p=0 "$dossier/voiceover.mp3") s)"
echo "Écrit : $dossier/decalages.json $decalages"
