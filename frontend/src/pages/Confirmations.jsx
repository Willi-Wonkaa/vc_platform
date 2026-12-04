import React from 'react';
import { ConfirmedForm, DjangoWidget, FormErrors } from '../components/Form.jsx';

const readinessChecks = [
  ['no_unmarked_attendance', 'Явка отмечена у всех участников'],
  ['no_open_entries', 'Все вошедшие участники отметили выход'],
  ['all_days_past', 'Все дни позиции уже прошли'],
  ['no_pending_applications', 'Все заявки обработаны'],
  ['no_approved_without_user', 'У одобренных заявок есть профиль волонтёра'],
];
const warningStyle = { color: 'var(--danger)', fontSize: 14 };

function Checklist({ checklist, group = false }) {
  const notes = {
    all_days_past: !group && !checklist.has_days && 'у позиции не заданы дни',
    no_pending_applications: !checklist.no_pending_applications && `необработанных: ${checklist.pending_applications_count}`,
    no_approved_without_user: !group && !checklist.no_approved_without_user
      && `без профиля: ${checklist.approved_without_user_count} (явку по ним проставить нельзя)`,
  };
  return <ul className="checklist">{readinessChecks.map(([key, label], index) => {
    const blocking = !group && index >= 2;
    const passed = checklist[key];
    const tone = passed ? 'ok' : blocking ? 'fail' : 'bad';
    return <li key={key} className={'checklist-' + tone}>
      {blocking && (passed ? '✅ ' : '⛔ ')}{label}{notes[key] && <span className="field-hint"> — {notes[key]}</span>}
    </li>;
  })}</ul>;
}

function PeopleHelped({ name, value, required = false }) {
  const id = 'id_' + name;
  return <div className="field" style={{ maxWidth: 320, marginTop: required ? '1rem' : undefined }}>
    <label htmlFor={id}>Людей получили помощь</label>
    <input type="number" min={0} id={id} name={name} defaultValue={value ?? ''} required={required} />
    {required && <div className="field-hint">Обязательно для закрытия позиции (db.md, правило 7).</div>}
  </div>;
}

function CloseActions({ backUrl, children }) {
  return <div className="event-form-actions">
    <a href={backUrl} className="btn secondary">Отмена</a>
    <button type="submit" className="btn danger">{children}</button>
  </div>;
}

export function ClosePosition({ row, backUrl, csrfToken }) {
  const { title, peopleHelped, checklist } = row;
  let outcome;
  if (checklist.already_finished) {
    outcome = <p className="pill neutral"><span className="dot" />Позиция уже завершена.</p>;
  } else if (!checklist.ready) {
    outcome = <><p style={warningStyle}>Устраните пункты выше, чтобы завершить позицию.</p>
      <a href={backUrl} className="btn secondary">← Вернуться к позиции</a></>;
  } else {
    outcome = <ConfirmedForm id="close-event-form" csrfToken={csrfToken}
      question={`Завершить позицию «${title}»? Это действие нельзя отменить.`}>
      <PeopleHelped name="people_helped" value={peopleHelped} required />
      <CloseActions backUrl={backUrl}>Завершить позицию</CloseActions>
    </ConfirmedForm>;
  }
  return <><h1>Завершить позицию</h1><p style={{ color: 'var(--text-secondary)' }}>«{title}»</p>
    <div className="card"><h3>Проверка перед завершением</h3><Checklist checklist={checklist} />{outcome}</div>
  </>;
}

export function CloseEventGroup({ title, rows, backUrl, csrfToken }) {
  return <><h1>Закрыть всё мероприятие</h1><p style={{ color: 'var(--text-secondary)' }}>«{title}»</p>
    {rows.length ? <ConfirmedForm csrfToken={csrfToken}
      question={`Завершить все готовые позиции мероприятия «${title}»? Неготовые и без числа помощи будут пропущены. Это действие нельзя отменить.`}>
      {rows.map(row => <div className="card" key={row.id}>
        <h3>{row.title}</h3><Checklist checklist={row.checklist} group />
        {row.checklist.ready ? <PeopleHelped name={`people_helped_${row.id}`} value={row.peopleHelped} />
          : <p style={warningStyle}>Не готова — будет пропущена.</p>}
      </div>)}
      <CloseActions backUrl={backUrl}>Завершить готовые позиции</CloseActions>
    </ConfirmedForm> : <><p className="pill neutral"><span className="dot" />Все позиции мероприятия уже завершены.</p>
      <a href={backUrl} className="btn secondary">← К мероприятию</a></>}
  </>;
}

export function ApplicationCancel({ title, csrfToken, shifts, reason, errors, submit }) {
  return <><h1>{title}</h1><div className="card" style={{ maxWidth: 500 }}>
    <ConfirmedForm csrfToken={csrfToken} data-modal-form=""
      question="Вы уверены, что хотите отказаться от участия? Это действие нельзя отменить.">
      <FormErrors errors={errors} className="form-errors" />
      {shifts && <div className="field">
        <label htmlFor={shifts.id || undefined}>{shifts.label}:</label>
        <div className="profile-contact-options">{shifts.options.map(option =>
          <label className="profile-contact-option" key={option.id}>
            <input type="checkbox" name="shifts" id={option.id} value={option.value} defaultChecked={option.selected} />
            <span>{option.label}</span>
          </label>)}</div>
        <div className="field-hint">Снимите галочку со смен, на которые всё-таки придёте — они останутся в заявке.</div>
      </div>}
      <div className="field"><label htmlFor={reason.id}>{reason.label}:</label><DjangoWidget field={reason} />
        <FormErrors errors={reason.errors} /></div>
      <div className="event-form-actions"><button type="submit" className="btn danger">{submit}</button></div>
    </ConfirmedForm>
  </div></>;
}
