import React from 'react';

// Shared card and popup markup. The existing popup controller remains the
// sole owner of open/close, keyboard handling and body scroll locking.
export function AchievementCard({ card }) {
  return <button type="button" className={'achievement ' + card.tierClass + (card.earned ? ' achievement--earned' : ' achievement--locked')}
    data-achievement="" data-ach-title={card.title + (card.step ? ' · ' + card.step : '')}
    data-ach-icon={card.icon} data-ach-desc={card.description} data-ach-tier={card.tier}
    data-ach-earned={card.earned ? '1' : '0'} data-ach-date={card.date || undefined}
    data-ach-percent={card.percent ?? undefined} data-ach-holders={card.percent == null ? card.holders : undefined}>
    <span className="achievement-icon">{card.icon}</span>
    <span className="achievement-title">{card.title}</span>
    {card.step && <span className="achievement-sub">{card.step}</span>}
  </button>;
}

export function AchievementPopup() {
  return <div className="achievement-popup-backdrop" data-achievement-popup="" hidden>
    <div className="achievement-popup" role="dialog" aria-modal="true">
      <button type="button" className="achievement-popup-close" aria-label="Закрыть" data-ach-close="">×</button>
      {['icon', 'title', 'tier', 'desc', 'meta', 'date'].map(name =>
        <div key={name} className={'achievement-popup-' + name} {...{['data-ach-popup-' + name]: ''}} />)}
    </div>
  </div>;
}
