import React from 'react';

const presets = [['today', 'Сегодня'], ['week', 'Неделя'], ['month', 'Месяц'], ['season', 'Сезон'], ['last_season', 'Пр. сезон']];
const statuses = [['all', 'Все'], ['ongoing', 'Идущие'], ['past', 'Прошедшие']];

export default function ReportScope({ period, status, start, end, label, chips }) {
  return <>
    <div className="report-scope-row"><div className="rs-daterange">
      <span className="rs-label">Период:</span>
      <div className="rs-presets">{presets.map(([key, text]) => <button type="button" key={key}
        className={'rs-preset' + (period === key ? ' active' : '')} data-preset={key}>{text}</button>)}</div>
      <span className="pill neutral" id="rs-range-label"><span className="dot" /><span className="mono">{label}</span></span>
      <button type="button" className="btn secondary btn-sm" id="rs-custom-toggle" title="Задать произвольный диапазон">📅 Даты…</button>
    </div></div>
    <div className="rs-custom" id="rs-custom-panel" hidden>
      <div className="rs-cal-pair" data-range-pair="">
        <input type="text" data-range-start="" id="rs-date-from" defaultValue={start} hidden />
        <input type="text" data-range-end="" id="rs-date-to" defaultValue={end} hidden />
      </div>
    </div>
    <div className="report-scope-row"><div className="rs-status">
      <span className="rs-label">Мероприятия:</span>
      <div className="rs-status-toggle" id="rs-status-toggle">{statuses.map(([key, text]) => <button type="button" key={key}
        className={'rs-status-btn' + (status === key ? ' active' : '')} data-status={key}>{text}</button>)}</div>
    </div></div>
    <div className="report-scope-row rs-chips-row">
      <div className="rs-chips-head">
        <span className="rs-label" id="rs-chips-count">В отчёте ({chips.length}):</span>
        <button type="button" className="btn secondary btn-sm" id="rs-chips-toggle" title="Скрыть/показать список мероприятий">Скрыть список</button>
      </div>
      <div className="rs-chips" id="rs-chips">
        {chips.map(chip => <span key={chip.id} className={`rs-chip ${chip.tone}` + (chip.excluded ? ' rs-chip--excluded' : '')}
          data-id={chip.id} data-event-url={chip.url} data-excluded={chip.excluded ? '1' : '0'} role="button" tabIndex={0}
          title={(chip.excluded ? 'Клик — вернуть в отчёт' : 'Клик — убрать из отчёта') + '; двойной клик — открыть мероприятие'}>
          <span className="rs-chip-label">{chip.title}{chip.date && <> <span className="rs-chip-date">{chip.date}</span></>}</span>
          <span className="rs-chip-icon">{chip.excluded ? '↩' : '×'}</span>
        </span>)}
        {!chips.length && <span className="cat-chips-empty">В выбранном периоде мероприятий нет.</span>}
      </div>
    </div>
  </>;
}
