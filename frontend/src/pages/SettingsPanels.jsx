import React from 'react';
import { Pill } from '../components.jsx';
import { TelegramLink } from '../components/Content.jsx';
import { DataTable } from '../components/DataTable.jsx';
import { ConfirmedForm, DjangoWidget, Form } from '../components/Form.jsx';
import { UserPicker } from '../components/UserPicker.jsx';
import { Fields } from './StandaloneForm.jsx';

const reference = {
  locations: ['Локации', 'Новая локация', 'Новая локация', 'locations-table', 'Поиск по названию, описанию…', 'Локаций пока нет.'],
  organizations: ['Организации', 'Новая организация', 'Новая организация', 'orgs-table', 'Поиск по названию…', 'Организаций пока нет.'],
  organizers: ['Организаторы', 'Новый организатор', 'Новый организатор', 'organizers-table', 'Поиск по ФИО, телефону, telegram, email…', 'Организаторов пока нет.'],
  perks: ['Плюшки', 'Новая плюшка', 'Новая плюшка', 'perks-table', 'Поиск по названию…', 'Плюшек пока нет.'],
  letters: ['Шаблоны писем', 'Новый шаблон', 'Новый шаблон письма', 'letters-table', '', 'Шаблонов писем пока нет.'],
  constants: ['Константы системы', '', '', undefined, '', 'Константы не заданы.'],
};

const compactCard = { padding: 0, overflow: 'hidden' };

function valueColumn(key, label, style = {}) {
  return { key, label, sortValue: row => row[key], render: row => row[key] || '—', ...style };
}

function numberColumn(key, label, sortKey = key) {
  return { key, label, cellClass: 'num mono', headerClass: 'num', sortValue: row => row[sortKey], render: row => row[key] };
}

function ReferenceActions({ kind, row, csrfToken }) {
  const letters = kind === 'letters';
  const question = letters ? `Удалить шаблон «${row.name}»? Он будет снят со всех мероприятий.`
    : `Удалить плюшку «${row.name}»? Она будет снята со всех мероприятий.`;
  return <>
    {letters ? <a href={row.editUrl} className="btn secondary btn-sm">Редактор</a>
      : <a href={row.editUrl} className="btn secondary btn-sm" data-modal="" data-modal-title={
        `${kind === 'constants' ? 'Изменить' : 'Редактировать'}: ${row.name}`}>Изменить</a>}
    {row.deleteUrl && <> <ConfirmedForm action={row.deleteUrl} csrfToken={csrfToken} question={question} className="inline">
      <button className="btn danger btn-sm" type="submit">Удалить</button>
    </ConfirmedForm></>}
  </>;
}

