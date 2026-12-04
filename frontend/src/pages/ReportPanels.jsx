import React from 'react';
import { Pill } from '../components.jsx';

function ReportHead({ title, children }) {
  return <div className="report-panel-head"><h2>{title}</h2><div className="report-panel-actions">{children}</div></div>;
}

function Chart({ title, empty, children }) {
  return <div className="card chart-card chart-card--half">
    <h3>{title}</h3>{children || <p className="chart-empty">{empty}</p>}
  </div>;
}

function AttendanceDonut({ attended, absent_excused, absent_unexcused, total, attPct, excPct }) {
  if (!total) return null;
  const legend = [
    ['seg-attended', 'Пришли', attended], ['seg-excused', 'Уважит.', absent_excused], ['seg-unexcused', 'Без предупр.', absent_unexcused],
  ];
  return <div className="donut-wrap">
    <div className="donut" style={{ '--att': attPct, '--exc': excPct }} data-att={attPct} data-exc={excPct}>
      <div className="donut-hole"><span className="donut-center">{total}<small>участий</small></span></div>
    </div>
    <div className="legend legend--col">{legend.map(([tone, label, count]) => <span className="legend-item" key={tone}>
      <span className={'legend-dot ' + tone} />{label} — <b>{count}</b>
    </span>)}</div>
  </div>;
}

export function ReportDashboard({ xlsx, docx, hasEvents, tiles, efficiency, attendance, people, ratings, lowRated }) {
  return <>
    <ReportHead title="Дашборд">
      <a className="btn secondary btn-sm" href={xlsx} title="Полный отчёт за период (Excel)">⬇ Excel</a>
      <a className="btn secondary btn-sm" href={docx} target="_blank" rel="noopener" title="Полный отчёт (DOCX)">⬇ DOCX</a>
    </ReportHead>
    {!hasEvents ? <div className="card"><p style={{ margin: 0, color: 'var(--text-secondary)' }}>
      В выбранном охвате нет мероприятий — измените период или верните убранные мероприятия.
    </p></div> : <>
      <div className="stat-grid report-kpis">{tiles.map(tile => <div className="stat-tile" key={tile.label}>
        <div className="label">{tile.label}</div><div className="value">{tile.value}
          {tile.total != null && <span className="kpi-sub"> / {tile.total}</span>}
        </div>
      </div>)}</div>
      <div className="report-charts">
        <Chart title="Закрытие набора по мероприятиям" empty="Ни у одного мероприятия охвата не задана плановая потребность в волонтёрах.">
          {efficiency.length > 0 && <>
            <div className="rc-rows">{efficiency.map((row, index) => <div className="rc-row" key={index}>
              <div className="rc-row-title">{row.title}</div>
              <div className="recruit-bar"><span className="recruit-bar-fill" style={{ width: `${Math.min(100, row.pct_closed)}%`, '--pct': Math.min(100, row.pct_closed) }} /></div>
              <div className="rc-row-num mono">{row.attended}/{row.needed} · {row.pct_closed}%</div>
            </div>)}</div>
            <div className="chart-note">Цвет полосы — % закрытия (красный → зелёный). Сортировка: худшие сверху.</div>
          </>}
        </Chart>
        <Chart title="Явка" empty="Явка ещё не проставлена.">{attendance.total > 0 && <AttendanceDonut {...attendance} />}</Chart>
        <Chart title="Топ волонтёров" empty="Нет данных.">
          {people.length > 0 && <div className="hbar-list">{people.map((row, index) => <div className="hbar-row" key={index}>
            <span className="hbar-label" title={row.name}>{row.name}</span>
            <span className="hbar-track"><span className="hbar-fill" style={{ width: `${row.width}%` }} /></span>
            <span className="hbar-val mono">{row.hours} ч</span>
          </div>)}</div>}
        </Chart>
        <Chart title="Оценки мероприятий" empty="Отзывов за период нет.">
          {ratings.count > 0 && <>
            <div className="ratingchart">{ratings.buckets.map(row => <div className="ratingchart-col" key={row.label} title={`Оценка ${row.label}: ${row.count} оценок`}>
              <span className="ratingchart-count">{row.count}</span><div className="ratingchart-track">
                <div className="ratingchart-fill" style={{ height: `${row.height}%` }} />
              </div><div className="ratingchart-x">{row.label}</div>
            </div>)}</div>
            <div className="chart-note">Оценки 0–10. Средняя <b>{ratings.avg}</b> · всего оценок: <b>{ratings.count}</b>.</div>
          </>}
        </Chart>
        {lowRated.length > 0 && <Chart title="⚠️ Низко оценённые мероприятия">
          <ul className="attention-list">{lowRated.map(row => <li key={row.url}><a href={row.url}>{row.title}</a> — <b>{row.rating}</b>/10 ({row.count} отзывов)</li>)}</ul>
        </Chart>}
      </div>
    </>}
  </>;
}

const linkFilters = [['', 'Все'], ['yes', 'Есть ссылка'], ['no', 'Нет ссылки']];

