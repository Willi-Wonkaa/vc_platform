import React from 'react';
import { PageHeader } from '../components/Content.jsx';
import { DataTable } from '../components/DataTable.jsx';
import { Form } from '../components/Form.jsx';
import { safeExternalUrl } from '../urls.mjs';
import { SheetHelp } from './EventEditors.jsx';
import { ModalForm } from './StandaloneForm.jsx';

export function EventSheetImport(props) {
  return <>
    <p>Загрузите XLSX с вкладкой «Смены» или свяжите Google Таблицу. Направления, позиции, смены и ответственные загрузятся автоматически.</p>
    <div className="fap-label-row"><strong>Как связать таблицу</strong><SheetHelp /></div>
    <ModalForm {...props} />
    <p className="event-dash-muted">Неизвестные имена тим-лидеров можно будет привязать к пользователям вручную. Ответственные за зоны не получают права менеджера платформы.</p>
  </>;
}

function LinkedSheet({ sheet, csrfToken, settingsUrl }) {
  const googleUrl = safeExternalUrl(sheet.url);
  return <div className="card">
    <div className="fap-actions"><strong>{sheet.name}</strong>
      {googleUrl && <a href={googleUrl} className="btn secondary" target="_blank" rel="noopener noreferrer">Открыть Google Таблицу ↗</a>}
    </div>
    {sheet.synced && <p className="event-dash-muted">Последний обмен: {sheet.synced} МСК</p>}
    {sheet.syncUrl && <>
      <div className="fap-actions">
        <Form csrfToken={csrfToken} action={sheet.syncUrl}><input type="hidden" name="direction" value="pull" /><button className="btn secondary" type="submit">Получить из Google</button></Form>
        <Form csrfToken={csrfToken} action={sheet.syncUrl}><input type="hidden" name="direction" value="push" /><button className="btn" type="submit">Отправить в Google</button></Form>
      </div>
      {!sheet.connected && <p>Для двустороннего обмена <a href={settingsUrl}>подключите Google</a>. Публичная таблица доступна для первого импорта без ключа.</p>}
    </>}
    {sheet.warnings.length > 0 && <details className="fap-warnings">
      <summary>Проверьте план: {sheet.warnings.length} предупреждений</summary>
      <ul>{sheet.warnings.map((warning, index) => <li key={index}>{warning}</li>)}</ul>
    </details>}
  </div>;
}

const direction = { key: 'direction', label: 'Направление / позиция', mobileLabel: 'Направление',
  render: row => row.position ? `${row.direction} · ${row.position}` : row.direction };
const leaderColumns = [
  direction, { key: 'name', label: 'Имя в таблице', mobileLabel: 'Имя', render: row => row.name },
  { key: 'profile', label: 'Пользователь', render: row => row.profile
    ? <a href={row.profile.url}>{row.profile.name}</a> : <span className="pill neutral">Не привязан</span> },
  { key: 'bind', label: '', render: row => <a className="btn secondary small"
    href={row.bindUrl} data-modal="" data-modal-title="Привязать тим-лидера">Привязать</a> },
];
const responsibleColumns = [direction, { key: 'name', label: 'Ответственный', render: row => row.name }];

export function EventSheet({ title, backUrl, linkUrl, exportUrl, settingsUrl, csrfToken, sheet, leaders, responsibles }) {
  return <>
    <PageHeader title="Таблица смен" backUrl={backUrl} backLabel={title}>
      <div className="fap-actions"><a className="btn" href={linkUrl} data-modal="" data-modal-title="Связать таблицу">Связать таблицу</a><SheetHelp />
        <a className="btn secondary" href={exportUrl}>Скачать XLSX</a><a className="btn secondary" href={settingsUrl}>Настроить Google</a>
      </div>
    </PageHeader>
    {sheet ? <LinkedSheet {...{ sheet, csrfToken, settingsUrl }} />
      : <div className="card"><p>Таблица ещё не связана. Загрузите план FaP или добавьте ссылку Google Таблицы.</p></div>}
    <DataTable rows={leaders} columns={leaderColumns} sortable={false} hideable={false}
      heading={<><h2>Тим-лидеры из таблицы</h2><p className="event-dash-muted">Имена не объединяются автоматически. Выберите соответствующего тим-лидера платформы для назначения на позиции направления.</p></>}
      emptyText="Имен тим-лидеров в таблице пока нет." />
    <DataTable rows={responsibles} columns={responsibleColumns} sortable={false} hideable={false}
      heading={<><h2>Ответственные за зоны</h2><p className="event-dash-muted">Отдельные контакты мероприятия. Роли менеджеров платформы не меняются.</p></>}
      emptyText="Ответственные не указаны." />
  </>;
}
