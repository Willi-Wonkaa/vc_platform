import React from 'react';
import { PageHeader } from '../components/Content.jsx';
import { Form, ConfirmedForm } from '../components/Form.jsx';
import { DataTable } from '../components/DataTable.jsx';
import { ModalForm } from './StandaloneForm.jsx';

const question = 'Откатить загрузку колонки? Участия, изменённые сотрудниками, останутся.';

function MigrationTable({ headings, children, id, className = '' }) {
  return <div className="table-scroll"><table className={'responsive-table migration-table ' + className} id={id}>
    <thead><tr>{headings.map(([label, style]) => <th key={label} className={style}>{label}</th>)}</tr></thead>
    <tbody>{children}</tbody>
  </table></div>;
}

function Table({ columns, ...props }) {
  return <DataTable {...props} columns={columns} sortable={false} hideable={false}
    cardClass={null} cardStyle={{ display: 'contents' }} tableClass="migration-table" />;
}

function Pill({ tone, children, title, hint }) {
  return <span className={['pill', tone, hint && 'migration-hint'].filter(Boolean).join(' ')}
    title={title} tabIndex={hint ? 0 : undefined}><span className="dot" />{children}</span>;
}

function Warnings({ warnings, prefix = '', inline }) {
  if (!warnings.length) return '—';
  return <details className={inline ? 'inline-details' : undefined}>
    <summary>{prefix}{warnings.length}</summary><ul>{warnings.map((warning, index) => <li key={index}>{warning}</li>)}</ul>
  </details>;
}

function Pending({ rows, empty }) {
  return rows.length ? <details><summary>{rows.length} колонок — подробнее</summary>
    <ul className="migration-pending">{rows.map(row => <li key={row.id}>«{row.name}» — <span
      className="migration-hint" title={row.state.hint}>{row.state.label}</span></li>)}</ul>
  </details> : empty;
}

const progressColumn = { key: 'loaded', label: 'Колонки', render: row => `${row.loaded} из ${row.total} загружены` };
const basesColumns = [
  { key: 'name', label: 'База', render: row => <><a href={row.url}>База {row.year}</a><br /><span className="muted">{row.filename} · {row.date}</span></> },
  { key: 'people', label: 'Люди', render: row => row.peopleLoaded ? <Pill tone="success">загружены</Pill>
    : <Pill tone="warning" title="Откройте базу и нажмите «Загрузить людей».">не загружены</Pill> },
  progressColumn, { key: 'pending', label: 'Не загружено', cellClass: 'wrap', render: row => <Pending rows={row.pending} empty="—" /> },
];
const libraryColumns = [
  { key: 'name', label: 'ФиП', render: row => <><strong>{row.title}</strong><br /><span className="muted">{row.filename}</span></> },
  { key: 'days', label: 'Дни', render: row => row.dates.join(', ') },
  { key: 'positions', label: 'Позиций', render: row => row.positions },
  { key: 'group', label: 'Мероприятие', render: row => row.group ? <><a href={row.group.url}>{row.group.title}</a> · v{row.version}</>
    : <Pill tone={row.groupDeleted ? 'warning' : ''}>{row.groupDeleted ? 'мероприятие удалено' : 'не привязан'}</Pill> },
  { key: 'warnings', label: 'Предупреждения', cellClass: 'wrap', render: row => <Warnings warnings={row.warnings} /> },
];
const groupsColumns = [
  { key: 'name', label: 'Мероприятие', render: row => <a href={row.url}>{row.title}</a> },
  { key: 'plans', label: 'ФиП', render: row => row.documents.map(document => `v${document.version} (${document.date})`).join(', ') || 'без ФиП' },
  progressColumn, { key: 'pending', label: 'Не загружено', cellClass: 'wrap', render: row => <Pending rows={row.pending} empty="всё загружено" /> },
];