function DobroRow({ row }) {
  const address = row.editUrl ? { 'data-dobro-link-cell': '', 'data-event-id': row.id, 'data-url': row.url,
    'data-edit-url': row.editUrl, title: 'Двойной клик — задать/изменить ссылку' } : {};
  return <tr data-href={row.href}>
    <td data-label="Мероприятие"><a href={row.href} className="dobro-event-name">{row.title}</a></td>
    <td data-label="Ссылка" data-sort-value={row.url ? '1' : '0'} {...address}>
      {row.url ? <a href={row.url} target="_blank" rel="noopener" className="dobro-link">{row.url}</a>
        : <span className="pill danger dobro-link--missing"><span className="dot" />нет ссылки</span>}
    </td>
    <td data-label="Тип" data-sort-value={row.kind}><Pill tone={row.kind === 'shared' ? 'info' : row.kind === 'unique' ? 'warning' : 'neutral'}>{row.kindLabel}</Pill></td>
    <td data-label="Часы проставлены" data-sort-value={row.logged ? '1' : '0'}>
      {row.tracksHours ? <label className={'dobro-event' + (row.toggleUrl ? '' : ' dobro-event--locked')}
        title={row.finished ? 'Отметить, что часы проставлены' : 'Доступно после завершения мероприятия'}>
        <input type="checkbox" data-dobro-toggle={row.id} data-toggle-url={row.toggleUrl} defaultChecked={row.logged} disabled={!row.toggleUrl} />
        <span>{row.logged ? 'выставлены' : 'не выставлены'}</span>
      </label> : <span className="dobro-events-empty">учёт не ведётся</span>}
    </td>
  </tr>;
}

export function DobroReport({ onlyUnlogged, hasLink, exportUrl, rows }) {
  return <>
    <ReportHead title="Добро.ру">
      <button type="button" className="btn secondary btn-sm" data-report-table-toggle="" data-only-unlogged={onlyUnlogged ? '0' : '1'}>
        {onlyUnlogged ? 'Показать все' : 'Только не проставленные'}
      </button>
      <div className="dobro-link-filter">{linkFilters.map(([value, label]) => <button key={value} type="button"
        className={'btn secondary btn-sm' + (hasLink === value ? ' active' : '')} data-dobro-link-filter={value}>{label}</button>)}</div>
      {exportUrl && <a href={exportUrl} className="btn btn-sm" title="Excel-отчёт по завершённым мероприятиям с непроставленными часами">⬇ Скачать отчёт</a>}
    </ReportHead>
    <p style={{ color: 'var(--text-secondary)' }}>Все ссылки Добро.ру, их тип, привязанные мероприятия и статус простановки часов.
      {onlyUnlogged && <> <b>Показаны только ссылки с непроставленными часами.</b></>}
    </p>
    <div className="card" style={{ padding: 0, overflow: 'hidden' }}><div className="table-scroll">
      <table className="responsive-table dobro-table" data-sortable="" id="rt-dobro">
        <thead><tr><th data-sort-key="title">Мероприятие</th><th data-sort-key="link">Ссылка</th>
          <th data-sort-key="kind">Тип</th><th data-sort-key="hours">Часы проставлены</th></tr></thead>
        <tbody>{rows.map(row => <DobroRow row={row} key={row.id} />)}
          {!rows.length && <tr><td colSpan={4}>В выбранном охвате мероприятий нет.</td></tr>}
        </tbody>
      </table>
    </div></div>
  </>;
}

export function ReportTables({ active, id, empty, hasEvents, xlsx, tabs, columns, rows }) {
  return <>
    <ReportHead title="Таблицы">
      <a className="btn secondary btn-sm" href={xlsx} title="Скачать все таблицы в Excel (по листу на таблицу)">⬇ Excel (все таблицы)</a>
    </ReportHead>
    <div className="report-subtabs">{tabs.map(tab => <button type="button" key={tab.key}
      className={'report-subtab' + (tab.key === active ? ' active' : '')} data-report-table={tab.key}>{tab.title}</button>)}</div>
    {hasEvents ? <>
      <div className="report-tools" data-report-tools="" data-table={'#' + id} />
      <div className="card" style={{ padding: 0, overflow: 'hidden' }}><div className="table-scroll">
        <table className="responsive-table wide-table" data-sortable="" id={id}>
          <thead><tr>{columns.map((column, index) => <th key={index} className={column.css.includes('num') ? 'num' : undefined}
            data-sort-key={column.sort || undefined} data-col-name={column.columnName}
            data-filterable={column.filterable ? '' : undefined}>{column.label}</th>)}</tr></thead>
          <tbody>{rows.map((row, index) => <tr key={index} data-href={row.href || undefined}>
            {columns.map((column, colIndex) => {
              const cell = row.cells[colIndex];
              return <td key={colIndex} className={column.css || undefined} data-label={column.mobileLabel}
                data-sort-value={cell.sort ?? undefined} data-filter-value={cell.filter ?? undefined}>
                {column.link && row.href ? <a href={row.href}>{cell.text}</a> : cell.text}
              </td>;
            })}
          </tr>)}
          {!rows.length && <tr><td colSpan={columns.length}>{empty}</td></tr>}
          </tbody>
        </table>
      </div></div>
    </> : <div className="card"><p style={{ margin: 0, color: 'var(--text-secondary)' }}>В охвате нет мероприятий.</p></div>}
  </>;
}
