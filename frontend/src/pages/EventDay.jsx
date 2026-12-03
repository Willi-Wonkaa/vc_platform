import React from 'react';
import { Action } from '../components.jsx';
import { DataTable } from '../components/DataTable.jsx';
import { TelegramLink } from '../components/Content.jsx';
import { DayPicker, DayBars, PieCharts } from '../components/DayWidgets.jsx';

function EventDayHeader({ groupUrl, groupTitle, title, subtitle, actionUrl, actionLabel }) {
  return <div className="page-header">
    <div><a href={groupUrl}>{groupTitle}</a><h1>{title}</h1><h2>{subtitle}</h2></div>
    <div className="fap-actions"><Action href={actionUrl} secondary>{actionLabel}</Action></div>
  </div>;
}

export function ShiftCell({ entries }) {
  if (!entries.length) return <span className="event-dash-muted">—</span>;
  return entries.map(entry => <div className="roster-shift" key={entry.id}>
    <span className={'roster-in' + (entry.arrived ? ' is-in' : '')} title={entry.arrived ? 'Пришёл (чек-ин)' : 'Чек-ина нет'}>{entry.arrived ? '✓' : '○'}</span>
    <a href={entry.href} className="roster-fn">{entry.label}</a>
    <span className="mono roster-time">{entry.start}–{entry.end}</span>
    <span className={'mono roster-meal' + (entry.ate ? ' is-fed' : '')} title={entry.mealTitle}>🍽 {entry.ate}/{entry.total}</span>
  </div>);
}

function RosterLegend() {
  return <span className="event-dash-muted roster-legend"><span className="roster-in is-in">✓</span> пришёл · <span className="roster-in">○</span> нет чек-ина · 🍽 поел / приёмов пищи в смене</span>;
}

export function Roster({ groupTitle, groupUrl, dashboardUrl, showPhone, days, rows }) {
  const columns = [
    {key:'last', label:'Фамилия', sortValue:r=>r.last, render:r=>r.last || '—'},
    {key:'first', label:'Имя', sortValue:r=>r.first, render:r=>r.first || '—'},
    {key:'age', label:'Возраст', headerClass:'num', cellClass:'num mono', sortValue:r=>r.age ?? '', render:r=>r.age || '—'},
    ...(showPhone ? [{key:'phone',label:'Телефон',cellClass:'mono',sortValue:r=>r.phone,render:r=>r.phone || '—'}] : []),
    {key:'tg',label:'Telegram',sortValue:r=>r.telegram,render:r=><TelegramLink name={r.telegram} />},
    ...days.map((day,index)=>({key:day.id,label:day.label,mobileLabel:day.short,
      headerClass:'roster-day'+(day.today?' is-today':''),cellClass:'roster-cell',
      sortValue:r=>r.cells[index].map(e=>e.label+' '+e.start).join(''),
      render:r=><ShiftCell entries={r.cells[index]} />})),
  ];
  return <>
    <EventDayHeader {...{groupTitle,groupUrl}} title="Общий список" subtitle={rows.length+' чел.'} actionUrl={dashboardUrl} actionLabel="Дашборд дня" />
    <DataTable id="roster-table" columns={columns} rows={rows}
      defaultSort={{key:'last',direction:'asc'}} cardClass="roster-card" tableClass="wide-table roster-table"
      search={{placeholder:'Поиск по ФИО, Telegram, функции…',label:'Поиск по общему списку',className:'roster-toolbar',children:<RosterLegend />}}
      emptyText="Одобренных на смены этого мероприятия пока нет." />
  </>;
}

const dayColumns = [
  {key:'label',label:'Функция',sortValue:r=>r.label,render:r=><a href={r.url}>{r.label}</a>},
  ...[['expected','Ожидается'],['arrived','Пришли'],['ate','Поели'],['toFeed','Осталось покормить']].map(([key,label])=>({key,label,headerClass:'num',cellClass:'num mono',render:r=>r[key]})),
  {key:'meals',label:'Приёмы пищи',cellClass:'mono',render:r=>r.meals},
];

function QuickDay({ item, group = false }) {
  return <a className={'pill '+(item.active?'info':'neutral')+(group?' mono':'')} href={'?day='+item.day} title={group?'День смен мероприятия':undefined}>{item.label}</a>;
}

export function EventDashboard({ groupTitle, groupUrl, rosterUrl, day, dayLabel, quickDays, groupDays, metrics, pieHtml, chart, rows }) {
  return <>
    <EventDayHeader {...{groupTitle,groupUrl}} title="Дашборд дня" subtitle={dayLabel} actionUrl={rosterUrl} actionLabel="Общий список" />
    <div className="card day-dash-picker">
      <DayPicker day={day} />
      <div className="day-dash-quick">{quickDays.map(item=><QuickDay key={item.day} item={item} />)}{groupDays.map(item=><QuickDay key={item.day} item={item} group />)}</div>
    </div>
    {!rows.length ? <div className="card"><p className="event-dash-muted">В этот день у мероприятия нет смен.</p></div> : <>
      <div className="stat-grid day-dash-kpis">{metrics.map(metric=><div key={metric.label} className="stat-tile"><div className="label">{metric.label}</div><div className="value">{metric.value}</div><div className="delta">{metric.hint}</div></div>)}</div>
      <div className="card"><h3 className="day-dash-title">Итоги дня</h3><PieCharts html={pieHtml} /></div>
      <div className="card"><h3 className="day-dash-title">По функциям</h3><DayBars chart={chart} />
        <details className="day-dash-details"><summary>Таблицей</summary>
          <DataTable id="day-dash-table" columns={dayColumns} rows={rows} hideable={false} cardStyle={{padding:0,border:0,boxShadow:'none'}} />
        </details>
      </div>
    </>}
  </>;
}
