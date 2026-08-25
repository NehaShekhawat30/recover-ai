import React from 'react';
import { theme } from '../../theme';

export const IsoServer: React.FC<{
  size?: number;
  height?: number;
  color?: string;
  style?: React.CSSProperties;
}> = ({ size = 150, height = 40, color = theme.colors.primary, style }) => {
  return (
    <div
      style={{
        width: size,
        height: size,
        position: 'relative',
        transformStyle: 'preserve-3d',
        ...style,
      }}
    >
      {/* Top face */}
      <div
        style={{
          position: 'absolute',
          width: size,
          height: size,
          backgroundColor: theme.colors.surface,
          border: `2px solid ${color}`,
          transform: `translateZ(${height}px)`,
        }}
      />
      {/* Front-left face */}
      <div
        style={{
          position: 'absolute',
          width: size,
          height: height,
          backgroundColor: theme.colors.surfaceLeft,
          border: `2px solid ${color}`,
          borderTop: 'none',
          transformOrigin: 'top left',
          transform: `rotateX(-90deg) translateY(-${height}px)`,
        }}
      />
      {/* Front-right face */}
      <div
        style={{
          position: 'absolute',
          width: size,
          height: height,
          backgroundColor: theme.colors.surfaceRight,
          border: `2px solid ${color}`,
          borderTop: 'none',
          transformOrigin: 'top left',
          transform: `rotateY(90deg) rotateZ(-90deg) translateX(-${size}px) translateY(-${size}px)`,
        }}
      />
    </div>
  );
};
