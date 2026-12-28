import React from "react";
import { Composition } from "remotion";
import { MenteFlashShort } from "./ShortComposition";

export const RemotionRoot: React.FC = () => (
  <Composition
    id="MenteFlashDemo"
    component={MenteFlashShort}
    durationInFrames={1020}
    fps={30}
    width={1080}
    height={1920}
  />
);
