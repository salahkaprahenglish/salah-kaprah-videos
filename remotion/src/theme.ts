// Pejuang NIP design tokens. One palette for every video so the channel is recognisable.
export const INK = '#1d1d1b';
export const YELLOW = '#FFCD4D';
export const RED = '#CE402C';
export const GREEN = '#278054';
export const MUTED = '#6e6860';
export const WHITE = '#ffffff';

export const THEMES: Record<string, {bg: string; bg2: string; accent: string}> = {
  cream: {bg: '#F6F1E7', bg2: '#FBF7EF', accent: '#F2E6CF'},
  mint: {bg: '#E8F3EC', bg2: '#F4FAF6', accent: '#D3EADB'},
  sky: {bg: '#E7F0F8', bg2: '#F4F8FC', accent: '#D2E3F2'},
  peach: {bg: '#FAECE2', bg2: '#FDF6F0', accent: '#F5D9C6'},
  lilac: {bg: '#EFEAF7', bg2: '#F8F5FC', accent: '#DDD3EF'},
};

export const COLORS: Record<string, string> = {
  ink: INK,
  red: RED,
  alert: RED,
  green: GREEN,
  muted: MUTED,
};

export const FONT = "Inter, 'Noto Sans', sans-serif";
