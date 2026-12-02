// Formato das props geradas por tools/build.py (não editar à mão).
export type Personagem = {
  emoji: string;
  pos?: 'esquerda' | 'centro' | 'direita' | 'topo' | 'baixo' | [number, number];
  tamanho?: number; // px (padrão 380)
  anim?: 'nenhuma' | 'pular' | 'tremer' | 'girar' | 'pulsar' | 'flutuar' | 'entrar_esquerda' | 'entrar_direita' | 'cair' | 'crescer' | 'balancar';
  atraso?: number; // segundos após o início da cena
  espelhar?: boolean;
  balao?: string; // balão de fala
};

export type Mensagem = {de: 'eu' | 'outro'; texto: string; nome?: string};

export type Cena = {
  inicio: number; // s
  dur: number; // s
  estilo: 'normal' | 'noticia' | 'pov' | 'choque' | 'chat' | 'texto';
  fundo: string; // preset ou cor CSS ou gradiente
  imagem?: string; // caminho dentro de public/
  personagens: Personagem[];
  texto_tela?: string;
  topo?: string;
  manchete?: string;
  particulas?: string;
  mensagens?: Mensagem[];
  camera: 'nenhuma' | 'zoom_in' | 'zoom_out' | 'punch' | 'tremer' | 'pan_esquerda' | 'pan_direita' | 'girar';
  transicao: 'corte' | 'flash' | 'whip' | 'glitch' | 'zoom';
};

export type Palavra = {texto: string; inicio: number; fim: number; enfase: boolean};
export type Legenda = {inicio: number; fim: number; palavras: Palavra[]};

export type MemeProps = {
  durSeg: number;
  audio?: string;
  cenas: Cena[];
  legendas: Legenda[];
  enfases: number[]; // instantes (s) para "punch zoom"
  estiloLegenda?: 'amarelo' | 'branco' | 'verde';
};