export function ReferencePanel({ kind, createUrl, rows, csrfToken }) {
  const [title, createLabel, modalTitle, id, placeholder, emptyText] = reference[kind];
  const name = valueColumn('name', 'Название');
  const actions = { key: 'actions', label: '', render: row => <ReferenceActions kind={kind} row={row} csrfToken={csrfToken} /> };
  const columns = {
    locations: [name, valueColumn('description', 'Описание', { sortValue: row => row.sortDescription }),
      { key: 'map', label: 'Карта', sortValue: row => row.mapUrl || '', render: row => row.mapUrl
        ? <a href={row.mapUrl} target="_blank" rel="noopener">Открыть карту →</a> : '—' }, actions],
    organizations: [{ ...name, render: row => <a href={row.href}>{row.name}</a> }, numberColumn('events', 'Мероприятий'),
      numberColumn('volunteers', 'Волонтёров'), numberColumn('rating', 'Рейтинг', 'sortRating')],
    organizers: [valueColumn('name', 'ФИО'), valueColumn('phone', 'Телефон', { cellClass: 'mono' }),
      { key: 'telegram', label: 'Telegram', sortValue: row => row.sortTelegram, render: row => <TelegramLink name={row.telegram} /> },
      valueColumn('email', 'Email')],
    perks: [name, actions],
    letters: [name, { key: 'background', label: 'Фон', render: row => <span className={'pill ' + (row.background ? 'success' : 'warning')}>
      {row.background ? 'PDF загружен' : 'нет фона'}</span> }, actions],
    constants: [{ ...name, cellClass: 'mono' }, valueColumn('value', 'Значение', { cellClass: 'mono' }),
      valueColumn('description', 'Описание'), actions],
  }[kind];
  const search = placeholder ? { label: placeholder, placeholder, className: 'table-search-bar' } : undefined;
  return <>
    <div className="settings-panel-head"><h2>{title}</h2>
      {createUrl && <a href={createUrl} className="btn" data-modal="" data-modal-title={modalTitle}>+ {createLabel}</a>}
    </div>
    {kind === 'letters' && <p className="field-hint" style={{ margin: '-4px 0 12px' }}>
      Загрузите оформленный PDF-макет и разместите поверх него поля (ФИО, мероприятие, часы, подпись). При выдаче письма поля заполняются автоматически.
    </p>}
    <DataTable id={id} rows={rows} columns={columns} cardStyle={compactCard} search={search}
      sortable={Boolean(search)} hideable={Boolean(search)} emptyText={emptyText}
      heading={kind === 'constants' && <p style={{ color: 'var(--text-secondary)', fontSize: '.85rem', padding: '16px 20px 0' }}>
        Изменение значения требует решения простого примера — он появляется только при попытке реально изменить значение.
      </p>} />
  </>;
}

export function SeasonPanel({ rows, action, fields, csrfToken }) {
  const columns = [
    valueColumn('start', 'Начало', { cellClass: 'mono' }),
    valueColumn('end', 'Конец', { cellClass: 'mono', render: row => row.end || <Pill tone="warning">Бессрочный — задайте дату конца</Pill> }),
    valueColumn('created', 'Создан', { cellClass: 'mono' }),
    { key: 'actions', label: '', render: row => <ConfirmedForm action={action} csrfToken={csrfToken} className="inline"
      question="Закрыть сезон? Churn будет зафиксирован, сезонные счётчики обнулены.">
      <input type="hidden" name="action" value="close_season" /><input type="hidden" name="season_id" value={row.id} />
      <button type="submit" className="btn danger" style={{ padding: '6px 12px' }}>Закрыть сезон</button>
    </ConfirmedForm> },
  ];
  return <>
    <div className="settings-panel-head"><h2>Сезоны</h2></div>
    <DataTable rows={rows} columns={columns} sortable={false} hideable={false} emptyText="Сезонов пока нет."
      heading={<p style={{ color: 'var(--text-secondary)', fontSize: '.85rem' }}>
        Закрытие сезона фиксирует churn в истории (carryover), обнуляет сезонные счётчики и создаёт новый бессрочный сезон, если следующий не задан.
      </p>} afterTable={<Form action={action} csrfToken={csrfToken} style={{ marginTop: '1rem', maxWidth: 400 }}>
        <input type="hidden" name="action" value="add_season" /><Fields {...fields} />
        <button type="submit" className="btn secondary">Добавить сезон</button>
      </Form>} />
  </>;
}

function SettingsHeading({ title, create, label, modalTitle = label }) {
  return <div className="settings-panel-head"><h2>{title}</h2>
    {create && <a href={create} className="btn" data-modal="" data-modal-title={modalTitle}>+ {label}</a>}
  </div>;
}

function DeleteButton({ url, csrfToken, question, children = 'Удалить', danger = true }) {
  return <ConfirmedForm action={url} csrfToken={csrfToken} className="inline" question={question}>
    <button type="submit" className={'btn btn-sm ' + (danger ? 'danger' : 'secondary')}>{children}</button>
  </ConfirmedForm>;
}

