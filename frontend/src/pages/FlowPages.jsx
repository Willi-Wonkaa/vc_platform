import React from 'react';
import { PageHeader } from '../components/Content.jsx';
import { DjangoWidget, Form, FormErrors } from '../components/Form.jsx';
import { DataTable } from '../components/DataTable.jsx';
import { Fields } from './StandaloneForm.jsx';

export function CaptchaModal({ action, description, question, reason, submit, csrfToken }) {
  return <Form csrfToken={csrfToken} action={action} data-modal-form="" className="captcha-confirm">
      {description && <p style={{ marginTop: 0 }}>{description}</p>}
      {reason && <div className="field"><label htmlFor="captcha-reason">{reason}</label>
        <textarea name="reason" id="captcha-reason" rows={3} required autoComplete="off" />
      </div>}
      <div className="field"><label htmlFor="captcha-answer">Подтвердите действие — решите пример: <b>{question}</b> =</label>
        <input name="captcha_answer" id="captcha-answer" type="number" required autoComplete="off" autoFocus />
      </div>
      <div className="modal-footer-actions" style={{ display: 'flex', justifyContent: 'flex-end', gap: 10, marginTop: '1rem' }}>
        <button type="submit" className="btn danger">{submit}</button>
      </div>
    </Form>;
}

export function Captcha({ title, ...props }) {
  return <><h1>{title}</h1><div className="card" style={{ maxWidth: 520 }}><CaptchaModal {...props} /></div></>;
}

export function InvitationCreatedModal({ role, expires, url, listUrl }) {
  return <>
    <p>Ссылка выдаёт права: <strong>{role}</strong>.</p>
    <p>Действует до {expires} МСК. Полученная роль останется после окончания срока ссылки.</p>
    <label htmlFor="created-invitation-url">Скопируйте ссылку перед закрытием окна</label>
    <input id="created-invitation-url" type="text" readOnly value={url} />
    <div className="fap-actions"><button className="btn" type="button" data-copy-text={url}>Скопировать</button>
      <a href={listUrl} className="btn secondary">К списку приглашений</a>
    </div>
  </>;
}

export function InvitationCreated(props) {
  return <><h1>Ссылка приглашения</h1><div className="card"><InvitationCreatedModal {...props} /></div></>;
}

