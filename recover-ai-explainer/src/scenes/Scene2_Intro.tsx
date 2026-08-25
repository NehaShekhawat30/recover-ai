import React from 'react';
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { theme } from '../theme';
import { IsoContainer } from '../components/isometric/IsoContainer';
import { IsoServer } from '../components/isometric/IsoServer';

export const Scene2_Intro: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // Animate the servers assembling
  const assembleProgress = spring({
    frame,
    fps,
    config: { damping: 14, stiffness: 100 },
  });

  const titleOpacity = interpolate(frame, [15, 30], [0, 1], { extrapolateRight: 'clamp' });
  const titleY = interpolate(frame, [15, 30], [20, 0], { extrapolateRight: 'clamp' });

  return (
    <AbsoluteFill style={{ backgroundColor: theme.colors.background }}>
      <IsoContainer>
        {/* Base Platform */}
        <IsoServer
          size={300}
          height={20}
          color={theme.colors.neutral}
          style={{
            transform: `translateZ(${-50}px) scale(${interpolate(assembleProgress, [0, 1], [0.8, 1])})`,
            opacity: interpolate(assembleProgress, [0, 1], [0, 1]),
          }}
        />

        {/* Server Stack */}
        <IsoServer
          size={120}
          height={60}
          color={theme.colors.primary}
          style={{
            transform: `translate(40px, 40px) translateZ(${interpolate(assembleProgress, [0, 1], [200, 20])}px)`,
          }}
        />
        
        <IsoServer
          size={120}
          height={60}
          color={theme.colors.primary}
          style={{
            transform: `translate(140px, 140px) translateZ(${interpolate(assembleProgress, [0, 1], [300, 20])}px)`,
          }}
        />
      </IsoContainer>

      {/* Typography layer (non-isometric) */}
      <div
        style={{
          position: 'absolute',
          bottom: '100px',
          left: '100px',
          opacity: titleOpacity,
          transform: `translateY(${titleY}px)`,
        }}
      >
        <h1 style={{ ...theme.typography.title, margin: 0, color: theme.colors.primary }}>
          RecoverAI
        </h1>
        <p style={{ ...theme.typography.subtitle, margin: '10px 0 0 0' }}>
          Autonomous Failed-Subscription Recovery.
        </p>
        <p style={{ ...theme.typography.body, color: theme.colors.neutral, marginTop: '20px' }}>
          Every money action: explainable, bounded, gated.
        </p>
      </div>
    </AbsoluteFill>
  );
};