function CatalogActions({ row, csrfToken, question }) {
  return <>
    {row.positionUrl && <a href={row.positionUrl} className="btn secondary btn-sm" data-modal=""
      data-modal-title={'Новая позиция: ' + row.name}>+ Позиция</a>}{' '}
    <a href={row.editUrl} className="btn secondary btn-sm" data-modal=""
      data-modal-title={'Редактировать: ' + row.name}>Изменить</a>{' '}
    <DeleteButton url={row.deleteUrl} csrfToken={csrfToken} question={question} />
  </>;
}

export function CategoriesPanel({ createTheme, createFunction, createPosition, themes, functions, positions, csrfToken }) {
  const actions = question => ({ key: 'actions', label: '', render: row => <CatalogActions row={row}
    csrfToken={csrfToken} question={question(row.name)} /> });
  const themesColumns = [valueColumn('name', 'Категория'), numberColumn('count', 'Функций по умолчанию'),
    actions(name => `Удалить категорию «${name}»? Она снимется со всех позиций, достижение за неё удалится.`)];
  const functionColumns = [valueColumn('name', 'Функция'), valueColumn('categories', 'Категории по умолчанию', { sortValue: undefined }),
    numberColumn('count', 'Позиций в пуле'), actions(name => `Удалить функцию «${name}»? Она будет снята со всех позиций, её позиции пула удалятся.`)];
  const positionColumns = [valueColumn('name', 'Позиция'), valueColumn('category', 'Функция'),
    actions(name => `Удалить позицию «${name}» из пула?`)];
  const search = placeholder => ({ label: placeholder, placeholder, className: 'table-search-bar' });
  return <>
    <SettingsHeading title="Категории забегов" create={createTheme} label="Новая категория" />
    <p className="muted">Тематические категории («Старт», «Дистанция», «Выдача стартовых пакетов»…): по ним считаются достижения и отчёты. Позиция получает их от своей функции, их можно поменять вручную.</p>
    <DataTable id="themes-table" rows={themes} columns={themesColumns} cardStyle={compactCard} hideable={false} emptyText="Категорий пока нет." />
    <div style={{ marginTop: '1.5rem' }}><SettingsHeading title="Функции" create={createFunction} label="Новая функция" /></div>
    <p className="muted">Функции — блоки ФиП («Волонтёры дистанции», «Организация выдачи пакетов участников»…), общие для всех забегов. У каждой — роли из пула и категории, которые она сама проставляет позиции.</p>
    <DataTable id="categories-table" rows={functions} columns={functionColumns} cardStyle={compactCard}
      search={search('Поиск функции…')} emptyText="Функций пока нет." />
    <div style={{ marginTop: '1.5rem' }}><SettingsHeading title="Позиции пула" create={createPosition}
      label="Новая позиция" modalTitle="Новая позиция пула" /></div>
    <DataTable id="position-templates-table" rows={positions} columns={positionColumns} cardStyle={compactCard}
      search={search('Поиск позиции или функции…')} emptyText="Позиций в пуле пока нет." />
  </>;
}

