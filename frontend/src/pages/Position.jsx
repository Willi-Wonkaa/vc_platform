import React from 'react';
import { Pill } from '../components.jsx';
import { DataTable } from '../components/DataTable.jsx';
import { Form } from '../components/Form.jsx';

function ConfirmAction({ url, csrfToken, question, children }) {
  return <Form action={url} csrfToken={csrfToken} className="inline" onSubmit={event => {
    if (!window.confirm(question)) event.preventDefault();
  }}>{children}</Form>;
}

function PositionToolbar({ toolbar, title, csrfToken }) {
  const { publishUrl, broadcastUrl, broadcastAt, shareUrl, editUrl, reopenUrl, reportUrl, closeUrl, canClose, deleteUrl } = toolbar;
  const broadcastQuestion = broadcastAt
    ? 'Рассылка по этой позиции уже была сделана. Отправить ещё раз (получат только те, кто пока не подал заявку)?'
    : `Сделать рассылку о позиции «${title}» подписанным волонтёрам?`;
  return <div className="event-toolbar">
    {publishUrl && <ConfirmAction url={publishUrl} csrfToken={csrfToken}
      question={`Опубликовать позицию «${title}»? После публикации откроется подача заявок.`}>
      <button type="submit" className="btn" data-tour="event-publish">📣 Опубликовать</button>
    </ConfirmAction>}
    {broadcastUrl && <ConfirmAction url={broadcastUrl} csrfToken={csrfToken} question={broadcastQuestion}>
      <button type="submit" className="btn secondary" data-tour="event-broadcast">
        🔔 {broadcastAt ? 'Сделать рассылку ещё раз' : 'Сделать рассылку'}
      </button>
    </ConfirmAction>}
    {broadcastAt && <Pill tone="success">Рассылка отправлена {broadcastAt}</Pill>}
    {shareUrl && <button type="button" className="btn secondary" data-share-url={shareUrl} data-tour="event-share">🔗 Поделиться</button>}
    {reopenUrl && <a href={reopenUrl} className="btn secondary" data-tour="event-reopen">✏️ Редактировать (явку, часы, набор)</a>}
    {editUrl && <a href={editUrl} className="btn secondary" data-modal="" data-modal-title={`Редактировать: ${title}`}>Редактировать</a>}
    <a href={reportUrl} className="btn secondary" target="_blank" rel="noopener" title="Скачать DOCX-отчёт по позиции">📄 Отчёт (DOCX)</a>
    {closeUrl && <a href={closeUrl} className={'btn ' + (canClose ? 'danger' : 'secondary')} data-tour="event-close">
      {canClose ? '✅ Завершить позицию' : 'Завершить позицию'}
    </a>}
    <a href={deleteUrl} className="btn danger" data-modal="" data-modal-title="Удаление позиции">🗑 Удалить</a>
  </div>;
}

export function PositionHeader({ title, eventsUrl, group, toolbar, apply, downloadUrl, finished, csrfToken }) {
  return <>
    {group && <p><a href={eventsUrl}>Мероприятия</a> / <a href={group.url}>{group.title}</a> / Функция</p>}
    {group?.sheetUrl && <p><a href={group.sheetUrl} target="_blank" rel="noopener noreferrer">Общая Google Таблица мероприятия ↗</a></p>}
    <div className="page-header">
      <h1>{title}</h1>
      {toolbar && <PositionToolbar toolbar={toolbar} title={title} csrfToken={csrfToken} />}
      {apply && (apply.mine
        ? <a href={apply.url} className="btn secondary" data-modal="" data-modal-title={`Моя заявка: ${title}`}
          data-tour="event-my-application">📝 Моя заявка на эту позицию</a>
        : <a href={apply.url} className="btn" data-modal="" data-modal-title={`Подать заявку: ${title}`} data-tour="event-apply">
          ✅ {apply.open ? 'Подать заявку на позицию' : 'Подать заявку (в резерв — набор закрыт)'}
        </a>)}
    </div>
    {downloadUrl && <p><a href={downloadUrl} className="btn secondary" download>Скачать Excel участников позиции</a></p>}
    {finished && <div className="card" style={{ background: 'var(--neutral-soft)' }}>
      <p style={{ margin: 0 }}><Pill>Позиция завершена</Pill> — заявки, явка и набор больше не редактируются, доступен только просмотр.</p>
    </div>}
  </>;
}

