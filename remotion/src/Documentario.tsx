// Estilo "documentário": ilustrações, fusões suaves, títulos serifados, camadas animadas (sprites, lupa,
// ondas, linhas brilhantes, sequência de textos), legendas elegantes. Props geradas por tools/build.py.
import React, {useEffect, useState} from 'react';
import {
  AbsoluteFill,
  Audio,
  Img,
  Sequence,
  continueRender,
  delayRender,
  interpolate,
  random,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
  Easing,
} from 'remotion';
import type {Legenda} from './tipos';

const W = 1080;
const H = 1920;
const FADE = 14; // frames de fusão entre cenas
const LARANJA = '#ffa53a';
const CREME = '#f3dcae';

type XY = [number, number]; // em % da tela

export type Sprite = {
  imagem: string;
  pos?: XY;
  largura?: number;
  rotacao?: number;
  espelhar?: boolean;
  atraso?: number;
  anim?: 'nenhuma' | 'boiar' | 'nadar' | 'entrar' | 'zoom' | 'tremer';
  toques?: number[]; // segundos (relativos à cena) em que a isca dá um "tranco"
  agua?: number; // fração da altura submersa (ex.: 0.32) — ativa linha d'água, reflexo e espuma
  aspecto?: number; // altura/largura (preenchido pelo build.py)
};
export type Lupa = {imagem: string; foco: XY; zoom?: number; pos: XY; raio?: number; alvo?: XY; inicio?: number; aspecto?: number};
export type Ondas = {pos: XY; tipo?: 'agua' | 'som'; inicio?: number; intervalo?: number; cor?: string; direcao?: number};
export type Linha = {pontos: XY[]; cor?: string; inicio?: number; dur?: number; espessura?: number};
export type SequenciaTxt = {textos: string[]; inicio?: number; intervalo?: number; pos?: XY; tamanho?: number};
export type Respingo = {pos: XY; tempos: number[]; forte?: boolean};

export type CenaDoc = {
  inicio: number;
  dur: number;
  fundo?: string;
  imagem?: string;
  kicker?: string;
  titulo?: string;
  camera?: 'zoom_in' | 'zoom_out' | 'pan_esquerda' | 'pan_direita' | 'nenhuma' | 'subir' | 'descer';
  sprites?: Sprite[];
  lupa?: Lupa;
  ondas?: Ondas[];
  linha?: Linha;
  sequencia?: SequenciaTxt;
  respingo?: Respingo;
  bolhas?: boolean;
  raios?: boolean;
  escurecer?: number; // 0–1 véu escuro para legibilidade
  agua?: number; // y% onde começa a água no cenário: ativa ondulação animada
};

export type DocProps = {durSeg: number; audio?: string; cenas: CenaDoc[]; legendas: Legenda[]};

// ---------- fontes ----------
const useFontes = () => {
  const [h] = useState(() => delayRender('fontes-doc'));
  useEffect(() => {
    const fs = [
      new FontFace('Playfair', `url(${staticFile('fonts/Playfair700.woff2')})`, {weight: '700'}),
      new FontFace('Playfair', `url(${staticFile('fonts/Playfair900.woff2')})`, {weight: '900'}),
      new FontFace('InterDoc', `url(${staticFile('fonts/Inter600.woff2')})`, {weight: '600'}),
    ];
    Promise.all(fs.map((f) => f.load()))
      .then((ok) => {
        ok.forEach((f) => document.fonts.add(f));
        continueRender(h);
      })
      .catch(() => continueRender(h));
  }, [h]);
};

const px = (p: XY): [number, number] => [(p[0] / 100) * W, (p[1] / 100) * H];
const sombra = '0 4px 18px rgba(0,0,0,.65), 0 2px 4px rgba(0,0,0,.8)';

// *palavra* -> destaque laranja
const Destaque: React.FC<{texto: string}> = ({texto}) => (
  <>
    {texto.split(/(\*[^*]+\*)/g).map((p, i) =>
      p.startsWith('*') ? (
        <span key={i} style={{color: LARANJA}}>
          {p.slice(1, -1)}
        </span>
      ) : (
        <span key={i}>{p}</span>
      ),
    )}
  </>
);


