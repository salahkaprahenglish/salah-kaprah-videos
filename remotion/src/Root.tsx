import React from 'react';
import {Composition} from 'remotion';
import {Video, VideoProps} from './Video';

const meta = ({props}: {props: VideoProps}) => ({
  durationInFrames: Math.max(1, props.total || 30),
  width: props.width || 1080,
  height: props.height || 1920,
  fps: props.fps || 30,
});

export const Root: React.FC = () => (
  <Composition
    id="Video"
    component={Video}
    durationInFrames={30}
    fps={30}
    width={1080}
    height={1920}
    defaultProps={{scenes: [], total: 30, width: 1080, height: 1920, fps: 30, theme: 'cream', series: ''} as VideoProps}
    calculateMetadata={meta as any}
  />
);
