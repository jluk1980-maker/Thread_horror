# Thread horreur

Vidéos YouTube d'histoires d'horreur racontées en voix off (format « thread », environ 9 minutes).

- `scripts/` : les scripts de voix off, un fichier Markdown par histoire. `[pause]` marque un silence d'une à deux secondes.
- `voix/` : les voix off générées (ElevenLabs), un dossier par histoire.
- `outils/` : les scripts pour préparer la voix off.

## Préparer une voix off

1. Générer la voix off dans ElevenLabs, en parties de moins de 5 000 caractères. Les mettre dans `voix/<histoire>/partie1.mp3`, `partie2.mp3`…
2. `bash outils/assembler_voix.sh voix/<histoire>` : assemble les parties en `voiceover.mp3` (0,6 s de silence entre deux parties, volume à -16 LUFS) et écrit `decalages.json`.
3. Télécharger le « words.json » de chaque partie (transcription ElevenLabs) en `voix/<histoire>/mots1.json`, `mots2.json`…
4. `python3 outils/mots_vers_captions.py voix/<histoire>` : écrit `voiceover.captions.json`, l'heure de chaque mot au format `Caption` de `@remotion/captions`.

## Histoires

| Histoire | Script | Voix off |
|---|---|---|
| Le chalet | `scripts/le-chalet.md` | `voix/chalet/` : voix « Kevan – Narrateur cinématique », en 3 parties, assemblées dans `voiceover.mp3` (9 min 35) |
