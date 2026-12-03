import React from 'react';
import { Pill } from '../components.jsx';
import { AppearanceIcon, TelegramLink } from '../components/Content.jsx';
import { DataTable } from '../components/DataTable.jsx';
import { Form } from '../components/Form.jsx';

const compactCard = { padding: 0, overflow: 'hidden' };
const buttonRow = { display: 'flex', alignItems: 'center', gap: 8, flexWrap: 'wrap' };

function DecisionButtons({ url, next, csrfToken }) {
  return <>
    <Form action={url} next={next} csrfToken={csrfToken} className="inline">
      <input type="hidden" name="status" value="approved" />
      <button type="submit" className="btn" style={{ padding: '6px 12px' }}>Принять</button>
    </Form>{' '}
    <Form action={url} next={next} csrfToken={csrfToken} className="inline">
      <input type="hidden" name="status" value="rejected" />
      <button type="submit" className="btn danger" style={{ padding: '6px 12px' }}>Отклонить</button>
    </Form>
  </>;
}

export function PendingApplications({ rows, pendingCount, csrfToken, next, processAllUrl, addUrl, importUrl, minecraft, ornaments }) {
  const columns = [
    { key: 'event', label: 'Мероприятие', sortValue: row => row.sortTitle, render: row => row.title },
    { key: 'name', label: 'ФИО', sortValue: row => row.name, render: row => row.name },
    { key: 'telegram', label: 'Telegram', sortValue: row => row.sortTelegram, render: row => <TelegramLink name={row.telegram} /> },
    { key: 'phone', label: 'Телефон', cellClass: 'mono', sortValue: row => row.sortPhone, render: row => row.phone },
    { key: 'date', label: 'Подано', cellClass: 'mono', sortValue: row => row.sortSubmitted, render: row => row.submitted },
    { key: 'actions', label: '', render: row => <DecisionButtons url={row.processUrl} next={next} csrfToken={csrfToken} /> },
  ];
  const searchText = 'Поиск по мероприятию, ФИО, телефону, telegram…';
  return <>
    <div className="page-header">
      <h1>Заявки</h1>
      <div style={buttonRow}>
        <a href={addUrl} className="btn secondary" data-modal="" data-modal-title="Добавить заявки волонтёров" data-tour="apps-add">
          <AppearanceIcon minecraft={minecraft} name="plus" fallback="➕" /> Добавить заявки
        </a>
        <a href={importUrl} className="btn secondary" data-tour="apps-import">
          <AppearanceIcon minecraft={minecraft} name="download" fallback="📥" /> Загрузить из Excel
        </a>
      </div>
    </div>
    {pendingCount > 0 && <div className="card mc-utility-panel" style={{ ...buttonRow, justifyContent: 'space-between', gap: 10 }}>
      <Pill tone="warning">Осталось обработать: {pendingCount}</Pill>
      <Form action={processAllUrl} csrfToken={csrfToken} className="inline">
        <button type="submit" className="btn" data-tour="apps-approve-all">Принять всех</button>
      </Form>
    </div>}
    <div className="mc-ornament-anchor" data-mc-ornament="vines">
      <DataTable id="apps-table" columns={columns} rows={rows} cardStyle={compactCard}
        search={{ placeholder: searchText, label: searchText, className: 'table-search-bar' }}
        defaultSort={{ key: 'date', direction: 'desc' }} emptyText="Необработанных заявок нет." />
      {ornaments && <div className="mc-table-vines" aria-hidden="true">
        <img className="mc-asset-light" src={ornaments.light} alt="" /><img className="mc-asset-dark" src={ornaments.dark} alt="" />
      </div>}
    </div>
  </>;
}

function PositionPicker({ row, positions, formId }) {
  if (!row.canTake) return <span className="muted">—</span>;
  if (positions.length === 1) {
    const [position] = positions;
    return <>
      <input type="hidden" name="position" value={position.id} form={formId} />
      <span className="pool-position-one" title={position.title}>{position.label}</span>
    </>;
  }
  if (!positions.length) return null;
  return <select name="position" form={formId} className="pool-position-pick" title="Позиция, на которую забрать">
    {positions.map(position => <option key={position.id} value={position.id}>{position.label}</option>)}
  </select>;
}