export function MigrationHub({ settingsUrl, bases, library, groups, baseForm, fapForm }) {
  return <><PageHeader title="Миграция старой базы"><a className="btn secondary" href={settingsUrl}>Настройки</a></PageHeader>
    <div className="card"><h2>Как идёт миграция</h2><ol className="migration-steps">
      <li><strong>База → люди.</strong> Загрузите файл базы (одна база — один год) и запустите загрузку людей — она идёт в фоне, с процентом и отменой.</li>
      <li><strong>ФиП.</strong> Загрузите сразу все файлы «Функции и позиции» в «Библиотеку ФиП» ниже.</li>
      <li><strong>Колонки базы ↔ ФиП.</strong> На странице базы для каждой колонки выберите ФиП и его день: мероприятие, позиции и смены создадутся сами. Колонки без ФиП можно собрать в мероприятие вручную.</li>
      <li><strong>Сопоставление.</strong> На странице мероприятия для каждого уникального значения выберите функцию. Роль определяется по тексту.</li>
      <li><strong>Загрузка колонок</strong> — в фоне; повтор не создаёт дублей, изменённое сопоставление переносит участия.</li>
    </ol></div>
    <div className="card" id="bases"><h2>Базы</h2>
      <div className="migration-upload"><p className="muted">Одна база — один год. Год можно не указывать: он возьмётся из имени файла или из дат в заголовках колонок. Если отправить сюда файл ФиП, он попадёт в библиотеку ФиП.</p>
        <ModalForm {...baseForm} /></div>
      <Table rows={bases} columns={basesColumns} emptyText="Баз пока нет." />
    </div>
    <div className="card" id="fap-library"><h2>Библиотека ФиП · {library.length}</h2>
      <div className="migration-upload"><p className="muted">Можно выбрать сразу несколько файлов. Читается только лист «Смены»; к мероприятиям файлы привязываются на странице базы (таблица «Колонки базы ↔ ФиП»).</p>
        <ModalForm {...fapForm} /></div>
      <Table rows={library} columns={libraryColumns} emptyText="Файлов ФиП пока нет." />
    </div>
    <div className="card"><h2>Мероприятия из баз</h2><Table rows={groups} columns={groupsColumns}
      emptyText="Мероприятий из баз пока нет — сопоставьте колонки базы с ФиП на странице базы." /></div>
  </>;
}

export function MigrationJob({ url, state, csrfToken, next, reload }) {
  return <div className="migration-job" role="status" data-migration-job="" data-status-url={url}
    data-reload-on-finish={reload ? '' : undefined}>
    <div className="migration-job-head"><span data-job-label="">{state.label}</span>
      {state.status === 'running' && <button className="btn secondary btn-sm" type="button" data-job-cancel="">Отменить загрузку</button>}</div>
    <div className="migration-job-track"><div className="migration-job-bar" data-job-bar="" style={{ width: state.percent + '%' }} /></div>
    <p className="migration-job-message" data-job-message="" hidden={!state.message}>{state.message}</p>
    <Form action={url} csrfToken={csrfToken} next={next} className="migration-job-confirm" data-job-confirm="" hidden>
      <input type="hidden" name="action" value="cancel" />
      <span>Отменить загрузку? Всё, что успела создать эта загрузка, будет удалено.</span>
      <button type="submit" className="btn danger btn-sm">Да, отменить</button>
      <button type="button" className="btn secondary btn-sm" data-job-confirm-no="">Нет</button>
    </Form>
  </div>;
}

function MigrationAction({ action, csrfToken, values, confirm, className, children }) {
  const ActionForm = confirm ? ConfirmedForm : Form;
  return <ActionForm csrfToken={csrfToken} question={confirm} className={className}>
    <input type="hidden" name="action" value={action} />
    {values && Object.entries(values).flatMap(([name, value]) => [].concat(value).map(item =>
      <input key={name + '-' + item} type="hidden" name={name} value={item} />))}
    {children}
  </ActionForm>;
}

function DateInput({ name, day }) {
  return <input type="text" name={name} defaultValue={day} data-datepicker="" data-dp-popup="" data-dp-keep-empty=""
    placeholder="ДД.ММ.ГГГГ" aria-label="Дата колонки" />;
}

