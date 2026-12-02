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
} from 'remotion';
import type {Cena, Legenda, MemeProps, Mensagem, Personagem} from './tipos';

const W = 1080;
const H = 1920;

// ---------- fontes ----------
const useFontes = () => {
  const [handle] = useState(() => delayRender('fontes'));
  useEffect(() => {
    const fs = [
      new FontFace('Anton', `url(${staticFile('fonts/Anton.woff2')})`),
      new FontFace('Bangers', `url(${staticFile('fonts/Bangers.woff2')})`),
    ];
    Promise.all(fs.map((f) => f.load()))
      .then((ok) => {
        ok.forEach((f) => document.fonts.add(f));
        continueRender(handle);
      })
      .catch(() => continueRender(handle));
  }, [handle]);
};

const contorno = (px: number, cor = '#000') =>
  `${px}px 0 ${cor}, -${px}px 0 ${cor}, 0 ${px}px ${cor}, 0 -${px}px ${cor}, ${px}px ${px}px ${cor}, -${px}px -${px}px ${cor}, ${px}px -${px}px ${cor}, -${px}px ${px}px ${cor}, 0 ${px * 2}px 0 rgba(0,0,0,.35)`;

// ---------- fundos ----------
const FUNDOS: Record<string, {bg: string; deco?: string[]}> = {
  quarto: {bg: 'linear-gradient(180deg,#f6d6a8 0%,#e8b07a 62%,#8a5a3b 62%,#6b4429 100%)', deco: ['🛏️', '🪟', '🖼️']},
  cidade: {bg: 'linear-gradient(180deg,#7fc8ff 0%,#bfe6ff 55%,#555 55%,#333 100%)', deco: ['🏢', '🏬', '🏢', '🚕']},
  shopping: {bg: 'linear-gradient(180deg,#ffe0f0 0%,#ffc2e2 60%,#e9e9e9 60%,#cfcfcf 100%)', deco: ['🛍️', '🏬', '👗', '👟']},
  escritorio: {bg: 'linear-gradient(180deg,#dfe7ef 0%,#c4d3e0 60%,#7a6a58 60%,#5b4d3f 100%)', deco: ['💻', '🗂️', '☕']},
  cozinha: {bg: 'linear-gradient(180deg,#fff3c4 0%,#ffe08a 58%,#d9d9d9 58%,#a8a8a8 100%)', deco: ['🍳', '🧂', '🥘']},
  rua: {bg: 'linear-gradient(180deg,#9ad0ff 0%,#d9f0ff 55%,#6d6d6d 55%,#4a4a4a 100%)', deco: ['🌳', '🚗', '🏠']},
  noite: {bg: 'linear-gradient(180deg,#0b1030 0%,#27215a 60%,#141414 60%,#000 100%)', deco: ['🌙', '⭐', '🏙️']},
  banco: {bg: 'linear-gradient(180deg,#e6f4ea 0%,#c3e6cb 60%,#2f5d3a 60%,#1e3d26 100%)', deco: ['🏦', '💳', '📉']},
  praia: {bg: 'linear-gradient(180deg,#6ec9ff 0%,#bdeaff 50%,#2aa1d6 50%,#2aa1d6 62%,#f5d998 62%,#e9c473 100%)', deco: ['🌴', '☀️', '⛱️']},
  fazenda: {bg: 'linear-gradient(180deg,#8fd3ff 0%,#d4f1ff 55%,#7cc35b 55%,#4f8f35 100%)', deco: ['🌾', '🚜', '🐄', '🌳']},
  churrasco: {bg: 'linear-gradient(180deg,#ffb36b 0%,#ff8a3d 55%,#6b3b1f 55%,#3d2112 100%)', deco: ['🔥', '🍖', '🥩']},
  vermelho: {bg: 'radial-gradient(circle at 50% 45%,#ff4d4d 0%,#a00000 70%,#400000 100%)'},
  azul: {bg: 'radial-gradient(circle at 50% 45%,#4da3ff 0%,#0050b3 70%,#001a40 100%)'},
  amarelo: {bg: 'radial-gradient(circle at 50% 45%,#fff36b 0%,#ffc400 70%,#b37700 100%)'},
  roxo: {bg: 'radial-gradient(circle at 50% 45%,#c77dff 0%,#7b2cbf 70%,#240046 100%)'},
  verde: {bg: 'radial-gradient(circle at 50% 45%,#7dff9b 0%,#14a44d 70%,#053b1a 100%)'},
  preto: {bg: '#0a0a0a'},
  branco: {bg: '#f4f4f4'},
  estudio: {bg: 'linear-gradient(180deg,#0d2a5c 0%,#163f85 60%,#0a1a3a 100%)', deco: []},
};