// ---------- água animada (distorção SVG) ----------
const FiltroAgua: React.FC<{id: string; escala?: number}> = ({id, escala = 16}) => {
  const f = useCurrentFrame();
  const bx = 0.0032 + 0.0007 * Math.sin(f * 0.06);
  const by = 0.028 + 0.006 * Math.sin(f * 0.045 + 1.3);
  return (
    <svg width={0} height={0} style={{position: 'absolute'}}>
      <defs>
        <filter id={id} x="-5%" y="-5%" width="110%" height="110%">
          <feTurbulence type="fractalNoise" baseFrequency={`${bx} ${by}`} numOctaves={2} seed={4} result="ruido" />
          <feDisplacementMap in="SourceGraphic" in2="ruido" scale={escala} xChannelSelector="R" yChannelSelector="G" />
        </filter>
      </defs>
    </svg>
  );
};

// ---------- fundo + câmera ----------
const Fundo: React.FC<{c: CenaDoc; idAgua: string}> = ({c, idAgua}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = f / Math.max(1, c.dur * fps);
  const cam = c.camera ?? 'zoom_in';
  const t =
    cam === 'zoom_in'
      ? `scale(${1.02 + 0.08 * p})`
      : cam === 'zoom_out'
        ? `scale(${1.1 - 0.08 * p})`
        : cam === 'pan_esquerda'
          ? `scale(1.12) translateX(${interpolate(p, [0, 1], [40, -40])}px)`
          : cam === 'pan_direita'
            ? `scale(1.12) translateX(${interpolate(p, [0, 1], [-40, 40])}px)`
            : cam === 'subir'
              ? `scale(1.12) translateY(${interpolate(p, [0, 1], [50, -50])}px)`
              : cam === 'descer'
                ? `scale(1.12) translateY(${interpolate(p, [0, 1], [-50, 50])}px)`
                : 'none';
  return (
    <AbsoluteFill style={{background: c.fundo ?? 'linear-gradient(180deg,#0b2a3a,#06141d)', transform: t}}>
      {c.imagem ? <Img src={staticFile(c.imagem)} style={{width: '100%', height: '100%', objectFit: 'cover'}} /> : null}
      {c.imagem && c.agua !== undefined ? (
        <Img
          src={staticFile(c.imagem)}
          style={{
            position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover',
            filter: `url(#${idAgua})`,
            WebkitMaskImage: `linear-gradient(180deg, transparent ${c.agua}%, #000 ${c.agua + 4}%)`,
            maskImage: `linear-gradient(180deg, transparent ${c.agua}%, #000 ${c.agua + 4}%)`,
          }}
        />
      ) : null}
      {c.agua !== undefined ? (
        <AbsoluteFill style={{background: `linear-gradient(180deg, transparent ${c.agua}%, rgba(255,255,255,${0.05 + 0.03 * Math.sin(f / 9)}) ${c.agua + 8}%, transparent ${c.agua + 30}%)`, mixBlendMode: 'screen'}} />
      ) : null}
    </AbsoluteFill>
  );
};

// ---------- efeitos de ambiente ----------
const Raios: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{mixBlendMode: 'screen', pointerEvents: 'none'}}>
      {[0, 1, 2, 3, 4].map((i) => (
        <div
          key={i}
          style={{
            position: 'absolute',
            top: -200,
            left: 120 + i * 190 + Math.sin((f + i * 30) / 40) * 30,
            width: 90 + (i % 2) * 60,
            height: 1500,
            background: 'linear-gradient(180deg, rgba(255,240,200,.35), rgba(255,240,200,0))',
            transform: 'rotate(14deg)',
            filter: 'blur(18px)',
            opacity: 0.5 + 0.3 * Math.sin((f + i * 17) / 25),
          }}
        />
      ))}
    </AbsoluteFill>
  );
};

