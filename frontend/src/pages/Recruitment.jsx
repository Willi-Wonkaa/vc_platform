import React from 'react';
import { Pill } from '../components.jsx';
import { TelegramLink } from '../components/Content.jsx';
import { ConfirmedForm, Form } from '../components/Form.jsx';

const toolbar = { display: 'flex', alignItems: 'center', gap: 8, flexWrap: 'wrap' };
const header = { ...toolbar, padding: '20px 20px 0', justifyContent: 'space-between' };

function RecruitmentHeader({ approved, needed, remaining, pending, addUrl, importUrl, approveAllUrl, csrfToken }) {
  return <div style={header}>
    <h3 style={{ padding: 0, margin: 0 }}>Набор: {approved} из {needed} (осталось {remaining})</h3>
    <div style={{ ...toolbar, gap: 10 }}>
      {addUrl && <a href={addUrl} className="btn secondary btn-sm" data-modal="" data-modal-title="Добавить волонтёров"
        data-tour="event-add-volunteers">➕ Добавить волонтёров</a>}
      {importUrl && <a href={importUrl} className="btn secondary btn-sm">📥 Загрузить заявки</a>}
      {approveAllUrl && <>
        <Pill tone="warning">Осталось обработать: {pending}</Pill>
        <Form action={approveAllUrl} csrfToken={csrfToken} className="inline">
          <button type="submit" className="btn btn-sm" data-tour="event-approve-all">Принять всех</button>
        </Form>
      </>}
    </div>
  </div>;
}

function PresenceStats({ expected, arrived, unmarked, excused, absent, ate }) {
  if (!expected) return null;
  return <div className="role-stats presence-stats" title="Явка среди принятых на смену; обед — среди пришедших">
    <span className={'role-stat' + (arrived < expected ? ' off' : '')}>Пришли: {arrived} из {expected}</span>
    {unmarked > 0 && <span className="role-stat">не отмечены — {unmarked}</span>}
    {excused > 0 && <span className="role-stat muted">ув. причина — {excused}</span>}
    {absent > 0 && <span className="role-stat off">не пришли — {absent}</span>}
    <span className={'role-stat' + (ate < arrived ? ' off' : '')}>Обед: {ate} из {arrived}</span>
  </div>;
}

function ShiftTools({ shift, csrfToken }) {
  const { id, reserve, notifyUrl, confirmUrl, confirmed, day, shortDay, mealUrl, mealCount, pending, approveAllUrl } = shift;
  return <div style={toolbar}>
    {reserve > 0 && <button type="button" className="btn secondary btn-sm" data-reserve-toggle={id}
      aria-expanded="false">Показать резерв ({reserve})</button>}
    {notifyUrl && <ConfirmedForm action={notifyUrl} csrfToken={csrfToken} className="inline"
      question={`Написать в бот всем из резерва смены ${shortDay}, кому ещё не писали: «все места заняты, ты в листе ожидания»?`}>
      <button type="submit" className="btn secondary btn-sm" title="Автоматически о резерве не пишем — только по вашему решению">Сообщить резерву</button>
    </ConfirmedForm>}
    {confirmUrl ? <ConfirmedForm action={confirmUrl} csrfToken={csrfToken} className="inline"
      question={confirmed ? null : `Подтвердить, что явка и часы за смену «${day}» актуализированы и данные можно забирать?`}>
      <button type="submit" className="btn secondary btn-sm">{confirmed ? '✅ Можно забирать — снять' : '☐ Можно забирать'}</button>
    </ConfirmedForm> : confirmed && <Pill tone="success">✅ Можно забирать</Pill>}
    {mealUrl && <a href={mealUrl} className="btn secondary btn-sm" data-modal="" data-modal-title={`Приёмы пищи ${shortDay}`}>Приёмы пищи ({mealCount})</a>}
    {approveAllUrl && <ConfirmedForm action={approveAllUrl} csrfToken={csrfToken} className="inline"
      question={`Принять все заявки (${pending}) на смену «${day}»?`}>
      <button type="submit" className="btn btn-sm">Принять всех на смену ({pending})</button>
    </ConfirmedForm>}
  </div>;
}

function ShiftHeader({ shift, csrfToken }) {
  return <div className="shift-recruit-head" style={header}>
    <div>
      <h4 style={{ margin: '0 0 4px' }}>Набор на смену «{shift.day}»: {shift.approved} из {shift.needed} (осталось {shift.remaining})</h4>
      <PresenceStats {...shift.presence} />
      <div className="role-stats" title="Роли среди одобренных: есть / по плану смены. Подсказка — ограничений нет">
        Роли: {shift.roles.map(role => <span key={role.role} className={'role-stat' + (role.have !== role.plan ? ' off' : '')}>
          {role.role} {role.have}/{role.plan}
        </span>)}
        {shift.withoutRole > 0 && <span className="role-stat muted">без роли — {shift.withoutRole}</span>}
      </div>
    </div>
    <ShiftTools shift={shift} csrfToken={csrfToken} />
  </div>;
}

