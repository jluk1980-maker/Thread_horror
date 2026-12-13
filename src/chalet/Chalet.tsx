// « Le chalet » : 93 plans (plans/chalet.json), voix off et sous-titres de voix/chalet.
import React from "react";
import { AbsoluteFill, Sequence, staticFile } from "remotion";
import { Audio } from "@remotion/media";
import type { Caption } from "@remotion/captions";
import plansJson from "../../plans/chalet.json";
import captionsJson from "../../voix/chalet/voiceover.captions.json";
import vitessesJson from "../../plans/chalet-vitesses.json";
import { ClipLent, FONDU, Grain, PlanJson, SousTitres, Vignette, VuePlan, msVersImage } from "../horreur/Plan";

const plans = plansJson as PlanJson[];
const captions = captionsJson as Caption[];

export const CHALET_FRAMES = msVersImage(plans[plans.length - 1].finMs);

// Clips ralentis par outils/preparer_clips.py : public/chalet/lent/<id>.mp4.
// Une reprise d'un clip (p93 → p10) utilise le clip ralenti de son plan d'origine.
const vitesses = vitessesJson as Record<string, { vitesse: number; images: number }>;
const clipLent = (plan: PlanJson): ClipLent => {
  const id = plan.media.replace(/^.*\/(p\d+)\.mp4$/, "$1");
  return { src: `chalet/lent/${id}.mp4`, images: vitesses[id].images };
};

export const Chalet: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "black" }}>
    {plans.map((plan, i) => {
      const debut = msVersImage(plan.debutMs);
      const duree = msVersImage(plan.finMs - plan.debutMs) + (i < plans.length - 1 ? FONDU : 0);
      return (
        <Sequence key={plan.id} name={plan.id} from={debut} durationInFrames={duree} premountFor={30}>
          <VuePlan plan={plan} clipLent={clipLent} />
        </Sequence>
      );
    })}
    <Vignette />
    <Grain />
    <SousTitres captions={captions} />
    <Audio src={staticFile("voix/chalet/voiceover.mp3")} />
  </AbsoluteFill>
);
