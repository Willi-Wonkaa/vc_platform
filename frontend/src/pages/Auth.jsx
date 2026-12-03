import React from 'react';
import { Form, FormField, FormErrors, SubmitButton } from '../components/Form.jsx';

const fullWidth = { width: '100%', justifyContent: 'center' };

function AuthLink({ href, children, external = false }) {
  return <a href={href} className="btn secondary" style={fullWidth}
    {...(external ? { target: '_blank', rel: 'noopener' } : {})}>{children}</a>;
}

export function Login({ fields, csrfToken, next, registerUrl, botUrl, errors }) {
  return (
    <div className="card" style={{ maxWidth: 380, margin: '3rem auto' }}>
      <h2>Вход в систему</h2>
      <Form {...{csrfToken, next}}>
        <FormErrors errors={errors} className="form-errors" />
        {fields.map(field => <FormField key={field.name} field={field} />)}
        <SubmitButton>Войти</SubmitButton>
      </Form>
      <div style={{ marginTop: 12, textAlign: 'center' }}><AuthLink href={registerUrl}>Зарегистрироваться</AuthLink></div>
      {botUrl && <div className="login-volunteer">
        <p>Уже наш волонтёр? Подтверди аккаунт в Telegram — бот найдёт тебя и пришлёт ссылку для входа.</p>
        <AuthLink href={botUrl} external>Уже наш волонтёр? Подтвердить в ТГ</AuthLink>
      </div>}
    </div>
  );
}

export function Register({ fields, csrfToken, next, loginUrl, policyUrl, consent, consentErrors, errors }) {
  return (
    <div className="card" style={{ maxWidth: 480, margin: '2rem auto' }}>
      <h2>Регистрация</h2>
      <p style={{ color: 'var(--text-secondary)', fontSize: '.9rem', marginTop: 0 }}>
        Фамилия, имя, Telegram, номер телефона и дата рождения обязательны. Остальные данные профиля можно будет заполнить позже.
      </p>
      <Form id="register-form" {...{csrfToken, next}}>
        <FormErrors errors={errors} className="form-errors" />
        {fields.map(field => <FormField key={field.name} field={field} markRequired
          afterWidget={field.name === 'password' ? <button type="button" className="btn secondary btn-sm" id="gen-password-btn"
            data-password-generate="" style={{ whiteSpace: 'nowrap' }}>Сгенерировать</button> : null}
          help={field.name === 'password' ? 'Минимум 8 символов, буквы, цифры и спецсимволы.' : null} />)}
        <div className="field">
          <label style={{ display: 'flex', gap: 8, alignItems: 'flex-start', fontWeight: 'normal' }}>
            <input type="checkbox" name="pd_consent" required defaultChecked={consent} style={{ marginTop: 3 }} />
            <span>Регистрируясь, вы соглашаетесь с <a href={policyUrl} target="_blank" rel="noopener">политикой обработки персональных данных</a><span style={{ color: 'var(--danger, #d33)' }}>*</span></span>
          </label>
          <FormErrors errors={consentErrors} />
        </div>
        <SubmitButton>Зарегистрироваться</SubmitButton>
      </Form>
      <div style={{ marginTop: 12, textAlign: 'center' }}><AuthLink href={loginUrl}>Уже есть аккаунт — войти</AuthLink></div>
    </div>
  );
}
