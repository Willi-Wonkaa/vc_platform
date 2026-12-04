import React from 'react';
import { Action, Pill, StatTile } from '../components.jsx';
import { AppearanceIcon, CardHeading } from '../components/Content.jsx';
import { DataTable } from '../components/DataTable.jsx';

const experienceKinds = {
  external: { label: 'Внешнее', tone: 'neutral' },
  upcoming: { label: 'Предстоит', tone: 'warning' },
  system: { label: 'Центр', tone: 'success' },
};

const applicationTones = { approved: 'success', rejected: 'neutral' };

function ExperienceCopy({ copy }) {
  return <div className="experience-copy" data-experience-copy="" style={{ padding: '14px 20px 0' }}>
    <span hidden data-experience-events="">{JSON.stringify(copy)}</span>
    <div style={{ display: 'flex', alignItems: 'center', gap: 10, flexWrap: 'wrap' }}>
      <button type="button" className="btn secondary btn-sm" data-copy-text="">🔗 Скопировать опыт</button>
      <button type="button" className="link-muted" data-experience-pick-open="">выбрать топ мероприятий</button>
    </div>
    <div className="cat-chips-row" data-experience-chosen="" style={{ marginTop: 8 }} />
  </div>;
}

function ExperienceActions({ row, csrfToken }) {
  if (!row.editUrl) return null;
  return <>
    <Action href={row.editUrl} secondary modalTitle="Редактировать">✎</Action>{' '}
    <form method="post" action={row.deleteUrl} className="inline" onSubmit={event => {
      if (!window.confirm('Удалить эту запись?')) event.preventDefault();
    }}>
      <input type="hidden" name="csrfmiddlewaretoken" value={csrfToken} />
      <button type="submit" className="btn danger">✕</button>
    </form>
  </>;
}

function Experience({ rows, copy, addUrl, csrfToken }) {
  const columns = [
    { key: 'event', label: 'Мероприятие', sortValue: row => row.title,
      render: row => row.href ? <a href={row.href}>{row.title}</a> : row.title },
    { key: 'date', label: 'Дата', cellClass: 'mono', sortValue: row => row.date, render: row => row.date },
    { key: 'kind', label: 'Тип', sortValue: row => experienceKinds[row.kind].label,
      render: row => <Pill tone={experienceKinds[row.kind].tone}>{experienceKinds[row.kind].label}</Pill> },
    { key: 'note', label: 'Что делал', sortValue: row => row.description, render: row => row.description },
  ];
  if (addUrl) columns.push({ key: 'actions', label: '', render: row => <ExperienceActions row={row} csrfToken={csrfToken} /> });
  return <DataTable cardId="experience" cardStyle={{ padding: 0, overflow: 'hidden' }} rows={rows} columns={columns}
    hideable={false} rowLimit={5} emptyText="Опыта пока нет." heading={<div style={{ padding: '20px 20px 0' }}>
      <CardHeading title="🎖️ Мой опыт">
        {addUrl && <Action href={addUrl} modalTitle="Добавить внешнее мероприятие">＋ Внешнее мероприятие</Action>}
      </CardHeading>
    </div>} toolbar={copy && <ExperienceCopy copy={copy} />} />;
}

export function Completion({ progress }) {
  return <aside className="profile-completion profile-completion--compact" id="profile-completion" data-profile-progress="">
    <div className="profile-completion-heading">
      <h3>Заполненность профиля</h3><strong data-profile-percent="">{progress.percent}%</strong>
    </div>
    <div className="recruit-bar" role="progressbar" aria-label="Заполненность профиля"
      aria-valuemin={0} aria-valuemax={100} aria-valuenow={progress.percent}>
      <span className="recruit-bar-fill" style={{ width: `${progress.percent}%`, '--pct': progress.percent }} />
    </div>
    <p className="field-hint" data-profile-count="">Заполнено {progress.filled} из {progress.total} полей</p>
  </aside>;
}