const Fundo: React.FC<{cena: Cena}> = ({cena}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = FUNDOS[cena.fundo];
  const bg = p ? p.bg : cena.fundo || '#222';
  const deco = p?.deco ?? [];
  const total = cena.dur * fps;
  return (
    <AbsoluteFill style={{background: bg}}>
      {cena.imagem ? (
        <Img
          src={staticFile(cena.imagem)}
          style={{
            width: '100%',
            height: '100%',
            objectFit: 'cover',
            transform: `scale(${interpolate(f, [0, total], [1.05, 1.18])})`,
          }}
        />
      ) : null}
      {deco.map((e, i) => {
        const x = [12, 78, 45, 88, 25][i % 5];
        const y = [18, 22, 38, 44, 8][i % 5] + (i > 2 ? 0 : 0);
        return (
          <div
            key={i}
            style={{
              position: 'absolute',
              left: `${x}%`,
              top: `${y}%`,
              fontSize: 170,
              opacity: 0.55,
              transform: `translate(-50%,-50%) rotate(${Math.sin((f + i * 20) / 25) * 4}deg)`,
              filter: 'blur(1px)',
            }}
          >
            {e}
          </div>
        );
      })}
      {/* vinheta */}
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at center, transparent 55%, rgba(0,0,0,.45) 100%)'}} />
    </AbsoluteFill>
  );
};

// ---------- personagens ----------
const POS: Record<string, [number, number]> = {
  esquerda: [27, 50],
  centro: [50, 48],
  direita: [73, 50],
  topo: [50, 28],
  baixo: [50, 66],
};

const Boneco: React.FC<{p: Personagem; idx: number}> = ({p, idx}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const f = frame - Math.round((p.atraso ?? 0) * fps);
  if (f < 0) return null;
  const [x, y] = Array.isArray(p.pos) ? p.pos : POS[p.pos ?? 'centro'] ?? POS.centro;
  const tam = p.tamanho ?? 380;
  const entrada = spring({frame: f, fps, config: {damping: 11, stiffness: 160}});
  let tx = 0, ty = 0, rot = 0, sc = 1;
  switch (p.anim ?? 'pular') {
    case 'pular':
      ty = -Math.abs(Math.sin(f / 5)) * 40;
      sc = 0.6 + 0.4 * entrada;
      break;
    case 'tremer':
      tx = (random(`tx${idx}${f}`) - 0.5) * 30;
      ty = (random(`ty${idx}${f}`) - 0.5) * 30;
      sc = 0.6 + 0.4 * entrada;
      break;
    case 'girar':
      rot = f * 12;
      sc = entrada;
      break;
    case 'pulsar':
      sc = (0.6 + 0.4 * entrada) * (1 + Math.sin(f / 3) * 0.08);
      break;
    case 'flutuar':
      ty = Math.sin(f / 12) * 30;
      rot = Math.sin(f / 18) * 6;
      sc = 0.6 + 0.4 * entrada;
      break;
    case 'entrar_esquerda':
      tx = interpolate(entrada, [0, 1], [-900, 0]);
      break;
    case 'entrar_direita':
      tx = interpolate(entrada, [0, 1], [900, 0]);
      break;
    case 'cair':
      ty = interpolate(entrada, [0, 1], [-1400, 0]);
      break;
    case 'crescer':
      sc = interpolate(f, [0, 20], [0.2, 1.3], {extrapolateRight: 'clamp'});
      break;
    case 'balancar':
      rot = Math.sin(f / 6) * 15;
      sc = 0.6 + 0.4 * entrada;
      break;
    default:
      sc = 1;
  }
  return (
    <div
      style={{
        position: 'absolute',
        left: `${x}%`,
        top: `${y}%`,
        transform: `translate(-50%,-50%) translate(${tx}px,${ty}px) rotate(${rot}deg) scale(${sc})`,
      }}
    >
      {p.balao ? (
        <div
          style={{
            position: 'absolute',
            bottom: '100%',
            marginBottom: 10,
            zIndex: 2,
            left: '50%',
            transform: `translateX(${x > 60 ? -82 : x < 40 ? -18 : -50}%) scale(${spring({frame: f - 6, fps, config: {damping: 12}})})`,
            transformOrigin: x > 60 ? '82% 100%' : x < 40 ? '18% 100%' : '50% 100%',
            textAlign: 'center',
            width: 'max-content',
            background: '#fff',
            color: '#111',
            fontFamily: 'Bangers, sans-serif',
            fontSize: 64,
            letterSpacing: 1,
            padding: '18px 34px',
            borderRadius: 40,
            border: '6px solid #111',
            maxWidth: 560,
            lineHeight: 1.05,
          }}
        >
          {p.balao}
        </div>
      ) : null}
      <div style={{fontSize: tam, lineHeight: 1, transform: p.espelhar ? 'scaleX(-1)' : undefined, filter: 'drop-shadow(0 25px 18px rgba(0,0,0,.45))'}}>
        {p.emoji}
      </div>
    </div>
  );
};