export function HardBanPanel({ addUrl, rows, csrfToken }) {
  const columns = [
    valueColumn('nick', 'Ник', { render: row => <>@{row.nick}{row.telegramId && <div className="muted">id {row.telegramId}</div>}</> }),
    { key: 'profile', label: 'Профиль', render: row => row.profile ? <a href={row.profile}>{row.name}</a> : <span className="muted">не найден</span> },
    { key: 'note', label: 'Причина', render: row => <span style={{ whiteSpace: 'pre-line' }}>{row.note || '—'}</span> },
    valueColumn('by', 'Добавил', { sortValue: row => row.sortWhen, render: row => <>{row.by}<div className="muted">{row.when}</div></> }),
    { key: 'actions', label: '', render: row => <DeleteButton url={row.deleteUrl} csrfToken={csrfToken}
      question={`Убрать @${row.nick} из стоп-листа?`} danger={false}>Убрать</DeleteButton> },
  ];
  const placeholder = 'Поиск по нику, имени, причине…';
  return <>
    <SettingsHeading title="Стоп-лист" />
    <p className="muted">Людям из этого списка бот отвечает стандартной отбивкой и больше ничего не делает, на сайт они не входят, уведомления им не уходят. Это не чёрный список: тот ставится в профиле тем, кого просто больше не берём на смены.</p>
    <div className="card"><h3 style={{ marginTop: 0 }}>Добавить</h3><Form action={addUrl} csrfToken={csrfToken} className="event-form">
      <div className="field"><label htmlFor="hard-ban-usernames">Ники Telegram</label>
        <textarea id="hard-ban-usernames" name="usernames" rows={3} required placeholder="@nick1, @nick2 — через пробел, запятую или с новой строки" /></div>
      <div className="field"><label htmlFor="hard-ban-note">Причина (видят только менеджеры)</label>
        <textarea id="hard-ban-note" name="note" rows={2} /></div>
      <button type="submit" className="btn danger">Добавить в стоп-лист</button>
    </Form></div>
    <DataTable id="hard-ban-table" rows={rows} columns={columns} cardStyle={compactCard} emptyText="Стоп-лист пуст."
      search={{ label: placeholder, placeholder, className: 'table-search-bar' }} />
  </>;
}

const pickerPlaceholder = 'Начните вводить имя или фамилию…';
function RequirementExceptions({ row, csrfToken }) {
  const columns = [
    { key: 'name', label: 'Волонтёр', render: item => <a href={item.profile}>{item.name}</a> },
    valueColumn('reason', 'Причина'),
    { key: 'remove', label: '', render: item => <DeleteButton url={item.removeUrl} csrfToken={csrfToken}
      question={`Снять отметку «не соответствует» для ${item.name}?`} danger={false}>Снять</DeleteButton> },
  ];
  return <details>
    <summary style={{ cursor: 'pointer', color: 'var(--text-secondary)', fontSize: 13 }}>Не соответствуют ({row.exceptions.length}) — раскрыть список</summary>
    <DataTable rows={row.exceptions} columns={columns} cardStyle={{ margin: '10px 0 12px', display: 'contents' }}
      cardClass={null} hideable={false} sortable={false} emptyText="Пока никто не отмечен." />
    <Form action={row.addUrl} csrfToken={csrfToken}>
      <div className="field"><label>Волонтёр</label><UserPicker placeholder={pickerPlaceholder} emptyText="Волонтёр не выбран" linkable /></div>
      <div className="field" style={{ maxWidth: 280 }}><label>Причина</label><DjangoWidget field={{ widgetHtml: row.reasonWidget }} /></div>
      <button type="submit" className="btn secondary btn-sm">Добавить в исключения</button>
    </Form>
  </details>;
}

export function RequirementsPanel({ createUrl, rows, csrfToken }) {
  const descriptionStyle = { color: 'var(--text-secondary)', fontSize: 13, margin: 0 };
  return <>
    <SettingsHeading title="Требования к волонтёрам" create={createUrl} label="Новое требование" />
    <p style={{ color: 'var(--text-secondary)' }}>По умолчанию все волонтёры соответствуют всем требованиям. Ниже — те, кто отмечен как
      <b> несоответствующий</b> (белый список исключений). При подаче заявки на меро с этим требованием их заявка автоматически уходит в резерв.</p>
    {rows.length ? rows.map(row => <div className="card" key={row.id} style={compactCard}>
      <div style={{ padding: '20px 20px 0', display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: 12, flexWrap: 'wrap' }}>
        <div><h3 style={{ margin: '0 0 4px' }}>{row.name}</h3>
          {row.description && <p style={descriptionStyle}>{row.description}</p>}
          {row.automatic && <Pill tone="info">Проверяется автоматически по дате рождения</Pill>}
        </div>
        <div style={{ display: 'flex', gap: 6 }}><CatalogActions row={row} csrfToken={csrfToken}
          question={`Удалить требование «${row.name}»? Оно будет снято со всех мероприятий и волонтёров.`} /></div>
      </div>
      <div style={{ padding: '16px 20px' }}>{row.automatic
        ? <p style={descriptionStyle}>Возраст проверяется автоматически по дате рождения в профиле — вручную отмечать исключения не нужно.</p>
        : <RequirementExceptions row={row} csrfToken={csrfToken} />}</div>
    </div>) : <div className="card"><p>Требований пока нет.</p></div>}
  </>;
}

