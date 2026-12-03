import { useState } from "react";
import {
  ArrowLeft,
  ArrowRight,
  Sparkles,
  Heart,
  Feather,
  Sun,
} from "lucide-react";
import { Button } from "./ui/button";
import {
  readingSections,
  zodiacSigns,
  type ReadingSection,
  type ZodiacSign,
} from "../lib/zodiac";
import type { Horoscope, HoroscopeSection } from "../types/horoscope";
import { ZodiacGlyph } from "./zodiac-glyph";

const sectionIcons = {
  General: Sparkles,
  Love: Heart,
  Work: Feather,
  Wellbeing: Sun,
};

export function CelestialReading({
  sign,
  horoscope,
  onClose,
  onNext,
}: {
  sign: ZodiacSign;
  horoscope: Horoscope;
  onClose: () => void;
  onNext: () => void;
}) {
  const [section, setSection] = useState<ReadingSection>("General");
  const sectionKey = section.toLowerCase() as HoroscopeSection;
  const reading = horoscope.content[sectionKey];

  return (
    <article
      className="celestial-reading"
      aria-label={`${sign.name} celestial reading`}
    >
      <Button
        variant="celestial"
        size="sm"
        onClick={onClose}
        className="return-button"
      >
        <ArrowLeft />
        All zodiacs
      </Button>

      <div className="reading-kicker">
        <span className="mini-star">✦</span>
        YOUR READING
      </div>

      <div className="reading-heading">
        <h1>{sign.name}</h1>
        <ZodiacGlyph
          index={zodiacSigns.indexOf(sign)}
          className="reading-glyph"
        />
      </div>

      <p className="sign-dates">{sign.dates}</p>

      <div className="sign-attributes">
        <span>{sign.element}</span>
        <span>{sign.quality}</span>
        <span>Ruled by {sign.planet}</span>
      </div>

      <div className="manuscript-rule">
        <span>✧</span>
      </div>

      <div
        className="reading-tabs"
        role="tablist"
        aria-label="Horoscope sections"
      >
        {readingSections.map((item) => {
          const Icon = sectionIcons[item];
          return (
            <Button
              key={item}
              variant="reading"
              role="tab"
              id={`tab-${item}`}
              aria-selected={section === item}
              aria-controls="reading-panel"
              onClick={() => setSection(item)}
            >
              <Icon />
              {item}
            </Button>
          );
        })}
      </div>

      <section
        id="reading-panel"
        role="tabpanel"
        aria-labelledby={`tab-${section}`}
        className="reading-prose"
        key={section}
      >
        <p className="reading-chapter">
          {String(readingSections.indexOf(section) + 1).padStart(2, "0")} /{" "}
          {section.toUpperCase()}
        </p>
        <h2>{section}</h2>
        <p>{reading}</p>
      </section>

      <div className="reading-end">
        <span>THE STARS SUGGEST. YOU DECIDE.</span>
        <Button
          variant="celestial"
          size="icon"
          onClick={onNext}
          aria-label="Read next zodiac sign"
        >
          <ArrowRight />
        </Button>
      </div>

      <p className="reading-note">
        A symbolic reading, for reflection and inspiration.
      </p>
    </article>
  );
}
