import React from 'react';

// Server supplies counts and percentage: never recalculate domain aggregates.
export function RecruitmentMeter({ approved, needed, percent, displayPercent, allowOver = false, children, className = '' }) {
  const overflow = allowOver && percent > 100;
  return (
    <div className={('recruit-cell ' + className).trim()}>
      {children}
      <div className="recruit-bar" style={{ width: 70 }}>
        <span className={'recruit-bar-fill' + (overflow ? ' recruit-bar-fill--over' : '')}
          style={{ width: Math.min(100, Math.max(0, percent)) + '%', '--pct': percent }} />
      </div>
      <span className={'recruit-pct' + (overflow ? ' recruit-pct--over' : '')} style={{ '--pct': percent }}>{approved}/{needed} · {displayPercent}%</span>
    </div>
  );
}