function Applicant({ row, csrfToken }) {
  const part = row.attendance;
  const starTitle = `Рекомендаций тим-лидеров: ${row.stars}`;
  const autoTitle = 'В резерве автоматически: одобрен(а) на другую смену в это время';
  return <>
    <span className={'volunteer-name' + (part ? ' attendance-' + part.status : '')}
      data-name-for={row.profileUrl ? (part?.id ?? '') : undefined}>
      {row.profileUrl ? <a href={row.profileUrl}>{row.name}</a> : row.name}
    </span>{' '}
    {row.age != null && <span className="volunteer-age" title="Возраст">{row.age}</span>}
    {row.stars > 0 && <span className="volunteer-stars" title={starTitle} aria-label={starTitle}>{row.starsLabel}</span>}
    {part?.starUrl && <Form className="inline star-form" action={part.starUrl} csrfToken={csrfToken} data-disable-on-submit="">
      <button type="submit" className={'star-btn' + (part.starred ? ' on' : '')} aria-pressed={part.starred}
        title={part.starred ? 'Убрать «крутышку» за эту смену' : 'Крутышка: рекомендую за эту смену'}
        aria-label={`Крутышка за смену: ${row.firstName}`}>{part.starred ? '★' : '☆'}</button>
    </Form>}
    {row.autoRejectReason && <span className="pill danger" title={row.autoRejectReason}>⚠️ авто</span>}
    {row.overlap && <span className="overlap-icon" tabIndex={0} role="img" title={row.overlap} aria-label={row.overlap}>⧉</span>}
    {row.autoReserved && <span className="overlap-icon overlap-icon--auto" tabIndex={0} role="img" title={autoTitle} aria-label={autoTitle}>⏸</span>}
  </>;
}

const choices = [
  { status: 'approved', css: 'approve', label: 'Принять', symbol: '✓' },
  { status: 'rejected', css: 'reject', label: 'В резерв', symbol: '✗' },
];

function Decisions({ row, csrfToken }) {
  if (!row.decisionUrl) return row.status === 'approved' ? <span className="decide-done" title="Одобрена">✓</span> : '—';
  return <div className="decide-btns">
    {choices.filter(choice => choice.status !== row.status).map(choice => <Form key={choice.status}
      className="inline" action={row.decisionUrl} csrfToken={csrfToken} data-disable-on-submit="">
      <input type="hidden" name="status" value={choice.status} />
      <button type="submit" className={'decide-btn ' + choice.css} title={choice.label}
        aria-label={`${choice.label}: ${row.firstName}`}>{choice.symbol}</button>
    </Form>)}
  </div>;
}

function Role({ row, roles, csrfToken }) {
  if (!row.roleUrl) return row.role || '—';
  const options = row.role && !roles.includes(row.role) ? [...roles, row.role] : roles;
  return <Form className="inline" action={row.roleUrl} csrfToken={csrfToken} data-role-form="">
    <select name="role" className="role-input" aria-label={`Роль: ${row.firstName}`} title={row.role} defaultValue={row.role}>
      <option value="">— роль —</option>
      {options.map(name => <option key={name} value={name}>{name}</option>)}
    </select>
  </Form>;
}

const attendanceChoices = [
  { id: 'pending', css: '', label: '—', title: 'Не отмечен' },
  { id: 'attended', css: 'att-attended', label: 'Был' },
  { id: 'absent_unexcused', css: 'att-unexcused', label: 'Не был' },
  { id: 'absent_excused', css: 'att-excused', label: 'Уваж.', title: 'Не был по уважительной причине' },
];

function Attendance({ part }) {
  if (!part) return '—';
  if (!part.statusUrl) return part.statusLabel;
  return <div className="attendance-btns" data-attendance-group={part.id}>
    {attendanceChoices.map(choice => <button type="button" key={choice.id}
      className={['att-btn', choice.css, part.status === choice.id ? 'active' : ''].filter(Boolean).join(' ')}
      data-attendance-set={choice.id} data-participation-id={part.id} data-attendance-url={part.statusUrl}
      title={choice.title}>{choice.label}</button>)}
  </div>;
}

