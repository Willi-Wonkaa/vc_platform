import React, { useEffect, useMemo, useState } from 'react';

// Only complete local datasets at this stage. Server-backed lists must keep
// the existing pager/search until the server contract has a tested adapter.
export function TableSearch({ value, onChange, placeholder, label, children, className = '', style, inputStyle, inputId }) {
  return (
    <div className={("card " + className).trim()} style={style}>
      <input type="search" value={value} onChange={event => onChange(event.target.value)}
        placeholder={placeholder} aria-label={label} id={inputId} style={inputStyle} />
      {children}
    </div>
  );
}

function Reveal({ run, onReveal }) {
  return <button type="button" className="col-reveal-btn" title="Показать скрытые колонки"
    aria-label="Показать скрытые колонки" onClick={() => onReveal(run)}>{run.direction}</button>;
}

function TableHeading({ column, index, direction, onSort, onHide, hideable, runs, onReveal, sortable }) {
  return (
    <th scope="col" className={(column.headerClass || '') + ' ' + (sortable ? 'sortable-th' : '') + (hideable ? ' hideable-th' : '') + (runs.length ? ' has-reveal' : '')}
      aria-sort={direction === 'asc' ? 'ascending' : direction === 'desc' ? 'descending' : 'none'}
      data-sort-dir={direction || undefined}>
      {sortable ? <button type="button" onClick={() => onSort(column.key)}
        style={{ border: 0, background: 'none', color: 'inherit', font: 'inherit', cursor: 'pointer', padding: 0, textAlign: 'inherit' }}>
        {column.label}
      </button> : column.label}
      {hideable && <button type="button" className="col-hide-btn" title="Скрыть колонку"
        aria-label={'Скрыть колонку ' + (column.mobileLabel || column.label)} onClick={() => onHide(index)}>👁</button>}
      {runs.map(run => <Reveal key={run.start} run={run} onReveal={onReveal} />)}
    </th>
  );
}

export function DataTable({ id, cardId, columns, rows, search, emptyText, hideable = true, sortable = true, heading, tableClass = '', cardStyle, cardClass = '', defaultSort = null, rowFilter, rowClass, toolbar, afterTable, busy = false, rowLimit, scrollClass = 'table-scroll' }) {
  const order = window.VCTableOrder;
  if (!order || typeof window.searchMatches !== 'function') throw new Error('Shared table utilities unavailable');
  const [query, setQuery] = useState('');
  const [applied, setApplied] = useState('');
  const [sort, setSort] = useState(defaultSort);
  const [hidden, setHidden] = useState(() => new Set());
  const [expanded, setExpanded] = useState(false);
  useEffect(() => {
    const timer = setTimeout(() => setApplied(query), 200);
    return () => clearTimeout(timer);
  }, [query]);

  // Sort complete dataset, not just visible rows, matching legacy numeric detection.
  const sorted = useMemo(() => {
    const col = columns.find(column => column.key === sort?.key);
    return col ? order.sortRows(rows, row => col.sortValue(row), sort.direction) : rows;
  }, [rows, columns, sort, order]);
  const visible = sorted.filter(row => (!search || window.searchMatches(row.searchText, applied)) && (!rowFilter || rowFilter(row)));
  const displayed = rowLimit && !expanded ? visible.slice(0, rowLimit) : visible;
  const runs = order.hiddenRuns(columns.length, index => hidden.has(index));
  const visibleCount = columns.length - hidden.size;

  function changeSort(key) {
    setSort(previous => {
      const direction = order.nextDirection(previous?.key === key ? previous.direction : null);
      return direction ? { key, direction } : null;
    });
  }
  function hide(index) {
    setHidden(previous => {
      // Keep at least one visible column so every hidden run can be restored.
      if (previous.size >= columns.length - 1) return previous;
      return new Set([...previous, index]);
    });
  }
  function reveal(run) {
    setHidden(previous => {
      const next = new Set(previous);
      for (let index = run.start; index <= run.end; index++) next.delete(index);
      return next;
    });
  }

  return (
    <>
      {search && <TableSearch {...search} value={query} onChange={setQuery} />}
      <div className={cardClass === null ? undefined : ("card " + cardClass).trim()} style={cardStyle} id={cardId}>
        {heading}
        {toolbar}
        <div className={scrollClass}>
          {/* Deliberately omit legacy data-sortable/data-hideable/data-table-filter:
              React owns this table's DOM. Legacy code owns only the fallback. */}
          <table className={["responsive-table", tableClass].filter(Boolean).join(" ")} id={id} aria-busy={busy}>
            <thead><tr>{columns.map((column, index) => !hidden.has(index) && (
              <TableHeading key={column.key} {...{column, index}} direction={sort?.key === column.key ? sort.direction : null}
                onSort={changeSort} onHide={hide} sortable={sortable && typeof column.sortValue === 'function'} hideable={hideable && visibleCount > 1 && !!column.label}
                runs={runs.filter(run => run.anchor === index)} onReveal={reveal} />
            ))}</tr></thead>
            <tbody>
              {displayed.map((row, rowIndex) => (
                <tr key={row.id} data-href={row.href || undefined} className={rowClass?.(row)}>
                  {columns.map((column, index) => !hidden.has(index) && (
                    <td key={column.key} data-label={column.mobileLabel || column.label} className={[column.cellClass, rowIndex === 0 && runs.some(run => run.anchor === index) ? 'has-reveal' : ''].filter(Boolean).join(" ")}>
                      {column.render(row)}
                      {rowIndex === 0 && runs.filter(run => run.anchor === index).map(run => <Reveal key={run.start} run={run} onReveal={reveal} />)}
                    </td>
                  ))}
                </tr>
              ))}
              {!visible.length && <tr><td colSpan={Math.max(1, visibleCount)} role="status">
                {applied.trim() ? 'Совпадений не найдено.' : emptyText}
              </td></tr>}
            </tbody>
          </table>
        </div>
        {rowLimit && visible.length > rowLimit ? (
          <button type="button" className="btn secondary btn-sm table-collapse-toggle" aria-expanded={expanded}
            style={{ margin: '10px 20px 16px' }} onClick={() => setExpanded(value => !value)}>
            {expanded ? 'Свернуть' : `Показать все (${visible.length})`}
          </button>
        ) : null}
        {afterTable}
      </div>
    </>
  );
}