const Bolhas: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      {Array.from({length: 22}).map((_, i) => {
        const vel = 2 + random(`bv${i}`) * 4;
        const y = H - ((random(`by${i}`) * H + f * vel) % (H + 100));
        const x = random(`bx${i}`) * W + Math.sin((f + i * 13) / 12) * 12;
        const r = 6 + random(`br${i}`) * 16;
        return <div key={i} style={{position: 'absolute', left: x, top: y, width: r, height: r, borderRadius: '50%', border: '2px solid rgba(255,255,255,.55)', background: 'rgba(255,255,255,.08)'}} />;
      })}
    </AbsoluteFill>
  );
};

// ---------- camadas ----------
const SpriteView: React.FC<{s: Sprite; idx: number; idAgua: string}> = ({s, idx, idAgua}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const f = frame - Math.round((s.atraso ?? 0) * fps);
  if (f < 0) return null;
  const [x, y] = px(s.pos ?? [50, 50]);
  const larg = s.largura ?? 600;
  const h = larg * (s.aspecto ?? 0.4);
  const sub = s.agua ?? 0;
  const yw = h * (1 - sub); // linha d'água em px dentro do sprite
  const ent = spring({frame: f, fps, config: {damping: 16, stiffness: 90}});
  let tx = 0, ty = 0, rot = s.rotacao ?? 0, sc = 1, op = 1;
  switch (s.anim ?? 'boiar') {
    case 'boiar':
      ty = Math.sin(f / 13) * 6;
      rot += Math.sin(f / 17) * 2.5 + Math.sin(f / 7) * 0.8;
      op = ent;
      break;
    case 'nadar':
      tx = interpolate(f, [0, 8 * fps], [-140, 140]);
      ty = Math.sin(f / 10) * 14;
      rot += Math.sin(f / 10) * 2;
      op = ent;
      break;
    case 'entrar':
      tx = interpolate(ent, [0, 1], [-700, 0]);
      break;
    case 'zoom':
      sc = interpolate(f, [0, 3 * fps], [0.9, 1.08], {extrapolateRight: 'clamp'});
      op = ent;
      break;
    case 'tremer':
      tx = (random(`sx${idx}${f}`) - 0.5) * 14;
      ty = (random(`sy${idx}${f}`) - 0.5) * 14;
      break;
  }
  const dir = s.espelhar ? 1 : -1; // para onde a boca aponta
  let mergulho = 0;
  const espumas: {d: number}[] = [];
  for (const t of s.toques ?? []) {
    const d = f - Math.round(t * fps);
    if (d >= 0 && d < 14) {
      const k = Math.sin((d / 14) * Math.PI);
      tx += dir * 55 * k;
      rot += dir * -9 * k; // a boca afunda e empurra água
      mergulho = Math.max(mergulho, k);
    }
    if (d >= 0 && d < 30) espumas.push({d});
  }
  const img = staticFile(s.imagem);
  const flip = s.espelhar ? 'scaleX(-1)' : '';
  const bocaX = s.espelhar ? larg * 0.94 : larg * 0.06;
  return (
    <div
      style={{
        position: 'absolute', left: x, top: y, width: larg, height: h, opacity: op,
        transform: `translate(-50%,-50%) translate(${tx}px,${ty + mergulho * 6}px) scale(${sc})`,
      }}
    >
      {sub > 0 ? (
        <>
          {/* reflexo: parte de cima espelhada na linha d'água */}
          <Img src={img} style={{position: 'absolute', left: 0, top: 0, width: larg, height: h, opacity: 0.28, clipPath: `inset(0 0 ${sub * 100}% 0)`, transformOrigin: `50% ${yw}px`, transform: `${flip} scaleY(-1) rotate(${-rot}deg)`, filter: `url(#${idAgua}) blur(2px) brightness(.8)`}} />
          {/* sombra de contato na água */}
          <div style={{position: 'absolute', left: larg * 0.05, top: yw - 10, width: larg * 0.9, height: 34, borderRadius: '50%', background: 'rgba(0,25,30,.35)', filter: 'blur(10px)'}} />
        </>
      ) : null}
      <div style={{position: 'absolute', inset: 0, transformOrigin: `50% ${yw}px`, transform: `rotate(${rot}deg)`}}>
        {/* parte acima da água */}
        <Img src={img} style={{position: 'absolute', left: 0, top: 0, width: larg, height: h, transform: flip, clipPath: sub > 0 ? `inset(0 0 ${sub * 100}% 0)` : undefined, filter: 'drop-shadow(0 14px 16px rgba(0,0,0,.35))'}} />
        {/* parte submersa: azulada, translúcida e distorcida */}
        {sub > 0 ? (
          <Img src={img} style={{position: 'absolute', left: 0, top: 0, width: larg, height: h, transform: flip, clipPath: `inset(${(1 - sub) * 100}% 0 0 0)`, opacity: 0.55, filter: `url(#${idAgua}) saturate(.55) brightness(.75) hue-rotate(-15deg) blur(1.2px)`}} />
        ) : null}
      </div>
      {sub > 0 ? (
        <>
          {/* anel de espuma na linha d'água */}
          <div style={{position: 'absolute', left: larg * 0.02, top: yw - 14, width: larg * 0.96, height: 28, borderRadius: '50%', border: `3px solid rgba(255,255,255,${0.35 + 0.15 * Math.sin(f / 6)})`, filter: 'blur(1.5px)'}} />
          {/* espuma e bolhas na boca a cada tranco */}
          {espumas.map(({d}, i) => {
            const k = d / 30;
            const r = 40 + k * 170;
            return (
              <React.Fragment key={i}>
                <div style={{position: 'absolute', left: bocaX - r + dir * 30 * k, top: yw - r * 0.45, width: 2 * r, height: r * 0.9, borderRadius: '50%', background: 'radial-gradient(circle, rgba(255,255,255,.85) 0%, rgba(255,255,255,.35) 45%, transparent 70%)', opacity: 1 - k, filter: 'blur(3px)'}} />
                {Array.from({length: 9}).map((_, j) => {
                  const a = random(`ea${idx}${i}${j}`) * Math.PI * 2;
                  const dd = (20 + random(`ed${idx}${i}${j}`) * 120) * Math.min(1, k * 2);
                  const rr = 6 + random(`er${idx}${i}${j}`) * 12;
                  return <div key={j} style={{position: 'absolute', left: bocaX + Math.cos(a) * dd + dir * 20, top: yw + Math.sin(a) * dd * 0.35, width: rr, height: rr, borderRadius: '50%', border: '2px solid rgba(255,255,255,.8)', opacity: 1 - k}} />;
                })}
              </React.Fragment>
            );
          })}
        </>
      ) : null}
    </div>
  );
};

