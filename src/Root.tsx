import React from "react";
import { Composition } from "remotion";
import { MenteFlashShort } from "./ShortComposition";

type EpisodeProps = {
  sceneDurations?: number[];
};

export const RemotionRoot: React.FC = () => (
  <Composition
    id="MenteFlashDemo"
    component={MenteFlashShort}
    durationInFrames={1020}
    fps={30}
    width={1080}
    height={1920}
    defaultProps={{ sceneDurations: [255, 255, 255, 255] }}
    calculateMetadata={({ props }) => {
      const durations = (props as EpisodeProps).sceneDurations ?? [255, 255, 255, 255];
      return {
        durationInFrames: durations.reduce((total, value) => total + value, 0) + 150
      };
    }}
  />
);