function ActiveApplications({ rows, eventsUrl, minecraft }) {
  const heading = <h3><AppearanceIcon minecraft={minecraft} name="clock" fallback="📨" /> Активные заявки</h3>;
  if (rows.length === 0) return <div className="card">
    {heading}
    <p style={{ color: 'var(--text-secondary)' }}>Активных заявок нет, но ты всегда можешь это исправить.</p>
    <Action href={eventsUrl}><AppearanceIcon minecraft={minecraft} name="calendar" fallback="📅" /> К мероприятиям</Action>
  </div>;
  const columns = [
    { key: 'event', label: 'Мероприятие', sortValue: row => row.sortTitle, render: row => <a href={row.href}>{row.title}</a> },
    { key: 'status', label: 'Статус заявки', sortValue: row => row.status,
      render: row => <Pill tone={applicationTones[row.status] || 'warning'}>{row.statusLabel}</Pill> },
  ];
  return <DataTable heading={heading} rows={rows} columns={columns} hideable={false} />;
}

export function Letters({ rows, downloadUrl }) {
  return <div className="card">
    <CardHeading title="Благодарственные письма">
      {downloadUrl && <a href={downloadUrl} className="btn secondary btn-sm">⬇ Скачать все письма</a>}
    </CardHeading>
    {rows.map(row => <p key={row.url}>
      «{row.title}» — <a href={row.url} target="_blank" rel="noopener" data-letter-modal={row.url}
        data-letter-title={'Письмо: ' + row.title}>открыть письмо</a>
      {row.downloadUrl && <> · <a href={row.downloadUrl}>скачать</a></>}
    </p>)}
    {!rows.length && <p>Писем пока нет: они появляются после явки на мероприятие, у которого задан шаблон письма.</p>}
  </div>;
}

export function OwnProfile({ name, telegram, progress, minecraft, achievementCount, achievementsUrl,
  statsUrl, editUrl, qrUrl, scannerUrl, wishesUrl, eventsUrl, stats, applications, experience, letters }) {
  return <>
    <div className="page-header profile-header">
      <h1>{name}</h1>
      <div className="profile-actions">
        <Action href={qrUrl} secondary modalTitle="Мой QR-код">Мой QR-код</Action>
        {scannerUrl && <Action href={scannerUrl} secondary>Сканер QR</Action>}
        {wishesUrl && <a href={wishesUrl} className="btn secondary"
          title="Люди, которые заранее попросились на следующий забег">🙋 Табличка желающих</a>}
        <a href={achievementsUrl} className="btn secondary" data-tour="profile-achievements">
          <AppearanceIcon minecraft={minecraft} name="award" fallback="🏅" /> Мои достижения
          {achievementCount > 0 && <span className="pill success" style={{ marginLeft: 4 }}>{achievementCount}</span>}
        </a>
        <Action href={statsUrl} secondary><AppearanceIcon minecraft={minecraft} name="chart" fallback="📊" /> Моя статистика</Action>
        <a href={editUrl} className="btn secondary" data-tour="profile-edit">
          <AppearanceIcon minecraft={minecraft} name="pencil" fallback="✎" /> Редактировать профиль
        </a>
      </div>
      <Completion progress={progress} />
    </div>
    <div className="pill-row" style={{ display: 'flex', flexWrap: 'wrap', gap: 8, alignItems: 'center' }}><Pill>{telegram}</Pill></div>
    <div className="stat-grid" style={{ marginTop: '1rem' }}>{stats.map(stat => <StatTile key={stat.label} {...stat} />)}</div>
    {applications && <ActiveApplications rows={applications} eventsUrl={eventsUrl} minecraft={minecraft} />}
    <h2 style={{ marginTop: '1.5rem' }}>Мой опыт</h2>
    <Experience {...experience} />
    {letters && <Letters {...letters} />}
  </>;
}

export function PublicExperience({ name, experience }) {
  return <>
    <div className="page-header"><h1>{name}</h1></div>
    <p style={{ color: 'var(--text-secondary)' }}>Участвовал(а) в {experience.total} мероприятиях.</p>
    <Experience {...experience} />
  </>;
}
