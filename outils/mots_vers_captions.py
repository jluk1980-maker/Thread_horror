"""Transforme les mots minutés d'ElevenLabs en sous-titres pour Remotion.

    python3 outils/mots_vers_captions.py voix/chalet

Lit dans le dossier :
  - mots1.json, mots2.json… : l'heure de chaque mot de chaque partie, telle
    qu'ElevenLabs la donne (fichier « words.json » de la transcription) ;
  - decalages.json : l'heure de début de chaque partie dans la piste finale
    (écrit par outils/assembler_voix.sh).

Écrit voiceover.captions.json au format `Caption` de `@remotion/captions` :
[{"text": " mot", "startMs": …, "endMs": …, "timestampMs": …, "confidence": 1}]

Les repères [pause] sont retirés. La ponctuation isolée (« : ! ? ») est
collée au mot voisin, comme dans le script.
"""

import json
import re
import sys
from pathlib import Path

OUVRANTS = {"«", "(", "["}


def charger_mots(chemin: Path) -> list[dict]:
    donnees = json.loads(chemin.read_text(encoding="utf-8"))
    if isinstance(donnees, dict):
        donnees = donnees.get("words", [])
    return [m for m in donnees if m.get("type", "word") == "word"]


def est_ponctuation(texte: str) -> bool:
    return re.fullmatch(r"[\W_]+", texte) is not None


def main() -> None:
    dossier = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    decalages = json.loads((dossier / "decalages.json").read_text())
    fichiers = sorted(dossier.glob("mots*.json"), key=lambda p: int(re.sub(r"\D", "", p.stem) or 0))
    if len(fichiers) != len(decalages):
        sys.exit(f"{len(fichiers)} fichiers mots*.json pour {len(decalages)} parties : il en faut autant.")

    captions: list[dict] = []
    en_attente = ""  # ponctuation ouvrante à coller au mot suivant
    for fichier, decalage in zip(fichiers, decalages):
        for mot in charger_mots(fichier):
            texte = mot["text"].strip()
            if not texte or texte.lower() == "[pause]":
                continue
            if est_ponctuation(texte):
                if texte in OUVRANTS:
                    en_attente += texte + " "
                elif captions:
                    sep = " " if texte[0] in ":;!?»" else ""
                    captions[-1]["text"] += sep + texte
                continue
            debut = round((mot["start"] + decalage) * 1000)
            fin = round((mot["end"] + decalage) * 1000)
            captions.append({
                "text": (" " if captions else "") + en_attente + texte,
                "startMs": debut,
                "endMs": max(fin, debut + 1),
                "timestampMs": round((debut + fin) / 2),
                "confidence": 1,
            })
            en_attente = ""

    sortie = dossier / "voiceover.captions.json"
    sortie.write_text(json.dumps(captions, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Écrit : {sortie} ({len(captions)} mots, fin à {captions[-1]['endMs'] / 1000:.1f} s)")


if __name__ == "__main__":
    main()
