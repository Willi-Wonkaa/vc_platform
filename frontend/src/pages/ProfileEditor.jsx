import React from 'react';
import { Pill } from '../components.jsx';
import { TelegramLink } from '../components/Content.jsx';
import { DjangoWidget, Form, FormErrors } from '../components/Form.jsx';
import { Completion } from './VolunteerProfile.jsx';

const sizes = [
  ['XS', 44, '158–166', '88–92'], ['S', 46, '164–174', '92–96'], ['M', 48, '170–180', '96–100'],
  ['L', 50, '176–186', '100–104'], ['XL', 52, '182–192', '104–108'], ['XXL', 54, '188–198', '108–112'],
];

function SizeGuide() {
  return <details className="field-hint"><summary>Как выбрать размер футболки</summary>
    <ul className="profile-size-guide">{sizes.map(([size, number, height, chest]) => <li key={size}>
      <b>{size}</b> ({number}) — Рост: <b>{height} см</b> | Обхват груди: <b>{chest} см</b>
    </li>)}</ul>
  </details>;
}

function ProfileField({ field }) {
  const wide = ['about', 'preferred_contact_methods', 'weekday_daytime_available'].includes(field.name);
  return <div className={wide ? 'field profile-field-wide' : 'field'} data-profile-completion-field={field.name}>
    <div className="profile-field-label">
      <label htmlFor={field.options ? undefined : field.id}>{field.label}:</label>
      {field.required && <span className="profile-required" aria-hidden="true">*</span>}
    </div>
    {field.options ? <>
      <div className="profile-contact-options">
        {field.options.map(option => <label className="profile-contact-option" key={option.label}>
          <DjangoWidget field={{ widgetHtml: option.html }} as="span" /> <span>{option.label}</span>
        </label>)}
      </div>
      <div className="field-hint legal-note">* WhatsApp и Instagram принадлежат компании Meta, деятельность которой признана экстремистской и запрещена на территории РФ.</div>
    </> : <DjangoWidget field={field} />}
    {field.absent && <label className="profile-contact-option"><DjangoWidget field={field.absent} as="span" /> <span>{field.absent.label}</span></label>}
    {field.name === 'tshirt_size' && <SizeGuide />}
    {field.help && <div className="field-hint">{field.help}</div>}
    <FormErrors errors={field.errors} />
  </div>;
}

function TelegramVerification({ telegram, verified, verifyUrl, csrfToken }) {
  return <div className="field">
    <label>Telegram</label>
    <div style={{ display: 'flex', alignItems: 'center', gap: 10, flexWrap: 'wrap', margin: '4px 0' }}>
      {telegram && <span><TelegramLink name={telegram} /></span>}
      <Pill tone={verified ? 'success' : 'warning'}>{verified ? 'подтверждён' : telegram ? 'не подтверждён' : 'не привязан'}</Pill>
      {verifyUrl && <Form action={verifyUrl} csrfToken={csrfToken} style={{ margin: 0 }}>
        <button type="submit" className="btn secondary" style={{ padding: '4px 12px', fontSize: '.85rem' }}>Подтвердить телеграм</button>
      </Form>}
    </div>
    <div style={{ color: 'var(--text-tertiary)', fontSize: 12 }}>«Подтвердить телеграм» перенесёт вас в бота — там подтвердите, что это ваш аккаунт. Это доказывает, что Telegram действительно принадлежит вам.</div>
  </div>;
}

export function ProfileEditor({ title, profileUrl, progress, action, next, telegram, verified, verifyUrl, missing, csrfToken, sections, errors }) {
  return <>
    <div className="page-header"><h1>{title}</h1><a href={profileUrl} className="btn secondary">← К профилю</a><Completion progress={progress} /></div>
    {missing.length > 0 && <div className="card" style={{ background: 'var(--warning-soft, #fff8e1)' }}>
      <p style={{ margin: 0 }}><Pill tone="warning">Не хватает для заявок</Pill> Чтобы подавать заявки на мероприятия, заполните: <b>{missing.join(', ')}</b>.</p>
    </div>}
    <div className="card profile-editor">
      <p style={{ color: 'var(--text-secondary)', fontSize: '.9rem', marginTop: 0 }}>
        Для подачи заявки нужны <b>ФИО</b> и хотя бы один способ связи (телефон, Telegram, email, ВК или Инстаграм).
        Выберите хотя бы один способ связи. Остальное — по желанию.
      </p>
      <TelegramVerification {...{ telegram, verified, verifyUrl, csrfToken }} />
      <Form csrfToken={csrfToken} next={next} action={action} data-profile-form="">
        <FormErrors errors={errors} className="form-errors" />
        {sections.map(section => <fieldset className="profile-form-section" key={section.key}>
          <legend>{section.title}</legend>
          <div className="profile-form-grid">{section.fields.map(field => <ProfileField key={field.name} field={field} />)}</div>
        </fieldset>)}
        <div className="event-form-actions"><button type="submit" className="btn">Сохранить</button><a href={profileUrl} className="btn secondary">Отмена</a></div>
      </Form>
    </div>
  </>;
}

function ProfileChoice({ row, value, children }) {
  return <label><input type="radio" name={`choice_${row.id}`} value={value} defaultChecked={row.choice === value} /> {children}</label>;
}

export function ProfileConflicts({ editUrl, profileUrl, rows, csrfToken }) {
  return <>
    <div className="page-header"><h1>Уточните данные профиля</h1><a className="btn secondary" href={editUrl}>Редактировать профиль</a></div>
    <div className="card">{rows.length ? <>
      <p>В архивной базе волонтёров есть данные, которые отличаются от вашего профиля. Выберите актуальный вариант или впишите новый. Поля, которые вы не трогаете, останутся как есть.</p>
      <Form csrfToken={csrfToken} data-disable-on-submit="">
        <div className="table-scroll"><table className="responsive-table">
          <thead><tr><th>Поле</th><th>Сейчас в профиле</th><th>В базе</th><th>Своё значение</th></tr></thead>
          <tbody>{rows.map(row => <tr key={row.id}>
            <td data-label="Поле"><strong>{row.label}</strong><br /><span className="muted">{row.source}</span>
              {row.error && <div className="field-error" role="alert">{row.error}</div>}
            </td>
            <td data-label="Сейчас в профиле"><ProfileChoice row={row} value="current">{row.current}</ProfileChoice></td>
            <td data-label="В базе"><ProfileChoice row={row} value="proposed">{row.proposed}</ProfileChoice></td>
            <td data-label="Своё значение"><ProfileChoice row={row} value="custom">другое:</ProfileChoice>
              <input type="text" name={`custom_${row.id}`} defaultValue={row.custom} maxLength={255} autoComplete="off" />
            </td>
          </tr>)}</tbody>
        </table></div>
        <button type="submit" className="btn">Сохранить выбор</button>
      </Form>
    </> : <><p>Все данные профиля актуальны — уточнять нечего.</p><a className="btn" href={profileUrl}>Открыть профиль</a></>}</div>
  </>;
}
