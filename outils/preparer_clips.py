"""Ralentit à l'avance les clips IA d'une histoire, avec images intermédiaires.

Les clips générés sont en 25 i/s et la vidéo en 30 i/s. Ralentis à 0,6× dans
le navigateur, ils n'affichaient plus qu'environ 15 images différentes par
seconde (saccades). Ici, ffmpeg les ralentit et invente les images manquantes
(minterpolate), pour un clip fluide à 30 i/s que Remotion lit à vitesse 1.

    python3 outils/preparer_clips.py chalet

Lit plans/<histoire>.json, écrit public/<histoire>/lent/<id>.mp4 et
plans/<histoire>-vitesses.json (vitesse et nombre d'images de chaque clip ralenti, lus par Remotion).
La vitesse se calcule comme dans src/horreur/Plan.tsx : le clip remplit son
plan, sans descendre sous 0,6×.
"""
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

FPS = 30
FONDU = 12  # même valeur que FONDU dans src/horreur/Plan.tsx

histoire = sys.argv[1] if len(sys.argv) > 1 else "chalet"
racine = Path(__file__).resolve().parent.parent
plans = json.loads((racine / f"plans/{histoire}.json").read_text())
dossier = racine / f"public/{histoire}/lent"
dossier.mkdir(parents=True, exist_ok=True)


def images(ms: float) -> int:
    return round(ms / 1000 * FPS)


def duree_clip(fichier: Path) -> float:
    sortie = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(fichier)],
        capture_output=True, text=True, check=True,
    )
    return float(sortie.stdout)


vitesses = {}
travaux = []
for i, p in enumerate(plans):
    if p["type"] != "clip":
        continue
    source = racine / "public" / p["media"]
    duree = images(p["finMs"] - p["debutMs"]) + (FONDU if i < len(plans) - 1 else 0)
    clip_images = int(duree_clip(source) * FPS)
    vitesse = min(1.0, max(0.6, clip_images / duree))
    vitesses[p["id"]] = {"vitesse": round(vitesse, 4)}
    travaux.append((source, dossier / f"{p['id']}.mp4", vitesse))


def ralentir(travail):
    source, sortie, vitesse = travail
    if sortie.exists():
        return f"déjà là  {sortie.name}"
    tmp = sortie.with_suffix(".part.mp4")
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(source), "-an",
         "-vf", f"setpts=PTS/{vitesse:.4f},minterpolate=fps={FPS}:mi_mode=mci",
         "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", str(tmp)],
        check=True,
    )
    tmp.rename(sortie)
    return f"ok {vitesse:.2f}×  {sortie.name}"


with ThreadPoolExecutor(max_workers=4) as pool:
    for message in pool.map(ralentir, travaux):
        print(message, flush=True)

def compter_images(fichier: Path) -> int:
    sortie = subprocess.run(
        ["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0",
         "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", str(fichier)],
        capture_output=True, text=True, check=True,
    )
    return int(sortie.stdout)


# Images réellement disponibles dans chaque clip ralenti (une de marge).
for _, sortie, _ in travaux:
    vitesses[sortie.stem]["images"] = compter_images(sortie) - 1

(racine / f"plans/{histoire}-vitesses.json").write_text(json.dumps(vitesses, indent=1) + "\n")
print(f"{len(travaux)} clips, vitesses dans plans/{histoire}-vitesses.json")
