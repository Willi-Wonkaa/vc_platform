import React from 'react';
import { Pill, StatTile } from '../components.jsx';
import { AppearanceIcon, TelegramLink } from '../components/Content.jsx';
import { DataTable } from '../components/DataTable.jsx';
import { ConfirmedForm } from '../components/Form.jsx';
import { Letters } from './VolunteerProfile.jsx';

const pillRow = { display: 'flex', flexWrap: 'wrap', gap: 8, alignItems: 'center' };
const compactCard = { padding: 0, overflow: 'hidden' };
const statusTone = { approved: 'success', rejected: 'neutral', cancelled: 'danger' };

function Presence({ presence }) {
  return <span className="presence-icons">
    <span className={'presence-icon presence-icon--site ' + (presence.site.active ? 'is-on' : 'is-off')}
      title={presence.site.title} aria-label={presence.site.title} role="img">
      <svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
        <circle cx="12" cy="12" r="9" /><path d="M3 12h18" /><path d="M12 3a14 14 0 0 1 0 18a14 14 0 0 1 0-18z" />
      </svg>
    </span>
    <span className={'presence-icon presence-icon--bot ' + (presence.bot.active ? 'is-on' : 'is-off')}
      title={presence.bot.title} aria-label={presence.bot.title} role="img">
      <svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M21.4 3.6 2.9 10.8c-1.2.5-1.2 1.2-.2 1.5l4.7 1.5 1.8 5.6c.2.6.1.9.8.9.5 0 .7-.2 1-.5l2.3-2.2 4.7 3.5c.9.5 1.5.2 1.7-.8l3.1-14.7c.3-1.3-.5-1.9-1.4-1.5zM8.6 13.4l9.9-6.2c.5-.3.9-.1.5.2l-8.4 7.6-.3 3.6-1.7-5.2z" /></svg>
    </span>
  </span>;
}

function StatusRow({ name, role, status, permanentUrl, blacklistUrl, unblacklistUrl, minecraft, csrfToken }) {
  return <div className="pill-row" style={pillRow}>
    <Pill tone={role.tone}>{role.label}</Pill>
    {permanentUrl && <ConfirmedForm question="Сделать полноценным тим-лидером?" action={permanentUrl} csrfToken={csrfToken} className="inline">
      <button type="submit" className="btn secondary btn-sm">Сделать постоянным</button>
    </ConfirmedForm>}
    {status && <Pill tone={unblacklistUrl ? 'danger' : 'warning'}>{status}</Pill>}
    {blacklistUrl && <a href={blacklistUrl} className="btn danger btn-sm" data-modal="" data-modal-title={`Блокировка: ${name}`} data-tour="profile-blacklist">
      <AppearanceIcon minecraft={minecraft} name="lock" fallback="🚫" /> В чёрный список
    </a>}
    {unblacklistUrl && <ConfirmedForm question={`Вывести «${name}» из чёрного списка? Churn будет обнулён.`}
      action={unblacklistUrl} csrfToken={csrfToken} className="inline" style={{ margin: 0 }}>
      <button type="submit" className="btn secondary btn-sm">✅ Вывести из ЧС</button>
    </ConfirmedForm>}
  </div>;
}

function ShiftApplications({ applications }) {
  return <div className="card">
    <h3>📨 Заявки на смены</h3>
    {applications.map((row, index) => <div className="profile-app-row" key={index}>
      <a href={row.url}><b>{row.title}</b></a>
      <ul className="profile-app-shifts">
        {row.shifts.map((shift, i) => <li key={i}>{shift.label} — <Pill tone={statusTone[shift.status] || 'warning'}>{shift.status_label}</Pill>
          {shift.auto && <> <span className="landing-muted">(авто: одобрен(а) на другую смену в это время)</span></>}
        </li>)}
      </ul>
    </div>)}
    {!applications.length && <p className="landing-muted">Активных заявок нет.</p>}
  </div>;
}

function ProfileFields({ fields }) {
  return fields.map(field => <p key={field.label} style={{ whiteSpace: 'pre-line' }}>
    {field.label}{field.label.endsWith('?') ? ' ' : ': '}
    {field.url ? <a href={field.url} target="_blank" rel="noopener noreferrer">{field.value}</a> : field.value}
  </p>);
}

function ProfileInfo({ info, minecraft }) {
  const values = info.managerFields;
  return <div className="card">
    <h3><AppearanceIcon minecraft={minecraft} name="user" fallback="ℹ️" /> Инфо</h3>
    <ProfileFields fields={info.fields} />
    {values && <>
      <p style={{ marginTop: 12, paddingTop: 12, borderTop: '1px solid var(--border-subtle)' }}>Churn score: <span className="mono">{values.churn}</span></p>
      {values.managerSince && <p>Менеджер с {values.managerSince}</p>}
      {values.leaderSince && <p>Тим-лидер с {values.leaderSince} · мероприятий как ТЛ: {values.leaderEvents}</p>}
    </>}
  </div>;
}