const LupaView: React.FC<{l: Lupa}> = ({l}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const f = frame - Math.round((l.inicio ?? 0.3) * fps);
  if (f < 0) return null;
  const s = spring({frame: f, fps, config: {damping: 14, stiffness: 120}});
  const r = l.raio ?? 230;
  const [cx, cy] = px(l.pos);
  const z = l.zoom ?? 2.6;
  const linhas = l.alvo ? px(l.alvo) : null;
  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      {linhas ? (
        <svg width={W} height={H} style={{position: 'absolute', opacity: s}}>
          {[-1, 1].map((k) => (
            <line key={k} x1={cx + k * r * 0.92} y1={cy + r * 0.38} x2={linhas[0]} y2={linhas[1]} stroke={CREME} strokeWidth={3} strokeOpacity={0.8} />
          ))}
          <circle cx={linhas[0]} cy={linhas[1]} r={10} fill={CREME} />
        </svg>
      ) : null}
      <div
        style={{
          position: 'absolute',
          left: cx - r,
          top: cy - r,
          width: 2 * r,
          height: 2 * r,
          borderRadius: '50%',
          overflow: 'hidden',
          border: `6px solid ${CREME}`,
          boxShadow: '0 0 0 3px rgba(0,0,0,.25), 0 20px 50px rgba(0,0,0,.55), inset 0 0 40px rgba(0,0,0,.35)',
          transform: `scale(${s})`,
          background: 'radial-gradient(circle,#2b5f78,#0e2a38)',
        }}
      >
        {(() => {
          // largura da imagem dentro da lupa = zoom x diâmetro; o ponto "foco" (em % da imagem) fica no centro
          const iw = z * 2 * r;
          const ih = iw * (l.aspecto ?? 0.5);
          return (
            <Img
              src={staticFile(l.imagem)}
              style={{
                position: 'absolute',
                width: iw,
                height: ih,
                left: r - (l.foco[0] / 100) * iw,
                top: r - (l.foco[1] / 100) * ih,
                transform: `scale(${1 + 0.04 * Math.sin(f / 20)})`,
                transformOrigin: `${l.foco[0]}% ${l.foco[1]}%`,
              }}
            />
          );
        })()}
      </div>
    </AbsoluteFill>
  );
};