function BaseColumn({ row }) {
  return <tr data-fap-row="" data-column-day={row.isoDay} data-fap-chosen={row.selected ? '' : undefined}
    className={row.skipped ? 'is-muted' : undefined}>
    <td data-label="Колонка базы" className="col-header"><span style={{ whiteSpace: 'pre-line' }}>{row.header}</span>
      {row.group && <div className="muted">→ <a href={row.group.url}>{row.group.title}</a></div>}</td>
    <td data-label="Людей" className="col-count">{row.people}</td>
    <td data-label="ФиП и день" className="col-fap">
      {row.loaded ? <>{row.fap ? `${row.fap} · ${row.day}` : 'без ФиП'}<input type="hidden" name={'fap_' + row.id} value={row.selected} /></>
        : <><select name={'fap_' + row.id} aria-label="ФиП и день" data-fap-select="" defaultValue={row.selected}>
          <option value="">— без ФиП —</option>
          {row.choices.map(choice => <optgroup key={choice.days[0].value} label={choice.label}>
            {choice.days.map(day => <option key={day.value} value={day.value}>{day.label}</option>)}
          </optgroup>)}
        </select>{row.suggested && <Pill tone="info" title="Подсказка: в ФиП есть день с датой этой колонки. Сохраните, чтобы применить.">✨ подсказка</Pill>}</>}
    </td>
    <td data-label="Дата" className="col-date">{row.lockedDay ? row.day : <DateInput name={'day_' + row.id} day={row.isoDay} />}</td>
    <td data-label="Состояние" className="col-state"><Pill tone={row.state.tone} title={row.state.hint} hint>{row.state.label}</Pill>
      {row.state.code === 'unmapped' && row.group && <> <a className="migration-hint-link" href={row.group.url + '#migration-mapping'}>где?</a></>}
    </td>
  </tr>;
}

function SkipColumn({ row, csrfToken, showName }) {
  return <MigrationAction action="skip" values={{ column: row.id, value: row.skipped ? '0' : '1' }} csrfToken={csrfToken} className="inline">
    <button type="submit" className="btn secondary btn-sm">{row.skipped ? 'Вернуть' : 'Пропустить'}{showName && ': ' + row.shortTitle}</button>
  </MigrationAction>;
}

function FreeColumns({ free, csrfToken, titleHint, groups }) {
  return <MigrationAction action="create_event" csrfToken={csrfToken}>
    <div className="field"><label htmlFor="migration-columns">Колонки одного мероприятия</label>
      <div className="category-chips" data-chip-select="migration-columns" data-chip-empty="Колонки не выбраны">
        <div className="cat-chips-row" data-chips-selected="" /><div className="cat-chips-available-wrap">
          <div className="cat-chips-available-label">Свободные колонки — нажмите, чтобы добавить:</div><div className="cat-chips-row" data-chips-available="" />
        </div>
      </div>
      <select multiple name="columns" id="migration-columns">{free.map(item => <option key={item.id} value={item.id}>{item.name}</option>)}</select>
    </div>
    <div className="field"><label htmlFor="migration-title">Название мероприятия</label>
      <input id="migration-title" name="title" type="text" maxLength={255} placeholder={`Пусто — как в таблице (${titleHint})`} /></div>
    <div className="field"><label htmlFor="migration-group">…или добавить в существующее мероприятие</label>
      <select name="group" id="migration-group" defaultValue=""><option value="">— создать новое —</option>
        {groups.map(item => <option key={item.id} value={item.id}>{item.title}</option>)}
      </select></div>
    <button type="submit" className="btn">Создать мероприятие</button>
  </MigrationAction>;
}

const baseHeadings = [['Колонка базы', 'col-header'], ['Людей', 'col-count'], ['ФиП и день', 'col-fap'],
  ['Дата', 'col-date'], ['Состояние', 'col-state']];

