import React from 'react';
import { Action } from '../components.jsx';
import { Form } from './Form.jsx';

export function PageHeader({ title, children, subtitle, icon, backUrl, backLabel }) {
  return (
    <div className="page-header">
      <div>
        {backUrl && <a href={backUrl}>{backLabel}</a>}
        <h1>{icon}{icon && ' '}{title}</h1>
        {subtitle && <p style={{ color: 'var(--text-secondary)', margin: '4px 0 0' }}>{subtitle}</p>}
      </div>
      {children}
    </div>
  );
}

export function CardHeading({ title, children }) {
  return <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 8, flexWrap: 'wrap' }}>
    <h3 style={{ margin: 0 }}>{title}</h3>{children}
  </div>;
}

export function EmptyState({ title, children }) {
  return <div className="card landing-empty"><h3>{title}</h3><p className="landing-muted">{children}</p></div>;
}

export function PostAction({ url, csrfToken, children, secondary = false, small = false }) {
  return <Form action={url} csrfToken={csrfToken}><button type="submit"
    className={'btn' + (secondary ? ' secondary' : '') + (small ? ' small' : '')}>{children}</button></Form>;
}

export function TelegramLink({ name }) {
  return !name || name === '—' ? '—' : <a className="tg-link" href={'https://t.me/' + encodeURIComponent(name)}
    target="_blank" rel="noopener noreferrer">@{name}</a>;
}

export function AppearanceIcon({ minecraft, name, fallback }) {
  return minecraft ? <svg className="mc-icon" viewBox="0 0 24 24" aria-hidden="true"><use href={'#mc-icon-' + name} /></svg> : fallback;
}
