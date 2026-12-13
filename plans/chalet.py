"""Découpage de « Le chalet » : un plan par moment de la voix off.

    python3 plans/chalet.py

Chaque plan commence sur les premiers mots qu'il illustre (« ancre »), cherchés
dans voix/chalet/voiceover.captions.json, et dure jusqu'au plan suivant.
Écrit plans/chalet.json, que lit la composition Remotion.

type : "image" = image IA animée (zoom lent, grain) ; "clip" = clip vidéo IA,
généré à partir de l'image du plan (première image du clip).
persos : personnages à reconnaître dans le plan (images de référence).
"""

import json
import re
from pathlib import Path

STYLE_NUIT = ("Cinematic film still, dark psychological thriller, cold blue-grey winter night palette, "
              "low-key moody lighting, soft film grain, 35mm lens, photorealistic, 16:9, no text, no watermark.")
STYLE_JOUR = ("Cinematic film still, psychological thriller, overcast cold daylight, desaturated winter palette, "
              "soft film grain, 35mm lens, photorealistic, 16:9, no text, no watermark.")
STYLE_INTERIEUR = ("Cinematic film still, psychological thriller, warm firelight inside a dark wooden chalet, "
                   "deep shadows, soft film grain, 35mm lens, photorealistic, 16:9, no text, no watermark.")
STYLE_SOLEIL = ("Cinematic film still, eerie calm, bright winter sunshine, blue sky, glittering snow, "
                "slightly desaturated, soft film grain, 35mm lens, photorealistic, 16:9, no text, no watermark.")
STYLE_SOUVENIR = ("Cinematic flashback film still, cold desaturated blue tint, heavy grain, slight blur at the edges, "
                  "35mm, photorealistic, 16:9, no text, no watermark.")