export function MigrationBase({ year, backUrl, filename, uploaded, people, peopleLoaded, job, csrfToken,
  fapForm, columns, free, titleHint, groups }) {
  return <><PageHeader title={'База ' + year}><a className="btn secondary" href={backUrl}>Миграция</a></PageHeader>
    <div className="card"><h2>Шаг 1. Люди</h2>
      <p className="muted">{filename} · загружена {uploaded} · строк связано с аккаунтами: {people}</p>
      {job && <MigrationJob {...job} />}
      {peopleLoaded ? <p><Pill tone="success">загружены {peopleLoaded}</Pill></p>
        : <p>Новые люди получат профиль; уже известные не дублируются. Если человек сам заполнял профиль и данные расходятся — при входе он выберет актуальные. Загрузка идёт в фоне: можно уходить на другие страницы, процент виден вверху страницы.</p>}
      <MigrationAction action="load_people" csrfToken={csrfToken}><button type="submit" className="btn">{peopleLoaded ? 'Догрузить людей' : 'Загрузить людей'}</button></MigrationAction>
    </div>
    <div className="card"><h2>Шаг 2. Колонки базы ↔ ФиП</h2>
      <p>Для каждой колонки выберите файл ФиП и его день. Мероприятие создаётся по названию ФиП (или берётся то, к которому ФиП уже привязан), позиции и смены — из ФиП, дата колонки — день ФиП. ✨ — подсказка по дате колонки, проверьте и сохраните. Колонкам без ФиП укажите дату вручную (ДД.ММ.ГГГГ).</p>
      <details className="migration-inline-upload"><summary>Загрузить ещё файлы ФиП</summary><ModalForm {...fapForm} /></details>
      <label className="migration-filter"><input type="checkbox" data-hide-fap-chosen="#fap-columns-table" /> Скрыть колонки с выбранным ФиП</label>
      <MigrationAction action="map_fap" csrfToken={csrfToken}>
        <MigrationTable headings={baseHeadings} id="fap-columns-table">{columns.map(row => <BaseColumn key={row.id} row={row} />)}</MigrationTable>
        <button type="submit" className="btn">Сохранить колонки и ФиП</button>
      </MigrationAction>
    </div>
    <div className="card"><h2>Колонки без ФиП → мероприятие</h2>
      {free.length ? <FreeColumns {...{ free, titleHint, groups, csrfToken }} /> : <p>Все колонки распределены по мероприятиям или пропущены.</p>}
      <h3>Пропустить колонку</h3><p className="muted">Пропущенная колонка не загружается и не считается забытой.</p>
      <div className="migration-skip-list">{columns.filter(row => !row.group).map(row => <SkipColumn key={row.id} {...{ row, csrfToken }} showName />)}</div>
    </div>
  </>;
}

function GroupColumn({ row, csrfToken }) {
  const { state, missing } = row;
  const canLoad = ['ready', 'changed', 'loaded'].includes(state.code);
  return <tr className={row.skipped ? 'is-muted' : undefined}>
    <td data-label="Колонка" className="col-header"><span style={{ whiteSpace: 'pre-line' }}>{row.header}</span>
      <div className="muted">База {row.year}{row.fap && ' · ФиП: ' + row.fap}</div></td>
    <td data-label="Дата" className="col-date">{row.lockedDay ? row.day || '—'
      : <MigrationAction action="set_day" values={{ column: row.id }} csrfToken={csrfToken} className="migration-date-form">
        <DateInput name="day" day={row.isoDay} />
        <button type="submit" className="btn secondary btn-sm">Сохранить</button>
      </MigrationAction>}</td>
    <td data-label="Людей" className="col-count">{row.people}</td>
    <td data-label="Состояние" className="col-state"><Pill tone={state.tone} title={state.hint} hint>{state.label}</Pill>
      {state.code === 'unmapped' && <>
        <a href="#migration-mapping" className="migration-hint-link" data-show-unmapped="">показать</a>
        <div className="migration-missing">
          {missing.slice(0, 4).map((value, index) => <div key={index}>«{value}»</div>)}
          {missing.length > 4 && <div>и ещё {missing.length - 4}</div>}
        </div>
      </>}
    </td>
    <td data-label="Действия" className="migration-actions">
      {canLoad && <MigrationAction action="load" values={{ columns: row.id }} csrfToken={csrfToken} className="inline">
        <button type="submit" className="btn btn-sm">{state.code === 'ready' ? 'Загрузить' : 'Перезагрузить'}</button>
      </MigrationAction>}
      {row.loaded ? <MigrationAction action="unload" values={{ column: row.id }} csrfToken={csrfToken} confirm={question} className="inline">
        <button type="submit" className="btn secondary btn-sm">Откатить</button>
      </MigrationAction> : <SkipColumn {...{ row, csrfToken }} />}
    </td>
  </tr>;
}

