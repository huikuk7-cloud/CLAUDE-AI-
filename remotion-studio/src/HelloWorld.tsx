import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";

export const HelloWorld: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const scale = spring({ frame, fps, config: { damping: 12 } });
  const opacity = interpolate(frame, [0, 20], [0, 1], { extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ background: "#0b0b12", justifyContent: "center", alignItems: "center" }}>
      <div style={{ color: "#ffd400", fontSize: 140, fontWeight: 900, fontFamily: "sans-serif", transform: `scale(${scale})`, opacity }}>
        Remotion OK
      </div>
    </AbsoluteFill>
  );
};
