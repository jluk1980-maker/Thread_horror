// Briques communes des vidéos « thread horreur » : un plan (image animée ou
// clip), le grain, le vignettage et les sous-titres.
import React, { useMemo } from "react";
import {
  AbsoluteFill,
  Freeze,
  Img,
  OffthreadVideo,
  Sequence,
  interpolate,
  random,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import type { Caption } from "@remotion/captions";

export const FPS = 30;
/** Fondu entre deux plans, en images. */
export const FONDU = 12;

export type PlanJson = {
  id: string;
  debutMs: number;
  finMs: number;
  type: string; // "image" | "clip" | "reprise:<ancre>"
  media: string; // chemin sous public/, ex. "chalet/p03.mp4"
  prompt: string;
};

export const msVersImage = (ms: number) => Math.round((ms / 1000) * FPS);

/** Image fixe avec un zoom lent (Ken Burns), différent d'un plan à l'autre. */
const ImageAnimee: React.FC<{ src: string; graine: string; duree: number; fixe?: boolean }> = ({
  src,
  graine,
  duree,
  fixe,
}) => {
  const frame = useCurrentFrame();
  const t = fixe ? 0 : frame / Math.max(1, duree);
  const zoomAvant = random(graine + "z") > 0.35;
  const echelle = zoomAvant ? 1.04 + 0.1 * t : 1.14 - 0.1 * t;
  const dx = (random(graine + "x") - 0.5) * 60 * t;
  const dy = (random(graine + "y") - 0.5) * 30 * t;
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <Img
        src={staticFile(src)}
        style={{
          width: "100%",
          height: "100%",
          objectFit: "cover",
          transform: `translate(${dx}px, ${dy}px) scale(${echelle})`,
        }}
      />
    </AbsoluteFill>
  );
};

/** Un clip IA déjà ralenti par outils/preparer_clips.py, et ses images disponibles. */
export type ClipLent = { src: string; images: number };

/**
 * Un clip IA ralenti à l'avance (30 i/s, images intermédiaires) pour remplir son
 * plan. S'il reste du temps, on montre d'abord la première image du clip,
 * figée, puis le clip démarre : le passage ne se voit pas.
 * OffthreadVideo extrait les images avec ffmpeg, image par image : pas de
 * décodage par le navigateur, donc pas d'image en mosaïque au rendu.
 */
const ClipAnime: React.FC<{ clip: ClipLent; duree: number }> = ({ clip, duree }) => {
  const joue = Math.min(duree, clip.images);
  const attente = duree - joue;
  const video = (
    <OffthreadVideo src={staticFile(clip.src)} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
  );
  return (
    <AbsoluteFill>
      {attente > 0 && (
        <Sequence durationInFrames={attente} layout="none">
          <AbsoluteFill>
            <Freeze frame={0}>{video}</Freeze>
          </AbsoluteFill>
        </Sequence>
      )}
      <Sequence from={attente} durationInFrames={joue} layout="none">
        <AbsoluteFill>{video}</AbsoluteFill>
      </Sequence>
    </AbsoluteFill>
  );
};

/** Variation lente de luminosité, comme une ampoule ou une bougie. */
const useScintillement = (graine: string, actif: boolean) => {
  const frame = useCurrentFrame();
  if (!actif) return 1;
  const lent = Math.sin(frame / 9 + random(graine) * 6) * 0.03;
  const saut = random(`${graine}-${Math.floor(frame / 3)}`) < 0.02 ? -0.06 : 0;
  return 1 + lent + saut;
};

export const VuePlan: React.FC<{
  plan: PlanJson;
  clipLent: (plan: PlanJson) => ClipLent;
}> = ({ plan, clipLent }) => {
  const frame = useCurrentFrame();
  const duree = msVersImage(plan.finMs - plan.debutMs) + FONDU;
  const opacite = interpolate(frame, [0, FONDU], [0, 1], { extrapolateRight: "clamp" });
  const nuit = /night|candle|dark bedroom/i.test(plan.prompt);
  const lumiere = useScintillement(plan.id, nuit);
  const estClip = plan.media.endsWith(".mp4");
  return (
    <AbsoluteFill style={{ opacity: opacite, filter: `brightness(${lumiere}) contrast(1.06) saturate(0.85)` }}>
      {estClip ? (
        <ClipAnime clip={clipLent(plan)} duree={duree} />
      ) : (
        <ImageAnimee src={plan.media} graine={plan.id} duree={duree} />
      )}
    </AbsoluteFill>
  );
};

/**
 * Grain de pellicule : 8 images de bruit précalculées (public/grain), une
 * différente à chaque image de la vidéo. Un filtre SVG recalculé à chaque image
 * coûtait cher et faisait sortir des images en mosaïque au rendu.
 */
export const Grain: React.FC = () => {
  const frame = useCurrentFrame();
  const n = Math.floor(random(`grain-${frame}`) * 8);
  return (
    <AbsoluteFill style={{ mixBlendMode: "overlay", opacity: 0.18, pointerEvents: "none" }}>
      <Img src={staticFile(`grain/g${n}.png`)} style={{ width: "100%", height: "100%" }} />
    </AbsoluteFill>
  );
};

export const Vignette: React.FC = () => (
  <AbsoluteFill
    style={{
      background: "radial-gradient(ellipse at center, rgba(0,0,0,0) 45%, rgba(0,0,0,0.75) 100%)",
      pointerEvents: "none",
    }}
  />
);

type Page = { debutMs: number; finMs: number; mots: Caption[] };

/** Groupe les mots par 4 au plus, sans jamais passer d'une phrase à la suivante. */
const decouper = (captions: Caption[]): Page[] => {
  const pages: Page[] = [];
  let mots: Caption[] = [];
  captions.forEach((c, i) => {
    mots.push(c);
    const suivant = captions[i + 1];
    const finPhrase = /[.!?…»:]$/.test(c.text.trim());
    const pause = suivant ? suivant.startMs - c.endMs > 600 : true;
    if (finPhrase || pause || mots.length >= 4) {
      pages.push({ debutMs: mots[0].startMs, finMs: c.endMs, mots });
      mots = [];
    }
  });
  // Chaque page reste affichée jusqu'à la suivante (au plus 0,5 s après son dernier mot).
  pages.forEach((p, i) => {
    const suite = pages[i + 1]?.debutMs ?? Infinity;
    p.finMs = Math.min(suite, p.finMs + 500);
  });
  return pages;
};

/** Sous-titres : quelques mots à la fois, le mot prononcé en rouge sang. */
export const SousTitres: React.FC<{ captions: Caption[] }> = ({ captions }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pages = useMemo(() => decouper(captions), [captions]);
  const ms = (frame / fps) * 1000;
  const page = pages.find((p) => ms >= p.debutMs && ms < p.finMs);
  if (!page) return null;
  return (
    <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 90 }}>
      <div
        style={{
          maxWidth: 1500,
          textAlign: "center",
          fontFamily: "Georgia, 'DejaVu Serif', serif",
          fontWeight: 700,
          fontSize: 62,
          lineHeight: 1.25,
          color: "#f2ede4",
          textShadow: "0 0 18px rgba(0,0,0,0.95), 0 3px 6px rgba(0,0,0,0.9)",
          whiteSpace: "pre-wrap",
        }}
      >
        {page.mots.map((m, i) => (
          <span key={m.startMs} style={{ color: ms >= m.startMs && ms < m.endMs ? "#c8102e" : undefined }}>
            {i === 0 ? m.text.trimStart() : m.text}
          </span>
        ))}
      </div>
    </AbsoluteFill>
  );
};
