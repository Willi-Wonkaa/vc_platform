import React from 'react';
import { ConfirmedForm, Form } from '../components/Form.jsx';
import { PageHeader } from '../components/Content.jsx';
import { DataTable } from '../components/DataTable.jsx';
import { UserPicker } from '../components/UserPicker.jsx';

export function PoolFilters({ title, groupUrl, days, selected, query, hideTaken }) {
  return <>
    <PageHeader title="Пул заявок" backUrl={groupUrl} backLabel={title} />
    <p className="muted">Волонтёры, подавшие заявку на всё мероприятие: строка на каждый день. Выберите несколько дней — человек соберётся в одну строку со счётчиком совпавших дней. «Забрать» создаёт заявку на вашу позицию и одобряет смены в эти дни.</p>
    <form method="get" className="card" style={{ display: 'flex', gap: 12, alignItems: 'flex-end', flexWrap: 'wrap' }}>
      <div className="field" style={{ minWidth: 260, flex: 1 }}>
        <label htmlFor="pool-days-filter">Дни</label>
        <div className="category-chips" data-chip-select="pool-days-filter" data-chip-empty="Все дни">
          <div className="cat-chips-row" data-chips-selected="" />
          <div className="cat-chips-available-wrap"><div className="cat-chips-row" data-chips-available="" /></div>
        </div>
        <select multiple hidden id="pool-days-filter" name="days" defaultValue={selected}>
          {days.map(day => <option value={day.value} key={day.value}>{day.label}</option>)}
        </select>
      </div>
      <input type="search" name="q" defaultValue={query} placeholder="Поиск по имени, @нику…" style={{ maxWidth: 260, margin: 0 }} />
      <label style={{ display: 'flex', alignItems: 'center', gap: 8, margin: 0 }}>
        <input type="checkbox" name="hide_taken" value="1" defaultChecked={hideTaken} style={{ width: 'auto', margin: 0 }} /> Скрыть забранных
      </label>
      <button type="submit" className="btn">Применить</button>
    </form>
  </>;
}

export function GroupHQ({ rows, addUrl, removeUrl, csrfToken }) {
  const columns = [
    { key: 'day', label: 'День', render: row => row.label },
    { key: 'hq', label: 'Штаб', render: row => <>
      {row.people.map(person => <ConfirmedForm key={person.id} csrfToken={csrfToken} action={removeUrl} className="inline"
        question={`Снять ${person.label} со штаба ${row.shortDay}?`}>
        <input type="hidden" name="day" value={row.id} /><input type="hidden" name="user" value={person.id} />
        <span className="pill info">{person.label} <button type="submit" className="cat-chip-x" aria-label="Снять">×</button></span>
      </ConfirmedForm>)}
      {row.automatic.map(person => <span className="pill" key={person.id}>{person.label} <span className="muted">по функции</span></span>)}
      {!row.people.length && !row.automatic.length && <span className="muted">—</span>}
    </> },
  ];
  return <DataTable rows={rows} columns={columns} sortable={false} hideable={false} cardStyle={{ marginTop: '1rem' }}
    emptyText="У мероприятия пока нет смен." heading={<>
      <h2 style={{ margin: '0 0 .5rem' }}>Штаб по дням</h2>
      <p className="muted" style={{ marginTop: 0 }}>В свой день штаб видит все позиции и набор, сканирует QR, выдаёт обеды и значки и получает запросы чек-ина волонтёров. Заявки не обрабатывает.</p>
    </>} afterTable={rows.length > 0 && <Form action={addUrl} csrfToken={csrfToken} className="event-form" style={{ marginTop: '.75rem' }}>
      <div className="field"><label htmlFor="hq-day">День</label>
        <select id="hq-day" name="day">{rows.map(row => <option value={row.id} key={row.id}>{row.label}</option>)}</select>
      </div>
      <div className="field"><label>Кто</label><UserPicker placeholder="Начните вводить имя или фамилию…" /></div>
      <button type="submit" className="btn secondary">Назначить штабом</button>
    </Form>} />;
}

const sheetHelp = [
  '1. Загрузите XLSX на Google Диск и откройте его в Google Таблицах. Для файла Excel выберите «Файл → Сохранить как Google Таблицы».',
  '2. Нужная вкладка должна называться «Смены».',
  '3. В «Настройках доступа» выберите «Все, у кого есть ссылка → Читатель».',
  '4. Скопируйте адрес таблицы из браузера.',
  '5. Нажмите «Связать таблицу», вставьте ссылку и сохраните.',
  '6. Для отправки изменений подключите JSON-ключ через «Настроить Google» и выдайте указанному там аккаунту доступ редактора. Затем нажмите «Отправить в Google», чтобы сохранить служебные ID. Дальше используйте кнопки обмена.',
].join('\n');

export function GroupToolbar({ title, eventsUrl, sheetUrl, dashboardUrl, rosterUrl, poolUrl, requestUrl, requestLabel, applyUrl, manager, csrfToken }) {
  return <div className="page-header">
    <div><a href={eventsUrl}>Мероприятия</a><h1>{title}</h1><h2>Функции</h2></div>
    <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
      {manager && <a className="btn secondary" href={manager.exportUrl} download>Скачать Excel участников</a>}
      {sheetUrl && <a className="btn secondary" href={sheetUrl} target="_blank" rel="noopener noreferrer">Google Таблица ↗</a>}
      {manager && <>
        <span className="fap-actions"><a className="btn secondary" href={manager.sheetEditUrl} data-modal="" data-modal-title="Связать таблицу">Связать таблицу</a>
          <span className="fap-help" tabIndex={0} role="img" aria-label="Как связать таблицу. Подробная инструкция — на странице настройки таблицы." title={sheetHelp}>?</span>
        </span>
        <a className="btn secondary" href={manager.planUrl}>План и обмен</a>
      </>}
      {dashboardUrl && <a className="btn secondary" href={dashboardUrl}>Дашборд дня</a>}
      {rosterUrl && <a className="btn secondary" href={rosterUrl}>Общий список</a>}
      {poolUrl && <a className="btn secondary" href={poolUrl}>Пул заявок</a>}
      {requestUrl && <a className="btn secondary" href={requestUrl} data-modal="" data-modal-title="Подать заявку на мероприятие">{requestLabel}</a>}
      <a href={applyUrl} className={manager ? 'btn secondary' : 'btn'} data-modal="" data-modal-title="Подать заявку на позицию" data-tour="events-apply">📝 Подать заявку</a>
      {manager && <>
        <a href={manager.editUrl} className="btn secondary" data-modal="" data-modal-title="Редактировать мероприятие">Мероприятие: изменить</a>
        <a href={manager.deleteUrl} className="btn danger" data-modal="" data-modal-title="Удалить мероприятие">Удалить</a>
        <a href={manager.addUrl} className="btn" data-modal="" data-modal-title={`Новая функция: ${title}`} data-tour="events-create">+ Функция</a>
        <ConfirmedForm action={manager.recruitUrl} csrfToken={csrfToken} className="inline" question={manager.recruitOpen
          ? `Закрыть набор на всё мероприятие «${title}»? Набор закроется на всех открытых сменах всех функций.`
          : `Открыть набор на всё мероприятие «${title}»? Все функции будут опубликованы, набор откроется на все будущие смены (кроме уже укомплектованных).`}>
          <button type="submit" className="btn secondary">{manager.recruitOpen ? 'Закрыть' : 'Открыть'} набор на всё мероприятие</button>
        </ConfirmedForm>
        {manager.closeUrl && <a href={manager.closeUrl} className="btn danger">Закрыть всё мероприятие</a>}
      </>}
    </div>
  </div>;
}