const OndasView: React.FC<{o: Ondas}> = ({o}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const f = frame - Math.round((o.inicio ?? 0) * fps);
  if (f < 0) return null;
  const [x, y] = px(o.pos);
  const per = Math.round((o.intervalo ?? 0.7) * fps);
  const cor = o.cor ?? 'rgba(255,255,255,.85)';
  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      {[0, 1, 2, 3].map((i) => {
        const fi = (f + i * Math.round(per / 4) * 1) % per;
        const k = fi / per;
        const r = 30 + k * (o.tipo === 'som' ? 420 : 260);
        if (o.tipo === 'som') {
          return (
            <svg key={i} width={W} height={H} style={{position: 'absolute', left: 0, top: 0, opacity: 1 - k}}>
              <path d={`M ${x + r * Math.cos(-0.6 + (o.direcao ?? 0))} ${y + r * Math.sin(-0.6 + (o.direcao ?? 0))} A ${r} ${r} 0 0 1 ${x + r * Math.cos(0.6 + (o.direcao ?? 0))} ${y + r * Math.sin(0.6 + (o.direcao ?? 0))}`} stroke={cor} strokeWidth={12} fill="none" strokeLinecap="round" style={{filter: `drop-shadow(0 0 10px ${cor})`}} />
            </svg>
          );
        }
        return <div key={i} style={{position: 'absolute', left: x - r, top: y - r * 0.28, width: 2 * r, height: r * 0.56, borderRadius: '50%', border: `4px solid ${cor}`, opacity: 1 - k}} />;
      })}
    </AbsoluteFill>
  );
};

const LinhaView: React.FC<{l: Linha}> = ({l}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const f = frame - Math.round((l.inicio ?? 0.4) * fps);
  if (f < 0) return null;
  const pts = l.pontos.map(px);
  let d = `M ${pts[0][0]} ${pts[0][1]}`;
  for (let i = 1; i < pts.length; i++) {
    const [x0, y0] = pts[i - 1];
    const [x1, y1] = pts[i];
    d += ` Q ${x0} ${y0} ${(x0 + x1) / 2} ${(y0 + y1) / 2}`;
  }
  d += ` T ${pts[pts.length - 1][0]} ${pts[pts.length - 1][1]}`;
  const prog = interpolate(f, [0, (l.dur ?? 1.2) * fps], [0, 1], {extrapolateRight: 'clamp', easing: Easing.inOut(Easing.ease)});
  const cor = l.cor ?? '#a6fdff';
  const pulso = 0.7 + 0.3 * Math.sin(f / 5);
  return (
    <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
      <path d={d} stroke={cor} strokeWidth={(l.espessura ?? 14) * 3} strokeOpacity={0.45 * pulso} fill="none" strokeLinecap="round" pathLength={1} strokeDasharray={`${prog} 1`} style={{filter: 'blur(6px)'}} />
      <path d={d} stroke={cor} strokeWidth={l.espessura ?? 14} fill="none" strokeLinecap="round" pathLength={1} strokeDasharray={`${prog} 1`} style={{filter: `drop-shadow(0 0 12px ${cor})`}} />
      {prog >= 1 ? <path d={d} stroke="#fff" strokeWidth={(l.espessura ?? 14) * 0.6} fill="none" strokeLinecap="round" pathLength={1} strokeDasharray="0.08 1" strokeDashoffset={-((f % 40) / 40) * 1.1 + 0.08} /> : null}
      {pts.map(([x, y], i) => (prog > i / pts.length ? <circle key={i} cx={x} cy={y} r={9 * pulso} fill="#fff" /> : null))}
    </svg>
  );
};