function PoolActions({ row, formId, takeUrl, byDay, next, csrfToken }) {
  return <>
    {row.canTake && <Form action={takeUrl} csrfToken={csrfToken} next={next} className="inline" id={formId}>
      <input type="hidden" name={byDay ? 'day' : 'request'} value={row.id} />
      {byDay && <input type="hidden" name="return_query" value="pool_view=day" />}
      <button type="submit" className="btn btn-sm">Забрать</button>
    </Form>}
    {row.days.filter(day => day.returnUrl).map(day => <Form key={day.returnUrl} action={day.returnUrl}
      csrfToken={csrfToken} next={next} className="inline">
      {byDay && <input type="hidden" name="return_query" value="pool_view=day" />}
      <button type="submit" className="btn secondary btn-sm">Вернуть{!byDay && ` ${day.label}`}</button>
    </Form>)}
    {byDay && row.days[0].taken && !row.days[0].returnUrl && <span className="muted">забран</span>}
  </>;
}

function poolNumber(key, title, subtitle, sortKey = key, cellClass = 'num mono') {
  return { key, label: subtitle ? <>{title}<br />{subtitle}</> : title,
    mobileLabel: subtitle ? `${title} ${subtitle}` : title, headerClass: 'num', cellClass,
    sortValue: row => row[sortKey] ?? '', render: row => row[key] ?? '—' };
}

export function PoolTable({ rows, positions, tableId, byDay, showMatch, showChurn, takeUrl, next, csrfToken, emptyText }) {
  const formId = row => `${tableId}-take-${row.id}`;
  const columns = [
    { key: 'last', label: 'Фамилия', sortValue: row => row.last, render: row => <>
      <a href={row.profileUrl}>{row.last || '—'}</a>
      {row.blacklisted && <> <span className="pill danger" title="Чёрный список">ЧС</span></>}
    </> },
    { key: 'first', label: 'Имя', sortValue: row => row.first, render: row => row.first || '—' },
    poolNumber('age', 'Возраст', null, 'age', 'num'),
    { key: 'telegram', label: 'Telegram', sortValue: row => row.sortTelegram, render: row => <TelegramLink name={row.telegram} /> },
    { key: 'days', label: byDay ? 'День' : 'Дни', cellClass: 'mono', render: row => byDay
      ? row.days[0].label : row.days.map((day, index) => <React.Fragment key={day.label}>
        {index > 0 && ', '}<span className={day.taken ? 'muted' : undefined}>{day.label}{day.taken && '✓'}</span>
      </React.Fragment>) },
  ];
  if (showMatch) columns.push(poolNumber('match', 'Совпало', 'дней', 'match', 'num'));
  columns.push(
    { key: 'position', label: 'Позиция', render: row => <PositionPicker row={row} positions={positions} formId={formId(row)} /> },
    { key: 'actions', label: 'Действие', render: row => <PoolActions {...{ row, byDay, next, csrfToken, takeUrl }} formId={formId(row)} /> },
    poolNumber('events', 'Забегов', 'за сезон'), poolNumber('shifts', 'Смен', 'за сезон'),
    poolNumber('hoursSeason', 'Часов', 'за сезон', 'sortHoursSeason'), poolNumber('hoursTotal', 'Часов', 'всего', 'sortHoursTotal'),
    poolNumber('stars', 'Звёзды', null, 'stars', 'num'),
  );
  if (showChurn) columns.push(poolNumber('churn', 'Churn', null, 'sortChurn', 'num'));
  columns.push(
    { key: 'taken', label: 'Забрал', render: row => byDay ? row.days[0].takenLabel || '—'
      : row.days.filter(day => day.taken).map(day => <div key={day.label}>{day.label}: {day.takenLabel}</div>) },
    { key: 'comment', label: 'Комментарий', cellClass: 'pool-comment', render: row => row.comment },
  );
  return <DataTable id={tableId} rows={rows} columns={columns} hideable={false} emptyText={emptyText}
    tableClass="pool-table" scrollClass="pool-scroll" cardClass={null} cardStyle={{ display: 'contents' }} />;
}
