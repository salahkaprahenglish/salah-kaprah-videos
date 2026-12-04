import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {FONT, INK, YELLOW, WHITE} from './theme';

// YouTube thumbnail 1280x720 (thumbnail-design skill: one focal point, 0-4 words, high contrast,
// mobile-legible at ~168x94, never repeats the title, avoids YouTube red/white).
export type ThumbProps = {top: string; big: string; icon?: string; tag?: string};

export const Thumbnail: React.FC<ThumbProps> = ({top, big, icon, tag = 'CPNS 2026'}) => {
  const bigSize = Math.min(240, Math.floor((icon ? 720 : 1120) / (0.64 * Math.max(3, big.length))));
  return (
    <AbsoluteFill style={{background: 'radial-gradient(circle at 75% 45%, #3a3a35 0%, #1d1d1b 65%)', fontFamily: FONT}}>
      {icon && <div style={{position: 'absolute', right: 36, top: 150, width: 420, height: 420, borderRadius: '50%', background: YELLOW}} />}
      {icon && <Img src={staticFile(`emoji/${icon}.png`)} style={{position: 'absolute', right: 76, top: 190, width: 340, height: 340,
        transform: 'rotate(8deg)', filter: 'drop-shadow(0 18px 26px rgba(0,0,0,0.45))'}} />}
      <div style={{position: 'absolute', left: 64, top: 52, background: YELLOW, color: INK, fontWeight: 900, fontSize: 44, padding: '8px 24px', borderRadius: 14}}>{tag}</div>
      <div style={{position: 'absolute', left: 64, top: 0, bottom: 0, display: 'flex', flexDirection: 'column', justifyContent: 'center', width: icon ? 760 : 1150}}>
        <div style={{fontSize: 84, fontWeight: 900, color: WHITE, lineHeight: 1, letterSpacing: -2, textTransform: 'uppercase'}}>{top}</div>
        <div style={{fontSize: bigSize, fontWeight: 900, color: YELLOW, lineHeight: 0.95, letterSpacing: -6, whiteSpace: 'nowrap', marginTop: 10,
          textShadow: '0 8px 0 rgba(0,0,0,0.35)'}}>{big}</div>
      </div>
      <div style={{position: 'absolute', left: 64, bottom: 44, fontWeight: 800, fontSize: 32, color: 'rgba(255,255,255,0.75)'}}>Pejuang NIP</div>
    </AbsoluteFill>
  );
};
