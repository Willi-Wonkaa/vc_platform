import React from 'react';

// Transitional widgets: the existing calendar/selects/day-dashboard controllers
// own their DOM after mounting. React does not update this static subtree.
export function DayPicker({ day }) {
  return <form method="get" className="day-dash-form">
    <div className="field"><label htmlFor="day-dash-day">День</label>
      <input type="text" id="day-dash-day" name="day" defaultValue={day} data-datepicker="" data-dp-popup="" autoComplete="off" />
    </div><button type="submit" className="btn">Показать</button>
  </form>;
}

export function ChipSelect({ id, options, label, empty }) {
  return <div className="field">
    <label htmlFor={id}>{label}</label>
    <div className="category-chips" data-chip-select={id} data-chip-empty={empty}>
      <div className="cat-chips-row" data-chips-selected="" />
      <div className="cat-chips-available-wrap"><div className="cat-chips-row" data-chips-available="" /></div>
    </div>
    <select multiple id={id} defaultValue={options.map(option => String(option.id))}>
      {options.map(option => <option key={option.id} value={option.id}>{option.label}</option>)}
    </select>
  </div>;
}

export function DayBars({ chart }) {
  return <>
    <ChipSelect id="day-fn-select" options={chart.functions} label="Показывать функции" empty="Не выбрано — графики пусты" />
    <div className="daybars-legend" aria-hidden="true">
      <span><i className="daybars-swatch daybars-swatch--expected" />Ожидается</span>
      <span><i className="daybars-swatch daybars-swatch--arrived" />Пришли (чек-ин)</span>
      <span><i className="daybars-swatch daybars-swatch--ate" />Поели</span>
    </div>
    <div className="daybars" data-day-bars="day-dashboard-data" data-day-bars-select="day-fn-select" />
    <script type="application/json" id="day-dashboard-data">{JSON.stringify(chart)}</script>
  </>;
}

export function PieCharts({ html }) {
  // Only server-generated pie_chart() SVG; no arbitrary response HTML.
  return <div className="pie-charts" dangerouslySetInnerHTML={{ __html: html.join('') }} />;
}
