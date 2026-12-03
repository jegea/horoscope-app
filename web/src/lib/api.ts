import type { Horoscope } from '../types/horoscope';

const API_URL = import.meta.env.VITE_API_URL;

export async function getHoroscopes(): Promise<Horoscope[]> {
  const response = await fetch(`${API_URL}/horoscopes`);

  if (!response.ok) {
    throw new Error(`Failed to fetch horoscopes: ${response.status}`);
  }

  return response.json() as Promise<Horoscope[]>;
}
