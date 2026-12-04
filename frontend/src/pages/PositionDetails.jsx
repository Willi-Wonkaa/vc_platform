import React from 'react';
import { Pill } from '../components.jsx';
import { ConfirmedForm, DjangoWidget, Form } from '../components/Form.jsx';
import { Fields } from './StandaloneForm.jsx';

const headerRow = { display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 8, flexWrap: 'wrap' };
const muted = { color: 'var(--text-secondary)', fontSize: 13 };
const noteStyle = { borderBottom: '1px solid var(--border-subtle)', paddingBottom: 8, marginBottom: 8 };
const timeStyle = { color: 'var(--text-tertiary)', fontSize: 12 };

function PositionStatus({ status }) {
  return <Pill tone={status.pill_class}>{status.label}</Pill>;
}

function ContactLinks({ people }) {
  if (!people.length) return <span className="event-dash-muted">не назначен</span>;
  return people.map((person, index) => <React.Fragment key={person.url}>
    {index > 0 && ', '}<a href={person.url}>{person.name}</a>
  </React.Fragment>);
}

function DashCell({ label, children, mono = false }) {
  return <div className="event-dash-cell">
    <div className="event-dash-label">{label}</div>
    <div className={'event-dash-value' + (mono ? ' mono' : '')}>{children}</div>
  </div>;
}

function ProgressBar({ percent, overflow }) {
  return <div className="recruit-bar"><span className={'recruit-bar-fill' + (overflow ? ' recruit-bar-fill--over' : '')}
    style={{ width: (overflow ? 100 : percent) + '%', '--pct': percent }} /></div>;
}

function Dashboard({ dashboard, status }) {
  const { id, leaders, manager, approved, needed, percent, overflow, days } = dashboard;
  return <div className="card event-dashboard">
    <div className="event-dash-grid">
      <DashCell label="ID позиции" mono>#{id}</DashCell>
      <DashCell label="Тим-лидеры"><ContactLinks people={leaders} /></DashCell>
      <DashCell label="Ответственный менеджер"><ContactLinks people={manager ? [manager] : []} /></DashCell>
      <DashCell label="Статус"><PositionStatus status={status} /></DashCell>
    </div>
    {needed > 0 && <div className="event-dash-recruit">
      <div className="event-dash-recruit-head">
        <span className="event-dash-label">Набор всего: {approved} / {needed}</span>
        <span className={'recruit-pct' + (overflow ? ' recruit-pct--over' : '')} style={{ '--pct': percent }}>{percent}%</span>
      </div>
      <ProgressBar percent={percent} overflow={overflow} />
      <div className="event-dash-days">
        {days.map(day => <div className="event-dash-day" key={day.id} title={`${day.day}: ${day.approved} из ${day.needed}`}>
          <div className="event-dash-day-label mono">{day.shortDay}</div>
          <ProgressBar percent={day.percent} overflow={day.overflow} />
          <div className={'event-dash-day-pct' + (day.overflow ? ' recruit-pct--over' : '')} style={{ '--pct': day.percent }}>
            {day.approved}/{day.needed} · {day.percent}%
          </div>
        </div>)}
      </div>
    </div>}
  </div>;
}

