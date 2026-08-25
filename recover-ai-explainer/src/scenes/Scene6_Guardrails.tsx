import React from 'react';
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { theme } from '../theme';
import { IsoContainer } from '../components/isometric/IsoContainer';

export const Scene6_Guardrails: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // Animate shield components
  const entryProgress = spring({ frame, fps, config: { damping: 12 } });
  
  // Sequence guardrail checks
  const check1 = spring({ frame: frame - 20, fps });
  const check2 = spring({ frame: frame - 35, fps });
  const check3 = spring({ frame: frame - 50, fps });
  const check4 = spring({ frame: frame - 65, fps });

  const renderCheck = (label: string, checkValue: number, yOffset: number) => {
    const isPassed = checkValue > 0.5;
    return (
      <div
        style={{
          position: 'absolute',
          transform: `translateY(${yOffset}px) translateZ(${interpolate(checkValue, [0, 1], [-20, 0])}px)`,
          opacity: interpolate(checkValue, [0, 1], [0, 1]),
          display: 'flex',
          alignItems: 'center',
          gap: '10px',
          backgroundColor: theme.colors.surface,
          padding: '10px 20px',
          border: `2px solid ${isPassed ? theme.colors.success : theme.colors.neutral}`,
          borderRadius: '8px',
          boxShadow: '0 10px 30px rgba(0,0,0,0.1)',
        }}
      >
        <div
          style={{
            width: '20px',
            height: '20px',
            borderRadius: '50%',
            backgroundColor: isPassed ? theme.colors.success : theme.colors.neutral,
          }}
        />
        <span style={{ fontSize: '24px', fontWeight: 600 }}>{label}</span>
      </div>
    );
  };

  return (
    <AbsoluteFill style={{ backgroundColor: theme.colors.background }}>
      <IsoContainer>
        {/* Main Gate Structure */}
        <div
          style={{
            width: 400,
            height: 400,
            border: `4px dashed ${theme.colors.neutral}`,
            position: 'relative',
            opacity: interpolate(entryProgress, [0, 1], [0, 1]),
            transform: `scale(${interpolate(entryProgress, [0, 1], [0.8, 1])})`,
          }}
        >
          {/* Action token waiting at the gate */}
          <div
            style={{
              position: 'absolute',
              top: '50%',
              left: '-100px',
              width: '60px',
              height: '60px',
              backgroundColor: theme.colors.primary,
              borderRadius: '50%',
              transform: `translateY(-50%) translateZ(30px) translateX(${interpolate(check4, [0, 1], [0, 200])}px)`,
              boxShadow: '0 20px 40px rgba(99, 91, 255, 0.4)',
            }}
          />
          
          {/* Gate Barrier */}
          <div
            style={{
              position: 'absolute',
              top: '10%',
              left: '50%',
              width: '20px',
              height: '80%',
              backgroundColor: theme.colors.neutral,
              transform: `translateX(-50%) translateZ(${interpolate(check4, [0, 1], [0, 150])}px)`,
            }}
          />
        </div>
      </IsoContainer>

      {/* 2D Overlay for Guardrails */}
      <div style={{ position: 'absolute', right: '100px', top: '200px', display: 'flex', flexDirection: 'column', gap: '20px' }}>
        {renderCheck('9 AM - 9 PM Bounds', check1, 0)}
        {renderCheck('Cooldown (Max 3/week)', check2, 0)}
        {renderCheck('Opt-out Check', check3, 0)}
        {renderCheck('MRR > ₹5,000', check4, 0)}
      </div>

      <div style={{ position: 'absolute', bottom: '100px', left: '100px' }}>
        <h2 style={{ ...theme.typography.title, color: theme.colors.text }}>The Final Authority</h2>
        <p style={{ ...theme.typography.subtitle }}>Hard-coded guardrails prevent any rogue actions.</p>
      </div>
    </AbsoluteFill>
  );
};
