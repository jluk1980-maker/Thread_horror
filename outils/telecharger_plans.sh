#!/usr/bin/env bash
# Télécharge les images et clips IA du chalet dans public/chalet/,
# d'après plans/chalet-liens.tsv (lignes « fichier<TAB>url »).
# Les liens ElevenLabs sont signés et expirent : lancer ce script avant
# l'heure indiquée dans le README. Un fichier déjà présent n'est pas retéléchargé.
set -euo pipefail
cd "$(dirname "$0")/.."

liste="${1:-plans/chalet-liens.tsv}"
dest="public/chalet"
mkdir -p "$dest"

ok=0; deja=0; echec=0
while IFS=$'\t' read -r fichier url; do
  [ -z "${fichier:-}" ] && continue
  if [ -s "$dest/$fichier" ]; then deja=$((deja + 1)); continue; fi
  if curl -fsSL --retry 3 --retry-delay 2 -o "$dest/$fichier.part" "$url"; then
    mv "$dest/$fichier.part" "$dest/$fichier"
    ok=$((ok + 1)); echo "ok    $fichier"
  else
    rm -f "$dest/$fichier.part"
    echec=$((echec + 1)); echo "ÉCHEC $fichier" >&2
  fi
done < "$liste"

echo "Téléchargés : $ok, déjà là : $deja, échecs : $echec"
[ "$echec" -eq 0 ]