# (ancre, type, persos, style, description)
PLANS = [
    # 1. Accroche
    ("Dimanche matin, neuf heures", "image", [], STYLE_SOLEIL,
     "Small French mountain village gendarmerie building in the morning, snow on the roofs, a blue police car parked outside, empty street."),
    ("Au bout du fil", "image", [], STYLE_JOUR,
     "Inside a small gendarmerie office, a French gendarme in uniform at a desk holding a landline phone to his ear, frozen, worried face, seen from the side."),
    ("« Ils sont tous morts", "clip", [], STYLE_JOUR,
     "Slow push-in towards an isolated dark wooden chalet at the edge of a snowy pine forest at dawn, fog, absolute stillness, ominous."),
    # 2. La route
    ("Vendredi soir, 22 heures", "clip", [], STYLE_NUIT,
     "A car driving up a narrow snowy mountain road at night between tall dark pine trees, headlights cutting through heavy falling snow, seen from behind."),
    ("Au volant, Hugo", "image", ["hugo", "camille"], STYLE_NUIT,
     "Inside a car at night, front seats seen from the back seat: Hugo driving, Camille in the passenger seat, dashboard glow, snow on the windshield."),
    ("À l'arrière, Julien", "image", ["julien", "lea"], STYLE_NUIT,
     "Inside a car at night, back seat: Julien and Léa laughing together, faces lit by the dashboard glow."),
    ("Ce week-end, c'est Hugo", "image", ["hugo"], STYLE_NUIT,
     "Close-up of Hugo driving at night, a soft sad smile, thinking of his late father, reflections of snow on the window."),
    ("et ce chalet", "image", [], STYLE_NUIT,
     "An old isolated two-storey dark wooden chalet high in a snowy mountain valley at night, shutters, no lights around."),
    ("Pas de voisins", "image", [], STYLE_NUIT,
     "Very wide shot of a deep snowy mountain valley at night, endless black pine forests, no lights anywhere, tiny road."),
    ("Dans le rétroviseur", "clip", ["camille"], STYLE_NUIT,
     "Close-up of a car rear-view mirror at night reflecting Camille's face: she looks out at the dark, then slowly smiles, calm, almost tender, unsettling."),
    # 3. L'arrivée et la soirée
    ("La route s'arrête", "image", ["hugo", "camille", "julien", "lea"], STYLE_NUIT,
     "Four friends walking in a line through deep snow between pine trees at night, carrying bags, flashlight beams, a parked car behind them."),
    ("Le chalet apparaît", "image", [], STYLE_NUIT,
     "A large dark wooden chalet suddenly appearing between snowy pine trees at night, one shutter banging in the wind."),
    ("Hugo allume le poêle", "image", ["julien"], STYLE_INTERIEUR,
     "Cozy chalet living room, a cast-iron wood stove freshly lit, Julien popping a champagne cork, foam spraying, laughter."),
    ("La soirée est parfaite", "image", ["hugo", "camille", "julien", "lea"], STYLE_INTERIEUR,
     "Four friends around a wooden table with a raclette grill, melted cheese, wine glasses, laughing, warm cozy evening."),
    ("Hugo parle de son père", "image", ["hugo"], STYLE_INTERIEUR,
     "Hugo standing at the dinner table raising his glass for a toast, emotional smile, friends blurred around him."),
    ("Camille, elle, lève", "image", ["camille"], STYLE_INTERIEUR,
     "Close-up of Camille raising her wine glass, looking straight ahead with a strange calm look, firelight on half of her face."),
    ("Tout le monde rit", "image", ["camille"], STYLE_NUIT,
     "Camille crouching alone in a dark chalet entrance hall next to a telephone wall socket, the lit living room with laughing friends blurred far behind her."),
    # 4. La première nuit
    ("Vers deux heures", "image", [], STYLE_NUIT,
     "Dark narrow wooden upstairs corridor in a chalet at night, two closed bedroom doors at the end, moonlight from a small window."),
    ("À trois heures quarante", "image", ["lea"], STYLE_NUIT,
     "Léa waking up in a dark bedroom at night, propped on one elbow, looking at the empty side of the bed, moonlight."),
    ("Puis elle entend", "image", [], STYLE_NUIT,
     "View from the top of a wooden staircase down to a chalet front door slowly closing in the dark, a thin line of cold moonlight."),
    ("Ensuite, plus rien", "image", [], STYLE_NUIT,
     "Exterior of the chalet at night, wind blowing powder snow across the empty clearing, pine trees bending, no one in sight."),
    # 5. Le corps de Julien
    ("Au matin, Julien", "image", ["hugo", "camille", "lea"], STYLE_JOUR,
     "Grey morning, Hugo, Camille and Léa searching around the chalet in the snow, calling out, a woodshed door open."),
    ("Ce sont les traces", "image", [], STYLE_JOUR,
     "Close-up of a single line of fresh footprints in deep snow leading from the chalet door towards the dark edge of a pine forest."),
    ("Au bout des pas", "image", [], STYLE_JOUR,
     "Slow tracking shot following footprints in the snow to the edge of the forest, revealing a man in a yellow hoodie lying on his back in the snow, still, a dark red stain in the snow near his head, seen from a distance, not graphic."),
    ("Léa hurle", "image", ["lea", "hugo", "camille"], STYLE_JOUR,
     "Léa screaming in despair in the snow, Hugo on his knees behind her, Camille holding Léa in her arms and stroking her hair, grey morning."),
    ("Hugo, lui, remarque", "reprise:Au bout des pas", ["hugo"], STYLE_JOUR,
     "Close-up of large deep boot prints in the snow next to smaller ones, coming out of the forest and going back into it, Hugo's worried face out of focus above."),
    ("Quelqu'un attendait Julien", "image", [], STYLE_JOUR,
     "Slow push-in into a dark dense snowy pine forest, mist between the trunks, a feeling that someone is watching from inside, nothing moves."),
    # 6. La journée
    ("Il faut prévenir", "image", [], STYLE_JOUR,
     "Close-up of a hand holding a smartphone with no signal in a chalet, cold daylight from the window, blurred background."),
    ("Hugo décroche le téléphone", "image", ["hugo"], STYLE_JOUR,
     "Hugo crouching by the wall holding a landline phone cord that has been cleanly cut at the socket, shocked face."),
    ("Alors Hugo décide", "image", ["hugo", "camille"], STYLE_JOUR,
     "At the chalet front door, Hugo in his navy jacket kissing Camille on the forehead before leaving, snow outside."),
    ("La porte se referme", "image", ["hugo"], STYLE_JOUR,
     "Seen through a frosted chalet window, Hugo walking away alone into the snowy forest path, getting smaller."),
    ("Une heure passe", "image", [], STYLE_JOUR,
     "An old wall clock in a dim chalet living room, the wood stove dying down, grey light, time passing."),
    ("Dehors, la neige recommence", "image", [], STYLE_JOUR,
     "A blizzard seen through a chalet window, heavy snow erasing all paths and tracks, the forest disappearing in white."),
    ("Camille fait les cent pas", "image", ["camille"], STYLE_JOUR,
     "Camille pacing nervously in the chalet living room, then zipping up her dark red parka, determined."),
    ("Léa reste seule", "image", ["lea"], STYLE_JOUR,
     "Léa alone sitting on a sofa in the big silent dark chalet, hugging her knees, staring at the front door."),
    ("Quand Camille revient", "reprise:Camille fait les cent pas", ["camille"], STYLE_JOUR,
     "Camille standing in the open doorway covered in snow, very pale, trembling, eyes wide, dusk light behind her."),
    ("Hugo est mort", "image", [], STYLE_JOUR,
     "At dusk in a snowy parking area, a man in a navy jacket lying face down in the snow next to a parked car, seen from far away, snow falling, not graphic."),
    ("Elles sont deux", "image", ["lea", "camille"], STYLE_NUIT,
     "Léa and Camille standing side by side at a chalet window at dusk, the forest turning black outside."),
    # 7. La deuxième nuit
    ("À cinq heures, il fait", "image", ["lea", "camille"], STYLE_NUIT,
     "Two women pushing a heavy wooden dresser against a bedroom door in a dark chalet room at night, lit by a single lamp."),
    ("Léa garde à la main", "image", ["lea", "camille"], STYLE_NUIT,
     "Léa sitting on the bed gripping an iron fire poker, Camille curled up under a blanket beside her, a single candle."),
    ("Les heures passent", "image", [], STYLE_NUIT,
     "A frosted bedroom window at night, moonlight, the candle flame perfectly still, oppressive silence."),
    ("À vingt-trois heures", "clip", [], STYLE_NUIT,
     "Extreme close-up of a key slowly turning in the lock of a dark wooden front door from outside, the lock clicking open, darkness."),
    ("Puis des pas", "image", [], STYLE_NUIT,
     "Low angle on heavy snowy black boots stepping slowly on the wooden floor of a dark chalet living room, melting snow."),
    ("Les pas traversent", "image", [], STYLE_NUIT,
     "Bottom of a dark wooden staircase, the shadow of a tall man stretching up the steps."),
    ("Et ils montent", "clip", [], STYLE_NUIT,
     "Slow point of view shot climbing a dark wooden staircase step by step toward an upstairs corridor, creaking wood, darkness."),
    ("Les pas s'arrêtent devant", "image", [], STYLE_NUIT,
     "From inside a dark bedroom, the thin line of light under the door interrupted by the shadow of two feet standing behind it."),
    ("Trois petits coups", "image", [], STYLE_NUIT,
     "Close-up of a man's knuckles gently knocking on an old wooden door in the dark."),
    ("« Qui est là", "image", ["lea"], STYLE_NUIT,
     "Extreme close-up of Léa's terrified face whispering, candlelight, tears in her eyes."),
    ("Personne ne répond", "image", ["camille"], STYLE_NUIT,
     "Camille sitting motionless behind Léa in the dark bedroom, half of her face in shadow, expressionless."),
    ("La porte pousse", "clip", ["maxime"], STYLE_NUIT,
     "A bedroom door slowly forced open, a wooden dresser sliding on the floor, a tall man in a black parka with snow on his shoulders appearing in the doorway, a hunting knife in his hand, backlit silhouette."),
    ("Léa lève le tisonnier", "image", ["lea"], STYLE_NUIT,
     "Léa raising an iron fire poker to defend herself, and a woman's hand grabbing her wrist from behind."),
    ("La main de Camille", "reprise:Léa lève le tisonnier", ["camille"], STYLE_NUIT,
     "Close-up of Camille's hand tightly gripping Léa's wrist in the candlelight."),
    ("Léa se retourne", "image", ["lea"], STYLE_NUIT,
     "Léa turning her head back, face frozen in disbelief and betrayal, candlelight."),
    # 8. Premier retournement
    ("Dans la chambre, il n'y a plus", "image", [], STYLE_NUIT,
     "A dark bedroom after the silence, an overturned candle smoking on the floor, a blanket, moonlight, no body visible."),
    ("Et puis Camille se met à rire", "clip", ["camille"], STYLE_NUIT,
     "Camille sitting on a bed in a dark candlelit bedroom, she throws off her blanket and starts laughing, a light relieved laugh, unsettling."),
    ("« T'en as mis", "image", ["camille", "maxime"], STYLE_NUIT,
     "Camille throwing herself into the arms of a tall bald bearded man in a black parka, in a dark candlelit room, embracing."),
    ("Il s'appelle Maxime", "image", ["maxime"], STYLE_NUIT,
     "Portrait of Maxime in the dark, a faint cold smile, candlelight, snow melting on his black parka."),
    ("Le fil du téléphone", "reprise:Tout le monde rit", ["camille"], STYLE_SOUVENIR,
     "Flashback: Camille kneeling in a dark entrance hall cutting a telephone cord with small scissors, laughter from another room."),
    ("Julien, à trois heures", "image", ["julien"], STYLE_SOUVENIR,
     "Flashback: Julien at night in a dark bedroom reading a message on his phone, the screen lighting his glasses, then getting up quietly."),
    ("Maxime l'attendait", "image", ["maxime"], STYLE_SOUVENIR,
     "Flashback: Maxime waiting motionless at the edge of a snowy pine forest at night, almost invisible."),
    ("Hugo, c'est Maxime", "image", ["maxime"], STYLE_SOUVENIR,
     "Flashback: Maxime crouching behind a parked car in a snowy parking area, waiting."),
    ("Et quand Camille est", "image", ["camille"], STYLE_SOUVENIR,
     "Flashback: a woman's hand taking car keys from the pocket of a navy jacket lying in the snow."),
    ("Et tout ça, pour quoi", "image", [], STYLE_INTERIEUR,
     "Close-up of life insurance contract papers and a fountain pen on a wooden table, a signature, lamp light, no readable text."),
    ("Si Hugo meurt seul", "image", [], STYLE_JOUR,
     "Two detectives in an office looking at a board with photos, one photo of a young dark-haired woman circled, cold light."),
    ("Mais si quatre personnes", "image", [], STYLE_JOUR,
     "Aerial view of a lost snowy valley with a tiny chalet and the blue flashing lights of police cars, grey daylight."),
    ("Julien et Léa ne sont pas", "image", ["julien", "lea"], STYLE_INTERIEUR,
     "A framed photo of Julien and Léa smiling, standing on a wooden shelf in the chalet, the glass cracked."),
    ("Maxime, lui, croit", "image", ["maxime"], STYLE_NUIT,
     "Maxime lying in bed at night with his arms behind his head, smiling, dreaming of the future."),
    ("Cette nuit-là", "image", ["camille", "maxime"], STYLE_NUIT,
     "Camille and Maxime in a bed in a dark chalet bedroom, he sleeps, she lies awake staring at the ceiling, moonlight."),
    # 9. Deuxième retournement
    ("Dimanche, six heures", "image", ["camille"], STYLE_JOUR,
     "Blue dawn light through a bedroom window, Camille sitting up in bed, wide awake."),
    ("Maxime dort encore", "image", ["camille", "maxime"], STYLE_JOUR,
     "Camille looking for a long time at Maxime sleeping beside her, cold dawn light, unreadable face."),
    ("Elle descend", "image", [], STYLE_JOUR,
     "Chalet kitchen at dawn, a coffee pot steaming on the stove, an iron fire poker leaning against the counter."),
    ("Quand Maxime descend", "clip", ["maxime", "camille"], STYLE_JOUR,
     "Maxime walking down a wooden staircase yawning in the dawn light, and at the bottom of the stairs Camille waiting in the shadow, holding an iron fire poker behind her back."),
    ("Camille le regarde", "image", ["camille"], STYLE_JOUR,
     "Camille standing still at the foot of the stairs, the fire poker hanging from her hand, looking down calmly, dawn light."),
    ("Et puis, pour un massacre", "image", [], STYLE_JOUR,
     "A man's hand lying on a wooden floor at the foot of a staircase, a hunting knife next to it, dawn light, not graphic."),
    ("Puis elle se met au travail", "image", ["camille"], STYLE_JOUR,
     "Close-up of Camille pulling on yellow rubber dishwashing gloves, calm and methodical."),
    ("Elle remet le couteau", "reprise:Et puis, pour un massacre", [], STYLE_JOUR,
     "Close-up of hands in yellow rubber gloves placing a hunting knife into a man's limp hand on a wooden floor."),
    ("Elle jette dans le poêle", "image", [], STYLE_INTERIEUR,
     "A pyjama and a small mobile phone burning inside an open cast-iron wood stove, flames."),
    ("Sur son propre portable", "image", [], STYLE_JOUR,
     "Close-up of a gloved thumb deleting a message on a smartphone, a second phone on the table, no readable text."),
    ("Elle sort, fait le tour", "clip", [], STYLE_JOUR,
     "A kitchen window of a wooden chalet shattering from outside, struck by an iron poker, glass flying inward in slow motion."),
    ("Elle glisse les clés", "image", [], STYLE_JOUR,
     "Close-up of gloved hands sliding car keys into the pocket of a black parka, then taking them back."),
    ("Il reste un dernier détail", "image", ["camille"], STYLE_JOUR,
     "Camille in front of a bathroom mirror, torn sweater, a small trickle of blood on her forehead, tousled hair, cold determined look."),
    ("Maintenant, elle a l'air", "reprise:Il reste un dernier détail", ["camille"], STYLE_JOUR,
     "Camille looking like a terrified survivor, messy hair, bruised forehead, torn sweater, staring into the camera."),
    # 10. La fin
    ("Dehors, la tempête", "clip", [], STYLE_SOLEIL,
     "The snowy mountain valley after the storm, bright sun, perfect blue sky, glittering snow, total calm, slow pan."),
    ("Camille marche jusqu'au", "image", ["camille"], STYLE_SOLEIL,
     "Camille walking in bright sunshine past a snow-covered shape lying next to a car, not looking at it."),
    ("Elle démarre la voiture", "clip", [], STYLE_SOLEIL,
     "A car driving down a winding sunny mountain road with hairpin turns, snow on the sides, seen from above."),
    ("Au premier virage", "image", ["camille"], STYLE_SOLEIL,
     "Camille parked on a sunny mountain bend, looking at herself in the rear-view mirror while messing up her hair."),
    ("Puis elle compose", "image", [], STYLE_SOLEIL,
     "Close-up of a finger dialing on a smartphone screen inside a car, sunlight, no readable text."),
    ("« Allô", "image", ["camille"], STYLE_SOLEIL,
     "Camille in the driver's seat on the phone, crying and panicking, in bright sunlight."),
    ("Le gendarme lui dit", "image", [], STYLE_JOUR,
     "The French gendarme in his office on the phone, reassuring, writing notes."),
    ("Elle raccroche", "image", ["camille"], STYLE_SOLEIL,
     "Camille lowering her phone in the car, tears stopping instantly, face becoming completely calm."),
    ("Camille relève la tête", "reprise:Au premier virage", ["camille"], STYLE_SOLEIL,
     "Camille slowly raising her head toward the car rear-view mirror, sunlight on the snowy mountains behind."),
    ("Et dans le rétroviseur", "image", ["camille"], STYLE_SOLEIL,
     "Close-up of a car rear-view mirror in bright sunlight reflecting Camille's calm, almost tender smile."),
    ("Le même que vendredi", "reprise:Dans le rétroviseur", [], "", ""),
]


