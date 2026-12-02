import React from 'react';
import {Composition} from 'remotion';
import {Meme} from './Meme';
import {Documentario, type DocProps} from './Documentario';
import type {MemeProps} from './tipos';
import exemplo from './exemplo.json';

export const FPS = 30;

export const Root: React.FC = () => (
  <>
  <Composition
    id="Documentario"
    component={Documentario as unknown as React.FC<Record<string, unknown>>}
    width={1080}
    height={1920}
    fps={FPS}
    durationInFrames={300}
    defaultProps={{durSeg: 3, cenas: [{inicio: 0, dur: 3, kicker: 'você sabia', titulo: 'Estilo *documentário*', raios: true, bolhas: true}], legendas: []} as unknown as Record<string, unknown>}
    calculateMetadata={({props}) => ({
      durationInFrames: Math.max(30, Math.ceil(((props as unknown as DocProps).durSeg || 10) * FPS)),
    })}
  />
  <Composition
    id="Meme"
    component={Meme as unknown as React.FC<Record<string, unknown>>}
    width={1080}
    height={1920}
    fps={FPS}
    durationInFrames={300}
    defaultProps={exemplo as unknown as Record<string, unknown>}
    calculateMetadata={({props}) => ({
      durationInFrames: Math.max(30, Math.ceil(((props as unknown as MemeProps).durSeg || 10) * FPS)),
    })}
  />
  </>
);
