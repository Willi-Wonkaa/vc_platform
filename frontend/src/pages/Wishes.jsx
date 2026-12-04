import React from 'react';
import { Pill } from '../components.jsx';
import { PageHeader, TelegramLink } from '../components/Content.jsx';
import { DataTable } from '../components/DataTable.jsx';
import { ConfirmedForm, Form } from '../components/Form.jsx';

const rowStyle = { flexWrap: 'wrap' };
const header = { display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 12, flexWrap: 'wrap' };

function WishPerson({ row }) {
  return <>
    {row.profileUrl ? <a href={row.profileUrl}><strong>{row.name}</strong></a> : <strong>{row.name}</strong>}
    {row.fullName && <div className="muted">{row.fullName}</div>}
    {!row.profileUrl && <div className="muted" title="Аккаунт не найден по Telegram, телефону и ФИО — можно привязать через ✎">нет на платформе</div>}
    <div className="row-actions" style={rowStyle}>
      {row.telegram && <TelegramLink name={row.telegram} />}
      {row.phone && <a href={'tel:' + row.phone} className="mono">{row.phone}</a>}
    </div>
  </>;
}

function WishEvent({ row }) {
  return <>
    {row.eventUrl ? <a href={row.eventUrl}><strong>{row.event}</strong></a> : row.event ? <>
      <strong>{row.event}</strong><div className="muted" title="Мероприятие с таким названием в базе не найдено (или их несколько) — привяжется само, когда его создадут">нет в базе</div>
    </> : <span className="muted">ближайший забег</span>}
    {row.match === 'name' && <span className="pill info" title="Совпадает с названием мероприятия">по названию</span>}
    {row.match === 'dates' && <span className="pill info" title="Совпадает с днём смены мероприятия">по датам</span>}
  </>;
}

function Taken({ taken, csrfToken, next }) {
  return <>
    <span className="pill success" title={taken.dateTime}><span className="dot" />Забрали</span>
    {taken.shift ? <span>в смену <a href={taken.shift.url}>{taken.shift.label}</a>{taken.group && ` («${taken.group.title}»)`}</span>
      : taken.group && <span>в <a href={taken.group.url}>«{taken.group.title}»</a></span>}
    <span className="muted">{taken.name && `${taken.name}, `}{taken.day}{taken.archived ? ' · в архиве' : taken.hideOn && ` · в табличке до ${taken.hideOn}`}</span>
    {taken.returnUrl && <Form action={taken.returnUrl} csrfToken={csrfToken} next={next} className="inline">
      <button type="submit" className="btn secondary btn-sm" title="Снять статус «Забрали» — человек снова в желающих (заявка в смене, если была, остаётся)">↩ Вернуть в желающие</button>
    </Form>}
  </>;
}

function WishStatus({ row, csrfToken, next, groupId }) {
  return <div className="row-actions" style={rowStyle}>
    {row.taken ? <Taken taken={row.taken} csrfToken={csrfToken} next={next} /> : <>
      <Pill tone="info">Желающий</Pill>
      <Form action={row.takeUrl} csrfToken={csrfToken} next={next} className="inline">
        {groupId && <input type="hidden" name="group" value={groupId} />}
        <button type="submit" className="btn btn-sm" title="Уже договорились с человеком сами — просто отметить">✓ Забрали</button>
      </Form>
      <a href={row.takeShiftUrl} className="btn secondary btn-sm" data-modal="" data-modal-title="Забрать в смену"
        title="Выбрать смену — человек сразу попадёт в неё с одобренной заявкой">В смену…</a>
    </>}
    {row.editUrl && <>
      <a href={row.editUrl} className="btn secondary btn-sm" data-modal="" data-modal-title="Желающий: изменить" title="Изменить">✎</a>
      <ConfirmedForm action={row.deleteUrl} csrfToken={csrfToken} next={next} className="inline"
        question={`Удалить «${row.name}»${row.day ? ` на ${row.day}` : ''} из таблички желающих? Отменить будет нельзя.`}>
        <button type="submit" className="btn secondary btn-sm" title="Удалить строку">✕</button>
      </ConfirmedForm>
    </>}
  </div>;
}