const SequenciaView: React.FC<{s: SequenciaTxt}> = ({s}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const f = frame - Math.round((s.inicio ?? 0.3) * fps);
  if (f < 0) return null;
  const per = Math.round((s.intervalo ?? 0.9) * fps);
  const i = Math.min(s.textos.length - 1, Math.floor(f / per));
  const fi = f - i * per;
  const pop = spring({frame: fi, fps, config: {damping: 10, stiffness: 200}});
  const [x, y] = px(s.pos ?? [50, 46]);
  return (
    <div
      style={{
        position: 'absolute',
        left: x,
        top: y,
        transform: `translate(-50%,-50%) scale(${0.6 + 0.4 * pop})`,
        fontFamily: 'Playfair',
        fontWeight: 900,
        fontSize: s.tamanho ?? 150,
        color: i === s.textos.length - 1 ? LARANJA : '#fff',
        textShadow: sombra,
        whiteSpace: 'nowrap',
        opacity: pop,
      }}
    >
      {s.textos[i]}
    </div>
  );
};

const RespingoView: React.FC<{r: Respingo}> = ({r}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const [x, y] = px(r.pos);
  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      {r.tempos.map((t, k) => {
        const d = frame - Math.round(t * fps);
        const vida = r.forte ? 34 : 26;
        if (d < 0 || d > vida) return null;
        const n = r.forte ? 44 : 18;
        const domo = r.forte ? (
          <div key={`d${k}`} style={{position: 'absolute', left: x - (120 + d * 14), top: y - (60 + d * 16) * Math.sin(Math.min(1, d / 12) * Math.PI * 0.5) * 1.6, width: 2 * (120 + d * 14), height: (60 + d * 16) * 1.2, borderRadius: '50% 50% 45% 45%', background: 'radial-gradient(ellipse at 50% 70%, rgba(255,255,255,.95) 0%, rgba(235,250,255,.7) 40%, rgba(235,250,255,0) 72%)', opacity: Math.max(0, 1 - d / vida) * 1.1, filter: 'blur(4px)'}} />
        ) : null;
        return [domo, ...Array.from({length: n}).map((_, i) => {
          const ang = -Math.PI / 2 + (random(`ra${k}${i}`) - 0.5) * (r.forte ? 2.6 : 2.2);
          const v = (r.forte ? 26 : 18) + random(`rv${k}${i}`) * (r.forte ? 34 : 22);
          const px_ = x + Math.cos(ang) * v * d;
          const py_ = y + Math.sin(ang) * v * d + 1.4 * d * d;
          const s = (r.forte ? 12 : 8) + random(`rs${k}${i}`) * (r.forte ? 26 : 14);
          return <div key={`${k}-${i}`} style={{position: 'absolute', left: px_, top: py_, width: s, height: s * 1.3, borderRadius: '50%', background: 'rgba(230,248,255,.92)', boxShadow: '0 0 6px rgba(255,255,255,.6)', opacity: 1 - d / vida}} />;
        })];
      })}
    </AbsoluteFill>
  );
};

// ---------- títulos ----------
const Titulo: React.FC<{kicker?: string; titulo?: string}> = ({kicker, titulo}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const a = spring({frame: f - 6, fps, config: {damping: 18, stiffness: 80}});
  const b = spring({frame: f - 12, fps, config: {damping: 18, stiffness: 80}});
  return (
    <div style={{position: 'absolute', top: 210, left: 60, right: 60, textAlign: 'center'}}>
      {kicker ? (
        <div style={{opacity: a, transform: `translateY(${(1 - a) * 20}px)`, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 22, fontFamily: 'InterDoc', fontWeight: 600, fontSize: 32, letterSpacing: 8, color: CREME, textTransform: 'uppercase', textShadow: sombra}}>
          <span style={{width: 70, height: 2, background: CREME, opacity: 0.8}} />
          {kicker}
          <span style={{width: 70, height: 2, background: CREME, opacity: 0.8}} />
        </div>
      ) : null}
      {titulo ? (
        <div style={{opacity: b, transform: `translateY(${(1 - b) * 30}px)`, marginTop: 14, fontFamily: 'Playfair', fontWeight: 900, fontSize: titulo.length > 18 ? 84 : 104, lineHeight: 1.16, color: '#fff', textShadow: sombra, textTransform: 'uppercase'}}>
          <Destaque texto={titulo} />
        </div>
      ) : null}
    </div>
  );
};