function Meals({ part, firstName, shiftId, mealCount }) {
  if (!part) return '—';
  return <span className="handout-slots">
    {part.meals.map(slot => <label className="handout-slot" key={slot.id ?? 'default'}>
      <input type="checkbox" data-handout-kind="lunch" data-handout-url={part.handoutUrl} data-handout-user={part.userId}
        data-handout-shift={shiftId} data-handout-slot={slot.id ?? ''} defaultChecked={slot.checked} disabled={!part.handoutUrl}
        aria-label={`Выдано «${slot.title}»: ${firstName}, ${part.shiftTime}`} />
      {(mealCount > 1 || slot.id) && <span>{slot.title}</span>}
    </label>)}
  </span>;
}

function Badge({ part, firstName }) {
  if (!part?.groupId) return '—';
  return <input type="checkbox" data-handout-kind="badge" data-handout-url={part.handoutUrl} data-handout-user={part.userId}
    data-handout-group={part.groupId} defaultChecked={part.badge} disabled={!part.handoutUrl}
    aria-label={`Выдан значок на всё мероприятие: ${firstName}`} title="Общий для всех смен и позиций человека в этом мероприятии" />;
}

function Hours({ part }) {
  if (!part) return '—';
  if (!part.hoursUrl) return part.hoursLabel;
  return <input type="number" min="0" step="0.01" defaultValue={part.hours} className="hours-input"
    data-attendance-hours="" data-participation-id={part.id} data-hours-url={part.hoursUrl} disabled={part.status !== 'attended'} />;
}

function RecruitRow({ row, shift, roles, csrfToken }) {
  const part = row.attendance;
  const reserve = row.status === 'rejected';
  const fresh = !reserve && row.status !== 'approved';
  return <tr className={'recruit-row' + (reserve ? ' row-reserve' : fresh ? ' row-new' : '')}
    data-participation-row={row.profileUrl ? (part?.id ?? '') : undefined} hidden={reserve}
    data-reserve={reserve ? shift.id : undefined} title={reserve ? 'В резерве' : fresh ? 'Новая заявка — примите или отправьте в резерв' : undefined}>
    <td data-label="ФИО" data-sort-value={row.sortName}><Applicant row={row} csrfToken={csrfToken} /></td>
    <td data-label="Решение" className="decide-col"><Decisions row={row} csrfToken={csrfToken} /></td>
    <td data-label="Telegram" data-sort-value={row.sortTelegram}><TelegramLink name={row.telegram} /></td>
    <td data-label="Телефон" data-sort-value={row.sortPhone} className="mono">{row.phone}</td>
    <td data-label="Роль" data-sort-value={row.role}><Role row={row} roles={roles} csrfToken={csrfToken} /></td>
    <td data-label="Явка" data-sort-value={part?.status ?? ''}><Attendance part={part} /></td>
    <td data-label="Питание" data-sort-value={part?.meal ? '1' : '0'}><Meals part={part} firstName={row.firstName} shiftId={shift.id} mealCount={shift.mealCount} /></td>
    <td data-label="Значок" data-sort-value={part?.badge ? '1' : '0'}><Badge part={part} firstName={row.firstName} /></td>
    <td data-label="Часы" data-hours-cell="" data-sort-value={part?.hours ?? ''} className="num mono"><Hours part={part} /></td>
  </tr>;
}

function ShiftTable({ shift, roles, csrfToken }) {
  return <div className="recruit-scroll">
    <table className="responsive-table recruit-table" data-sortable="">
      <thead><tr>
        <th data-sort-key="name">ФИО</th><th className="decide-col" title="Принять ✓ или в резерв ✗">Решение</th>
        <th data-sort-key="tg">Telegram</th><th data-sort-key="phone">Телефон</th>
        <th data-sort-key="role" title="Роль человека в смене — подсказка для планирования, без ограничений">Роль ⓘ</th>
        <th data-sort-key="attendance">Явка</th><th data-sort-key="lunch">Питание</th>
        <th data-sort-key="badge" title="Один значок на человека на всё мероприятие, общий для всех его смен и позиций">Значок ⓘ</th>
        <th data-sort-key="hours" className="num">Часы</th>
      </tr></thead>
      <tbody>
        {shift.rows.map(row => <RecruitRow key={row.id} row={row} shift={shift} roles={roles} csrfToken={csrfToken} />)}
        {!shift.rows.length && <tr><td colSpan={9}>Заявок на эту смену пока нет.</td></tr>}
      </tbody>
    </table>
  </div>;
}

export default function Recruitment({ shifts, roles, csrfToken, ...head }) {
  return <div className="card" id="applications" style={{ padding: 0, overflow: 'hidden' }}>
    <RecruitmentHeader {...head} csrfToken={csrfToken} />
    {shifts.map(shift => <React.Fragment key={shift.id}>
      <ShiftHeader shift={shift} csrfToken={csrfToken} />
      <ShiftTable shift={shift} roles={roles} csrfToken={csrfToken} />
    </React.Fragment>)}
  </div>;
}