function WishesTable({ rows, csrfToken, next, groupId, id, empty, search }) {
  const columns = [
    { key: 'person', label: 'Человек', sortValue: row => row.name, render: row => <WishPerson row={row} /> },
    { key: 'event', label: 'Мероприятие', sortValue: row => row.event, render: row => <WishEvent row={row} /> },
    { key: 'day', label: 'День', cellClass: 'mono', sortValue: row => row.sortDay, render: row => row.day || '—' },
    { key: 'position', label: 'Позиция', sortValue: row => row.position, render: row => row.position || '—' },
    { key: 'added', label: 'Добавил', sortValue: row => row.sortCreated, render: row => <>
      {row.author || '—'}<div className="muted">{row.created} · {row.source}</div>
      {row.message && <details><summary className="muted">сообщение</summary><div style={{ whiteSpace: 'pre-wrap' }}>{row.message}</div></details>}
    </> },
    { key: 'taken', label: 'Статус', sortValue: row => Number(Boolean(row.taken)),
      render: row => <WishStatus row={row} csrfToken={csrfToken} next={next} groupId={groupId} /> },
  ];
  return <DataTable id={id} columns={columns} rows={rows} hideable={false} emptyText={empty} search={search}
    cardClass={groupId ? null : ''} cardStyle={groupId ? { display: 'contents' } : { padding: 0, overflow: 'hidden' }} />;
}

function AddWish({ url, small = false }) {
  return <a href={url} className={small ? 'btn secondary btn-sm' : 'btn'} data-modal="" data-modal-title="Добавить желающих">{small ? '+ Добавить' : '+ Добавить желающих'}</a>;
}

export function Wishes({ profileUrl, addUrl, hideDays, filters, toggle, rows, csrfToken, next }) {
  const placeholder = 'Поиск по имени, @юзернейму, забегу, позиции…';
  return <>
    <PageHeader title="Табличка желающих" backUrl={profileUrl} backLabel="Профиль"><AddWish url={addUrl} /></PageHeader>
    <p className="muted">Люди, которые заранее попросились на следующий забег. На странице мероприятия они показываются сами — по названию или датам; там же их отмечают «✓ Забрал». Статус «Забрали» висит {hideDays} дн. или до конца мероприятия, потом человек уходит в архив. В боте — кнопка «🙋 Желающие».</p>
    <div style={header}>
      <nav className="tabs" aria-label="Фильтр таблички">{filters.map(filter => <a key={filter.url} href={filter.url}
        className={filter.active ? 'active' : undefined}>{filter.label}</a>)}</nav>
      {toggle && <a href={toggle.url} className="btn secondary btn-sm">{toggle.label}</a>}
    </div>
    <WishesTable id="wishes-table" rows={rows} next={next} csrfToken={csrfToken}
      empty="Здесь пока никого. Нажмите «+ Добавить желающих» и вставьте сообщение из чата."
      search={{ label: placeholder, placeholder, className: 'table-search-bar' }} />
  </>;
}

export function GroupWishes({ groupId, openCount, addUrl, listUrl, toggle, matched, others, csrfToken, next }) {
  return <div className="card" id="wishes" style={{ padding: 0, overflow: 'hidden' }}>
    <div style={{ ...header, padding: '16px 16px 8px' }}>
      <h2 style={{ margin: 0 }}>🙋 Желающие{openCount > 0 && <> <span className="pill info">{openCount}</span></>}</h2>
      <div className="row-actions"><a href={toggle.url} className="btn secondary btn-sm">{toggle.label}</a>
        <AddWish url={addUrl} small /><a href={listUrl} className="btn secondary btn-sm">Вся табличка</a>
      </div>
    </div>
    <WishesTable id="group-wishes-table" rows={matched} next={next} csrfToken={csrfToken} groupId={groupId}
      empty="Под это мероприятие (по названию или датам) пока никто не просился." />
    {others.length > 0 && <details style={{ padding: '8px 16px 16px' }}>
      <summary>Остальные желающие без совпадения ({others.length})</summary>
      <WishesTable id="group-wishes-others" rows={others} next={next} csrfToken={csrfToken} groupId={groupId} empty="Пока никого." />
    </details>}
  </div>;
}
