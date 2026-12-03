import React from 'react';
import { Action, Pill } from '../components.jsx';
import { DataTable } from '../components/DataTable.jsx';
import { PageHeader, CardHeading, TelegramLink } from '../components/Content.jsx';

const eventColumns = [
  { key: 'name', label: 'Название', render: row => <a href={row.href}>{row.title}</a> },
  { key: 'status', label: 'Статус', render: row => <Pill tone={row.status.tone}>{row.status.label}</Pill> },
];
const contactColumns = [
  { key: 'name', label: 'ФИО', render: row => <a href={row.href}>{row.name}</a> },
  { key: 'phone', label: 'Телефон', render: row => <span className="mono">{row.phone}</span> },
];

function EditAction({ editUrl, name, children = 'Редактировать' }) {
  return <Action href={editUrl} secondary modalTitle={'Редактировать: ' + name}>{children}</Action>;
}

function RelatedEvents({ rows, title }) {
  return <DataTable columns={eventColumns} rows={rows} heading={<CardHeading title={title} />}
    emptyText="Мероприятий нет." sortable={false} hideable={false} />;
}

export function Organization({ name, editUrl, description, metrics, rating, comment, events, organizers }) {
  return <>
    <PageHeader title={name}><EditAction {...{editUrl, name}} /></PageHeader>
    <div className="card">
      <p>{description}</p>
      <p>{metrics.map((metric, i) => <React.Fragment key={metric.label}>{i > 0 && ' · '}{metric.label}: {metric.value}</React.Fragment>)}</p>
      <p>Рейтинг: {rating}</p><p>Комментарий: {comment}</p>
    </div>
    <RelatedEvents rows={events} title="Мероприятия" />
    <DataTable columns={contactColumns} rows={organizers} sortable={false} hideable={false}
      heading={<CardHeading title="Контактные лица"><EditAction {...{editUrl, name}}>＋ Привязать организатора</EditAction></CardHeading>}
      emptyText="Контактные лица не указаны." />
  </>;
}

export function Organizer({ name, editUrl, contacts, organizations, events, interactions }) {
  return <>
    <PageHeader title={name}><EditAction {...{editUrl, name}} /></PageHeader>
    <div className="card"><h3>Контакты</h3>
      {contacts.map(contact => <p key={contact.label}>{contact.label}: {contact.telegram ? <TelegramLink name={contact.value} /> : contact.value}</p>)}
    </div>
    <div className="card">
      <CardHeading title="Организации"><EditAction {...{editUrl, name}}>＋ Привязать организацию</EditAction></CardHeading>
      {organizations.length ? organizations.map(org => <p key={org.id}><a href={org.href}>{org.name}</a></p>) : <p>Не привязан ни к одной организации.</p>}
    </div>
    <RelatedEvents rows={events} title="Мероприятия (контактное лицо)" />
    <div className="card"><h3>История взаимодействия</h3>
      {interactions.length ? interactions.map(log => <p key={log.id}>{log.date} — {log.type} ({log.author}): {log.note}</p>) : <p>Записей о взаимодействии пока нет.</p>}
    </div>
  </>;
}
