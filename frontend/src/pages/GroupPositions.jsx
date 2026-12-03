import React, { useState } from 'react';
import { Pill } from '../components.jsx';
import { DataTable } from '../components/DataTable.jsx';
import { RecruitmentMeter } from '../components/RecruitmentMeter.jsx';

function ShiftStack({ rows, render, empty = '—' }) {
  return <div className="shift-stack">{rows.length ? rows.map(render) : <span className="event-dash-muted">{empty}</span>}</div>;
}

function Chat({ shift, hasGroupChat }) {
  return <div className="shift-stack-item">
    {shift.chatUrl ? <a href={shift.chatUrl} target="_blank" rel="noopener">чат</a>
      : <span className="event-dash-muted">{hasGroupChat ? 'общий' : '—'}</span>}
    {shift.chatEditUrl && <> <a href={shift.chatEditUrl} className="btn secondary btn-sm" data-modal=""
      data-modal-title={`Чат смены ${shift.day}`}>{shift.chatUrl ? '✎' : 'Указать'}</a></>}
  </div>;
}

const staffColumns = [
  { key: 'leads', label: 'Тим-лидер', sortValue: row => row.staff.sortLeads,
    render: row => <ShiftStack rows={row.staff.leads} render={(lead, index) => <div key={index} className="shift-stack-item">{lead}</div>} /> },
  { key: 'manager', label: 'Менеджер', sortValue: row => row.staff.manager, render: row => row.staff.manager },
  { key: 'date', label: 'Смены', cellClass: 'mono', sortValue: row => row.sortDate,
    render: row => <ShiftStack rows={row.staff.shifts} empty="смены не заданы" render={shift =>
      <div key={shift.id} className={'shift-stack-item shift-stack-item--' + shift.status}>{shift.date}</div>} /> },
  { key: 'recruit', label: 'Набор', sortValue: row => row.staff.recruitPercent,
    render: row => <ShiftStack rows={row.staff.shifts} render={shift => {
      const open = shift.recruit.open;
      return <RecruitmentMeter key={shift.id} {...shift.recruit} allowOver className="shift-stack-item">
        <span className={'shift-recruit-letter shift-recruit-letter--' + (open ? 'open' : 'closed')}
          title={open ? 'Набор открыт' : 'Набор закрыт'}>{open ? 'О' : 'З'}</span>
      </RecruitmentMeter>;
    }} /> },
  { key: 'chat', label: 'Чат смены', render: row => <ShiftStack rows={row.staff.shifts}
    render={shift => <Chat key={shift.id} shift={shift} hasGroupChat={row.staff.hasGroupChat} />} /> },
  { key: 'applications', label: 'Заявок', sortValue: row => row.staff.recruitPercent,
    render: row => <ShiftStack rows={row.staff.shifts}
      render={shift => <RecruitmentMeter key={shift.id} {...shift.applications} className="shift-stack-item" />} /> },
  { key: 'dobro', label: '❤️', mobileLabel: 'Добро.ру', sortValue: row => row.staff.dobro.type,
    render: ({ staff: { dobro } }) => <span className={'dobro-status dobro-status--' + dobro.tone} title={dobro.label}>
      {dobro.symbol}{dobro.index && <sub>{dobro.index}</sub>}
    </span> },
  { key: 'id', label: 'ID', cellClass: 'num mono', headerClass: 'num', sortValue: row => row.id, render: row => `#${row.id}` },
];

const volunteerColumns = [
  { key: 'location', label: 'Локация', sortValue: row => row.volunteer.location, render: row => row.volunteer.location || '—' },
  { key: 'date', label: 'Дата', cellClass: 'mono', sortValue: row => row.sortDate, render: row => row.volunteer.dates },
  { key: 'status', label: 'Статус', sortValue: row => row.volunteer.status,
    render: row => <Pill tone={row.volunteer.pill.pill_class}>{row.volunteer.pill.label}</Pill> },
  { key: 'recruit', label: 'Набор', sortValue: row => Number(row.volunteer.open),
    render: row => <Pill tone={row.volunteer.open ? 'success' : 'neutral'}>{row.volunteer.open ? 'Открыт' : 'Закрыт'}</Pill> },
];

const functionColumn = {
  key: 'function', label: 'Функция', headerClass: 'wrap', cellClass: 'wrap', sortValue: row => row.label,
  render: row => <>
    <a href={row.href} className={'fn-tag' + (row.tone ? ' fn-tone-' + row.tone : '')}>{row.label}</a>
    {row.subtitle && <div className="fn-subtitle">{row.subtitle}</div>}
  </>,
};

export default function GroupPositions({ rows, staffView, hidePassed }) {
  const [hideCompleted, setHideCompleted] = useState(hidePassed);
  return <DataTable id="events-table" rows={rows} columns={[functionColumn, ...(staffView ? staffColumns : volunteerColumns)]}
    cardStyle={{ padding: 0, overflow: 'hidden' }} defaultSort={{ key: 'date', direction: 'asc' }}
    rowFilter={row => !hideCompleted || !row.passed}
    emptyText={rows.length ? 'Совпадений не найдено.' : 'Функций пока нет. Нажмите «+ Функция»: выберите функцию и добавьте смены.'}
    search={{
      inputId: 'event-search', inputStyle: { maxWidth: 360, margin: 0 }, label: 'Поиск функций',
      placeholder: 'Поиск по названию, локации, организации…',
      style: { display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 12, flexWrap: 'wrap' },
      children: <label style={{ display: 'flex', alignItems: 'center', gap: 8, margin: 0, fontWeight: 500, fontSize: '.88rem', whiteSpace: 'nowrap' }}>
        <input type="checkbox" id="hide-passed" checked={hideCompleted} onChange={event => setHideCompleted(event.target.checked)}
          style={{ width: 'auto', margin: 0 }} /> Скрыть прошедшие
      </label>,
    }} />;
}