const roles = {
  assign_manager: ['Назначить менеджером', 'Выбранные волонтёры получат роль менеджера. Список содержит только тех, кто ещё не является менеджером.', 'назначить менеджером', 'not_manager'],
  revoke_manager: ['Снять роль менеджера', 'У выбранных пользователей роль менеджера будет отозвана. Список содержит только действующих менеджеров.', 'снять роль менеджера у', 'manager'],
  assign_team_lead: ['Назначить тим-лидером', 'Выбранные волонтёры получат роль тим-лидера. Список содержит только тех, кто ещё не является тим-лидером.', 'назначить тим-лидером', 'not_team_lead'],
  revoke_team_lead: ['Снять роль тим-лидера', 'У выбранных пользователей роль тим-лидера будет отозвана. Список содержит только действующих тим-лидеров.', 'снять роль тим-лидера у', 'team_lead'],
};

function RoleSection({ action, count, preselect, question, csrfToken }) {
  const [title, hint, verb, filter] = roles[action];
  const captchaId = action + '-captcha';
  return <div className="card"><h3>{title}</h3><p style={{ color: 'var(--text-secondary)', fontSize: '.85rem' }}>{hint}</p>
    {count ? <Form csrfToken={csrfToken} data-role-form="" data-confirm-verb={verb}>
      <input type="hidden" name="action" value={action} />
      <div className="field"><label>Поиск ({count} доступно)</label>
        <UserPicker placeholder={pickerPlaceholder} fieldName={action + '-users'} emptyText="Никто не выбран"
          filter={filter} preselect={preselect || undefined} multiple />
      </div>
      <div className="field" style={{ maxWidth: 220 }}><label htmlFor={captchaId}>{question} =</label>
        <input type="number" id={captchaId} name="captcha_answer" required /></div>
      <button type="submit" className={'btn' + (action.startsWith('revoke') ? ' danger' : '')}>{title}</button>
    </Form> : <p style={{ color: 'var(--text-secondary)' }}>Подходящих пользователей нет.</p>}
  </div>;
}

export function RolesPanel({ sections, csrfToken, temporaryUrl, positions }) {
  return <><SettingsHeading title={temporaryUrl ? 'Тим-лидеры' : 'Менеджеры'} />
    {sections.map(section => <RoleSection key={section.action} {...section} csrfToken={csrfToken} />)}
    {temporaryUrl && <div className="card" style={{ marginTop: '1rem' }}>
      <h3 style={{ marginTop: 0 }}>Назначить временным тим-лидером на позицию</h3>
      <p className="muted">Человек станет тим-лидером только выбранной позиции. Вне её у него права волонтёра. Менеджеры видят его как «Тим-лидер (временный)»; сделать постоянным — кнопкой в профиле.</p>
      <Form action={temporaryUrl} csrfToken={csrfToken} className="event-form">
        <div className="field"><label htmlFor="temp-tl-position">Мероприятие и позиция</label>
          <select id="temp-tl-position" name="position" required defaultValue="">
            <option value="">— выберите позицию —</option>{positions.map(([id, title]) => <option key={id} value={id}>{title}</option>)}
          </select></div>
        <div className="field"><label>Кто</label><UserPicker placeholder={pickerPlaceholder} /></div>
        <button type="submit" className="btn">Назначить временным тим-лидером</button>
      </Form>
    </div>}
  </>;
}