const groupHeadings = [['Колонка', 'col-header'], ['Дата', 'col-date'], ['Людей', 'col-count'],
  ['Состояние', 'col-state'], ['Действия', 'col-actions']];

function ColumnList({ columns, ready, csrfToken }) {
  return <div className="card"><h2>Колонки базы</h2>
    <p className="muted">Наведите на состояние, чтобы узнать, что не так и что сделать. Дату можно ввести вручную (ДД.ММ.ГГГГ) или выбрать в календаре.</p>
    <MigrationTable headings={groupHeadings}>{columns.map(row => <GroupColumn key={row.id} {...{ row, csrfToken }} />)}</MigrationTable>
    {ready.length > 0 && <MigrationAction action="load" values={{ columns: ready }} csrfToken={csrfToken}>
      <button type="submit" className="btn">Загрузить все готовые ({ready.length}) в фоне</button>
    </MigrationAction>}
  </div>;
}

const overlapsColumns = [
  { key: 'name', label: 'Человек', render: row => <a href={row.profile.url}>{row.profile.name}</a> },
  { key: 'shifts', label: 'Смены', cellClass: 'wrap', render: row => row.shifts.map((shift, index) => <div key={index}>{shift}</div>) },
];

function Overlaps({ rows }) {
  return <div className="card"><h2>Пересечения по времени · {rows.length}</h2>
    <p>Эти люди стоят в разных позициях в одно и то же время. Это допустимо (тим-лидер может вести несколько наборов), но проверьте, нет ли ошибки в базе.</p>
    <Table rows={rows.map(row => ({ ...row, id: row.profile.id }))} columns={overlapsColumns} />
  </div>;
}

function Documents({ documents, fapForm }) {
  return <div className="card"><h2>ФиП</h2>
    {documents.length ? <ul>{documents.map(document => <li key={document.id}>
      v{document.version} · {document.title} · {document.date}{document.applied && ' · применён'}
      {document.warnings.length > 0 && <> · <Warnings warnings={document.warnings} inline prefix="предупреждений: " /></>}
    </li>)}</ul> : <p>ФиП не прикреплён. Можно загружать и без него: позиции создаются из значений базы, время смен — «не указано», часы 0. Несколько файлов сразу загружаются в «Миграция → Загрузить ФиП».</p>}
    <details className="migration-inline-upload"><summary>Загрузить новую версию ФиП для этого мероприятия</summary>
      <ModalForm {...fapForm} />
    </details>
  </div>;
}

const shiftColumns = [
  { key: 'day', label: 'День', render: row => row.day },
  { key: 'shift', label: 'Смена', cellClass: 'mono', render: row => row.shift },
  ...[['needed', 'Нужно'], ['positions', 'Позиций'], ['people', 'Из базы']].map(([key, label]) =>
    ({ key, label, cellClass: 'num', headerClass: 'num', render: row => row[key] })),
];

function Preview({ document, applied, functions }) {
  return <div className="card" id="migration-preview"><h2>Итог: функции, тим-лидеры, смены</h2>
    <p className="muted">По ФиП «{document.title}» v{document.version}{!applied && ' — ещё не применён: так получится после применения'}.
      Смена функции на день — с самого раннего check-in до самого позднего check-out; «из базы» — сколько людей встанет в смену по сопоставлению значений.</p>
    {functions.map((item, index) => <div key={index} className="migration-preview-function">
      <h3>{item.url ? <a href={item.url}>{item.name}</a> : item.name}</h3>
      <div className="migration-preview-leaders">Тим-лидеры: {item.leaders.length ? item.leaders.map((leader, index) => {
        const label = leader.name + (leader.days ? ' · ' + leader.days : '');
        return leader.profile ? <a key={index} href={leader.profile.url} className="pill success"><span className="dot" />{label}</a>
          : <Pill key={index} tone="warning" title="Не найден в базе однозначно — назначьте в функции вручную">{label} — нет в базе</Pill>;
      }) : <span className="muted">не указаны (по умолчанию в смене 1 место тим-лидера)</span>}</div>
      <Table rows={item.days.map(day => ({ ...day, id: day.day }))} columns={shiftColumns} />
    </div>)}
  </div>;
}

