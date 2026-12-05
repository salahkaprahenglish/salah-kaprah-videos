import React from 'react';
import {Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {FONT, INK, RED, WHITE, YELLOW} from './theme';
import type {Word} from './Video';

// "Si Pejuang NIP": the channel mascot, a CPNS applicant in the classic test outfit
// (white shirt, black trousers, brown document folder, yellow "NIP ?" lanyard card).
// Pure SVG so it renders offline. Expressions + poses are chosen per scene in the spec:
//   "character": {"expr": "kaget", "pose": "map"}
// expr: senang | kaget | sedih | kesal | mikir | semangat | panik | datar
// pose: map (holding the brown folder) | semangat (fist up) | pusing (hands on head) | tunjuk (pointing)

export type Character = {expr?: string; pose?: string; size?: number; style?: string; who?: string};
// other clay characters: assets/<who>/<expr>.png (same keying tool). aspect = width/height of their PNGs
const AR: Record<string, number> = {pejuang: 828 / 1400, mertua: 528 / 1400};

// 3D clay renders (Gemini, keyed by tools/key_pejuang.py) in assets/pejuang/<expr>.png. Default look;
// "style": "svg" falls back to the flat vector mascot below.
export const CLAY = ['datar', 'kaget', 'mikir', 'semangat', 'panik', 'senang', 'sedih', 'kesal', 'tunjuk'];

const ClayPejuang: React.FC<{expr: string; words: Word[]; size: number; enterAt: number; still?: boolean; who?: string}> = ({expr, words, size, enterAt, still, who = 'pejuang'}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = still ? 1 : spring({frame: f - enterAt, fps, config: {damping: 10, stiffness: 140}});
  const open = talkOpen(f, words);
  const bob = Math.sin(f / 8) * 5;
  const jump = expr === 'semangat' ? -Math.abs(Math.sin(f / 6)) * 16 : 0;
  const shakeX = expr === 'panik' || expr === 'kaget' ? Math.sin(f * 1.7) * (expr === 'panik' ? 6 : 2) : 0;
  const tilt = expr === 'mikir' ? Math.sin(f / 14) * 2 : Math.sin(f / 20) * 0.8;
  // framed from head to mid-thigh so the face reads on a phone; bottom fades out
  const h = size * 1.3, ih = h / 0.64, w = ih * (AR[who] || AR.pejuang);
  return (
    <div style={{width: w, height: h, position: 'relative', overflow: 'hidden', transform: `translate(${shakeX}px, ${bob * 0.6 + jump}px) scale(${s})`, transformOrigin: '50% 100%',
      WebkitMaskImage: 'linear-gradient(to bottom, black 82%, transparent 100%)', maskImage: 'linear-gradient(to bottom, black 82%, transparent 100%)'}}>
      <Img src={staticFile(`${who}/${expr}.png`)} style={{position: 'absolute', left: 0, top: 0, width: w, height: ih,
        transform: `rotate(${tilt}deg) scale(${1 - 0.006 * open}, ${1 + 0.012 * open})`, transformOrigin: '50% 60%'}} />
    </div>
  );
};
export type Bubble = {text: string; from?: string; at: number};

const SKIN = '#F5C9A0';
const SKIN_D = '#E3A97E';
const HAIR = '#2a211c';
const PANTS = '#2b2b2e';
const MAP = '#C8924F';
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

// how open the mouth is while the narrator speaks (0..1)
const talkOpen = (f: number, words: Word[]) => {
  for (const w of words) {
    if (f >= w.s && f <= w.e) {
      const len = Math.max(2, w.e - w.s);
      return 0.35 + 0.65 * Math.abs(Math.sin(((f - w.s) / len) * Math.PI * Math.max(1, Math.round(len / 5))));
    }
  }
  return 0;
};

const Arm: React.FC<{d: string}> = ({d}) => (
  <g>
    <path d={d} stroke={INK} strokeWidth={34} fill="none" strokeLinecap="round" strokeLinejoin="round" />
    <path d={d} stroke={WHITE} strokeWidth={22} fill="none" strokeLinecap="round" strokeLinejoin="round" />
  </g>
);
const Hand: React.FC<{x: number; y: number}> = ({x, y}) => <circle cx={x} cy={y} r={17} fill={SKIN} stroke={INK} strokeWidth={5} />;

export const Pejuang: React.FC<{c: Character; words: Word[]; size: number; enterAt?: number; still?: boolean}> = (props) => {
  const e = props.c.expr || 'datar';
  if (props.c.who && props.c.who !== 'pejuang') return <ClayPejuang who={props.c.who} expr={e} words={[]} size={props.size} enterAt={props.enterAt || 0} still={props.still} />;
  if (props.c.style !== 'svg' && CLAY.includes(e)) return <ClayPejuang expr={e} words={props.words} size={props.size} enterAt={props.enterAt || 0} still={props.still} />;
  return <SvgPejuang {...props} />;
};

const SvgPejuang: React.FC<{c: Character; words: Word[]; size: number; enterAt?: number; still?: boolean}> = ({c, words, size, enterAt = 0, still}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const expr = c.expr || 'datar';
  const pose = c.pose || 'map';
  const s = still ? 1 : spring({frame: f - enterAt, fps, config: {damping: 10, stiffness: 140}});
  const bob = Math.sin(f / 8) * 5;
  const jump = expr === 'semangat' ? -Math.abs(Math.sin(f / 6)) * 14 : 0;
  const shakeX = expr === 'panik' ? Math.sin(f * 1.7) * 5 : 0;
  const open = talkOpen(f, words);
  const blink = expr !== 'senang' && f % 96 > 91 ? 0.12 : 1;

  // ---- eyes & brows per expression
  const eyes = (() => {
    const L = 166, R = 234, Y = 178;
    if (expr === 'senang' || expr === 'semangat')
      return (
        <g stroke={INK} strokeWidth={7} fill="none" strokeLinecap="round">
          <path d={`M${L - 13},${Y + 4} Q${L},${Y - 12} ${L + 13},${Y + 4}`} />
          <path d={`M${R - 13},${Y + 4} Q${R},${Y - 12} ${R + 13},${Y + 4}`} />
        </g>
      );
    if (expr === 'kaget' || expr === 'panik')
      return (
        <g>
          {[L, R].map((x) => (
            <g key={x}>
              <circle cx={x} cy={Y} r={21} fill={WHITE} stroke={INK} strokeWidth={5} />
              <circle cx={x} cy={Y + 2} r={8} fill={INK} transform={`translate(0 ${Y}) scale(1 ${blink}) translate(0 ${-Y})`} />
            </g>
          ))}
        </g>
      );
    const dx = expr === 'mikir' ? 5 : 0, dy = expr === 'mikir' ? -6 : 0;
    const ry = expr === 'kesal' ? 7 : 13;
    return (
      <g transform={`translate(0 ${Y}) scale(1 ${blink}) translate(0 ${-Y})`}>
        {[L, R].map((x) => (
          <g key={x}>
            <ellipse cx={x + dx} cy={Y + dy} rx={10} ry={ry} fill={INK} />
            <circle cx={x + dx + 3} cy={Y + dy - 4} r={3} fill={WHITE} />
          </g>
        ))}
      </g>
    );
  })();
  const brows = (() => {
    const p = (d: string, k: number) => <path key={k} d={d} stroke={HAIR} strokeWidth={8} strokeLinecap="round" fill="none" />;
    switch (expr) {
      case 'sedih': return [p('M148,150 L182,142', 1), p('M218,142 L252,150', 2)];
      case 'kesal': return [p('M148,142 L184,156', 1), p('M216,156 L252,142', 2)];
      case 'kaget': case 'panik': return [p('M146,136 Q165,124 184,134', 1), p('M216,134 Q235,124 254,136', 2)];
      case 'mikir': return [p('M148,150 L182,150', 1), p('M218,140 Q236,130 254,140', 2)];
      default: return [p('M148,148 Q165,140 182,147', 1), p('M218,147 Q235,140 252,148', 2)];
    }
  })();
  const mouth = (() => {
    const MY = 222;
    if (open > 0.05) {
      const ry = (expr === 'kaget' || expr === 'panik' ? 10 : 5) + 13 * open;
      return (
        <g>
          <ellipse cx={200} cy={MY} rx={expr === 'senang' || expr === 'semangat' ? 22 : 17} ry={ry} fill="#7a2620" stroke={INK} strokeWidth={5} />
          <ellipse cx={200} cy={MY + ry * 0.45} rx={9} ry={Math.max(2, ry * 0.35)} fill="#e0706a" />
        </g>
      );
    }
    switch (expr) {
      case 'senang': case 'semangat':
        return <path d={`M176,${MY - 6} Q200,${MY + 22} 224,${MY - 6} Z`} fill="#7a2620" stroke={INK} strokeWidth={5} strokeLinejoin="round" />;
      case 'kaget': case 'panik':
        return <ellipse cx={200} cy={MY} rx={13} ry={17} fill="#7a2620" stroke={INK} strokeWidth={5} />;
      case 'sedih':
        return <path d={`M180,${MY + 8} Q200,${MY - 10} 220,${MY + 8}`} stroke={INK} strokeWidth={6} fill="none" strokeLinecap="round" />;
      case 'kesal':
        return <path d={`M180,${MY + 2} L190,${MY - 3} L200,${MY + 2} L210,${MY - 3} L220,${MY + 2}`} stroke={INK} strokeWidth={6} fill="none" strokeLinecap="round" strokeLinejoin="round" />;
      case 'mikir':
        return <path d={`M186,${MY + 2} Q204,${MY - 4} 216,${MY + 4}`} stroke={INK} strokeWidth={6} fill="none" strokeLinecap="round" />;
      default:
        return <path d={`M184,${MY} Q200,${MY + 9} 216,${MY}`} stroke={INK} strokeWidth={6} fill="none" strokeLinecap="round" />;
    }
  })();

  // ---- arms per pose (shoulders at ~(128,268) and (272,268))
  const arms = (() => {
    const wave = Math.sin(f / 5) * 6;
    switch (pose) {
      case 'semangat':
        return (
          <g>
            <Arm d="M130,272 Q102,320 104,372" /><Hand x={104} y={378} />
            <Arm d={`M270,272 Q318,236 ${326 + wave},${178}`} /><Hand x={326 + wave} y={170} />
            <rect x={60} y={335} width={70} height={92} rx={6} fill={MAP} stroke={INK} strokeWidth={5} transform="rotate(-8 95 380)" />
          </g>
        );
      case 'pusing':
        return (
          <g>
            <Arm d="M130,272 Q86,236 112,150" /><Hand x={114} y={146} />
            <Arm d="M270,272 Q314,236 288,150" /><Hand x={286} y={146} />
          </g>
        );
      case 'tunjuk':
        return (
          <g>
            <Arm d="M130,272 Q102,320 104,372" /><Hand x={104} y={378} />
            <Arm d={`M270,272 Q330,262 ${364 + wave * 0.5},236`} /><Hand x={366 + wave * 0.5} y={233} />
            <rect x={60} y={335} width={70} height={92} rx={6} fill={MAP} stroke={INK} strokeWidth={5} transform="rotate(-8 95 380)" />
          </g>
        );
      default: // map: holding the brown folder, other arm relaxed
        return (
          <g>
            <rect x={58} y={318} width={74} height={98} rx={6} fill={MAP} stroke={INK} strokeWidth={5} transform="rotate(-8 95 367)" />
            <path d="M66,330 L124,322" stroke="#a8743a" strokeWidth={4} transform="rotate(-8 95 367)" />
            <Arm d="M130,272 Q104,312 112,352" /><Hand x={112} y={356} />
            <Arm d="M270,272 Q298,320 296,372" /><Hand x={296} y={378} />
          </g>
        );
    }
  })();

  return (
    <div style={{width: size, height: size * 1.3, transform: `translate(${shakeX}px, ${bob + jump}px) scale(${s})`, transformOrigin: '50% 90%'}}>
      <svg viewBox="0 0 400 520" width={size} height={size * 1.3}>
        <ellipse cx={200} cy={505} rx={112} ry={13} fill="rgba(29,29,27,0.14)" />
        {/* legs + shoes */}
        <rect x={152} y={372} width={42} height={118} rx={14} fill={PANTS} stroke={INK} strokeWidth={5} />
        <rect x={206} y={372} width={42} height={118} rx={14} fill={PANTS} stroke={INK} strokeWidth={5} />
        <ellipse cx={168} cy={492} rx={34} ry={13} fill="#111" />
        <ellipse cx={232} cy={492} rx={34} ry={13} fill="#111" />
        {/* body: white shirt */}
        <rect x={120} y={248} width={160} height={148} rx={48} fill={WHITE} stroke={INK} strokeWidth={6} />
        <line x1={200} y1={262} x2={200} y2={392} stroke="#d8d4cc" strokeWidth={4} />
        {[290, 320, 350].map((y) => <circle key={y} cx={200} cy={y} r={4} fill="#bdb7ad" />)}
        {/* collar */}
        <path d="M170,250 L200,282 L230,250" fill={WHITE} stroke={INK} strokeWidth={5} strokeLinejoin="round" />
        {/* lanyard + NIP card */}
        <path d="M176,256 L196,318 M224,256 L204,318" stroke={RED} strokeWidth={5} />
        <g transform={`rotate(${Math.sin(f / 10) * 4} 200 318)`}>
          <rect x={172} y={314} width={56} height={66} rx={8} fill={YELLOW} stroke={INK} strokeWidth={5} />
          <rect x={181} y={324} width={18} height={18} rx={4} fill={INK} />
          <text x={210} y={340} fontFamily={FONT} fontWeight={800} fontSize={15} fill={INK} textAnchor="middle">NIP</text>
          <text x={200} y={372} fontFamily={FONT} fontWeight={800} fontSize={24} fill={RED} textAnchor="middle">?</text>
        </g>
        {arms}
        {/* neck + head */}
        <rect x={182} y={238} width={36} height={22} fill={SKIN_D} />
        <circle cx={114} cy={182} r={17} fill={SKIN} stroke={INK} strokeWidth={5} />
        <circle cx={286} cy={182} r={17} fill={SKIN} stroke={INK} strokeWidth={5} />
        <circle cx={200} cy={170} r={88} fill={SKIN} stroke={INK} strokeWidth={6} />
        {/* hair */}
        <path d="M112,170 C104,92 160,66 206,72 C262,66 304,104 290,170 C282,134 258,118 232,116 L238,100 L214,114 L210,96 L192,114 C160,112 128,132 112,170 Z"
          fill={HAIR} stroke={INK} strokeWidth={5} strokeLinejoin="round" />
        {(expr === 'senang' || expr === 'semangat') && (
          <g fill="#f29b8a" opacity={0.6}><ellipse cx={146} cy={206} rx={14} ry={8} /><ellipse cx={254} cy={206} rx={14} ry={8} /></g>
        )}
        {brows}
        {eyes}
        {mouth}
        {(expr === 'panik' || expr === 'kaget') && (
          <path d={`M300,${110 + (f % 30)} q12,18 0,26 q-12,-8 0,-26 Z`} fill="#7fc4f0" stroke={INK} strokeWidth={3}
            opacity={interpolate(f % 30, [0, 5, 25, 30], [0, 1, 1, 0], clamp)} />
        )}
        {expr === 'mikir' && (
          <text x={312} y={98 + Math.sin(f / 7) * 5} fontFamily={FONT} fontWeight={800} fontSize={56} fill={INK}>?</text>
        )}
        {expr === 'kesal' && (
          <g stroke={RED} strokeWidth={6} strokeLinecap="round" transform={`translate(292 96) scale(${1 + 0.1 * Math.sin(f / 3)})`}>
            <path d="M-12,-4 L-4,-4 L-4,-12 M4,-12 L4,-4 L12,-4 M12,4 L4,4 L4,12 M-4,12 L-4,4 L-12,4" fill="none" />
          </g>
        )}
      </svg>
    </div>
  );
};

// speech bubble from another person (e.g. "Mertua: Kapan jadi PNS?")
export const SpeechBubble: React.FC<{b: Bubble; width: number; still?: boolean}> = ({b, width, still}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = still ? 1 : spring({frame: f - b.at, fps, config: {damping: 11, stiffness: 150}});
  return (
    <div style={{maxWidth: width, marginBottom: 18, transform: `scale(${s}) rotate(${(1 - s) * -6}deg)`, transformOrigin: '20% 100%', opacity: Math.min(1, s * 2)}}>
      {b.from && (
        <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 34, color: WHITE, background: INK, display: 'inline-block', padding: '6px 18px',
          borderRadius: 20, marginLeft: 26, marginBottom: -6, position: 'relative', zIndex: 2}}>{b.from}</div>
      )}
      <div style={{position: 'relative', background: WHITE, border: `6px solid ${INK}`, borderRadius: 40, padding: '22px 36px',
        fontFamily: FONT, fontWeight: 800, fontSize: 64, color: INK, lineHeight: 1.15, textAlign: 'center', boxShadow: '0 8px 0 rgba(29,29,27,0.12)'}}>
        {b.text}
        <div style={{position: 'absolute', left: '50%', bottom: -34, width: 0, height: 0, borderLeft: '22px solid transparent', borderRight: '22px solid transparent',
          borderTop: `34px solid ${INK}`, transform: 'translateX(-50%)'}} />
      </div>
    </div>
  );
};