function ShiftRecruitment({ row, csrfToken }) {
  const open = row.recruit === 'open';
  return <div className="shift-cell-inline">
    <Pill tone={open ? 'success' : 'neutral'}>{open ? 'Открыт' : 'Закрыт'}</Pill>
    {row.toggleUrl && <Form action={row.toggleUrl} csrfToken={csrfToken} className="inline">
      <button type="submit" className="btn secondary btn-sm">{open ? 'Закрыть' : 'Открыть'}</button>
    </Form>}
  </div>;
}

function ShiftChat({ staff, day }) {
  return <div className="shift-cell-inline">
    {staff.chatUrl ? <a href={staff.chatUrl} target="_blank" rel="noopener">чат смены</a>
      : <span className="shift-cell-muted">{staff.hasGroupChat ? 'общий чат' : '—'}</span>}
    {staff.chatEditUrl && <a href={staff.chatEditUrl} className="btn secondary btn-sm" data-modal="" data-modal-title={`Чат смены ${day}`}>
      {staff.chatUrl ? 'Изменить' : 'Указать'}
    </a>}
  </div>;
}

function ShiftActions({ row, title, csrfToken }) {
  return <div className="row-actions shift-cell-inline">
    <a href={row.editUrl} className="btn secondary btn-sm" data-modal="" data-modal-title={`Редактировать смену: ${title}`}>Изменить</a>
    {row.deleteUrl && <ConfirmAction url={row.deleteUrl} csrfToken={csrfToken} question="Удалить эту смену позиции?">
      <button type="submit" className="btn danger btn-sm">Удалить</button>
    </ConfirmAction>}
  </div>;
}

export function PositionShifts({ title, rows, viewStaff, addUrl, csrfToken }) {
  const columns = [
    { key: 'day', label: 'Дата', cellClass: 'mono', sortValue: row => row.sortDay, render: row => row.day },
    { key: 'start', label: 'Начало', cellClass: 'mono', sortValue: row => row.sortStart, render: row => <>
      {row.start}
      {row.dateUnknown && <span className="qr-shift-meta">Дата условная: 01.01.2026</span>}
      {row.legacyHeader && <span className="qr-shift-meta" style={{ whiteSpace: 'pre-line' }}>{row.legacyHeader}</span>}
    </> },
    { key: 'end', label: 'Окончание', cellClass: 'mono', sortValue: row => row.sortEnd, render: row => row.end },
    { key: 'location', label: 'Локация', sortValue: row => row.location, render: row => row.location || '—' },
  ];
  if (viewStaff) columns.push({ key: 'needed', label: 'Нужно волонтёров', headerClass: 'num', cellClass: 'num mono',
    sortValue: row => row.staff.needed, render: row => row.staff.needed });
  columns.push({ key: 'recruit', label: 'Набор', sortValue: row => row.recruit, render: row => <ShiftRecruitment row={row} csrfToken={csrfToken} /> });
  if (viewStaff) columns.push({ key: 'chat', label: 'Чат смены', render: row => <ShiftChat staff={row.staff} day={row.smallDate} /> });
  if (addUrl) columns.push({ key: 'actions', label: '', render: row => <ShiftActions row={row} title={title} csrfToken={csrfToken} /> });
  return <DataTable rows={rows} columns={columns} hideable={false} emptyText="Смены не заданы." tableClass="shift-table"
    rowClass={row => `shift-row shift-row--${row.shiftStatus}`} cardStyle={{ padding: 0, overflow: 'hidden' }}
    heading={<>
      <h3 style={{ padding: '20px 20px 0' }}>Смены</h3>
      <p style={{ padding: '0 20px', color: 'var(--text-secondary)', fontSize: 13 }}>Ближайшая/идущая смена — сверху, прошедшие уходят в конец списка.</p>
    </>} afterTable={addUrl && <div style={{ padding: '16px 20px' }}>
      <a href={addUrl} className="btn secondary" data-modal="" data-modal-title={`Новая смена: ${title}`}>+ Добавить смену</a>
    </div>} />;
}
