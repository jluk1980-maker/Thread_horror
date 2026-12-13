import React from "react";
import { Composition } from "remotion";
import { Chalet, CHALET_FRAMES } from "./chalet/Chalet";
import { FPS } from "./horreur/Plan";

export const RemotionRoot: React.FC = () => (
  <>
    {/* Le chalet : 9 min 35, voix Kevan, plans dans plans/chalet.json */}
    <Composition id="Le-chalet" component={Chalet} durationInFrames={CHALET_FRAMES} fps={FPS} width={1920} height={1080} />
  </>
);
