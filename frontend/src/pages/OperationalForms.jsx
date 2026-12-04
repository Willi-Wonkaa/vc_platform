import React from 'react';
import { DjangoWidget, Form, FormErrors } from '../components/Form.jsx';
import { UserPicker } from '../components/UserPicker.jsx';

const footerStyle = { display: 'flex', justifyContent: 'flex-end', gap: 10, marginTop: '1rem' };

function Footer({ children }) {
  return <div className="modal-footer-actions" style={footerStyle}><button type="submit" className="btn">{children}</button></div>;
}

export function Field({ field, help, style }) {
  if (!field) return null;
  return <div className="field" style={style}>
    <label htmlFor={field.id || undefined}>{field.label}:</label><DjangoWidget field={field} />
    {help && <div className="field-hint">{help}</div>}<FormErrors errors={field.errors} />
  </div>;
}

export function ChipsField({ field, label, empty, available, hint, children, single = false,
  instruction = 'нажмите, чтобы добавить' }) {
  return <div className="field">
    <label>{label || field.label}</label>
    <div className="category-chips" data-chip-select={field.id} data-chip-empty={empty}
      data-chip-single={single ? '' : undefined}>
      <div className="cat-chips-row" data-chips-selected="" />
      <div className="cat-chips-available-wrap">
        <div className="cat-chips-available-label">{available}{instruction ? ' — ' + instruction : ''}:</div>
        <div className="cat-chips-row" data-chips-available="" />{children}
      </div>
    </div>
    <DjangoWidget field={field} />{hint && <div className="field-hint">{hint}</div>}
    <FormErrors errors={field.errors} />
  </div>;
}

export function ApplicationForm({ fields, csrfToken, errors, submit, cancelUrl }) {
  return <Form csrfToken={csrfToken} data-modal-form="" id="application-form" className="event-form">
    <FormErrors errors={errors} className="form-errors" />
    <Field field={fields.event} />
    <ChipsField field={fields.selected_shifts} label="Смены" available="Доступные смены"
      empty="Смены не выбраны — заявка будет подана на все открытые смены меро"
      hint="Если не выбрать ни одной смены — заявка подаётся на все открытые смены мероприятия." />
    <Field field={fields.functions} /><Field field={fields.role_in_event} />
    <div className="event-form-actions" style={{ justifyContent: 'space-between', alignItems: 'center' }}>
      {cancelUrl ? <a href={cancelUrl} className="btn secondary btn-sm" style={{ opacity: 0.6 }}
        data-modal="" data-modal-title="Отказаться от участия">Отказаться от участия</a> : <span />}
      <button type="submit" className="btn">{submit}</button>
    </div>
  </Form>;
}

export function ManualApplication({ action, fixed, events, csrfToken, submit }) {
  return <Form action={action} csrfToken={csrfToken} data-modal-form="">
    {fixed ? <><input type="hidden" name="event" value={fixed.id} /><p style={{ marginTop: 0 }}>
      Мероприятие: <b>{fixed.title}</b> — заявки будут добавлены именно на него.</p></>
      : <div className="field"><label htmlFor="manual-application-event">Мероприятие</label>
        <select id="manual-application-event" name="event" required defaultValue="">
          <option value="">— выберите мероприятие —</option>
          {events.map(event => <option key={event.id} value={event.id}>{event.title}</option>)}
        </select></div>}
    <div className="field"><label>Волонтёры</label>
      <UserPicker fieldName="users" emptyText="Волонтёры не выбраны" placeholder="Начните вводить имя или фамилию…" multiple>
        <button type="button" className="btn secondary btn-sm add-ref-btn" data-add-ref-picker="volunteer"
          style={{ marginTop: 8 }}>＋ Создать нового волонтёра</button>
      </UserPicker>
      <div className="field-hint">Нет волонтёра в списке — «＋ Создать нового»: заполните профиль (фамилия, имя и Telegram или телефон), он сразу появится в выбранных.</div>
    </div>
    <Footer>{submit}</Footer>
  </Form>;
}

export function PoolRequestForm({ group, fields, csrfToken, errors, submit }) {
  return <Form csrfToken={csrfToken} data-modal-form="" className="event-form" id="pool-request-form">
    <FormErrors errors={errors} className="form-errors" />
    <p className="muted">Мероприятие «{group}». Отметьте дни, когда можете прийти, — тимлид сам выберет для вас позицию.</p>
    <ChipsField field={fields.days} available="Доступные дни" empty="Дни не выбраны" />
    <Field field={fields.comment} />
    <div className="event-form-actions" style={{ justifyContent: 'flex-end' }}><button type="submit" className="btn">{submit}</button></div>
  </Form>;
}

