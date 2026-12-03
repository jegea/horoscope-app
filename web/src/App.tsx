import { useEffect, useState } from 'react';
import { ZodiacWheel } from './components/zodiac-wheel';
import { CelestialReading } from './components/celestial-reading';
import { zodiacSigns } from './lib/zodiac';
import { getHoroscopes } from './lib/api';
import type { Horoscope } from './types/horoscope';
import nebulaUrl from './assets/astra-nebula.png';

export default function App() {
  const [selected, setSelected] = useState<number | null>(null);
  const [horoscopes, setHoroscopes] = useState<Horoscope[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const sign = selected === null ? undefined : zodiacSigns[selected];

  useEffect(() => {
    async function loadHoroscopes() {
      try {
        const data = await getHoroscopes();
        setHoroscopes(data);
      } catch (err) {
        setError(
          err instanceof Error ? err.message : 'Unable to load horoscopes.',
        );
      } finally {
        setLoading(false);
      }
    }

    void loadHoroscopes();
  }, []);

  const horoscope = sign
    ? horoscopes.find((item) => item.sign === sign.name.toLowerCase())
    : undefined;

  return (
    <main className={`observatory ${sign ? 'has-reading' : ''}`}>
      <img
        className="nebula-backdrop"
        src={nebulaUrl}
        alt=""
        aria-hidden="true"
      />

      <div className="atmosphere-veil" />

      <div className="observatory-brand">
        <span className="brand-emblem" aria-hidden="true">✳</span>
        <span>Twelve</span>
        <span className="brand-subtitle">YOUR DAILY HOROSCOPE</span>
      </div>

      <div className="edition-mark">
        <span className="edition-moon" aria-hidden="true">☾</span>
        <div>
          YOUR DAILY GUIDE
          <span>NEW READINGS EVERY DAY</span>
        </div>
      </div>

      <div className="observatory-content">
        <section className="atlas-composition" aria-label="The zodiac atlas">
          <div className="atlas-caption">
            <span /> YOUR DAY, WRITTEN IN THE STARS <span />
          </div>

          <div className="wheel-stage">
            <svg
              className="background-orbits"
              viewBox="0 0 1000 1000"
              aria-hidden="true"
            >
              <ellipse
                cx="500"
                cy="500"
                rx="492"
                ry="210"
                transform="rotate(-30 500 500)"
              />
              <ellipse
                cx="500"
                cy="500"
                rx="492"
                ry="210"
                transform="rotate(30 500 500)"
              />
              <circle cx="500" cy="500" r="465" />
              <path d="M 500 15 V 80 M 500 920 V 985 M 15 500 H 80 M 920 500 H 985" />
            </svg>

            <ZodiacWheel
              selected={selected}
              onSelect={setSelected}
            />
          </div>

          <div className="atlas-invitation">
            <span className="invitation-star" aria-hidden="true">✧</span>

            <p>
              {sign
                ? `${sign.name} · ${sign.element} · ${sign.planet}`
                : 'Discover the twelve signs and find your daily reading.'}
            </p>

            <span className="invitation-detail">
              {sign
                ? 'EXPLORE ANOTHER SIGN IN THE WHEEL'
                : 'CHOOSE YOUR SIGN. DISCOVER YOURS.'}
            </span>
          </div>
        </section>

        {loading && (
          <p role="status">Consulting the stars...</p>
        )}

        {error && (
          <p role="alert">Unable to load horoscopes: {error}</p>
        )}

      {sign && horoscope && (
        <CelestialReading
          key={sign.name}
          sign={sign}
          horoscope={horoscope}
          onClose={() => setSelected(null)}
          onNext={() => setSelected(((selected ?? 0) + 1) % 12)}
        />
      )}
      </div>

      <div className="observatory-marginalia">
        <span>EST. IN THE STARS</span>

        <div className="element-legend">
          <span>△ <i>FIRE</i></span>
          <span>♁ <i>EARTH</i></span>
          <span>♧ <i>AIR</i></span>
          <span>▽ <i>WATER</i></span>
        </div>

        <span>AN ATLAS OF THE INNER COSMOS</span>
      </div>
    </main>
  );
}
