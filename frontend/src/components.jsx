import React from 'react';

// Keep Django's canonical button/modal and table contracts during migration.
export function Action({ href, children, secondary = false, modalTitle, external = false }) {
  return (
    <a href={href} className={secondary ? 'btn secondary' : 'btn'}
       {...(modalTitle ? { 'data-modal': '', 'data-modal-title': modalTitle } : {})}
       {...(external ? { target: '_blank', rel: 'noopener' } : {})}>
      {children}
    </a>
  );
}

export function Pill({ tone = 'neutral', children }) {
  return <span className={'pill ' + tone}><span className="dot" />{children}</span>;
}

export function StatTile({ label, value, icon }) {
  return (
    <div className="stat-tile">
      {icon && <img className="mc-stat-icon" src={icon} alt="" />}
      <div className="value">{value}</div>
      <div className="label">{label}</div>
    </div>
  );
}