export function AddReference({ kind, field, children }) {
  return <button type="button" className="btn secondary btn-sm add-ref-btn" data-add-ref={kind}
    data-target={field.id} style={{ marginTop: 8 }}>{children}</button>;
}

export function OrganizationForm({ csrfToken, fields, errors, submit }) {
  return <Form csrfToken={csrfToken} data-modal-form="">
    <FormErrors errors={errors} className="form-errors" />
    <Field field={fields.name} /><Field field={fields.description} />
    <ChipsField field={fields.organizers} empty="Организаторы не выбраны" available="Доступные организаторы">
      <AddReference kind="organizer" field={fields.organizers}>＋ Новый организатор</AddReference>
    </ChipsField>
    <Field field={fields.internal_rating} /><Field field={fields.comment} />
    <Footer>{submit}</Footer>
  </Form>;
}

export function OrganizerForm({ csrfToken, fields, errors, submit }) {
  const contactFields = ['phone', 'email', 'telegram_username', 'VK_username', 'whatsapp', 'comments'];
  return <Form csrfToken={csrfToken} data-modal-form="">
    <FormErrors errors={errors} className="form-errors" />
    <div className="field-row" style={{ display: 'flex', gap: 12 }}>
      <Field field={fields.first_name} style={{ flex: 1 }} /><Field field={fields.last_name} style={{ flex: 1 }} />
    </div>
    <ChipsField field={fields.organizations} empty="Организации не выбраны" available="Доступные организации">
      <AddReference kind="organization" field={fields.organizations}>＋ Новая организация</AddReference>
    </ChipsField>
    {contactFields.map(name => <Field key={name} field={fields[name]} />)}
    <Footer>{submit}</Footer>
  </Form>;
}

export function FunctionPoolForm({ csrfToken, fields, errors, emojiHelp, submit }) {
  return <Form csrfToken={csrfToken} data-modal-form="">
    <FormErrors errors={errors} className="form-errors" />
    <Field field={fields.name} /><Field field={fields.emoji} help={emojiHelp} />
    {fields.default_categories && <ChipsField field={fields.default_categories} empty="Категории не выбраны"
      available="Доступные категории" hint="Проставляются позиции сами при выборе этой функции; на позиции их можно поменять." />}
    <Footer>{submit}</Footer>
  </Form>;
}

export function ConstantForm({ fields, csrfToken, description, challenge }) {
  return <Form csrfToken={csrfToken} data-modal-form="">
    <p style={{ color: 'var(--text-secondary)', fontSize: '0.85rem' }}>{description}</p>
    <Field field={fields.value} />
    {challenge && <div className="field">
      <label htmlFor="constant-captcha">{challenge} =</label>
      <input type="number" name="captcha_answer" id="constant-captcha" required autoFocus />
      <div className="field-hint">Значение меняется — подтвердите действие решением примера.</div>
    </div>}
    <div className="event-form-actions"><button type="submit" className="btn">{challenge ? 'Подтвердить и сохранить' : 'Сохранить'}</button></div>
  </Form>;
}

export function WishForm({ csrfToken, fields, errors, help, submit, editing, rawText, hasShifts,
  group, next, missingAccount, user }) {
  return <>
    {rawText && <details className="muted" style={{ marginBottom: '.75rem' }}><summary>Исходное сообщение</summary>
      <div style={{ whiteSpace: 'pre-wrap' }}>{rawText}</div>
    </details>}
    {!editing && !hasShifts ? <p>Нет предстоящих смен, где вы можете одобрять заявки{group ? ` в «${group.title}»` : ''}.
      Если вы уже договорились с человеком сами — отметьте строку «✓ Забрали».</p>
      : <Form csrfToken={csrfToken} data-modal-form="">
        {editing ? <>
          <FormErrors errors={errors} className="form-errors" />
          <div className="field"><label>{user.label}</label>
            <UserPicker placeholder="Найти человека в базе…" emptyText="Нет на платформе — укажите контакты ниже"
              preselect={user.preselect || undefined} linkable />
            <FormErrors errors={user.errors} />
          </div>
        </> : <>
          {group && <input type="hidden" name="group" value={group.id} />}
          {next && <input type="hidden" name="next" value={next} />}
          <p className="muted">Человек получит одобренную заявку на выбранную смену и появится в её таблице явки.
            {missingAccount && ' Аккаунта на платформе нет — будет создан по ФИО.'}</p>
          <FormErrors errors={errors} className="form-errors" />
        </>}
        {Object.entries(fields).map(([name, field]) => <Field key={name} field={field} help={help[name]} />)}
        <Footer>{submit}</Footer>
      </Form>}
  </>;
}
