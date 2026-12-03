import React from 'react';
import { PageHeader } from '../components/Content.jsx';
import { Form } from '../components/Form.jsx';

function TileText({ tile }) {
  return <>
    <span className="rt-icon">{tile.icon}</span>
    <span className="rt-title">{tile.title}</span>
    <span className="rt-desc">{tile.desc}</span>
  </>;
}

function AppearanceLauncher({ href }) {
  return <a className="btn secondary appearance-launcher" href={href} data-modal="" data-modal-title="Оформление и тема"
    title="Оформление и тема" aria-label="Оформление и тема">
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.7" aria-hidden="true">
      <path d="M12 3a9 9 0 1 0 0 18h1.5a2.5 2.5 0 0 0 1.6-4.4 1.5 1.5 0 0 1 1-2.6h1.4A3.5 3.5 0 0 0 21 10.5C21 6.4 17.6 3 12 3Z" />
      <path d="M6.5 11h1m2-4h1m4 0h1m2 4h1" strokeWidth="2.8" />
    </svg>
  </a>;
}

export function PersonalSettings({ appearanceUrl }) {
  return <>
    <div className="settings-heading">
      <div><h1>Настройки</h1><p className="appearance-intro">Ваше личное пространство.</p></div>
      <AppearanceLauncher href={appearanceUrl} />
    </div>
    <div className="card personal-settings-card">
      <h2>Всё по вашему вкусу</h2>
      <p>Выберите оформление и цветовую тему с помощью кнопки с палитрой справа. Изменения сохраняются сразу и действуют на всех ваших устройствах.</p>
    </div>
  </>;
}

export function ManagementSettings({ appearanceUrl, guide, links, tabs, active }) {
  return <>
    <div className="settings-heading">
      <h1>Настройки</h1>
      <div className="event-toolbar">{links.map(link => <a className="btn secondary" href={link.url} key={link.url}>{link.label}</a>)}</div>
      <button type="button" className="companion-launch" id="companion-launch" style={{ maxWidth: 320 }}>
        <img src={guide} alt="Компаньон" />
        <span className="companion-launch-text">
          <span className="companion-launch-title">Гайд по настройкам</span>
          <span className="companion-launch-desc">Гусь проведёт по разделам за руку</span>
        </span>
      </button>
      <AppearanceLauncher href={appearanceUrl} />
    </div>
    <div className="card settings-hub-card">
      <div className="report-types settings-tabs" id="settings-tabs">
        {tabs.map(tab => <button type="button" key={tab.key} data-tab={tab.key} data-url={tab.url}
          className={'report-type settings-tab' + (tab.key === active ? ' active' : '')}>
          <TileText tile={tab} />
        </button>)}
      </div>
    </div>
  </>;
}

export function ReportViews({ views, active }) {
  return <>
    <h1>Отчёты</h1>
    <div className="card report-views-card">
      <div className="report-types" id="report-views">
        {views.map(view => <button type="button" key={view.key} data-view={view.key}
          className={'report-type report-view-btn' + (view.key === active ? ' active' : '')}>
          <TileText tile={view} />
        </button>)}
      </div>
    </div>
  </>;
}

export function TechTools({ backUrl, loginUrl, links, csrfToken }) {
  return <>
    <PageHeader title="Спец. возможности" backUrl={backUrl} backLabel="Техническая диагностика" />
    <p className="landing-muted">Исключительные инструменты технического администратора. Действия в режиме «под пользователем» помечаются в логах.</p>
    <div className="card"><div className="report-types">
      {links.map(link => <a key={link.url} className="report-type" href={link.url}><TileText tile={link} /></a>)}
    </div></div>
    <div className="card">
      <h3>Войти под пользователем</h3>
      <p className="landing-muted">Сессия станет сессией выбранного человека, все действия разрешены. Сверху появится плашка с кнопкой «Вернуться в свой аккаунт». Нельзя войти под собой, другим техадмином и заблокированным.</p>
      <Form action={loginUrl} csrfToken={csrfToken}>
        <div className="field">
          <label>Пользователь</label>
          <div className="category-chips" data-chip-select="" data-chip-single="" data-select-remote="users"
            data-field-name="user" data-empty-text="Не выбран">
            <div className="cat-chips-search"><input type="text" placeholder="ФИО, @telegram или телефон…" data-chips-search="" readOnly /></div>
            <div className="cat-chips-row" data-chips-selected="" />
          </div>
        </div>
        <button type="submit" className="btn">Войти</button>
      </Form>
    </div>
  </>;
}
