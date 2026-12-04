import React from 'react';

function ShiftLink({ shift }) {
  return <a href={shift.url}><strong>{shift.name}</strong></a>;
}

function LastAttendance({ last }) {
  return <div className="qr-last-mark"><div className="event-dash-label">Последняя отмеченная смена</div>
    {last ? <>
      <ShiftLink shift={last.shift} /><span className="qr-shift-meta">{last.shift.group} · {last.shift.start}</span>
      <div className="qr-last-times"><span>Вход <strong>{last.entered}</strong></span>
        <span>Выход <strong>{last.exited || 'ещё не отмечен'}</strong></span></div>
    </> : <span className="event-dash-muted">Отметок пока нет</span>}
  </div>;
}

function Checkmark({ shiftId, kind, label, checked, canMark, slot }) {
  return <input type="checkbox" data-qr-mark={kind} data-shift-id={shiftId} data-slot-id={slot}
    aria-label={label} defaultChecked={checked} disabled={!canMark} />;
}

function AttendanceMark({ row, kind, label, timeTitle }) {
  return <td className="qr-mark-cell">
    <Checkmark shiftId={row.id} kind={kind} checked={Boolean(row[kind])} canMark={row.canMark}
      label={`Отметить ${label}: ${row.name}, ${row.start}`} />
    {row[kind] && <time className="qr-mark-time" title={timeTitle}>{row[kind]}</time>}
  </td>;
}

function ShiftRow({ row, nearest }) {
  return <tr className={nearest ? 'qr-nearest-shift' : undefined}>
    <td>{nearest && <span className="qr-nearest-label">Ближайшая смена</span>}
      <ShiftLink shift={row} /><span className="qr-shift-meta">{row.group}</span>
      <span className="qr-shift-meta">{row.start} — {row.end}</span>
      {!row.canMark && <span className="qr-shift-meta">Отметка недоступна</span>}
    </td>
    <AttendanceMark row={row} kind="in" label="вход" timeTitle={row.entered + ' МСК'} />
    <AttendanceMark row={row} kind="out" label="выход" />
    <td className="qr-mark-cell">{row.meals.map(meal => <label key={meal.id ?? 'default'} className="qr-meal-slot">
      <Checkmark shiftId={row.id} kind="lunch" checked={meal.checked} canMark={row.canMark}
        slot={meal.id ?? ''} label={`Выдан приём пищи «${meal.name}»: ${row.name}`} /> <span>{meal.name}</span>
    </label>)}</td>
  </tr>;
}

function BadgeRows({ rows }) {
  return <div className="table-scroll"><table className="qr-shifts-table"><thead><tr><th>Мероприятие</th><th>Значок</th></tr></thead>
    <tbody>{rows.map(row => <tr key={row.id}>
      <td>{row.name}<span className="qr-shift-meta">Один значок на всё мероприятие</span></td>
      <td className="qr-mark-cell"><Checkmark shiftId={row.id} kind="badge" checked={row.checked}
        canMark={row.canMark} label={'Выдан значок: ' + row.name} /></td>
    </tr>)}</tbody>
  </table></div>;
}

function Enrollment({ shifts, leadMinutes }) {
  return <details className="qr-enrollment"><summary>＋ Записать на смену</summary>
    {shifts.length ? <form data-qr-enroll="">
      <label htmlFor="qr-enroll-shift">Открытые смены</label>
      <select name="shift_id" id="qr-enroll-shift" defaultValue="" required>
        <option value="">Выберите смену</option>
        {shifts.map(shift => <option key={shift.id} value={shift.id}>{shift.group} · {shift.name} · {shift.start} — {shift.endTime}</option>)}
      </select>
      <p className="event-dash-muted qr-mark-help">Вход будет выбран, если смена уже идёт или начинается в ближайшие {leadMinutes} мин. Он сохранится при закрытии окна.</p>
      <button type="submit" className="btn">Записать на смену</button>
    </form> : <p className="event-dash-muted">Нет доступных смен с открытым набором.</p>}
  </details>;
}

export default function QrResult({ ticket, time, timeLabel, suggested, name, avatar, profileUrl, shirt,
  notice, last, shifts, badges, enrollment, leadMinutes }) {
  return <section className="qr-person-card" data-qr-result="" data-scan-ticket={ticket} data-scan-time={time}
    data-suggested-entry={suggested || undefined}>
    <header className="qr-person-header"><span className="qr-person-avatar" aria-hidden="true">{avatar}</span>
      <div><span className="event-dash-label">Участник</span>
        <h2><a href={profileUrl} className="qr-profile-link">{name} <span aria-hidden="true">↗</span></a></h2>
        <span className="event-dash-muted">Профиль участника · время по Москве</span>
        <p className="qr-shirt-size">Размер футболки: <strong>{shirt}</strong></p>
      </div>
    </header>
    {notice && <p className="qr-scan-notice" role="status">{notice}</p>}
    <LastAttendance last={last} />
    <div className="qr-shifts-heading"><h3>Смены участника</h3><span className="event-dash-muted">{shifts.length}</span></div>
    <div className="table-scroll"><table className="qr-shifts-table" data-qr-shifts-table="">
      <thead><tr>{['Смена', 'Вход', 'Выход', 'Питание'].map(label => <th key={label} scope="col">{label}</th>)}</tr></thead>
      <tbody>{shifts.length ? shifts.map((row, index) => <ShiftRow key={row.id} row={row} nearest={index === 0} />)
        : <tr><td colSpan={4} className="qr-empty-state">Нет доступных смен</td></tr>}</tbody>
    </table></div>
    {badges.length > 0 && <BadgeRows rows={badges} />}
    <p className="qr-mark-help event-dash-muted">Галочки сохранятся при закрытии окна. Отметки можно менять и при повторном открытии.
      Время отметок: {timeLabel} МСК. Каждый приём пищи смены выдаётся один раз, значок — один на мероприятие.</p>
    <Enrollment shifts={enrollment} leadMinutes={leadMinutes} />
    <p data-qr-mark-status="" className="qr-mark-error" role="alert" />
    <p data-qr-draft-status="" className="field-hint" role="status" />
  </section>;
}