def main() -> None:
    racine = Path(__file__).resolve().parent.parent
    captions = json.loads((racine / "voix/chalet/voiceover.captions.json").read_text())
    norm = lambda s: re.sub(r"[^\w']", "", s.lower().replace("’", "'"))
    mots = [norm(c["text"]) for c in captions]

    plans, i = [], 0
    for n, (ancre, type_, persos, style, description) in enumerate(PLANS, 1):
        cible = [norm(w) for w in ancre.split() if norm(w)]
        while i < len(mots) and mots[i:i + len(cible)] != cible:
            i += 1
        if i >= len(mots):
            raise SystemExit(f"Ancre introuvable dans les sous-titres : {ancre!r}")
        plans.append({
            "id": f"p{n:02d}",
            "ancre": ancre,
            "debutMs": 0 if n == 1 else captions[i]["startMs"],
            "type": type_,
            "persos": persos,
            "prompt": f"{description} {style}".strip(),
        })
        i += len(cible)

    # Fichier affiché par chaque plan (téléchargé par outils/telecharger_plans.sh).
    par_ancre = {p["ancre"]: p for p in plans}
    for p in plans:
        if p["type"].startswith("reprise:"):
            src = par_ancre[p["type"].split(":", 1)[1]]
            p["source"] = src["id"]
            p["media"] = src["media"]
        else:
            p["media"] = f"chalet/{p['id']}.{'mp4' if p['type'] == 'clip' else 'jpg'}"

    fin = captions[-1]["endMs"] + 1500
    for a, b in zip(plans, plans[1:] + [{"debutMs": fin}]):
        a["finMs"] = b["debutMs"]
    (racine / "plans/chalet.json").write_text(json.dumps(plans, ensure_ascii=False, indent=1))
    nb = {t: sum(p["type"] == t for p in plans) for t in ("image", "clip")}
    print(f"{len(plans)} plans ({nb['image']} images, {nb['clip']} clips), "
          f"de {min(p['finMs'] - p['debutMs'] for p in plans) / 1000:.1f} à "
          f"{max(p['finMs'] - p['debutMs'] for p in plans) / 1000:.1f} s")


if __name__ == "__main__":
    main()
