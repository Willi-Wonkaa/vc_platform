import React, { useEffect, useRef } from 'react';

export function AchievementCard({ card, onOpen }) {
  return <button type="button" className={'achievement ' + card.tierClass + (card.earned ? ' achievement--earned' : ' achievement--locked')}
    aria-haspopup="dialog" onClick={()=>onOpen(card)}>
    <span className="achievement-icon">{card.icon}</span>
    <span className="achievement-title">{card.title}</span>
    {card.step && <span className="achievement-sub">{card.step}</span>}
  </button>;
}

// No document listener survives the React root; restore the prior scroll lock
// and keyboard focus, including when soft navigation unmounts the popup.
export function AchievementPopup({ card, onClose }) {
  const close=useRef(null);
  const open=!!card;
  useEffect(()=>{
    if(!open)return;
    const focused=document.activeElement;
    const overflow=document.body.style.overflow;
    document.body.style.overflow='hidden';
    close.current?.focus();
    function key(event){if(event.key==='Escape'){event.preventDefault();onClose();}}
    document.addEventListener('keydown',key);
    return ()=>{
      document.removeEventListener('keydown',key);
      document.body.style.overflow=overflow;
      if(focused?.isConnected)focused.focus();
    };
  },[open,onClose]);
  const meta=card?.percent!=null&&card.percent!==''?'Есть у '+card.percent+'% волонтёров':
    card?.holders!=null&&card.holders!==''?'Получили: '+card.holders:'';
  return <div className="achievement-popup-backdrop" hidden={!open} onClick={event=>{if(event.target===event.currentTarget)onClose();}}>
    <div className="achievement-popup" role="dialog" aria-modal="true" aria-label={card?.title}>
      <button ref={close} type="button" className="achievement-popup-close" aria-label="Закрыть" onClick={onClose}>×</button>
      <div className="achievement-popup-icon">{card?.icon||'🏅'}</div>
      <div className="achievement-popup-title">{card?.title}{card?.step?' · '+card.step:''}</div>
      <div className="achievement-popup-tier" style={{display:card?.tier?'':'none'}}>{card?.tier}</div>
      <div className="achievement-popup-desc">{card?.description}</div>
      <div className="achievement-popup-meta" style={{display:meta?'':'none'}}>{meta}</div>
      <div className="achievement-popup-date" style={{display:card?.earned&&card.date?'':'none'}}>{card?.earned&&card.date?'Получено '+card.date:''}</div>
    </div>
  </div>;
}
