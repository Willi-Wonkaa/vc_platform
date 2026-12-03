import React from 'react';

// Server supplies counts and percentage: never recalculate domain aggregates.
export function RecruitmentMeter({ approved, needed, percent, displayPercent, allowOver = false }) {
  return (
    <div className="recruit-cell">
      <div className="recruit-bar" style={{ width: 70 }}>
        <span className={'recruit-bar-fill' + (allowOver && percent > 100 ? ' recruit-bar-fill--over' : '')}
          style={{ width: Math.min(100, Math.max(0, percent)) + '%', '--pct': percent }} />
      </div>
      <span className="recruit-pct" style={{ '--pct': percent }}>{approved}/{needed} · {displayPercent}%</span>
    </div>
  );
}
