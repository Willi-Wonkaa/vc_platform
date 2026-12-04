import React from 'react';
import { Pill } from '../components.jsx';
import { PageHeader, TelegramLink } from '../components/Content.jsx';
import { DataTable } from '../components/DataTable.jsx';
import { Form } from '../components/Form.jsx';

function ImportErrors({ errors, title = 'Ошибки' }) {
  if (!errors.length) return null;
  return <div className="card">
    <h3>{title}</h3>
    <ul>{errors.map((error, index) => <li key={index}>{error}</li>)}</ul>
  </div>;
}

const columns = [
  { key: 'title', label: 'Мероприятие', render: row => <>
    {row.title}{row.missing && <><br /><Pill tone="danger">Мероприятие не найдено</Pill></>}
  </> },
  { key: 'name', label: 'ФИО', render: row => row.name },
  { key: 'telegram', label: 'Telegram', render: row => <TelegramLink name={row.telegram} /> },
  { key: 'phone', label: 'Телефон', cellClass: 'mono', render: row => row.phone },
  { key: 'profile', label: 'Профиль', render: row => row.profile },
];

export function ImportPreview({ fixedTitle, backUrl, errors, blocked, commitUrl, csrfToken, missingEvents, rows }) {
  return <>
    <PageHeader title="Загрузка заявок из Excel">
      <a className="btn secondary" href={backUrl}>{fixedTitle ? '← К мероприятию' : '← К заявкам'}</a>
    </PageHeader>
    {fixedTitle && <div className="card"><p style={{ margin: 0 }}>Все заявки будут добавлены на мероприятие: <b>{fixedTitle}</b>.</p></div>}
    <ImportErrors errors={errors} />
    <DataTable rows={rows} columns={columns} sortable={false} hideable={false} cardStyle={{ padding: 0, overflow: 'hidden' }}
      emptyText="Нет строк для импорта." heading={<h3 style={{ padding: '20px 20px 0' }}>Будет создано заявок: {rows.length}</h3>}
      afterTable={<>
        {missingEvents.length > 0 && <div className="card" style={{ margin: '16px 20px', padding: 16 }}>
          <h4 style={{ marginTop: 0 }}>Нужно создать мероприятия</h4>
          <p style={{ color: 'var(--text-secondary)', fontSize: '.85rem', marginTop: 0 }}>Создайте недостающие мероприятия — до этого подтвердить импорт нельзя.</p>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
            {missingEvents.map(item => <a key={item.title} href={item.url} className="btn secondary btn-sm" data-modal=""
              data-modal-title={`Новое мероприятие: ${item.title}`}>+ Создать «{item.title}»</a>)}
          </div>
        </div>}
        {rows.length > 0 && <div style={{ padding: '16px 20px' }}>
          <Form csrfToken={csrfToken} action={commitUrl}>
            <button type="submit" className="btn" disabled={blocked}
              title={blocked ? 'Сначала создайте недостающие мероприятия' : undefined}>Подтвердить импорт</button>
          </Form>
        </div>}
      </>} />
  </>;
}

export function ImportMismatch({ positionId, title, errors, titles, count, backUrl, action, csrfToken }) {
  return <>
    <PageHeader title="Расхождение с названием мероприятия"><a className="btn secondary" href={backUrl}>← К мероприятию</a></PageHeader>
    <ImportErrors errors={errors} title="Ошибки в файле" />
    <div className="card">
      <p>Вы загружаете заявки на мероприятие <b>«{title}»</b> (#{positionId}), но в файле в колонке «Мероприятие» указано {titles.length === 1 ? 'другое название' : 'другие названия'}:</p>
      <ul>{titles.map(item => <li key={item}><b>{item}</b></li>)}</ul>
      <p style={{ color: 'var(--text-secondary)', fontSize: '.9rem' }}>Колонка «Мероприятие» в файле будет проигнорирована — все {count} заявок всё равно будут добавлены именно на «{title}». Продолжить?</p>
      <Form action={action} csrfToken={csrfToken}>
        <input type="hidden" name="confirm_mismatch" value="yes" />
        <input type="hidden" name="event" value={positionId} />
        <div className="event-form-actions">
          <button type="submit" className="btn">Всё равно добавить на «{title}»</button>
          <a href={backUrl} className="btn secondary">Отмена</a>
        </div>
      </Form>
    </div>
  </>;
}