const invitationColumns = [
  { key: 'user', label: 'Пользователь', render: row => <a href={row.url}>{row.name} #{row.userId}</a> },
  { key: 'date', label: 'Когда воспользовался, МСК', mobileLabel: 'Когда воспользовался', render: row => row.date },
];

export function InvitationDetail({ id, role, rows }) {
  return <>
    <h2>Приглашение #{id} · {role}</h2>
    <p className="event-dash-muted">Получили роль по этой ссылке: {rows.length}. Время по Москве (МСК).</p>
    <DataTable cardClass={null} cardStyle={{ display: 'contents' }} rows={rows} columns={invitationColumns}
      sortable={false} hideable={false} emptyText="Этой ссылкой пока никто не воспользовался." />
  </>;
}

export function InvitationStatus({ message, homeUrl }) {
  return <div className="card"><p>{message}</p><a className="btn secondary" href={homeUrl}>На главную</a></div>;
}

export function HardBanned({ message }) {
  return <div className="card"><p className="landing-lead">{message}</p></div>;
}

export function ApproveAll({ event, pending, overflow, action, backUrl, csrfToken }) {
  return <>
    <h1>Принять все заявки?</h1>{event && <p style={{ color: 'var(--text-secondary)' }}>«{event}»</p>}
    <div className="card">
      <p>Необработанных заявок: <b>{pending}</b>. Если принять их все, наберётся <b>{overflow.total_after}</b> человек — нужно было {overflow.needed}.</p>
      <p>Это на <b>{overflow.extra}</b> человек больше плана (<b>{overflow.pct}%</b> от заявленного количества).</p>
      <p>Принять всех, несмотря на перебор?</p>
      <Form action={action} csrfToken={csrfToken} style={{ display: 'flex', gap: '.5rem', marginTop: '1rem' }}>
        <input type="hidden" name="confirm" value="yes" /><button type="submit" className="btn danger">Да, принять всех</button>
        <a href={backUrl} className="btn secondary">Нет, вернуться к заявкам</a>
      </Form>
    </div>
  </>;
}

export function ProfileCommentForm({ title, action, fields, csrfToken, submit }) {
  return <><PageHeader title={title} /><div className="card" style={{ maxWidth: 600 }}>
    <Form action={action} csrfToken={csrfToken}><Fields {...fields} /><button type="submit" className="btn">{submit}</button></Form>
  </div></>;
}

export function ExternalExperienceForm({ title, fields, csrfToken, submit }) {
  return <><h1>{title}</h1><div className="card" style={{ maxWidth: 500 }}>
    <Form csrfToken={csrfToken} data-modal-form="">
      <FormErrors errors={fields.errors} className="form-errors" />
      {fields.fields.map(field => <div className="field" key={field.name}>
        <label htmlFor={field.id}>{field.label}:</label><DjangoWidget field={field} /><FormErrors errors={field.errors} />
      </div>)}
      <div className="event-form-actions"><button type="submit" className="btn">{submit}</button></div>
    </Form>
  </div></>;
}

export function GoogleSheetsSettings({ backUrl, email, fields, csrfToken }) {
  return <>
    <PageHeader title="Подключение Google Таблиц"><a href={backUrl} className="btn secondary">К мероприятиям</a></PageHeader>
    <div className="card">
      <p>Один сервисный аккаунт можно использовать для всех мероприятий. Чтение публичного XLSX доступно без ключа. Для чтения через API и отправки изменений нужен ключ и доступ к файлу.</p>
      <ol>
        <li>Откройте <a href="https://console.cloud.google.com/" target="_blank" rel="noopener noreferrer">Google Cloud Console</a> и выберите или создайте проект.</li>
        <li>В разделе «API и сервисы → Библиотека» включите <strong>Google Sheets API</strong>.</li>
        <li>Откройте «IAM и администрирование → Сервисные аккаунты», создайте аккаунт. Дополнительные роли проекта для доступа к таблице не нужны.</li>
        <li>В аккаунте откройте «Ключи → Добавить ключ → Создать ключ → JSON». Загрузите полученный файл ниже.</li>
        <li>Скопируйте email подключённого аккаунта и в нужной Google Таблице через «Настройки доступа» добавьте его как <strong>редактора</strong>.</li>
        <li>В мероприятии нажмите «Связать таблицу», вставьте ссылку, затем «Отправить в Google» для первого сохранения плана и служебных ID. После этого используйте кнопки обмена.</li>
      </ol>
      {email && <p>Подключён аккаунт: <strong>{email}</strong></p>}
      <Form csrfToken={csrfToken} encType="multipart/form-data"><Fields {...fields} />
        <button type="submit" className="btn">Сохранить подключение</button>
      </Form>
    </div>
  </>;
}

export function AppearanceSettings({ action, csrfToken, error, appearance, colorTheme, options, themes }) {
  return <Form action={action} csrfToken={csrfToken} className="appearance-form" data-appearance-form="">
    {error && <p className="appearance-error" role="alert">{error}</p>}
    <fieldset className="appearance-fieldset"><legend>Ваше оформление</legend>
      <div className="appearance-options">{options.map(option => <label key={option.key} className="appearance-option">
        <input type="radio" name="appearance" value={option.key} defaultChecked={appearance === option.key} required />
        <span className={'appearance-preview appearance-preview--' + option.key} aria-hidden="true">
          <span className="preview-nav"><i /><i /><i /></span>
          <span className="preview-page"><b /><span className="preview-banner" /><span className="preview-tiles"><i /><i /><i /></span><span className="preview-lines" /></span>
          <span className="preview-moon" />
        </span>
        <span className="appearance-option-copy"><strong>{option.title}</strong><span>{option.description}</span></span>
        <span className="appearance-check" aria-hidden="true">✓</span>
      </label>)}</div>
    </fieldset>
    <div className="card appearance-theme-card"><fieldset className="appearance-fieldset"><legend>Свет и настроение</legend>
      <p className="appearance-intro">Оба оформления доступны в светлой и тёмной теме.</p>
      <div className="appearance-themes">{themes.map(theme => <label key={theme.value} className="appearance-theme-option">
        <input type="radio" name="color_theme" value={theme.value} defaultChecked={colorTheme === theme.value} /><span>{theme.label}</span>
      </label>)}</div>
    </fieldset></div>
    <p className="appearance-save-status" data-appearance-status="" role="status" aria-live="polite" />
  </Form>;
}
