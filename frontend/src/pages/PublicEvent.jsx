import React from 'react';
import { Action, Pill } from '../components.jsx';
import { safeExternalUrl } from '../urls.mjs';

export default function PublicEvent({ event, shifts, apply }) {
  const mapUrl = safeExternalUrl(event.mapUrl);
  return (
    <>
      <div className="page-header"><h1>{event.title}</h1></div>
      <div className="card">
        <p style={{ color: 'var(--text-secondary)' }}>
          <Pill tone={event.status === 'ongoing' ? 'success' : 'neutral'}>{event.statusLabel}</Pill>
          {event.location && <> · 📍 {event.location}{mapUrl && <> (<a href={mapUrl} target="_blank" rel="noopener">карта</a>)</>}</>}
        </p>
        {event.description && <p style={{ whiteSpace: 'pre-line' }}>{event.description}</p>}
        {shifts.length > 0 && (
          <>
            <h3>Смены</h3>
            <ul>{shifts.map(shift => (
              <li key={shift.id}>{shift.day} · {shift.start}–{shift.end}{shift.location && ' · ' + shift.location}</li>
            ))}</ul>
          </>
        )}
        <Action href={apply.url} modalTitle={apply.modalTitle}>✅ Подать заявку</Action>
        {!apply.modalTitle && <p style={{ color: 'var(--text-secondary)', fontSize: '.85rem', marginTop: '.5rem' }}>Чтобы подать заявку, нужно войти в аккаунт.</p>}
      </div>
    </>
  );
}
