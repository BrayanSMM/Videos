import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";

const scenes = [
  { kicker: "EL MENSAJE · PARTE 01", title: "UN MENSAJE\nA LAS 03:33", accent: "#8B5CF6" },
  { kicker: "ALGO NO CUADRA", title: "NO DEBES\nSALIR MAÑANA", accent: "#06B6D4" },
  { kicker: "LA PRUEBA", title: "UNA FOTO\nIMPOSIBLE", accent: "#F59E0B" },
  { kicker: "NO ESTÁS SOLO", title: "HAY ALGUIEN\nEN TU CASA", accent: "#EF4444" }
];

type Props = { sceneDurations?: number[] };

export const MenteFlashShort: React.FC<Props> = ({ sceneDurations = [255, 255, 255, 255] }) => {
  const frame = useCurrentFrame();
  const durations = scenes.map((_, index) => Math.max(1, sceneDurations[index] ?? 255));
  const totalDuration = durations.reduce((total, value) => total + value, 0);
  let sceneIndex = 0;
  let sceneStart = 0;
  for (let index = 0; index < durations.length; index++) {
    if (frame < sceneStart + durations[index]) {
      sceneIndex = index;
      break;
    }
    sceneStart += durations[index];
    sceneIndex = Math.min(index + 1, durations.length - 1);
  }
  const scene = scenes[sceneIndex];
  const sceneDuration = durations[sceneIndex];
  const localFrame = frame - sceneStart;
  const enter = interpolate(localFrame, [0, 18], [0, 1], { extrapolateRight: "clamp" });
  const exit = interpolate(localFrame, [sceneDuration - 18, sceneDuration], [1, 0], { extrapolateLeft: "clamp" });
  const opacity = Math.min(enter, exit);
  const translateY = interpolate(enter, [0, 1], [70, 0]);

  return (
    <AbsoluteFill style={{
      background: "radial-gradient(circle at 50% 35%, #20234a 0%, #090b18 55%, #05060d 100%)",
      color: "white", fontFamily: "Arial, Helvetica, sans-serif",
      justifyContent: "center", alignItems: "center", padding: 88, overflow: "hidden"
    }}>
      <AbsoluteFill style={{
        opacity: 0.18,
        backgroundImage: "linear-gradient(rgba(255,255,255,.08) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,.08) 1px, transparent 1px)",
        backgroundSize: "72px 72px"
      }} />
      <div style={{
        position: "absolute", top: 105, left: 80, right: 80,
        display: "flex", justifyContent: "space-between", alignItems: "center",
        fontSize: 28, fontWeight: 800, letterSpacing: 5, color: "#c4b5fd"
      }}>
        <span>MENTE FLASH STUDIO</span><span>●●●</span>
      </div>
      <div style={{
        position: "absolute", width: 650, height: 650, borderRadius: "50%",
        border: `3px solid ${scene.accent}`, opacity: 0.18,
        transform: `scale(${1 + Math.sin(frame / 18) * 0.035})`
      }} />
      <div style={{
        opacity, transform: `translateY(${translateY}px)`,
        textAlign: "center", width: "100%", zIndex: 2
      }}>
        <div style={{
          display: "inline-block", padding: "18px 30px", borderRadius: 999,
          border: `2px solid ${scene.accent}`, color: scene.accent,
          fontSize: 30, fontWeight: 800, letterSpacing: 7, marginBottom: 65
        }}>{scene.kicker}</div>
        <div style={{
          whiteSpace: "pre-line", fontSize: 91, lineHeight: 1.18,
          fontWeight: 900, letterSpacing: -3,
          textShadow: "0 12px 45px rgba(0,0,0,.4)"
        }}>{scene.title}</div>
        <div style={{
          width: 170, height: 10, borderRadius: 20, background: scene.accent,
          margin: "70px auto 0"
        }} />
      </div>
      <div style={{
        position: "absolute", bottom: 115, left: 80, right: 80,
        height: 8, background: "rgba(255,255,255,.16)", borderRadius: 20
      }}>
        <div style={{
          height: "100%", width: `${(frame / totalDuration) * 100}%`,
          background: scene.accent, borderRadius: 20
        }} />
      </div>
    </AbsoluteFill>
  );
};
