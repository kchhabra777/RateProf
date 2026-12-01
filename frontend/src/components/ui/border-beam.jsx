import React from "react";

export const BorderBeam = ({
  size = 140,
  duration = 8,
  borderWidth = 1.5,
  colorFrom = "#ec4899",
  colorTo = "#a855f7",
  className = "",
  style = {}
}) => {
  // Respect the OS "reduce motion" setting: keep the static gradient edge, skip the spin
  const [reduceMotion, setReduceMotion] = React.useState(() =>
    typeof window !== "undefined" && window.matchMedia
      ? window.matchMedia("(prefers-reduced-motion: reduce)").matches
      : false
  );

  React.useEffect(() => {
    if (typeof window === "undefined" || !window.matchMedia) return;
    const mq = window.matchMedia("(prefers-reduced-motion: reduce)");
    const onChange = (e) => setReduceMotion(e.matches);
    mq.addEventListener?.("change", onChange);
    return () => mq.removeEventListener?.("change", onChange);
  }, []);

  return (
    <div
      className={className}
      style={{
        position: "absolute",
        inset: 0,
        borderRadius: "inherit",
        padding: `${borderWidth}px`,
        WebkitMask: "linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0)",
        WebkitMaskComposite: "xor",
        mask: "linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0)",
        maskComposite: "exclude",
        pointerEvents: "none",
        overflow: "hidden",
        zIndex: 0,
        ...style
      }}
    >
      <div
        style={{
          position: "absolute",
          top: "50%",
          left: "50%",
          width: "250%",
          height: "250%",
          transform: "translate(-50%, -50%)",
          background: `conic-gradient(from 0deg, transparent 0deg 280deg, ${colorFrom} 330deg, ${colorTo} 360deg)`,
          animation: reduceMotion ? "none" : `borderBeamSpin ${duration}s linear infinite`,
        }}
      />
    </div>
  );
};

export default BorderBeam;
