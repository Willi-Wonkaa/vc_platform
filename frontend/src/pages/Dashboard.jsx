import React from 'react';
import { Action, Pill, StatTile } from '../components.jsx';

function Welcome({ welcome, eventUrl }) {
  if (!welcome) return null;
  return (
    <section className="mc-welcome card">
      {welcome.light && <img className="mc-welcome-image mc-asset-light" src={welcome.light} alt="" />}
      {welcome.dark && <img className="mc-welcome-image mc-asset-dark" src={welcome.dark} alt="" />}
      <div className="mc-welcome-copy">
        <p className="appearance-eyebrow">Вместе строим события</p>
        <h2>Большие события<br />начинаются с тебя.</h2>
        <p>Новая смена, знакомые лица и помощь, которая меняет многое.</p>
        <Action href={eventUrl}>Найти мероприятие <span aria-hidden="true">→</span></Action>
      </div>
      <div className="mc-welcome-scene" aria-hidden="true"><span /><i /><b /></div>
    </section>
  );
}

function Incidents({ incidents, csrfToken }) {
  return (
    <div className="card" style={{ marginTop: '1.5rem' }}>
      <h3 data-tour="dash-incidents">🔔 Что нужно посмотреть</h3>
      {incidents.length === 0 && <p style={{ color: 'var(--text-secondary)', margin: 0 }}>Новостей нет.</p>}
      {incidents.map(item => (
        <div key={item.id} style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 10, borderBottom: '1px solid var(--border-subtle)', padding: '10px 0' }}>
          <div>
            <Pill tone={item.tone}>{item.label}</Pill>
            <span style={{ marginLeft: 6 }}>{item.text}</span>
            {item.userUrl && <a href={item.userUrl} style={{ marginLeft: 6 }}>профиль →</a>}
            {item.eventUrl && <a href={item.eventUrl} style={{ marginLeft: 6 }}>мероприятие →</a>}
          </div>
          <form method="post" action={item.resolveUrl} className="inline">
            <input type="hidden" name="csrfmiddlewaretoken" value={csrfToken} />
            <button type="submit" className="btn secondary btn-sm" title="Отметить решённым">✓</button>
          </form>
        </div>
      ))}
    </div>
  );
}

export default function Dashboard({ name, role, welcome, stats, manager, incidents, csrfToken, actions }) {
  return (
    <>
      <h1>Здравствуйте, {name}</h1>
      <Pill tone="info">{role}</Pill>
      <Welcome welcome={welcome} eventUrl={actions[0].url} />
      <div className="stat-grid" style={{ marginTop: '1rem' }}>
        {stats.map(stat => <StatTile key={stat.label} {...stat} />)}
      </div>
      {manager && <Incidents incidents={incidents} csrfToken={csrfToken} />}
      <div className="card" data-mc-surface="personal" style={{ marginTop: '1.5rem' }}>
        <h3 data-tour="dash-quick-actions">Быстрые действия</h3>
        {actions.map((action, index) => (
          <React.Fragment key={action.url}>
            {index > 0 && ' '}
            <Action href={action.url} secondary={index !== 0} modalTitle={action.modalTitle}>{action.label}</Action>
          </React.Fragment>
        ))}
      </div>
    </>
  );
}
