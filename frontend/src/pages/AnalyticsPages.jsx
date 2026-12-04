import React from 'react';
import { PageHeader } from '../components/Content.jsx';
import { UserPicker } from '../components/UserPicker.jsx';

function AnalyticsCard({ id, title, hint, children }) {
  return <div className="card analytics-card" id={id}>
    {title && <h2>{title}</h2>}{hint && <p className="hint">{hint}</p>}{children}
  </div>;
}

function Downtimes() {
  return <AnalyticsCard title="Простои системы" hint="Ручные отметки — нет автоматического мониторинга аптайма. Записи здесь рисуются красными/жёлтыми зонами на графиках онлайна выше.">
    <form className="downtime-form" id="downtime-form">
      <select name="kind" id="downtime-kind" aria-label="Тип простоя">
        <option value="crash">Сбой</option><option value="planned">Плановое отключение</option>
      </select>
      <label>С <input type="datetime-local" id="downtime-start" required /></label>
      <label>По <input type="datetime-local" id="downtime-end" required /></label>
      <input type="text" id="downtime-comment" placeholder="Комментарий (необязательно)"
        style={{ flex: 1, minWidth: 200, padding: '0.4rem 0.6rem' }} />
      <button type="submit" className="btn">Добавить запись</button>
    </form>
    <div className="downtime-list"><table>
      <thead><tr>{['Тип', 'Начало', 'Конец', 'Комментарий', ''].map(label => <th key={label}>{label}</th>)}</tr></thead>
      <tbody id="downtime-table-body" />
    </table></div>
  </AnalyticsCard>;
}

function ChartPeriod() {
  return <AnalyticsCard><div className="analytics-filters-row">
    <strong>Период для графиков ниже:</strong>
    {[[1, 'Сутки'], [7, 'Неделя'], [30, 'Месяц']].map(([days, label]) =>
      <button type="button" className="btn secondary period-preset" data-days={days} key={days}>{label}</button>)}
    <input type="date" id="filter-date-from" aria-label="Начало периода" /><span>—</span>
    <input type="date" id="filter-date-to" aria-label="Конец периода" />
    <button type="button" className="btn" id="filter-apply">Применить</button>
  </div></AnalyticsCard>;
}

function ClicksChart({ source, title, hint }) {
  return <AnalyticsCard title={title} hint={hint}>
    <div className="analytics-filters-row"><select id={source + '-clicks-role-filter'} aria-label="Фильтр по роли">
      <option value="">Все роли</option><option value="volunteer">Волонтёр</option>
      <option value="team_leader">Тим-лидер</option><option value="manager">Менеджер</option>
    </select></div>
    <div id={'chart-clicks-' + source} />
  </AnalyticsCard>;
}

function Logs({ url }) {
  return <AnalyticsCard title="Логи" hint="Полная последовательность событий из файловых логов (см. logs/*.log) — для восстановления цепочки действий пользователя и диагностики сбоев.">
    <div className="log-tabs">{['web', 'bot', 'db'].map(channel => <button key={channel} type="button"
      className={'log-tab-btn' + (channel === 'web' ? ' active' : '')} data-channel={channel}>{channel}.log</button>)}</div>
    <div className="log-actions"><a className="btn secondary" id="log-download-link" href={url}>⬇ Скачать web.log</a></div>
    <div className="log-viewer" id="log-viewer" />
  </AnalyticsCard>;
}

export function AnalyticsDashboard({ journeysUrl, logsUrl }) {
  return <>
    <h1>Техническая аналитика</h1>
    <p className="hint">Нагрузка системы, время отклика, сценарии использования веба и бота. Данные реальные, обновляются без перезагрузки страницы.</p>
    <div className="analytics-grid">
      <AnalyticsCard title="Онлайн на сайте (веб)" hint="Уникальные активные сессии по минутам, последний час. Обновление каждые 5 секунд, пока вкладка открыта. Колесо мыши/жест — зум по оси времени.">
        <div id="chart-online-web" /><div className="downtime-legend">
          <span><span className="downtime-swatch" style={{ background: '#e5484d' }} /> Сбой</span>
          <span><span className="downtime-swatch" style={{ background: '#f2b90c' }} /> Плановое отключение</span>
        </div>
      </AnalyticsCard>
      <AnalyticsCard title="Онлайн в Telegram-боте" hint="Уникальные пользователи, приславшие боту сообщение/нажавшие кнопку, по минутам. Обновление каждые 5 секунд.">
        <div id="chart-online-bot" />
      </AnalyticsCard>
      <Downtimes /><ChartPeriod />
      <div className="analytics-two-col">
        <ClicksChart source="web" title="Клики по кнопкам — веб" hint="Все пункты меню и основные действия. Роль фильтрует по снимку роли пользователя на момент клика." />
        <ClicksChart source="bot" title="Клики по кнопкам/командам — Telegram-бот" hint="Все команды, reply-кнопки меню и inline-кнопки бота (сгруппированы по типу действия)." />
      </div>
      <AnalyticsCard title="Время загрузки страниц" hint="Время ответа сервера (мс) по каждому типу страницы: минимум / 25-й перцентиль / медиана / 75-й перцентиль / максимум. Считается на бэкенде в ActivityTrackingMiddleware от начала обработки запроса до готового ответа.">
        <div id="chart-load" />
      </AnalyticsCard>
      <AnalyticsCard title="Время на странице" hint="Логарифмическая шкала — забытая открытая вкладка на 30+ минут не искажает картину. Считается от захода на страницу до heartbeat/ухода (JS, раз в 5 секунд, пока вкладка видима).">
        <div id="chart-duration" />
      </AnalyticsCard>
      <div className="analytics-two-col">
        <AnalyticsCard title="Топ страниц сайта" hint="По числу просмотров за период."><div id="chart-top-pages" /></AnalyticsCard>
        <AnalyticsCard title="Топ команд/кнопок бота" hint="По числу кликов за период, только реально встретившееся."><div id="chart-top-bot" /></AnalyticsCard>
      </div>
      <AnalyticsCard id="journey-graph" title="Граф путей" hint="Как люди проходят по сайту и боту: сессии с «Входом» и «Выходом», полосы бот/сайт, число переходов над стрелками, выбор порога разрыва сессии, путь конкретного человека.">
        <a className="btn" href={journeysUrl}>Открыть граф путей</a>
      </AnalyticsCard>
      <Logs url={logsUrl} />
    </div>
  </>;
}

