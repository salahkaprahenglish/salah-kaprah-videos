import React from 'react';
import {AbsoluteFill, Img, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import {COLORS, FONT, GREEN, INK, RED, THEMES, WHITE, YELLOW} from './theme';
import {Pejuang, SpeechBubble, type Character, type Bubble} from './Pejuang';

// ---------- props (written by tools/render_video.py; all times in frames) ----------
export type Word = {s: number; e: number; w: string};
export type Block = {text: string; weight: 'Bold' | 'ExtraBold'; size: number; color: string; count?: boolean; at: number};
export type Scene = {
  from: number; dur: number; chip: string; icon?: string; iconSize?: number; iconAt: number;
  blocks: Block[];
  table?: {rows: string[][]; highlight: number[]; size: number; at: number[]};
  bars?: {items: [string, number, string, boolean?][]; size: number; at: number[]};
  words: Word[];
  character?: Character; bubble?: Bubble; bg?: string; with?: Character;
};
export type VideoProps = {scenes: Scene[]; total: number; width: number; height: number; fps: number; theme: string; series: string; captions?: boolean};

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const W8 = (w: string) => (w === 'ExtraBold' ? 800 : 700);

// deterministic pseudo random
const rnd = (i: number) => {
  const x = Math.sin(i * 12.9898 + 78.233) * 43758.5453;
  return x - Math.floor(x);
};

// Indonesian number formatting for count-up: 'Rp5.904.680' -> value scaled by p
const countText = (text: string, p: number) => {
  const m = text.match(/\d[\d.]*(,\d+)?/);
  if (!m || m.index === undefined) return text;
  const num = m[0];
  const dec = m[1] ? m[1].length - 1 : 0;
  const val = parseFloat(num.replace(/\./g, '').replace(',', '.')) * p;
  const s = val.toLocaleString('id-ID', {minimumFractionDigits: dec, maximumFractionDigits: dec});
  return text.slice(0, m.index) + s + text.slice(m.index + num.length);
};

// ---------- background: soft gradient, drifting blobs, dot grid ----------
const Background: React.FC<{theme: string}> = ({theme}) => {
  const f = useCurrentFrame();
  const {width, height} = useVideoConfig();
  const t = THEMES[theme] || THEMES.cream;
  const blobs = [0, 1, 2].map((i) => {
    const r = Math.min(width, height) * (0.45 + 0.12 * i);
    const x = width * (0.15 + 0.35 * i) + Math.sin(f / (70 + 20 * i) + i * 2) * 90;
    const y = height * (0.2 + 0.3 * i) + Math.cos(f / (90 + 15 * i) + i) * 90;
    return (
      <div key={i} style={{position: 'absolute', left: x - r / 2, top: y - r / 2, width: r, height: r, borderRadius: '50%',
        background: `radial-gradient(circle, ${t.accent} 0%, ${t.accent}00 70%)`, opacity: 0.9}} />
    );
  });
  return (
    <AbsoluteFill style={{background: `linear-gradient(160deg, ${t.bg2} 0%, ${t.bg} 100%)`}}>
      {blobs}
      <AbsoluteFill style={{
        backgroundImage: 'radial-gradient(rgba(29,29,27,0.07) 2.5px, transparent 2.5px)',
        backgroundSize: '46px 46px', backgroundPosition: `${(f * 0.4) % 46}px ${(f * 0.25) % 46}px`,
      }} />
    </AbsoluteFill>
  );
};

// ---------- small pieces ----------
const Mark: React.FC<{kind: 'x' | 'check'; size: number; p: number}> = ({kind, size, p}) => (
  <svg width={size} height={size} viewBox="0 0 100 100" style={{marginLeft: size * 0.25, transform: `scale(${p}) rotate(${(1 - p) * -90}deg)`, flexShrink: 0}}>
    <circle cx="50" cy="50" r="48" fill={kind === 'x' ? RED : GREEN} />
    {kind === 'x'
      ? <path d="M32 32 L68 68 M68 32 L32 68" stroke={WHITE} strokeWidth="11" strokeLinecap="round" />
      : <path d="M27 52 L44 68 L74 34" stroke={WHITE} strokeWidth="11" strokeLinecap="round" strokeLinejoin="round" fill="none" />}
  </svg>
);

const Confetti: React.FC<{start: number; seed: number}> = ({start, seed}) => {
  const f = useCurrentFrame() - start;
  if (f < 0 || f > 28) return null;
  const cols = [YELLOW, RED, GREEN, '#4a90d9', INK];
  return (
    <div style={{position: 'absolute', left: '50%', top: '50%', width: 0, height: 0, pointerEvents: 'none', zIndex: -1}}>
      {Array.from({length: 26}).map((_, i) => {
        const a = rnd(seed * 31 + i) * Math.PI * 2;
        const v = 14 + rnd(seed * 17 + i) * 18;
        const r0 = 260 + rnd(seed + i) * 120;
        const x = Math.cos(a) * (r0 + v * f * 1.4);
        const y = Math.sin(a) * (r0 * 0.45 + v * f * 1.1) + 0.6 * f * f;
        const o = interpolate(f, [16, 28], [1, 0], clamp);
        return <div key={i} style={{position: 'absolute', left: x, top: y, width: 16, height: 26, background: cols[i % cols.length],
          borderRadius: 4, opacity: o, transform: `rotate(${f * 18 + i * 40}deg)`}} />;
      })}
    </div>
  );
};

// ---------- one text line: words spring in one by one; count-up lines roll ----------
const Line: React.FC<{b: Block; first: boolean; scale: number; mark?: 'x' | 'check'; hook: boolean; seed: number}> = ({b, first, scale, mark, hook, seed}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const size = b.size * scale;
  const color = COLORS[b.color] || INK;
  const words = b.text.split(' ');
  const landing = b.at + 32;
  let content: React.ReactNode;
  if (b.count) {
    const p = first ? 1 : Easing.out(Easing.cubic)(interpolate(f, [b.at + 3, landing], [0, 1], clamp));
    const punch = f >= landing ? 1 + 0.2 * Math.exp(-(f - landing) / 5) * Math.cos((f - landing) / 2) : 1;
    const o = first ? 1 : interpolate(f, [b.at, b.at + 4], [0, 1], clamp);
    content = (
      <span style={{display: 'inline-block', transform: `scale(${punch})`, opacity: o, fontVariantNumeric: 'tabular-nums', position: 'relative'}}>
        {countText(b.text, p)}
        {!first && <Confetti start={landing} seed={seed} />}
      </span>
    );
  } else {
    content = words.map((w, i) => {
      const s = first ? 1 : spring({frame: f - b.at - i * 2, fps, config: {damping: 13, stiffness: 160}});
      return (
        <span key={i} style={{display: 'inline-block', opacity: Math.min(1, s * 1.4), transform: `translateY(${(1 - s) * 50}px) scale(${0.85 + 0.15 * s})`,
          marginRight: i < words.length - 1 ? size * 0.26 : 0}}>{w}</span>
      );
    });
  }
  // hook line breathes so the first frame is not static
  const breathe = hook && b.weight === 'ExtraBold' && size >= 100 ? 1 + 0.03 * Math.sin((f / 30) * Math.PI * 2 * 1.2) : 1;
  // marker sweep behind red/alert ExtraBold key lines
  const marker = b.weight === 'ExtraBold' && (b.color === 'alert') && size >= 90;
  const mp = first ? 1 : interpolate(f, [b.at + 6, b.at + 20], [0, 1], clamp);
  const mk = mark ? (first ? 1 : spring({frame: f - b.at - 8, fps, config: {damping: 10}})) : 0;
  return (
    <div style={{display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${breathe})`, margin: `${size * 0.04}px 0`}}>
      <div style={{position: 'relative', fontFamily: FONT, fontWeight: W8(b.weight), fontSize: size, lineHeight: 1.12, color, whiteSpace: 'nowrap', letterSpacing: -size * 0.012}}>
        {marker && <div style={{position: 'absolute', left: -size * 0.12, right: -size * 0.12, bottom: size * 0.08, height: size * 0.36,
          background: YELLOW, opacity: 0.55, borderRadius: size * 0.1, transformOrigin: 'left center', transform: `scaleX(${mp})`, zIndex: -1}} />}
        {content}
      </div>
      {mark && <Mark kind={mark} size={size * 0.72} p={mk} />}
    </div>
  );
};

// white infographic card; appears together with its first row/bar (never shown empty)
const Card: React.FC<{width: number; at: number; first: boolean; children: React.ReactNode}> = ({width, at, first, children}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = first ? 1 : spring({frame: f - at + 2, fps, config: {damping: 15, stiffness: 140}});
  return (
    <div style={{width, marginTop: 22, padding: '30px 34px', background: 'rgba(255,255,255,0.88)', borderRadius: 38,
      boxShadow: '0 18px 44px rgba(29,29,27,0.10), 0 2px 0 rgba(29,29,27,0.04)', boxSizing: 'border-box',
      opacity: Math.min(1, s * 1.5), transform: `translateY(${(1 - s) * 40}px) scale(${0.94 + 0.06 * s})`}}>{children}</div>
  );
};

const Table: React.FC<{t: NonNullable<Scene['table']>; first: boolean; width: number; scale: number}> = ({t, first, width, scale}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const size = t.size * scale;
  const n = t.rows[0].length;
  const firstCol = n > 2 ? 0.46 : 0.56;
  return (
    <Card width={width} at={t.at[0]} first={first}><div style={{width: '100%', fontFamily: FONT}}>
      {t.rows.map((r, i) => {
        const s = first ? 1 : spring({frame: f - t.at[i], fps, config: {damping: 14, stiffness: 150}});
        const hl = t.highlight.includes(i);
        const hp = hl ? (first ? 1 : interpolate(f, [t.at[i] + 8, t.at[i] + 22], [0, 1], clamp)) : 0;
        const head = i === 0;
        return (
          <div key={i} style={{position: 'relative', display: 'flex', alignItems: 'center', height: size * 1.9, marginBottom: 8, borderRadius: size * 0.42,
            overflow: 'hidden', background: head ? INK : i % 2 ? '#F7F4EE' : WHITE, boxShadow: 'none',
            opacity: Math.min(1, s * 1.3), transform: `translateX(${(1 - s) * 120}px)`}}>
            {hl && <div style={{position: 'absolute', inset: 0, background: YELLOW, transformOrigin: 'left', transform: `scaleX(${hp})`}} />}
            {r.map((c, j) => (
              <div key={j} style={{position: 'relative', width: j === 0 ? `${firstCol * 100}%` : `${((1 - firstCol) / (n - 1)) * 100}%`,
                padding: `0 ${size * 0.55}px`, textAlign: j === 0 ? 'left' : 'right', fontSize: size, whiteSpace: 'nowrap',
                fontWeight: head || hl ? 800 : 700, color: head ? WHITE : INK, fontVariantNumeric: 'tabular-nums', overflow: 'hidden'}}>{c}</div>
            ))}
          </div>
        );
      })}
    </div></Card>
  );
};

const Bars: React.FC<{b: NonNullable<Scene['bars']>; first: boolean; width: number; scale: number}> = ({b, first, width, scale}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const size = b.size * scale;
  const vmax = Math.max(...b.items.map((it) => it[1])) || 1;
  return (
    <Card width={width} at={b.at[0]} first={first}><div style={{width: '100%', fontFamily: FONT}}>
      {b.items.map((it, i) => {
        const g = first ? 1 : spring({frame: f - b.at[i], fps, config: {damping: 16, stiffness: 90}});
        const col = it[3] ? RED : INK;
        return (
          <div key={i} style={{marginBottom: i < b.items.length - 1 ? size * 0.45 : 0, opacity: Math.min(1, g * 2)}}>
            <div style={{fontSize: size * 1.02, fontWeight: 700, color: INK, marginBottom: 8, whiteSpace: 'nowrap'}}>{it[0]}</div>
            <div style={{display: 'flex', alignItems: 'center'}}>
              <div style={{height: size * 1.15, width: `${Math.max(3, (it[1] / vmax) * 62 * g)}%`, background: col, borderRadius: size * 0.6}} />
              <div style={{marginLeft: size * 0.4, fontSize: size * 1.12, fontWeight: 800, color: col, opacity: interpolate(g, [0.5, 1], [0, 1], clamp),
                fontVariantNumeric: 'tabular-nums', whiteSpace: 'nowrap'}}>{it[2]}</div>
            </div>
          </div>
        );
      })}
    </div></Card>
  );
};

// karaoke captions: the narration in short chunks, current word highlighted
const Captions: React.FC<{words: Word[]; portrait: boolean}> = ({words, portrait}) => {
  const f = useCurrentFrame();
  if (!words.length) return null;
  const chunks: Word[][] = [];
  let cur: Word[] = [];
  words.forEach((w, i) => {
    cur.push(w);
    const next = words[i + 1];
    const end = /[.,!?]$/.test(w.w) || cur.length >= (portrait ? 4 : 7) ||
      (next && [...cur, next].map((x) => x.w).join(' ').length > (portrait ? 25 : 56)) || // keep the line inside its box
      (next && next.s - w.e > 9);
    if (end || !next) { chunks.push(cur); cur = []; }
  });
  const idx = chunks.findIndex((c, i) => f >= c[0].s - 2 && (i === chunks.length - 1 ? f <= c[c.length - 1].e + 20 : f < chunks[i + 1][0].s - 2));
  if (idx < 0) return null;
  const c = chunks[idx];
  const size = portrait ? 54 : 46;
  return (
    <div style={{position: 'absolute', left: 0, right: 0, bottom: portrait ? 400 : 70, display: 'flex', justifyContent: 'center'}}>
      <div style={{maxWidth: portrait ? 860 : 1500, padding: `${size * 0.3}px ${size * 0.5}px`, background: 'rgba(255,255,255,0.92)', borderRadius: size * 0.5,
        boxShadow: '0 8px 24px rgba(0,0,0,0.10)', fontFamily: FONT, fontWeight: 800, fontSize: size, color: INK, textAlign: 'center', lineHeight: 1.3}}>
        {c.map((w, i) => {
          const on = f >= w.s && f <= w.e + 2;
          return <span key={i} style={{padding: `0 ${size * 0.14}px`, borderRadius: size * 0.2, background: on ? YELLOW : 'transparent',
            marginRight: 2}}>{w.w.replace(/[,.]$/, '')}</span>;
        })}
      </div>
    </div>
  );
};

// ---------- one scene ----------
const SceneView: React.FC<{sc: Scene; idx: number; portrait: boolean; captions: boolean}> = ({sc, idx, portrait, captions}) => {
  const f = useCurrentFrame();
  const {fps, width, height} = useVideoConfig();
  const first = idx === 0;
  const regionTop = portrait ? 300 : 120;
  const regionH = portrait ? (captions ? 1080 : 1200) : (captions ? 780 : 840);
  const maxW = portrait ? 920 : 1500;

  // estimate content height to scale it into the region
  const iconSize = sc.icon ? (sc.iconSize || (portrait ? 230 : 170)) : 0;
  const charSize = sc.character ? (sc.character.size || (portrait ? 520 : 340)) : 0;
  let est = (iconSize ? iconSize + 20 : 0) + (charSize ? charSize * 1.3 + 10 : 0) + (sc.bubble ? 190 : 0) + 90 + 30 + (sc.bg ? 70 : 0);
  sc.blocks.forEach((b) => (est += b.text ? b.size * 1.22 : b.size));
  if (sc.table) est += 22 + 60 + sc.table.rows.length * (sc.table.size * 1.9 + 8);
  if (sc.bars) est += 22 + 60 + sc.bars.items.length * (sc.bars.size * (1.3 + 1.2 + 0.45) + 14);
  const vscale = Math.min(1, regionH / est);

  // per-line width fit; lines with the same style shrink together
  const fitOf = (b: Block) => Math.min(1, (maxW - (b.color === 'red' || b.color === 'green' ? b.size * 0.9 : 0)) / Math.max(1, b.text.length * b.size * 0.56 * vscale));
  const groupFit: Record<string, number> = {};
  sc.blocks.forEach((b) => { if (b.text) { const k = b.weight + b.size; groupFit[k] = Math.min(groupFit[k] ?? 1, fitOf(b)); } });

  const used = {x: false, check: false};
  const chipS = first ? 1 : spring({frame: f, fps, config: {damping: 12}});
  const iconS = first ? 1 : spring({frame: f - sc.iconAt, fps, config: {damping: 9, stiffness: 120}});
  const exit = interpolate(f, [sc.dur - 5, sc.dur], [0, 1], clamp);
  const zoom = 1 + 0.03 * (f / sc.dur);
  // camera punch when a count-up lands
  const land = sc.blocks.find((b) => b.count && !first);
  const lf = land ? f - (land.at + 32) : -1;
  const shake = lf >= 0 && lf < 12 ? Math.sin(lf * 2.4) * 9 * (1 - lf / 12) : 0;
  const flash = lf >= 0 && lf < 8 ? 0.35 * (1 - lf / 8) : 0;

  return (
    <AbsoluteFill>
      {sc.bg && (
        <AbsoluteFill>
          <Img src={staticFile(`bg/${sc.bg}.jpg`)} style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${1.04 + 0.05 * (f / sc.dur)})`}} />
          <AbsoluteFill style={{background: 'linear-gradient(to bottom, rgba(0,0,0,0.18) 0%, rgba(0,0,0,0) 25%, rgba(0,0,0,0) 70%, rgba(0,0,0,0.25) 100%)'}} />
        </AbsoluteFill>
      )}
      <div style={{position: 'absolute', left: 0, right: 0, top: regionTop, height: regionH, display: 'flex', flexDirection: 'column', alignItems: 'center',
        justifyContent: 'center', opacity: 1 - exit, transform: `translate(${shake}px, ${-exit * 40}px) scale(${zoom * vscale})`, transformOrigin: 'center center'}}>
        {sc.bubble && <SpeechBubble b={sc.bubble} width={maxW} still={first} />}
        {sc.character && (
          <div style={{display: 'flex', alignItems: 'flex-end', justifyContent: 'center', gap: 10}}>
            <Pejuang c={sc.character} words={sc.words} size={sc.with ? charSize * 0.88 : charSize} still={first} />
            {sc.with && <Pejuang c={sc.with} words={[]} size={charSize * 0.88} still={first} enterAt={4} />}
          </div>
        )}
        {sc.icon && !sc.character && (
          <Img src={staticFile(`emoji/${sc.icon}.png`)} style={{width: iconSize, height: iconSize, marginBottom: 20,
            transform: `translateY(${Math.sin(f / 9) * 10}px) rotate(${Math.sin(f / 14) * 5 + (1 - iconS) * -30}deg) scale(${iconS})`,
            filter: 'drop-shadow(0 12px 18px rgba(0,0,0,0.15))'}} />
        )}
        <div style={sc.bg ? {display: 'flex', flexDirection: 'column', alignItems: 'center', background: 'rgba(255,255,255,0.9)', borderRadius: 44,
          padding: '28px 40px 34px', boxShadow: '0 14px 40px rgba(0,0,0,0.18)', maxWidth: maxW + 40, marginTop: -30, position: 'relative',
          opacity: chipS, transform: `translateY(${(1 - chipS) * 40}px) scale(${0.92 + 0.08 * chipS})`} :
          {display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
        <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 46, color: INK, background: YELLOW, padding: '14px 34px', borderRadius: 45,
            marginBottom: 30, transform: `translateY(${(1 - chipS) * -40}px)`, opacity: chipS, boxShadow: '0 6px 0 rgba(29,29,27,0.12)'}}>{sc.chip}</div>
          {sc.blocks.map((b, i) => {
            if (!b.text) return <div key={i} style={{height: b.size}} />;
            let mark: 'x' | 'check' | undefined;
            if (b.weight === 'ExtraBold' && b.color === 'red' && !used.x) { used.x = true; mark = 'x'; }
            if (b.weight === 'ExtraBold' && b.color === 'green' && !used.check) { used.check = true; mark = 'check'; }
            return <Line key={i} b={b} first={first} scale={groupFit[b.weight + b.size] ?? 1} mark={mark} hook={first} seed={idx * 10 + i} />;
          })}
          {sc.table && <Table t={sc.table} first={first} width={maxW} scale={1} />}
          {sc.bars && <Bars b={sc.bars} first={first} width={maxW} scale={1} />}
        </div>
      </div>
      {flash > 0 && <AbsoluteFill style={{background: WHITE, opacity: flash}} />}
      {captions && <Captions words={sc.words} portrait={portrait} />}
    </AbsoluteFill>
  );
};

export const Video: React.FC<VideoProps> = ({scenes, total, theme, series, captions = true}) => {
  const f = useCurrentFrame();
  const {width, height} = useVideoConfig();
  const portrait = height > width;
  return (
    <AbsoluteFill style={{fontFamily: FONT}}>
      <Background theme={theme} />
      {scenes.map((sc, i) => (
        <Sequence key={i} from={sc.from} durationInFrames={sc.dur}>
          <SceneView sc={sc} idx={i} portrait={portrait} captions={captions} />
        </Sequence>
      ))}
      {/* progress bar: shows the end is near */}
      <div style={{position: 'absolute', left: 0, top: 0, width: '100%', height: portrait ? 12 : 8, background: 'rgba(29,29,27,0.12)'}}>
        <div style={{height: '100%', width: `${(f / Math.max(1, total - 1)) * 100}%`, background: RED}} />
      </div>
      {series && (
        <div style={{position: 'absolute', left: 60, top: portrait ? 190 : 44, background: INK, color: WHITE, fontWeight: 800, fontSize: portrait ? 38 : 34,
          padding: '12px 26px', borderRadius: 40, fontFamily: FONT}}>{series}</div>
      )}
    </AbsoluteFill>
  );
};