// ---------- legendas ----------
const Legendas: React.FC<{legendas: Legenda[]}> = ({legendas}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const atual = legendas.find((l) => t >= l.inicio && t < l.fim);
  if (!atual) return null;
  const fi = Math.round((t - atual.inicio) * fps);
  const o = interpolate(fi, [0, 4], [0, 1], {extrapolateRight: 'clamp'});
  return (
    <div style={{position: 'absolute', top: 1420, left: 70, right: 70, textAlign: 'center', opacity: o, transform: `translateY(${(1 - o) * 10}px)`, display: 'flex', flexWrap: 'wrap', justifyContent: 'center', columnGap: 18, fontFamily: 'Playfair', fontWeight: 700, fontSize: 70, lineHeight: 1.15, textShadow: sombra}}>
      {atual.palavras.map((p, i) => {
        const ativa = t >= p.inicio && t < p.fim + 0.05;
        return (
          <span key={i} style={{color: p.enfase ? LARANJA : '#fff', opacity: ativa || t > p.fim ? 1 : 0.75}}>
            {p.texto}
          </span>
        );
      })}
    </div>
  );
};

// ---------- cena ----------
const CenaView: React.FC<{c: CenaDoc; primeira: boolean; idCena: number}> = ({c, primeira, idCena}) => {
  const f = useCurrentFrame();
  const op = primeira ? 1 : interpolate(f, [0, FADE], [0, 1], {extrapolateRight: 'clamp'});
  const idAgua = `agua-${idCena}`;
  return (
    <AbsoluteFill style={{opacity: op, overflow: 'hidden'}}>
      <FiltroAgua id={idAgua} />
      <Fundo c={c} idAgua={idAgua} />
      {c.raios ? <Raios /> : null}
      {(c.sprites ?? []).map((s, i) => (
        <SpriteView key={i} s={s} idx={i} idAgua={idAgua} />
      ))}
      {(c.ondas ?? []).map((o, i) => (
        <OndasView key={i} o={o} />
      ))}
      {c.respingo ? <RespingoView r={c.respingo} /> : null}
      {c.linha ? <LinhaView l={c.linha} /> : null}
      {c.bolhas ? <Bolhas /> : null}
      {c.lupa ? <LupaView l={c.lupa} /> : null}
      <AbsoluteFill style={{background: `linear-gradient(180deg, rgba(0,0,0,${0.45 * (c.escurecer ?? 0.6)}) 0%, transparent 28%, transparent 62%, rgba(0,0,0,${0.7 * (c.escurecer ?? 0.6)}) 100%)`}} />
      {c.sequencia ? <SequenciaView s={c.sequencia} /> : null}
      <Titulo kicker={c.kicker} titulo={c.titulo} />
    </AbsoluteFill>
  );
};

export const Documentario: React.FC<DocProps> = (props) => {
  useFontes();
  const {fps} = useVideoConfig();
  return (
    <AbsoluteFill style={{background: '#000'}}>
      {props.cenas.map((c, i) => {
        const de = Math.round(c.inicio * fps);
        const dur = Math.round(c.dur * fps) + (i < props.cenas.length - 1 ? FADE : 0);
        return (
          <Sequence key={i} from={de} durationInFrames={Math.max(1, dur)}>
            <CenaView c={c} primeira={i === 0} idCena={i} />
          </Sequence>
        );
      })}
      <Legendas legendas={props.legendas ?? []} />
      {props.audio ? <Audio src={staticFile(props.audio)} /> : null}
    </AbsoluteFill>
  );
};
