// « Le chalet » : 93 plans (plans/chalet.json), voix off et sous-titres de voix/chalet.
import React from "react";
import { AbsoluteFill, Sequence, staticFile } from "remotion";
import { Audio } from "@remotion/media";
import type { Caption } from "@remotion/captions";
import plansJson from "../../plans/chalet.json";
import captionsJson from "../../voix/chalet/voiceover.captions.json";
import { FONDU, Grain, PlanJson, SousTitres, Vignette, VuePlan, msVersImage } from "../horreur/Plan";

const plans = plansJson as PlanJson[];
const captions = captionsJson as Caption[];

export const CHALET_FRAMES = msVersImage(plans[plans.length - 1].finMs);

// Durée des clips générés (ltx-v2-fast) : 8 s pour p10 et p50, 6 s pour les autres.
const clipSec = (media: string) => (/p(10|50)\.mp4$/.test(media) ? 8 : 6);
// Image de départ d'un clip : même numéro, en .jpg.
const imageDepart = (plan: PlanJson) => plan.media.replace(/\.mp4$/, ".jpg");

export const Chalet: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "black" }}>
    {plans.map((plan, i) => {
      const debut = msVersImage(plan.debutMs);
      const duree = msVersImage(plan.finMs - plan.debutMs) + (i < plans.length - 1 ? FONDU : 0);
      return (
        <Sequence key={plan.id} name={plan.id} from={debut} durationInFrames={duree} premountFor={30}>
          <VuePlan plan={plan} clipSec={clipSec} imageDepart={imageDepart} />
        </Sequence>
      );
    })}
    <Vignette />
    <Grain />
    <SousTitres captions={captions} />
    <Audio src={staticFile("voix/chalet/voiceover.mp3")} />
  </AbsoluteFill>
);
