export const horoscopeSections = [
  'general',
  'love',
  'work',
  'wellbeing',
] as const;

export type HoroscopeSection = (typeof horoscopeSections)[number];

export type HoroscopeContent = Record<HoroscopeSection, string>;

export interface Horoscope {
  id: string;
  sign: string;
  date: string;
  content: HoroscopeContent;
  model: string | null;
  prompt_version: string | null;
  created_at: string;
}