const mappingHeadings = [['Значение в базе', 'col-value'], ['Людей', 'col-count'], ['Функция', 'col-function']];

function MappingRow({ row, index, positions, functions }) {
  const titleId = 'new-title-' + index;
  return <tr data-mapping-row="" className={row.selected ? undefined : 'is-unmapped'}>
    <td data-label="Значение в базе" className="col-value">{row.raw}
      <input type="hidden" name={'key_' + index} value={row.key} /><input type="hidden" name={'raw_' + index} value={row.raw} />
      <div>{row.mapped ? <Pill tone="success">сохранено</Pill> : row.suggested
        ? <Pill tone="info" title="Подсказка по коду и тексту ФиП — проверьте и сохраните.">✨ подсказка</Pill>
        : <Pill tone="warning" title="Выберите функцию, «＋ Новая функция» или «Пропустить значение» и сохраните.">не выбрано</Pill>}</div>
    </td>
    <td data-label="Людей" className="col-count">{row.counts.map(item => <div key={item.id} className="mono">{item.day}: {item.count}</div>)}</td>
    <td data-label="Функция" className="col-function">
      <select name={'target_' + index} aria-label="Функция" data-target-select="" defaultValue={row.selected}>
        <option value="">— не выбрано —</option><option value="skip">Пропустить значение</option>
        {positions.length > 0 && <optgroup label="Функции мероприятия">{positions.map(position =>
          <option key={position.id} value={position.id}>{position.name}</option>)}</optgroup>}
        <optgroup label="Добавить функцию из пула">{functions.map(item =>
          <option key={item.id} value={'pool:' + item.id}>{item.name}</option>)}</optgroup>
        <option value="new">＋ Новая функция</option>
      </select>
      <div className={'migration-new-title' + (row.selected === 'new' ? '' : ' is-hidden')} data-new-title-wrap="">
        <label htmlFor={titleId}>Название новой функции</label>
        <input type="text" id={titleId} name={'title_' + index} maxLength={100} autoComplete="off" data-new-title="" />
      </div>
      {row.teamLead && <div className="muted">роль: тим-лидер (по тексту)</div>}
    </td>
  </tr>;
}

function Mappings({ url, rows, unmapped, positions, functions, csrfToken }) {
  return <div className="card" id="migration-mapping"><h2>Сопоставление значений{unmapped ? ' · не сохранено: ' + unmapped : ''}</h2>
    <p>Одно значение — одна строка на все колонки мероприятия; несопоставленные — сверху. ✨ — подсказка по номеру функции и тексту ФиП: проверьте и сохраните. Значение сопоставляется с <b>функцией</b>; человек встаёт в смену этой функции в день колонки. Роль определяется по тексту: «тим-лидер» → тим-лидер функции, остальное — волонтёр.</p>
    {rows.length ? <>
      <label className="migration-filter"><input type="checkbox" data-mapping-filter="#migration-mapping-table" /> Только несопоставленные</label>
      <Form action={url} csrfToken={csrfToken}><input type="hidden" name="action" value="save_mappings" />
        <MigrationTable headings={mappingHeadings} id="migration-mapping-table" className="mapping-table">
          {rows.map((row, index) => <MappingRow key={row.key} {...{ row, index, positions, functions }} />)}
        </MigrationTable>
        <button type="submit" className="btn">Сохранить сопоставление</button>
      </Form>
    </> : <p>У колонок мероприятия нет заполненных значений.</p>}
  </div>;
}

export function MigrationGroup({ title, url, backUrl, eventUrl, job, preview, columns, ready, overlaps,
  documents, fapForm, rows, unmapped, positions, functions, csrfToken }) {
  return <><PageHeader title={title}><div className="event-toolbar">
    <a className="btn secondary" href={eventUrl}>Открыть мероприятие</a><a className="btn secondary" href={backUrl}>Миграция</a>
  </div></PageHeader>
    {job && <MigrationJob {...job} />}{preview && <Preview {...preview} />}
    <ColumnList {...{ columns, ready, csrfToken }} />
    {overlaps.length > 0 && <Overlaps rows={overlaps} />}
    <Documents {...{ documents, fapForm }} />
    <Mappings {...{ url, rows, unmapped, positions, functions, csrfToken }} />
  </>;
}