function JourneyChips({ name, label, options, selected }) {
  const id = 'jg-' + name;
  return <div className="field">
    <label htmlFor={id}>{label}</label>
    <div className="category-chips" data-chip-select={id} data-chip-empty="Не выбрано — все">
      <div className="cat-chips-row" data-chips-selected="" />
      <div className="cat-chips-available-wrap"><div className="cat-chips-row" data-chips-available="" /></div>
    </div>
    <select multiple name={name} id={id} defaultValue={selected}>{options.map(([key, title]) =>
      <option key={key} value={key}>{title}</option>)}</select>
  </div>;
}

function JourneyGraph() {
  return <>
    <div className="jg-summary" data-jg-summary="" />
    <div className="jg-frame" data-jg-frame="">
      <div className="jg-toolbar">
        <span className="jg-toolbar-title">Ctrl + колесо — масштаб (на весь экран — просто колесо), перетаскивание — мышью</span>
        <button type="button" data-jg-zoom="in" title="Крупнее">+</button>
        <button type="button" data-jg-zoom="out" title="Мельче">−</button>
        <button type="button" data-jg-zoom="fit" title="Вписать">⤢</button>
        <button type="button" data-jg-fullscreen="">На весь экран</button>
      </div>
      <div className="jg-canvas" data-jg-canvas=""><div className="jg-empty">Загрузка…</div></div>
    </div>
    <div className="jg-legend">
      {[
        ['bot', 'Telegram-бот'], ['web', 'Сайт'], ['entry', 'Вход / Выход сессии'], ['cross', 'переход между ботом и сайтом'],
      ].map(([key, label]) => <span key={key}><i className={'jg-sw-' + key} />{label}</span>)}
      <span>Пунктир — обратный переход (дуга). Наведите на узел — подсветятся его переходы. Показаны самые частые переходы.</span>
    </div>
  </>;
}

export function AnalyticsJourneys({ backUrl, graphUrl, personUrl, refreshUrl, roles, defaultRoles,
  sources, defaultSources, gaps, defaultGap }) {
  return <><PageHeader title="Граф путей" backUrl={backUrl} backLabel="Аналитика" />
    <div data-journey-graph="" data-url-graph={graphUrl} data-url-person={personUrl} data-url-refresh={refreshUrl}>
      <div className="card jg-card">
        <p className="jg-hint">Шаг — экран сайта (имя URL) или действие в Telegram-боте. Над стрелкой — число переходов, толщина растёт медленно (логарифм).
          Пауза больше выбранного порога — новая сессия: у каждой свои «Вход» и «Выход». Роль — роль человека на момент обработки лога.
          Данные из логов обрабатываются раз в 10 минут.</p>
        <form className="jg-form" data-jg-form="">
          <JourneyChips name="role" label="Роль" options={roles} selected={defaultRoles} />
          <JourneyChips name="source" label="Площадка" options={sources} selected={defaultSources} />
          <div className="field field--narrow"><label htmlFor="jg-gap">Новая сессия после паузы</label>
            <select name="gap" id="jg-gap" defaultValue={defaultGap}>{gaps.map(([value, label]) => <option key={value} value={value}>{label}</option>)}</select>
          </div>
          <div className="field field--narrow"><label htmlFor="jg-date-from">С</label><input type="text" id="jg-date-from" name="date_from" data-datepicker="" data-dp-popup="" autoComplete="off" /></div>
          <div className="field field--narrow"><label htmlFor="jg-date-to">По</label><input type="text" id="jg-date-to" name="date_to" data-datepicker="" data-dp-popup="" autoComplete="off" /></div>
          <div className="field"><label>&nbsp;</label><button type="submit" className="btn">Показать</button>{' '}
            <button type="button" className="btn secondary" data-jg-refresh="">Пересчитать новые логи</button>
            <span data-jg-status="" className="jg-hint" />
          </div>
        </form>
        <JourneyGraph />
      </div>
      <div className="card jg-card">
        <h2>Путь конкретного человека</h2>
        <p className="jg-hint">Те же период и порог сессии. Каждая сессия — отдельный граф «Вход → шаги → Выход»; над стрелкой — пауза до следующего шага.</p>
        <form className="jg-form" data-jg-person-form="">
          <div className="field"><UserPicker placeholder="Начните вводить имя или фамилию…" emptyText="Человек не выбран" /></div>
          <div className="field"><button type="submit" className="btn secondary">Показать путь</button></div>
        </form>
        <div data-jg-person="" />
      </div>
    </div>
  </>;
}