// ---------- partículas ----------
const Chuva: React.FC<{emojis: string}> = ({emojis}) => {
  const f = useCurrentFrame();
  const lista = Array.from(new Intl.Segmenter('pt', {granularity: 'grapheme'}).segment(emojis), (x) => x.segment);
  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      {Array.from({length: 26}).map((_, i) => {
        const vel = 9 + random(`v${i}`) * 14;
        const y = ((random(`y${i}`) * H + f * vel) % (H + 300)) - 200;
        const x = random(`x${i}`) * W;
        return (
          <div key={i} style={{position: 'absolute', left: x, top: y, fontSize: 70 + random(`s${i}`) * 70, transform: `rotate(${f * (random(`r${i}`) * 8 - 4)}deg)`}}>
            {lista[i % lista.length]}
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

// ---------- estilos especiais ----------
const TextoGrande: React.FC<{texto: string; topo?: boolean; abaixo?: boolean}> = ({texto, topo, abaixo}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = spring({frame: f, fps, config: {damping: 9, stiffness: 200}});
  return (
    <div
      style={{
        position: 'absolute',
        top: topo ? 150 : abaixo ? '29%' : '18%',
        width: '100%',
        textAlign: 'center',
        padding: '0 60px',
        fontFamily: 'Bangers, sans-serif',
        fontSize: texto.length > 22 ? 100 : 140,
        lineHeight: 1.05,
        color: '#fff',
        letterSpacing: 3,
        textShadow: contorno(7),
        transform: `scale(${s}) rotate(${Math.sin(f / 10) * 1.5}deg)`,
      }}
    >
      {texto}
    </div>
  );
};

const Noticia: React.FC<{manchete?: string}> = ({manchete}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const entra = spring({frame: f, fps, config: {damping: 14}});
  const pisca = Math.floor(f / 15) % 2 === 0;
  return (
    <AbsoluteFill>
      <div style={{position: 'absolute', top: 90, left: 50, display: 'flex', gap: 16, alignItems: 'center'}}>
        <div style={{background: '#e00', color: '#fff', fontFamily: 'Anton', fontSize: 52, padding: '6px 22px', borderRadius: 8}}>
          {pisca ? '●' : '○'} AO VIVO
        </div>
      </div>
      <div style={{position: 'absolute', bottom: 150, left: 0, right: 0, transform: `translateX(${interpolate(entra, [0, 1], [-1100, 0])}px)`}}>
        <div style={{background: '#ffd400', color: '#000', fontFamily: 'Anton', fontSize: 64, padding: '8px 40px', display: 'inline-block'}}>
          URGENTE
        </div>
        <div style={{background: '#c00', color: '#fff', fontFamily: 'Anton', fontSize: 66, lineHeight: 1.1, padding: '20px 40px', textTransform: 'uppercase'}}>
          {manchete ?? ''}
        </div>
      </div>
      <div style={{position: 'absolute', bottom: 70, height: 70, width: '100%', background: '#111', overflow: 'hidden'}}>
        <div style={{whiteSpace: 'nowrap', color: '#fff', fontFamily: 'Anton', fontSize: 44, lineHeight: '70px', transform: `translateX(${1080 - f * 9}px)`}}>
          {`${(manchete ?? '').toUpperCase()}  •  PLANTÃO DO MEME  •  ${(manchete ?? '').toUpperCase()}  •  INFORMAÇÕES A QUALQUER MOMENTO`}
        </div>
      </div>
    </AbsoluteFill>
  );
};

const Chat: React.FC<{msgs: Mensagem[]; dur: number}> = ({msgs, dur}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const passo = (dur * fps * 0.85) / Math.max(1, msgs.length);
  return (
    <AbsoluteFill style={{background: '#0b141a', padding: '330px 50px 0'}}>
      <div style={{position: 'absolute', top: 0, left: 0, right: 0, height: 270, paddingTop: 120, background: '#202c33', color: '#e9edef', fontFamily: 'sans-serif', fontSize: 48, display: 'flex', alignItems: 'center', paddingLeft: 50, fontWeight: 700}}>
        ← {msgs.find((m) => m.de === 'outro')?.nome ?? 'Contato'}
      </div>
      {msgs.map((m, i) => {
        const fi = f - i * passo;
        if (fi < 0) return null;
        const s = spring({frame: fi, fps, config: {damping: 12, stiffness: 180}});
        const eu = m.de === 'eu';
        return (
          <div key={i} style={{display: 'flex', justifyContent: eu ? 'flex-end' : 'flex-start', marginBottom: 26}}>
            <div
              style={{
                background: eu ? '#005c4b' : '#202c33',
                color: '#e9edef',
                fontFamily: 'sans-serif',
                fontSize: 54,
                padding: '22px 32px',
                borderRadius: 26,
                maxWidth: 800,
                transform: `scale(${s})`,
                transformOrigin: eu ? 'right' : 'left',
              }}
            >
              {m.texto}
            </div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

// ---------- câmera e transições ----------
const cameraTransform = (cena: Cena, f: number, fps: number) => {
  const total = cena.dur * fps;
  const p = f / Math.max(1, total);
  switch (cena.camera) {
    case 'zoom_in':
      return `scale(${1 + 0.18 * p})`;
    case 'zoom_out':
      return `scale(${1.2 - 0.18 * p})`;
    case 'punch': {
      const s = spring({frame: f, fps, config: {damping: 8, stiffness: 300}});
      return `scale(${1.35 - 0.25 * s})`;
    }
    case 'tremer':
      return `translate(${(random(`cx${f}`) - 0.5) * 36}px,${(random(`cy${f}`) - 0.5) * 36}px) scale(1.06)`;
    case 'pan_esquerda':
      return `scale(1.15) translateX(${interpolate(p, [0, 1], [60, -60])}px)`;
    case 'pan_direita':
      return `scale(1.15) translateX(${interpolate(p, [0, 1], [-60, 60])}px)`;
    case 'girar':
      return `scale(${1.1 + 0.05 * p}) rotate(${interpolate(p, [0, 1], [-3, 3])}deg)`;
    default:
      return 'none';
  }
};

const Transicao: React.FC<{tipo: Cena['transicao']}> = ({tipo}) => {
  const f = useCurrentFrame();
  if (tipo === 'corte') return null;
  if (tipo === 'flash') {
    const o = interpolate(f, [0, 6], [1, 0], {extrapolateRight: 'clamp'});
    return <AbsoluteFill style={{background: '#fff', opacity: o}} />;
  }
  if (tipo === 'glitch' && f < 8) {
    return (
      <AbsoluteFill style={{mixBlendMode: 'screen'}}>
        {Array.from({length: 7}).map((_, i) => (
          <div key={i} style={{position: 'absolute', left: 0, right: 0, top: random(`g${i}${f}`) * H, height: 30 + random(`h${i}${f}`) * 120, background: ['#f0f', '#0ff', '#ff0'][i % 3], opacity: 0.7, transform: `translateX(${(random(`gx${i}${f}`) - 0.5) * 300}px)`}} />
        ))}
      </AbsoluteFill>
    );
  }
  return null;
};

const transicaoTransform = (tipo: Cena['transicao'], f: number) => {
  if (tipo === 'whip') {
    const x = interpolate(f, [0, 7], [W * 0.9, 0], {extrapolateRight: 'clamp'});
    return {transform: `translateX(${x}px)`, filter: f < 7 ? `blur(${interpolate(f, [0, 7], [30, 0])}px)` : undefined};
  }
  if (tipo === 'zoom') {
    const s = interpolate(f, [0, 8], [2.2, 1], {extrapolateRight: 'clamp'});
    return {transform: `scale(${s})`, filter: f < 8 ? `blur(${interpolate(f, [0, 8], [20, 0])}px)` : undefined};
  }
  return {};
};

const CenaView: React.FC<{cena: Cena}> = ({cena}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const tr = transicaoTransform(cena.transicao, f);
  const choque = cena.estilo === 'choque';
  return (
    <AbsoluteFill style={{...tr, overflow: 'hidden'}}>
      <AbsoluteFill style={{transform: cameraTransform(cena, f, fps)}}>
        {cena.estilo === 'chat' ? (
          <Chat msgs={cena.mensagens ?? []} dur={cena.dur} />
        ) : (
          <>
            <Fundo cena={cena} />
            {cena.personagens.map((p, i) => (
              <Boneco key={i} p={p} idx={i} />
            ))}
          </>
        )}
        {cena.particulas ? <Chuva emojis={cena.particulas} /> : null}
      </AbsoluteFill>
      {choque ? (
        <AbsoluteFill style={{background: 'radial-gradient(ellipse at center, transparent 35%, rgba(200,0,0,.55) 100%)', opacity: 0.6 + 0.4 * Math.sin(f / 2)}} />
      ) : null}
      {cena.estilo === 'noticia' ? <Noticia manchete={cena.manchete} /> : null}
      {cena.estilo === 'pov' ? <TextoGrande texto={`POV: ${cena.topo ?? ''}`} topo /> : cena.topo ? <TextoGrande texto={cena.topo} topo /> : null}
      {cena.texto_tela ? <TextoGrande texto={cena.texto_tela} abaixo={Boolean(cena.topo) || cena.estilo === 'pov'} /> : null}
      <Transicao tipo={cena.transicao} />
    </AbsoluteFill>
  );
};

// ---------- legendas ----------
const CORES = {amarelo: '#ffe600', branco: '#ffffff', verde: '#3dff6e'};

const Legendas: React.FC<{legendas: Legenda[]; destaque: string}> = ({legendas, destaque}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const atual = legendas.find((l) => t >= l.inicio && t < l.fim);
  if (!atual) return null;
  const fi = Math.round((t - atual.inicio) * fps);
  const pop = spring({frame: fi, fps, config: {damping: 10, stiffness: 260}});
  return (
    <div
      style={{
        position: 'absolute',
        top: 1180,
        left: 50,
        right: 50,
        textAlign: 'center',
        fontFamily: 'Anton, sans-serif',
        fontSize: 108,
        lineHeight: 1.12,
        textTransform: 'uppercase',
        display: 'flex',
        flexWrap: 'wrap',
        justifyContent: 'center',
        columnGap: 56,
        transform: `scale(${0.7 + 0.3 * pop})`,
      }}
    >
      {atual.palavras.map((p, i) => {
        const ativa = t >= p.inicio && t < p.fim + 0.05;
        const cor = p.enfase ? '#ff3b3b' : ativa ? destaque : '#fff';
        return (
          <span
            key={i}
            style={{
              display: 'inline-block',
              color: cor,
              textShadow: contorno(6),
              transform: ativa ? 'scale(1.08) rotate(-2deg)' : 'scale(1)',
            }}
          >
            {p.texto}
          </span>
        );
      })}
    </div>
  );
};

// ---------- composição ----------
export const Meme: React.FC<MemeProps> = (props) => {
  useFontes();
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  // punch zoom global nas palavras enfatizadas
  let punch = 1;
  for (const e of props.enfases ?? []) {
    const d = frame - Math.round(e * fps);
    if (d >= 0 && d < 12) punch = Math.max(punch, 1 + 0.12 * Math.exp(-d / 3.5));
  }
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <AbsoluteFill style={{transform: `scale(${punch})`}}>
        {props.cenas.map((c, i) => (
          <Sequence key={i} from={Math.round(c.inicio * fps)} durationInFrames={Math.max(1, Math.round(c.dur * fps))}>
            <CenaView cena={c} />
          </Sequence>
        ))}
      </AbsoluteFill>
      <Legendas legendas={props.legendas ?? []} destaque={CORES[props.estiloLegenda ?? 'amarelo']} />
      {props.audio ? <Audio src={staticFile(props.audio)} /> : null}
    </AbsoluteFill>
  );
};
