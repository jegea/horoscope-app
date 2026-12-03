import { zodiacSigns } from "../lib/zodiac";
import { ZodiacGlyph } from "../components/zodiac-glyph";

type Point = { x: number; y: number };
const center = 400;
function polar(radius: number, angle: number): Point {
  const radians = (angle * Math.PI) / 180;
  return {
    x: center + radius * Math.cos(radians),
    y: center + radius * Math.sin(radians),
  };
}
function sectorPath(start: number, end: number) {
  const a = polar(105, start);
  const b = polar(292, start);
  const c = polar(292, end);
  const d = polar(105, end);
  return `M ${a.x} ${a.y} L ${b.x} ${b.y} A 292 292 0 0 1 ${c.x} ${c.y} L ${d.x} ${d.y} A 105 105 0 0 0 ${a.x} ${a.y} Z`;
}

export function ZodiacWheel({
  selected,
  onSelect,
}: {
  selected: number | null;
  onSelect: (index: number) => void;
}) {
  return (
    <svg
      className="zodiac-wheel"
      viewBox="0 0 800 800"
      aria-label="Interactive celestial zodiac atlas"
    >
      <defs>
        <radialGradient id="solar-core">
          <stop offset="0" stopColor="var(--ivory)" />
          <stop offset="0.3" stopColor="var(--gold-bright)" />
          <stop offset="0.78" stopColor="var(--gold)" />
          <stop offset="1" stopColor="var(--gold-shadow)" />
        </radialGradient>
        <radialGradient id="instrument-shade">
          <stop offset="0" stopColor="var(--instrument)" stopOpacity="0.35" />
          <stop offset="1" stopColor="var(--instrument)" stopOpacity="0.8" />
        </radialGradient>
        <filter id="star-glow">
          <feGaussianBlur stdDeviation="2" />
        </filter>
        <filter id="sun-glow">
          <feGaussianBlur stdDeviation="9" />
        </filter>
        <pattern
          id="sun-texture"
          width="7"
          height="7"
          patternUnits="userSpaceOnUse"
        >
          <circle
            cx="2"
            cy="2"
            r="0.6"
            fill="var(--gold-shadow)"
            opacity="0.4"
          />
        </pattern>
      </defs>
      <circle cx="400" cy="400" r="359" fill="url(#instrument-shade)" />
      <g className="wheel-geometry" fill="none">
        {[95, 101, 105, 218, 222, 290, 295, 322, 328, 348, 354, 360].map(
          (r) => (
            <circle
              key={r}
              cx="400"
              cy="400"
              r={r}
              className={r === 354 || r === 295 ? "ring-strong" : "ring-fine"}
            />
          ),
        )}
        <circle
          cx="400"
          cy="400"
          r="377"
          className="orbit-exterior"
          strokeDasharray="1 7"
        />
        {Array.from({ length: 180 }, (_, i) => {
          const a = polar(i % 5 === 0 ? 330 : 339, i * 2);
          const b = polar(347, i * 2);
          return (
            <line
              key={i}
              x1={a.x}
              y1={a.y}
              x2={b.x}
              y2={b.y}
              className={i % 5 === 0 ? "tick-major" : "tick-minor"}
            />
          );
        })}
        {Array.from({ length: 72 }, (_, i) => {
          const a = polar(96, i * 5);
          const b = polar(i % 6 === 0 ? 89 : 92, i * 5);
          return (
            <line
              key={i}
              x1={a.x}
              y1={a.y}
              x2={b.x}
              y2={b.y}
              className="tick-major"
            />
          );
        })}
        {[0, 90, 180, 270].map((angle) => {
          const p = polar(371, angle);
          return (
            <g
              key={angle}
              transform={`translate(${p.x} ${p.y}) rotate(${angle})`}
            >
              <path d="M -6 0 L 0 -4 L 6 0 L 0 4 Z" className="ring-strong" />
              <path d="M -11 0 H -7 M 7 0 H 11" className="ring-fine" />
            </g>
          );
        })}
      </g>
      {zodiacSigns.map((sign, i) => {
        const angle = -105 + i * 30;
        const mid = angle + 15;
        const glyph = polar(256, mid);
        const constellation = polar(164, mid);
        const label = polar(309, mid);
        const lineA = polar(105, angle);
        const lineB = polar(322, angle);
        const selectedSign = selected === i;
        return (
          <g
            key={sign.name}
            className={`zodiac-sector ${selectedSign ? "is-selected" : ""}`}
            role="button"
            tabIndex={0}
            aria-label={`Read ${sign.name} horoscope`}
            aria-pressed={selectedSign}
            onClick={() => onSelect(i)}
            onKeyDown={(event) => {
              if (event.key === "Enter" || event.key === " ") {
                event.preventDefault();
                onSelect(i);
              }
            }}
          >
            <path
              d={sectorPath(angle, angle + 30)}
              className="sector-surface"
            />
            <line
              x1={lineA.x}
              y1={lineA.y}
              x2={lineB.x}
              y2={lineB.y}
              className="sector-divider"
            />
            <g transform={`translate(${glyph.x - 23} ${glyph.y - 23})`}>
              <svg width="46" height="46">
                <ZodiacGlyph index={i} className="zodiac-glyph" />
              </svg>
            </g>
            <text
              className="zodiac-name"
              textAnchor="middle"
              transform={`translate(${label.x} ${label.y}) rotate(${mid + 90 + (mid > 0 && mid < 180 ? 180 : 0)})`}
            >
              {sign.name.toUpperCase()}
            </text>
            <g
              transform={`translate(${constellation.x} ${constellation.y}) rotate(${mid + 90})`}
              className="constellation"
            >
              <polyline
                points={sign.stars.map(([x, y]) => `${x},${y}`).join(" ")}
                fill="none"
              />
              {sign.stars.map(([x, y], index) => (
                <g key={index}>
                  <circle
                    cx={x}
                    cy={y}
                    r={index === 1 ? 5 : 3.5}
                    className="star-halo"
                    filter="url(#star-glow)"
                  />
                  <circle
                    cx={x}
                    cy={y}
                    r={index === 1 ? 2.3 : 1.4}
                    className="star-point"
                  />
                </g>
              ))}
            </g>
            <g
              transform={`translate(${polar(233, mid).x} ${polar(233, mid).y}) rotate(${mid})`}
              className="sector-ornament"
            >
              <path d="M -3 0 H 3 M 0 -3 V 3" />
            </g>
          </g>
        );
      })}
      <g className="central-orrery" fill="none">
        <circle cx="400" cy="400" r="78" className="ring-fine" />
        <circle
          cx="400"
          cy="400"
          r="70"
          className="ring-fine"
          strokeDasharray="2 5"
        />
        <path
          d="M 400 322 L 467.55 439 L 332.45 439 Z M 400 478 L 332.45 361 L 467.55 361 Z"
          className="sacred-geometry"
        />
        <ellipse
          cx="400"
          cy="400"
          rx="83"
          ry="29"
          transform="rotate(-35 400 400)"
          className="sacred-geometry"
        />
        <ellipse
          cx="400"
          cy="400"
          rx="83"
          ry="29"
          transform="rotate(35 400 400)"
          className="sacred-geometry"
        />
        {Array.from({ length: 24 }, (_, i) => {
          const a = polar(43, i * 15);
          const b = polar(i % 2 === 0 ? 63 : 53, i * 15);
          return (
            <line
              key={i}
              x1={a.x}
              y1={a.y}
              x2={b.x}
              y2={b.y}
              className="solar-ray"
            />
          );
        })}
        <circle
          cx="400"
          cy="400"
          r="33"
          fill="var(--gold)"
          opacity="0.25"
          filter="url(#sun-glow)"
        />
        <circle
          cx="400"
          cy="400"
          r="29"
          fill="url(#solar-core)"
          className="sun-body"
        />
        <circle cx="400" cy="400" r="29" fill="url(#sun-texture)" />
        <circle cx="400" cy="400" r="35" className="ring-strong" />
        <path
          d="M 395 390 Q 400 385 405 390 M 395 410 Q 400 414 405 410 M 390 398 H 394 M 406 398 H 410 M 400 397 L 398 403 H 402"
          className="sun-face"
        />
        <circle cx="400" cy="322" r="2.5" className="orbital-star" />
        <circle cx="468" cy="439" r="2.5" className="orbital-star" />
        <circle cx="332" cy="439" r="2.5" className="orbital-star" />
      </g>
      <g className="cardinal-labels">
        <text x="400" y="13" textAnchor="middle">
          N
        </text>
        <text x="787" y="404" textAnchor="middle">
          E
        </text>
        <text x="400" y="795" textAnchor="middle">
          S
        </text>
        <text x="13" y="404" textAnchor="middle">
          W
        </text>
      </g>
    </svg>
  );
}
