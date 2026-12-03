import React from 'react';
import { Action, Pill } from '../components.jsx';
import { DataTable } from '../components/DataTable.jsx';
import { RecruitmentMeter } from '../components/RecruitmentMeter.jsx';

const columns = [
  { key: 'title', label: 'Название', sortValue: row => row.title, render: row => <a href={row.href}>{row.title}</a> },
  { key: 'managers', label: 'Менеджеры', sortValue: row => row.managers, render: row => row.managers },
  { key: 'recruit', label: 'Набор', sortValue: row => row.recruit.percent, render: row => <RecruitmentMeter {...row.recruit} allowOver /> },
  { key: 'applications', label: 'Заявки', sortValue: row => row.applications.percent, render: row => <RecruitmentMeter {...row.applications} /> },
  { key: 'dobro', label: 'Добро.ру', sortValue: row => row.dobro.status, render: row => <Pill tone={row.dobro.tone}>{row.dobro.label}</Pill> },
];

export default function EventList({ rows, createUrl }) {
  return (
    <>
      <div className="page-header">
        <h1>Мероприятия</h1>
        {createUrl && <Action href={createUrl} modalTitle="Новое мероприятие">+ Новое мероприятие</Action>}
      </div>
      <DataTable id="event-groups-table" columns={columns} rows={rows}
        search={{ placeholder: 'Поиск по названию и менеджерам…', label: 'Поиск мероприятий' }}
        emptyText="Мероприятий пока нет." />
    </>
  );
}
