# Thread horreur

Vidéos YouTube d'histoires d'horreur racontées en voix off (format « thread », environ 9 minutes).

- `scripts/` : les scripts de voix off, un fichier Markdown par histoire. `[pause]` marque un silence d'une à deux secondes.
- `voix/` : les voix off générées (ElevenLabs), un dossier par histoire.
- `outils/` : les scripts pour préparer la voix off et récupérer les visuels.
- `plans/` : le découpage en plans de chaque histoire (un plan par moment de la voix off), avec les invites des images IA.
- `src/` : le projet Remotion (vidéo 1920×1080, 30 i/s). `public/<histoire>/` reçoit les images et clips IA.

## Préparer une voix off

1. Générer la voix off dans ElevenLabs, en parties de moins de 5 000 caractères. Les mettre dans `voix/<histoire>/partie1.mp3`, `partie2.mp3`…
2. `bash outils/assembler_voix.sh voix/<histoire>` : assemble les parties en `voiceover.mp3` (0,6 s de silence entre deux parties, volume à -16 LUFS) et écrit `decalages.json`.
3. Télécharger le « words.json » de chaque partie (transcription ElevenLabs) en `voix/<histoire>/mots1.json`, `mots2.json`…
4. `python3 outils/mots_vers_captions.py voix/<histoire>` : écrit `voiceover.captions.json`, l'heure de chaque mot au format `Caption` de `@remotion/captions`.

## Histoires

| Histoire | Script | Voix off |
|---|---|---|
| Le chalet | `scripts/le-chalet.md` | `voix/chalet/` : voix « Kevan – Narrateur cinématique », en 3 parties, assemblées dans `voiceover.mp3` (9 min 35) |

## Visuels du chalet

93 plans, chacun calé sur le mot de la voix off qui l'ouvre (`plans/chalet.py` → `plans/chalet.json`) :

- **74 images IA** (ElevenLabs, 1376×768), animées dans Remotion : zoom et glissement lents, grain, vignette, vacillement à la bougie.
- **11 clips vidéo IA** (LTX 2, 6 ou 8 s, 1080p) pour les moments forts : p03, p04, p10, p42, p45, p50, p55, p72, p79, p83, p85. Chaque clip est ralenti (jusqu'à 0,6×) pour remplir son plan, à l'avance par `outils/preparer_clips.py` : ffmpeg invente les images intermédiaires pour un clip fluide à 30 i/s (`public/chalet/lent/`, vitesses dans `plans/chalet-vitesses.json`).
- **8 reprises** d'un plan déjà vu : p26 (p24), p36 (p34), p52 (p51), p58 (p17), p76 (p74), p82 (p81), p91 (p86), p93 (le clip p10).
- Les sous-titres sont tirés de `voiceover.captions.json` : 4 mots au plus, coupés à la fin des phrases, le mot prononcé en rouge.

`plans/chalet-elevenlabs.tsv` liste chaque génération (nœud, session, crédits). Les lignes `-bloque` sont des générations refusées par la modération d'ElevenLabs, remplacées par une autre image ou une reprise.

### Récupérer les images et les clips

`plans/chalet-liens.tsv` donne un lien de téléchargement pour chaque fichier. **Ces liens expirent le 13 décembre 2026 à 17 h UTC (18 h à Paris).**

```bash
bash outils/telecharger_plans.sh   # → public/chalet/*.jpg et *.mp4
```

Après expiration, les fichiers restent dans le flow ElevenLabs du projet (voir `chalet-elevenlabs.tsv`) : on peut les y télécharger à la main avec le même nom (`p25.jpg`…).

### Voir et rendre la vidéo

Les clips ralentis sont déjà dans le dépôt. Après un changement de plans ou de clips, les refaire (une dizaine de minutes ; effacer d'abord ceux à refaire dans `public/chalet/lent/`) :

```bash
python3 outils/preparer_clips.py chalet
```

```bash
npm install
npm run dev                       # Remotion Studio, composition « Le-chalet »
npx remotion render Le-chalet out/le-chalet.mp4
```