function Situation({ total, meals, shifts }) {
  const tiles = [
    { label: 'Набор: одобрено / нужно', value: `${total.approved}/${total.needed}`, detail: `новых заявок: ${total.new}` },
    { label: 'Пришли', value: total.arrived, detail: `из ${total.people} одобренных` },
    { label: 'Сейчас на смене', value: total.on_shift }, { label: 'Значки выданы', value: total.badges },
    ...meals.map(meal => ({ label: `${meal.title}: выдано`, value: meal.issued })),
  ];
  return <div className="card position-situation" data-tour="event-situation">
    <h3 style={{ margin: '0 0 12px' }}>Ситуация</h3>
    <div className="stat-grid">{tiles.map(({ label, value, detail }) => <div className="stat-tile" key={label}>
      <div className="label">{label}</div><div className="value">{value}</div>{detail && <div className="delta">{detail}</div>}
    </div>)}</div>
    <div className="hbar-list" style={{ marginTop: 14 }}>
      {shifts.map(shift => <div key={shift.id} className="hbar-row"
        title={`${shift.day}: одобрено ${shift.approved} из ${shift.needed}, пришли ${shift.arrived}, на смене ${shift.on_shift}, значки ${shift.badges}, новых заявок ${shift.new}`}>
        <span className="hbar-label">{shift.label}</span>
        <span className="hbar-track"><span className="hbar-fill" style={{ width: `${shift.arrived_pct}%` }} /></span>
        <span className="hbar-val mono">пришли {shift.arrived}/{shift.approved}
          {shift.meals.map(meal => <React.Fragment key={meal.title}> · {meal.title} {meal.issued}</React.Fragment>)} · на смене {shift.on_shift}
        </span>
      </div>)}
    </div>
  </div>;
}

function DobroHours({ dobro, csrfToken }) {
  return <div className="card"><div style={{ ...headerRow, gap: '1rem' }}>
    <div>
      <h3 style={{ margin: '0 0 6px' }}>❤️ Часы на Добро.ру</h3>
      <Pill tone={dobro.logged ? 'success' : 'danger'}>{dobro.logged ? 'Часы выставлены' : 'Часы не выставлены'}</Pill>
      {dobro.url && <a href={dobro.url} style={{ marginLeft: 8 }}>открыть ссылку</a>}
    </div>
    <ConfirmedForm action={dobro.toggleUrl} csrfToken={csrfToken} className="inline"
      question={dobro.logged ? 'Отметить, что часы на Добро.ру ещё НЕ выставлены?' : 'Отметить, что часы на Добро.ру выставлены?'}>
      <button type="submit" className={dobro.logged ? 'btn secondary' : 'btn'}>
        {dobro.logged ? 'Отметить как «не выставлены»' : 'Отметить, что часы выставлены'}
      </button>
    </ConfirmedForm>
  </div></div>;
}

const changeKinds = {
  new: ['success', 'Новая'], changed: ['warning', 'Изменена'], withdrawn: ['danger', 'Отказ'],
};

function ChangeLog({ logs, url, csrfToken }) {
  return <div className="card">
    <div style={headerRow}>
      <h3 style={{ margin: 0 }} data-tour="event-changelog">🔔 Изменения по заявкам</h3>
      <Form action={url} csrfToken={csrfToken} className="inline"><button type="submit" className="btn secondary btn-sm">Прочитано</button></Form>
    </div>
    {logs.map(log => <p key={log.id} style={{ ...noteStyle, marginTop: 12 }}>
      {changeKinds[log.kind] && <Pill tone={changeKinds[log.kind][0]}>{changeKinds[log.kind][1]}</Pill>} {log.text}
      <br /><span className="mono" style={timeStyle}>{log.created}</span>
    </p>)}
  </div>;
}

function Chips({ title, rows, empty }) {
  if (!rows.length && !empty) return null;
  return <div className="cat-chips-row" style={{ marginTop: 6 }}>
    <span style={muted}>{title}:</span>
    {rows.map(row => <span key={row.id} className={'cat-chip ' + row.tone} title={row.description || undefined}>
      <span className="cat-chip-label">{row.title}</span>
    </span>)}
    {!rows.length && <span style={muted}>{empty}</span>}
  </div>;
}