function Comments({ comments, minecraft, name }) {
  return <div className="card">
    <h3><AppearanceIcon minecraft={minecraft} name="lock" fallback="🔒" /> Комментарии к волонтёру</h3>
    <p style={{ opacity: .7, fontSize: '.85rem' }}>Сам волонтёр эти комментарии не видит.</p>
    {comments.rows.map(comment => <p key={comment.id}>
      {comment.source && <><strong>{comment.source}</strong><br /></>}
      {comment.at} — {comment.author}{comment.event ? ` (${comment.event})` : ''}: {comment.text}
    </p>)}
    {!comments.rows.length && <p>Комментариев нет.</p>}
    {comments.addUrl && <a href={comments.addUrl} className="btn secondary" data-modal="" data-modal-title={`Комментарий: ${name}`}
      data-tour="profile-comment" style={{ marginTop: '1rem' }}>＋ Добавить комментарий</a>}
  </div>;
}

const experienceColumns = [
  { key: 'event', label: 'Мероприятие', sortValue: row => row.title, render: row => row.href ? <a href={row.href}>{row.title}</a> : row.title },
  { key: 'date', label: 'Дата', cellClass: 'mono', sortValue: row => row.sortDay, render: row => row.day },
  { key: 'kind', label: 'Тип', sortValue: row => row.kind,
    render: row => row.kind === 'external' ? <Pill>Внешнее</Pill> : <Pill tone="success">Внутреннее</Pill> },
  { key: 'note', label: 'Что делал', sortValue: row => row.note, render: row => row.note || '—' },
  { key: 'status', label: 'Статус заявки', sortValue: row => row.status,
    render: row => row.status ? <Pill tone={statusTone[row.status] || 'warning'}>{row.statusLabel}</Pill> : '—' },
  { key: 'attendance', label: 'Присутствие', sortValue: row => row.attendance, render: row => row.attendance || '—' },
  { key: 'hours', label: 'Часы', headerClass: 'num', cellClass: 'num mono', sortValue: row => row.sortHours, render: row => row.hours },
];

const churnColumns = [
  { key: 'at', label: 'Дата', cellClass: 'mono', render: row => row.at },
  { key: 'reason', label: 'Причина', render: row => row.reason },
  { key: 'delta', label: 'Изменение', cellClass: 'mono', render: row => row.delta },
  { key: 'value', label: 'Стало', cellClass: 'mono', render: row => row.value },
  { key: 'detail', label: 'Кто/контекст', render: row => row.detail },
];

export default function StaffProfile(props) {
  const { name, presence, minecraft, achievementsUrl, achievementCount, statsUrl, technicalActions,
    telegram, stats, applications, info, questionnaire, comments, experience, letters, churn } = props;
  return <>
    <div className="page-header">
      <h1>{name}{presence && <Presence presence={presence} />}</h1>
      <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
        <a href={achievementsUrl} className="btn secondary"><AppearanceIcon minecraft={minecraft} name="award" fallback="🏅" /> Достижения
          {achievementCount > 0 && <span className="pill success" style={{ marginLeft: 4 }}>{achievementCount}</span>}
        </a>
        <a href={statsUrl} className="btn secondary"><AppearanceIcon minecraft={minecraft} name="chart" fallback="📊" /> Статистика</a>
        {technicalActions && <>
          <a href={technicalActions.editUrl} className="btn secondary">✏️ Редактировать профиль</a>
          <a href={technicalActions.deleteUrl} className="btn danger" data-modal="" data-modal-title={`Удаление профиля: ${name}`}>🗑️ Удалить профиль</a>
        </>}
      </div>
    </div>
    <StatusRow {...props} />
    <div className="pill-row" style={{ ...pillRow, marginTop: 8 }}><Pill>
      {telegram ? <span className="mono" style={{ userSelect: 'all' }}><TelegramLink name={telegram} /></span> : 'Telegram не указан'}
    </Pill></div>
    <div className="stat-grid" style={{ marginTop: '1rem' }}>{stats.map(stat => <StatTile key={stat.label} {...stat} />)}</div>
    {applications && <ShiftApplications applications={applications} />}
    {info && <ProfileInfo info={info} minecraft={minecraft} />}
    {questionnaire && <div className="card"><h3>Анкета волонтёра</h3><ProfileFields fields={questionnaire} /></div>}
    {comments && <Comments comments={comments} minecraft={minecraft} name={name} />}
    <h2 style={{ marginTop: '1.5rem' }}>Опыт и заявки</h2>
    <DataTable columns={experienceColumns} rows={experience} defaultSort={{ key: 'date', direction: 'desc' }}
      cardStyle={compactCard} hideable={false} rowLimit={5} emptyText="Опыта пока нет." />
    {letters && <Letters {...letters} />}
    {churn && <DataTable columns={churnColumns} rows={churn} cardStyle={compactCard} sortable={false} hideable={false} rowLimit={8}
      emptyText="Изменений чарна пока не было." heading={<h3 style={{ padding: '20px 20px 0' }}>
        <AppearanceIcon minecraft={minecraft} name="lock" fallback="🔒" /> История чарна
      </h3>} />}
  </>;
}
