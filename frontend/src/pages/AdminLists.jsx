import React from 'react';
import { Action } from '../components.jsx';
import { DataTable } from '../components/DataTable.jsx';
import { PageHeader, EmptyState, PostAction } from '../components/Content.jsx';

const textColumn = (key, label) => ({key, label, render: row => row[key]});

export function RoleInvitations({ rows, csrfToken, createUrl }) {
  const columns = [
    textColumn('role', 'Роль'), textColumn('creator', 'Создал'),
    textColumn('expires', 'Действует до, МСК'), textColumn('count', 'Использований'),
    textColumn('status', 'Статус'),
    {key: 'actions', label: '', render: row => <>
      <Action href={row.detailUrl} secondary modalTitle="Использования приглашения">Открыть</Action>
      {row.revokeUrl && <PostAction url={row.revokeUrl} csrfToken={csrfToken} secondary small>Отозвать ссылку</PostAction>}
    </>},
  ];
  return <>
    <PageHeader title="Приглашения"><Action href={createUrl} modalTitle="Создать ссылку приглашения">Создать ссылку</Action></PageHeader>
    <p className="event-dash-muted">Ссылка выдаёт выбранную роль после входа или регистрации. До окончания срока ей могут воспользоваться несколько пользователей. Полученные права сохраняются.</p>
    <DataTable columns={columns} rows={rows} emptyText="Приглашений пока нет." sortable={false} />
  </>;
}

export function EventArchive({ rows, ttl, settingsUrl, csrfToken }) {
  const columns = [
    {key: 'name', label: 'Мероприятие', render: row => <b>{row.name}</b>},
    textColumn('author', 'Удалил'), textColumn('archived', 'Когда'), textColumn('purge', 'Удалится окончательно'),
    {key: 'actions', label: '', render: row => <PostAction url={row.restoreUrl} csrfToken={csrfToken}>Вернуть</PostAction>},
  ];
  return <>
    <PageHeader title="Архив мероприятий" backUrl={settingsUrl} backLabel="Настройки" />
    <p className="landing-muted">Удалённые мероприятия хранятся здесь {ttl} часа: их не видно в списках, боте и рассылках, но все функции, смены, заявки и явка сохранены. «Вернуть» восстанавливает мероприятие целиком. По истечении срока оно удаляется окончательно.</p>
    {rows.length ? <DataTable columns={columns} rows={rows} sortable={false} hideable={false} emptyText="Архив пуст" /> :
      <EmptyState title="Архив пуст">Здесь появятся мероприятия, которые удалили за последние сутки.</EmptyState>}
  </>;
}
