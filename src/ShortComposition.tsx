import React from "react";
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame } from "remotion";

const scenes = [
  { kicker: "EL MENSAJE · PARTE 01", title: "UN MENSAJE\nA LAS 03:33", accent: "#8B5CF6" },
  { kicker: "ALGO NO CUADRA", title: "NO DEBES\nSALIR MAÑANA", accent: "#06B6D4" },
  { kicker: "LA PRUEBA", title: "UNA FOTO\nIMPOSIBLE", accent: "#F59E0B" },
  { kicker: "NO ESTÁS SOLO", title: "HAY ALGUIEN\nEN TU CASA", accent: "#EF4444" },
  { kicker: "", title: "", accent: "#FF4D8D", outro: true }
];

type Props = {
  sceneDurations?: number[];
  sceneImages?: string[][];
};

export const MenteFlashShort: React.FC<Props> = ({
  sceneDurations = [255, 255, 255, 255],
  sceneImages = []
}) => {
  const frame = useCurrentFrame();
  const durations = scenes.map((_, index) => index === 4 ? 150 : Math.max(1, sceneDurations[index] ?? 255));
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
  const shots = sceneImages[sceneIndex] ?? [];
  const shotDuration = shots.length ? sceneDuration / shots.length : 105;
  const shotIndex = shots.length ? Math.min(shots.length - 1, Math.floor(localFrame / shotDuration)) : -1;
  const imagePath = shotIndex >= 0 ? shots[shotIndex] : null;
  const shotFrame = localFrame - Math.max(0, shotIndex) * shotDuration;
  const imageOpacity = interpolate(shotFrame, [0, 12, shotDuration - 12, shotDuration], [0.35, 1, 1, 0.85], { extrapolateRight: "clamp" });
  const enter = interpolate(localFrame, [0, 18], [0, 1], { extrapolateRight: "clamp" });
  const exit = interpolate(localFrame, [sceneDuration - 18, sceneDuration], [1, 0], { extrapolateLeft: "clamp" });
  const opacity = Math.min(enter, exit);
  const zoom = 1.04 + Math.min(0.08, localFrame / Math.max(1, sceneDuration) * 0.08);
  const isOutro = sceneIndex === 4;
  const pop = interpolate(localFrame % 45, [0, 12, 24, 45], [0.94, 1.08, 1, 1], { extrapolateRight: "clamp" });
  const glow = 0.55 + 0.35 * Math.sin(localFrame / 8);

  if (isOutro) {
    return (
      <AbsoluteFill style={{ background: "linear-gradient(135deg, #ff3d77 0%, #ff8a00 30%, #8b5cf6 65%, #16c7d9 100%)", color: "white", fontFamily: "Arial, Helvetica, sans-serif", overflow: "hidden", justifyContent: "center", alignItems: "center" }}>
        <AbsoluteFill style={{ background: "radial-gradient(circle at 20% 20%, rgba(255,255,255,.35), transparent 28%), radial-gradient(circle at 80% 75%, rgba(255,255,255,.24), transparent 30%)" }} />
        <div style={{ position: "absolute", top: 220, left: 80, fontSize: 110, transform: `rotate(-12deg) scale(${pop})` }}>✨</div>
        <div style={{ position: "absolute", top: 360, right: 90, fontSize: 100, transform: `rotate(12deg) scale(${1.08 - (pop - 0.94)})` }}>💜</div>
        <div style={{ position: "absolute", bottom: 300, left: 100, fontSize: 105, transform: `rotate(10deg) scale(${pop})` }}>🔥</div>
        <div style={{ position: "absolute", bottom: 230, right: 100, fontSize: 100 }}>⭐</div>
        <div style={{ zIndex: 2, textAlign: "center", padding: "0 65px", transform: `scale(${pop})` }}>
          <div style={{ fontSize: 48, fontWeight: 900, letterSpacing: 5, marginBottom: 55, textShadow: "0 5px 20px rgba(0,0,0,.25)" }}>¿QUIERES SABER QUÉ PASA?</div>
          <div style={{ fontSize: 112, fontWeight: 1000, lineHeight: 1.05, textShadow: `0 8px 30px rgba(0,0,0,${glow})` }}>LIKE</div>
          <div style={{ fontSize: 64, fontWeight: 900, marginTop: 18, textShadow: "0 4px 18px rgba(0,0,0,.3)" }}>PARA PARTE DOS</div>
          <div style={{ display: "inline-block", marginTop: 65, padding: "25px 48px", borderRadius: 28, background: "white", color: "#7c2d92", fontSize: 54, fontWeight: 1000, boxShadow: "0 12px 35px rgba(0,0,0,.25)", transform: `scale(${1 + (pop - 1) * 0.5})` }}>＋ SUSCRÍBETE</div>
        </div>
      </AbsoluteFill>
    );
  }

  return (
    <AbsoluteFill style={{ backgroundColor: "#05060d", color: "white", fontFamily: "Arial, Helvetica, sans-serif", overflow: "hidden" }}>
      {imagePath ? (
        <Img
          src={staticFile(imagePath)}
          style={{ position: "absolute", width: "100%", height: "100%", objectFit: "cover", opacity: imageOpacity, transform: `scale(${zoom})` }}
        />
      ) : (
        <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 35%, #20234a 0%, #090b18 55%, #05060d 100%)" }} />
      )}
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(3,5,12,.55) 0%, rgba(3,5,12,.08) 35%, rgba(3,5,12,.2) 58%, rgba(3,5,12,.82) 100%)" }} />
      <div style={{ opacity, transform: "translateY(0px)", textAlign: "center", width: "100%", zIndex: 2, position: "absolute", top: "38%", padding: "0 70px" }}>
        <div style={{ display: "inline-block", padding: "15px 25px", borderRadius: 999, border: `2px solid ${scene.accent}`, color: "white", background: "rgba(5,6,13,.62)", fontSize: 25, fontWeight: 800, letterSpacing: 5, marginBottom: 45, textShadow: "0 2px 10px #000" }}>{scene.kicker}</div>
        <div style={{ whiteSpace: "pre-line", fontSize: 78, lineHeight: 1.16, fontWeight: 900, letterSpacing: -2, textShadow: "0 8px 35px rgba(0,0,0,.9)" }}>{scene.title}</div>
      </div>
      <div style={{ position: "absolute", bottom: 115, left: 80, right: 80, height: 8, background: "rgba(255,255,255,.28)", borderRadius: 20, zIndex: 3 }}>
        <div style={{ height: "100%", width: `${(frame / totalDuration) * 100}%`, background: scene.accent, borderRadius: 20 }} />
      </div>
      <div style={{ position: "absolute", right: 80, bottom: 145, zIndex: 3, fontSize: 18, color: "white", opacity: 0.8, textShadow: "0 2px 8px #000" }}>
        {shots.length ? `PLANO ${shotIndex + 1}/${shots.length}` : "IMAGEN PENDIENTE"}
      </div>
    </AbsoluteFill>
  );
};
