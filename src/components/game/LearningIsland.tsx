import { Link } from "@tanstack/react-router";
import type { PointerEvent } from "react";

const glyphs = ["{ }", "</>", "[ ]", "O(n)", "01"];

function tilt(event: PointerEvent<HTMLAnchorElement>) {
  if (
    event.pointerType !== "mouse" ||
    !window.matchMedia(
      "(hover: hover) and (pointer: fine) and (prefers-reduced-motion: no-preference)",
    ).matches
  )
    return;
  const link = event.currentTarget;
  const bounds = link.getBoundingClientRect();
  const x = (event.clientX - bounds.left) / bounds.width - 0.5;
  const y = (event.clientY - bounds.top) / bounds.height - 0.5;
  link.style.setProperty("--algo-tilt", `rotateX(${-y * 9}deg) rotateY(${x * 13}deg)`);
}

function resetTilt(event: PointerEvent<HTMLAnchorElement>) {
  event.currentTarget.style.removeProperty("--algo-tilt");
}

export function LearningIsland({ interactive = false }: { interactive?: boolean }) {
  const robot = (
    <span className="algo-tilt">
      <img
        className="algo-robot"
        src="/algo-robot.png"
        width={1254}
        height={1254}
        alt=""
        draggable={false}
      />
    </span>
  );
  return (
    <div className="algo-scene">
      <div className="algo-stage">
        <span className="algo-glow" aria-hidden="true" />
        <span className="algo-shadow" aria-hidden="true" />
        <span className="algo-code" aria-hidden="true">
          {glyphs.map((glyph) => (
            <span key={glyph}>{glyph}</span>
          ))}
        </span>
        {interactive ? (
          <Link
            to="/ai-assistant"
            aria-label="Ask Algo — open AI Assistant"
            className="algo-target"
            onPointerMove={tilt}
            onPointerLeave={resetTilt}
            onPointerCancel={resetTilt}
          >
            {robot}
            <span className="algo-bubble" aria-hidden="true">
              Need help? Ask Algo!
            </span>
          </Link>
        ) : (
          <span className="algo-target" aria-hidden="true">
            {robot}
          </span>
        )}
      </div>
    </div>
  );
}