export function PositionOverview({ status, description, location, organization, scale, peopleHelped, categories, perks,
  requirements, published, announcementUrl, dashboard, situation, dobro, markReadUrl, logs, csrfToken }) {
  return <>
    {dashboard && <Dashboard dashboard={dashboard} status={status} />}
    {situation && <Situation {...situation} />}
    {dobro && <DobroHours dobro={dobro} csrfToken={csrfToken} />}
    {markReadUrl && <ChangeLog logs={logs} url={markReadUrl} csrfToken={csrfToken} />}
    <div className="card">
      <p>{description}</p><p style={{ display: 'flex', alignItems: 'center', gap: 8, flexWrap: 'wrap' }}><PositionStatus status={status} /></p>
      <p>Локация: {location} · Организация: {organization}{scale && ` · Масштаб: ${scale}`}</p>
      <Chips title="Категории" rows={categories} empty="не указаны" />
      <Chips title="Плюшки" rows={perks} />
      <Chips title="Требования" rows={requirements} />
      {requirements.length > 0 && <ul style={{ ...muted, margin: '8px 0 0', paddingLeft: 18 }}>
        {requirements.filter(row => row.description).map(row => <li key={row.id}><strong>{row.title}</strong> — {row.description}</li>)}
      </ul>}
      {announcementUrl && <p style={{ marginTop: 8 }}>📢 Пост в канале: <a href={announcementUrl} target="_blank" rel="noopener">{announcementUrl}</a></p>}
      {published != null && <p>{published ? `Опубликовано: ${published}` : <><Pill tone="warning">Не опубликовано</Pill> — волонтёры ещё не получили уведомление в боте</>}</p>}
      {peopleHelped != null && <p>Людям помогли: {peopleHelped}</p>}
    </div>
  </>;
}

export function ParticipantFeedback({ count, chat, dobro, submitted, reviewCount, average, reviewUrl, reviews, csrfToken, fields }) {
  return <>
    <div className="card">
      <h3 data-tour="event-participant">👥 Для участников позиции</h3>
      <p>Волонтёров участвовало: {count}</p>
      {chat && <p>Ссылка на чат: <a href={chat}>{chat}</a></p>}
      {dobro && <p>Добро.ру: <a href={dobro}>{dobro}</a></p>}
      {submitted && <p style={muted}>Вы уже оставили оценку этой позиции.</p>}
      {reviewUrl && <Form action={reviewUrl} csrfToken={csrfToken} style={{ maxWidth: 400 }}>
        <Fields {...fields} /><button type="submit" className="btn secondary">Оставить оценку</button>
      </Form>}
    </div>
    <div className="card">
      <h3>⭐ Отзывы о позиции</h3>
      {average && <p style={{ ...muted, marginTop: -8 }}>Средняя оценка: {average}/10 ({reviewCount} отзывов)</p>}
      {reviews.map(review => <div key={review.id} style={{ border: '1px solid var(--border-subtle)', borderRadius: 'var(--radius-lg)', padding: '14px 16px', marginBottom: 10 }}>
        <div style={headerRow}>
          <span style={{ display: 'inline-flex', alignItems: 'center', gap: 6 }}>{review.stars} <span className="mono" style={{ ...muted, fontSize: 12 }}>{review.rating}/10</span></span>
          <span className="mono" style={timeStyle}>{review.date}</span>
        </div>
        {review.comment && <p style={{ margin: '8px 0 0', whiteSpace: 'pre-wrap' }}>{review.comment}</p>}
      </div>)}
      {!reviews.length && <p style={muted}>Отзывов пока нет.</p>}
    </div>
  </>;
}

export function PositionComments({ comments, form, url, csrfToken }) {
  return <>
    {comments.length > 0 && <div className="card"><h3>📝 Комментарии к позиции</h3>
      {comments.map(comment => <p key={comment.id} style={noteStyle}>
        <span style={{ whiteSpace: 'pre-line' }}>{comment.text}</span><br /><span className="mono" style={timeStyle}>{comment.date}</span>
      </p>)}
    </div>}
    {form && <div className="card"><h3 data-tour="event-comment">Добавить комментарий</h3>
      <Form action={url} csrfToken={csrfToken} style={{ maxWidth: 500 }}>
        <DjangoWidget field={form} /><button type="submit" className="btn secondary" style={{ marginTop: 8 }}>Добавить</button>
      </Form>
    </div>}
  </>;
}
