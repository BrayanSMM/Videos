import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";

const scenes = [
  {
    kicker: "MENTE FLASH",
    title: "Tu cerebro\npuede aprender\nmás rápido",
    caption: "Comprender es mejor que memorizar sin pensar.",
    subtitles: [{ start: 18, end: 105, text: "Tu cerebro puede aprender más rápido" }, { start: 105, end: 220, text: "Comprende cada idea, no memorices sin pensar" }],
    accent: "#8B5CF6"
  },
  {
    kicker: "TRUCO 01",
    title: "Haz preguntas\nantes de leer",
    caption: "Haz preguntas para activar tu curiosidad.",
    subtitles: [{ start: 12, end: 105, text: "Mira el título y hazte preguntas" }, { start: 105, end: 220, text: "Tu mente buscará respuestas y prestará atención" }],
    accent: "#06B6D4"
  },
  {
    kicker: "TRUCO 02",
    title: "Explica la idea\ncon tus palabras",
    caption: "Explica lo aprendido sin mirar tus apuntes.",
    subtitles: [{ start: 12, end: 105, text: "Cierra el libro y explica lo aprendido" }, { start: 105, end: 220, text: "Si te atascas, revisa esa parte" }],
    accent: "#F59E0B"
  },
  {
    kicker: "RECUERDA",
    title: "Aprender mejor\nes practicar",
    caption: "Practica y repasa un poco cada día.",
    subtitles: [{ start: 12, end: 105, text: "Practica un poco cada día" }, { start: 105, end: 220, text: "Repasa y guarda este consejo" }],
    accent: "#22C55E"
  }
];

export const MenteFlashShort: React.FC = () => {
  const frame = useCurrentFrame();
  const sceneDuration = 225;
  const sceneIndex = Math.min(scenes.length - 1, Math.floor(frame / sceneDuration));
  const scene = scenes[sceneIndex];
  const localFrame = frame - sceneIndex * sceneDuration;
  const enter = interpolate(localFrame, [0, 18], [0, 1], { extrapolateRight: "clamp" });
  const exit = interpolate(localFrame, [sceneDuration - 18, sceneDuration], [1, 0], { extrapolateLeft: "clamp" });
  const opacity = Math.min(enter, exit);
  const translateY = interpolate(enter, [0, 1], [70, 0]);
  const captionOpacity = interpolate(localFrame, [28, 42], [0, 1], { extrapolateRight: "clamp" });
  const activeSubtitle = scene.subtitles.find(
    (item) => localFrame >= item.start && localFrame < item.end
  );
  const subtitleOpacity = activeSubtitle
    ? interpolate(localFrame, [activeSubtitle.start, activeSubtitle.start + 8, activeSubtitle.end - 8, activeSubtitle.end], [0, 1, 1, 0], { extrapolateRight: "clamp" })
    : 0;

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
        position: "absolute", bottom: 235, left: 90, right: 90,
        opacity: captionOpacity, textAlign: "center", zIndex: 3,
        padding: "22px 26px", borderRadius: 22,
        background: "rgba(10, 12, 28, 0.82)",
        border: "1px solid rgba(255,255,255,0.16)",
        fontSize: 34, fontWeight: 700, lineHeight: 1.25,
        textShadow: "0 3px 12px rgba(0,0,0,.55)"
      }}>{scene.caption}</div>
      {activeSubtitle && (
        <div style={{
          position: "absolute", bottom: 405, left: 82, right: 82,
          opacity: subtitleOpacity, zIndex: 4, textAlign: "center",
          padding: "20px 24px", borderRadius: 18,
          background: "rgba(3, 5, 15, 0.94)",
          border: `3px solid ${scene.accent}`,
          fontSize: 39, fontWeight: 900, lineHeight: 1.2,
          textShadow: "0 3px 14px rgba(0,0,0,.7)"
        }}>{activeSubtitle.text}</div>
      )}
      <div style={{
        position: "absolute", bottom: 115, left: 80, right: 80,
        height: 8, background: "rgba(255,255,255,.16)", borderRadius: 20
      }}>
        <div style={{
          height: "100%", width: `${(frame / 900) * 100}%`,
          background: scene.accent, borderRadius: 20
        }} />
      </div>
    </AbsoluteFill>
  );
};
