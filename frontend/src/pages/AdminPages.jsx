import React, { Fragment, useState } from 'react';
import { EmptyState, PageHeader, TelegramLink } from '../components/Content.jsx';
import { DataTable } from '../components/DataTable.jsx';
import { ConfirmedForm, Form } from '../components/Form.jsx';
import { UserPicker } from '../components/UserPicker.jsx';

const pickerHint = 'ФИО, @telegram или телефон…';
const tableStyle = { padding: 0, overflow: 'hidden' };

export function AccountArchive({ backUrl, csrfToken, days, rows }) {
  const columns = [
    { key: 'name', label: 'Аккаунт', render: row => <><b>{row.name || '—'}</b> <span className="landing-muted">#{row.userId} · записей: {row.count}</span></> },
    { key: 'telegram', label: 'Telegram', render: row => <TelegramLink name={row.telegram} /> },
    { key: 'phone', label: 'Телефон', cellClass: 'mono', render: row => row.phone },
    { key: 'deletedBy', label: 'Удалил', render: row => row.deletedBy },
    { key: 'reason', label: 'Причина', render: row => row.reason },
    { key: 'deleted', label: 'Когда', render: row => row.deleted },
    { key: 'purge', label: 'Удалится навсегда', mobileLabel: 'Удалится', render: row => `${row.purge} (${row.remaining})` },
    { key: 'restore', label: '', render: row => <ConfirmedForm csrfToken={csrfToken} action={row.restore}
      question={`Восстановить аккаунт «${row.name}» со всеми данными?`}>
      <button type="submit" className="btn">Восстановить</button>
    </ConfirmedForm> },
  ];
  return <><PageHeader title="Удалённые аккаунты" backUrl={backUrl} backLabel="Настройки" />
    <p className="landing-muted">Удалённые аккаунты хранятся здесь {days} дней в отдельной базе: их нет нигде в системе, но все данные
      (участия, часы, роли, достижения, комментарии) сохранены. «Восстановить» возвращает аккаунт целиком.
      По истечении срока он удаляется навсегда. Раздел видит только технический администратор.</p>
    {rows.length ? <DataTable rows={rows} columns={columns} hideable={false} sortable={false} scrollClass="recruit-scroll" />
      : <EmptyState title="Архив пуст">Здесь появятся аккаунты, удалённые за последние {days} дней.</EmptyState>}
  </>;
}

function MergePreview({ preview, csrfToken, url }) {
  const [differences, setDifferences] = useState(false);
  const { target, source, fresher, first, second, question, rows } = preview;
  return <div className="card">
    <h3>Останется: <a href={target.url}>{target.name}</a> (#{target.id}, история: {target.history})</h3>
    <p className="landing-muted">Будет удалён: <a href={source.url}>{source.name}</a> (#{source.id}, история: {source.history} — перейдёт в оставшийся). Свежее данные у: #{fresher}.</p>
    <label className="toggle-rows-label"><input type="checkbox" checked={differences}
      onChange={event => setDifferences(event.target.checked)} /> Скрыть одинаковые поля или где одно пустое</label>
    <div className="recruit-scroll"><table className="responsive-table">
      <thead><tr><th>Поле</th><th>Остаётся (#{target.id})</th><th>Удаляемый (#{source.id})</th><th>Итог</th></tr></thead>
      <tbody>{rows.filter(row => !differences || !row.same).map(row => <tr key={row.label}>
        <td data-label="Поле">{row.label}</td><td data-label="Остаётся">{row.target}</td>
        <td data-label="Удаляемый">{row.source}</td><td data-label="Итог"><b>{row.result}</b></td>
      </tr>)}
      {!differences && <tr><td>Telegram</td><td><TelegramLink name={target.telegram} /></td>
        <td><TelegramLink name={source.telegram} /></td><td>—</td></tr>}
      </tbody>
    </table></div>
    <Form csrfToken={csrfToken}>
      <input type="hidden" name="action" value="merge" />
      <input type="hidden" name="first" value={first} /><input type="hidden" name="second" value={second} />
      <div className="field" style={{ maxWidth: 220 }}><label htmlFor="merge-captcha">{question} =</label>
        <input id="merge-captcha" name="captcha_answer" type="number" required />
      </div>
      <button type="submit" className="btn danger">Объединить аккаунты</button>{' '}
      <a href={url} className="btn secondary">Отмена</a>
    </Form>
  </div>;
}

export function AccountMerge({ backUrl, url, csrfToken, preview }) {
  return <><PageHeader title="Объединение аккаунтов" backUrl={backUrl} backLabel="Настройки" />
    <p className="landing-muted">Для дублей одного человека. Останется аккаунт с бо́льшими правами (иначе — где больше истории);
      в него переносится всё из второго: смены, заявки, часы, достижения, комментарии, роли. Различающиеся данные анкеты
      берутся из более свежего аккаунта (последний вход). Второй аккаунт удаляется — это не отменить.</p>
    {preview ? <MergePreview {...{ preview, csrfToken, url }} /> : <div className="card"><Form csrfToken={csrfToken}>
      <input type="hidden" name="action" value="preview" />
      <div className="field"><label>Первый аккаунт</label><UserPicker fieldName="first" placeholder={pickerHint} /></div>
      <div className="field"><label>Второй аккаунт</label><UserPicker fieldName="second" placeholder={pickerHint} /></div>
      <button type="submit" className="btn">Показать, что получится</button>
    </Form></div>}
  </>;
}

function PortTile({ port }) {
  const { id, alive, since, stage, last, steps } = port;
  const tone = alive === null ? 'none' : alive ? 'up' : 'down';
  return <div className={'stat-tile port-tile port-tile--' + tone}>
    <div className="stat-label">Порт {id}</div>
    <div className="stat-value">{alive === null ? 'нет данных' : alive ? 'жив' : 'не жив'}
      {alive && last?.slow && <> <span className="pill warning">медленно</span></>}
    </div>
    {last && <div className="stat-hint">{!alive && stage + ' — '}с {since}<br />
      проверено {last.time}{last.total ? ` · ${last.total} мс` : ''}
      {steps.length > 0 && <><br />{steps.map((step, index) => <Fragment key={step.key}>
        {index > 0 && ' · '}<span className={step.slow ? 'pill warning' : undefined}>{step.label} {step.ms === null ? '—' : `${step.ms} мс`}</span>
      </Fragment>)}</>}
    </div>}
  </div>;
}

function PortHours({ hours }) {
  return <div className="port-hours">{hours.map(({ hour, pct, count }) => {
    const tone = pct === null ? 'none' : pct === 100 ? 'up' : pct === 0 ? 'down' : 'partial';
    const detail = pct === null ? 'нет проверок' : `${pct}% из ${count}`;
    return <span key={hour} className={'port-hour port-hour--' + tone} title={`${hour} — ${detail}`} />;
  })}</div>;
}

const portColumns = [
  { key: 'id', label: 'Порт', cellClass: 'mono', render: row => row.id },
  ...[['1h', 'Аптайм 1 ч', '1 ч'], ['24h', '24 ч', '24 ч'], ['7d', '7 дн', '7 дн']].map(([key, label, mobileLabel]) => ({
    key, label, mobileLabel, headerClass: 'num', cellClass: 'num',
    render: row => row.uptime[key] === null ? '—' : row.uptime[key] + '%',
  })),
  { key: 'hours', label: 'Последние 24 часа (по часам)', mobileLabel: 'По часам', render: row => <PortHours hours={row.hours} /> },
  { key: 'failures', label: 'Причины отказов за сутки', mobileLabel: 'Причины', cellClass: 'wrap',
    render: row => row.failures.length ? row.failures.map(stage => <div key={stage.label}>{stage.label}: {stage.count}</div>) : '—' },
];

export function Ports({ backUrl, target, ports }) {
  return <><PageHeader title="Порты прода" backUrl={backUrl} backLabel="Спец. возможности" />
    {!target ? <div className="card"><p>Мониторинг выключен: на этом сервере не задан <code>PORT_HEALTH_TARGET</code>. Проверки идут с тестового стенда.</p></div> : <>
      <p className="muted">Цель: <b>{target}</b>. Раз в минуту каждый порт проверяется как браузером пользователя: DNS → соединение → TLS → <code>/healthz/</code> (сайт и база) → <code>/login/</code>, затем — путь тестового волонтёра: вход (только если сессия протухла) → ЛК → список мероприятий; шаг дольше 3 с — «медленно». Порт 80 — страница-переключатель портов. Падения и восстановления приходят в техбот (тема «Хелсчеки»).</p>
      <div className="stat-grid">{ports.map(port => <PortTile key={port.id} port={port} />)}</div>
      <DataTable id="ports-uptime" columns={portColumns} rows={ports} cardStyle={tableStyle} hideable={false} sortable={false} />
      <div className="card">
        <h2 style={{ marginTop: 0 }}>Смены состояния за 7 дней</h2>
        {ports.map(port => <details key={port.id} open={port.alive === false}>
          <summary>Порт {port.id} — {port.changes.length}</summary>
          <ul>{port.changes.length ? port.changes.map((change, index) => <li className="mono" key={index}>
            {change.date} — {change.ok ? <span className="pill success">поднялся</span> : <><span className="pill danger">упал</span> {change.stage}</>}
          </li>) : <li>Смен не было.</li>}</ul>
        </details>)}
      </div>
    </>}
  </>;
}

function QueueForm({ addUrl, csrfToken, today, time }) {
  return <div className="card">
    <h3>Добавить в очередь</h3>
    <p className="landing-muted">Сообщение уйдёт выбранным людям в Telegram не раньше указанного времени. Без даты и времени — сразу. Люди без Telegram пропускаются.</p>
    <Form action={addUrl} csrfToken={csrfToken}>
      <div className="field"><label>Кому</label><UserPicker placeholder={pickerHint} fieldName="users" emptyText="Никто не выбран" multiple /></div>
      <div className="field"><label htmlFor="nq-text">Текст</label><textarea name="text" id="nq-text" rows={4} required /></div>
      <div className="field-row" style={{ display: 'flex', gap: 12 }}>
        <div className="field"><label htmlFor="nq-date">Дата</label><input id="nq-date" type="text" name="date" defaultValue={today} data-datepicker="" data-dp-popup="" autoComplete="off" /></div>
        <div className="field"><label htmlFor="nq-time">Время</label><input id="nq-time" type="text" name="time" defaultValue={time} data-timepicker="" autoComplete="off" /></div>
      </div>
      <button type="submit" className="btn">Добавить в очередь</button>
    </Form>
  </div>;
}

export function Notifications({ backUrl, url, sendUrl, cancelUrl, addUrl, csrfToken, preselect,
  kind, kinds, history, total, more, rows, today, time }) {
  const columns = [
    { key: 'when', label: 'Когда придёт', cellClass: 'mono', sortValue: row => row.sortWhen, render: row => row.when },
    { key: 'name', label: 'Кому', sortValue: row => row.sortName, render: row => row.name || <span className="muted">чат {row.chat}</span> },
    { key: 'kind', label: 'Тип', sortValue: row => row.kind, render: row => row.kind },
    { key: 'text', label: 'Текст', cellClass: 'wrap', render: row => <span title={row.fullText}>{row.shortText}</span> },
    { key: 'queued', label: 'Поставлено в очередь', mobileLabel: 'Поставлено', sortValue: row => row.sortQueued, render: row => row.queued },
    { key: 'status', label: 'Статус', sortValue: row => row.status, render: row => <span className={'pill ' + row.tone} title={row.error || undefined}>{row.status}</span> },
    { key: 'source', label: 'Источник', cellClass: 'wrap', render: row => row.source },
    { key: 'actions', label: '', render: row => <>
      {row.sendKey && <Form action={sendUrl} csrfToken={csrfToken} style={{ display: 'inline' }}>
        <input type="hidden" name="key" value={row.sendKey} /><button type="submit" className="btn small">Отправить сейчас</button>
      </Form>}
      {row.cancelId && <Form action={cancelUrl} csrfToken={csrfToken} style={{ display: 'inline' }}>
        <input type="hidden" name="id" value={row.cancelId} /><button type="submit" className="btn secondary small">Отменить</button>
      </Form>}
    </> },
  ];
  return <><PageHeader title="Очередь оповещений" backUrl={backUrl} backLabel="Спец. возможности" />
    <p className="muted">Что и кому бот пришлёт: <b>в очереди</b> — уже поставленные сообщения, <b>запланировано</b> — то, что система отправит сама по расписанию (напоминания о сменах, запросы оценки, дни рождения), с расчётным временем. Время — московское.</p>
    <div className="card"><form method="get" action={url} className="field-row"
      style={{ display: 'flex', gap: 12, flexWrap: 'wrap', alignItems: 'flex-end' }}>
      <div className="field" style={{ minWidth: 260, flex: 1 }}><label>Кому</label>
        <UserPicker placeholder={pickerHint} emptyText="Все" preselect={preselect || undefined} multiple />
      </div>
      <div className="field"><label htmlFor="nq-kind">Тип</label><select id="nq-kind" name="kind" defaultValue={kind}>
        <option value="">Все типы</option>{kinds.map(([value, label]) => <option key={value} value={value}>{label}</option>)}
      </select></div>
      <div className="field"><label><input type="checkbox" name="history" value="1" defaultChecked={history} /> История за 7 дней</label></div>
      <div className="field"><button type="submit" className="btn">Показать</button></div>
    </form></div>
    <DataTable id="notification-queue" columns={columns} rows={rows} cardStyle={tableStyle}
      defaultSort={{ key: 'when', direction: 'asc' }} hideable={false} emptyText="Ничего не запланировано." />
    <p className="muted">Показано {rows.length} из {total}.{more && <> <a className="btn secondary" href={more}>Показать ещё</a></>}</p>
    <QueueForm {...{ addUrl, csrfToken, today, time }} />
  </>;
}
