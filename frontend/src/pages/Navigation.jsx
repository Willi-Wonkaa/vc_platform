import React from 'react';
import { AppearanceIcon } from '../components/Content.jsx';

function NavigationIcon({ item, minecraft }) {
  return <AppearanceIcon minecraft={minecraft && Boolean(item.icon)} name={item.icon} fallback={item.fallback} />;
}

export function SidebarNavigation({ account, homeUrl, sidebar, minecraft }) {
  return <>
    {minecraft && <a className="world-wordmark" href={homeUrl}>RUNC<span>Вместе строим события</span></a>}
    <a href={account.url} className="sidebar-account">
      <div className="avatar-placeholder">{account.avatar
        ? <img className="mc-avatar" src={account.avatar} alt={'Аватар ' + account.name} />
        : Array.from(account.name)[0]?.toUpperCase()}</div>
      <div className="username">{account.name}</div>
      <div className="role">{account.role}</div>
    </a>
    {sidebar.map(section => <React.Fragment key={section.title}>
      <div className="nav-section-title">{section.title}</div>
      {section.links.map(item => <a key={item.url} href={item.url}
        data-track={item.track || undefined} className={'nav-link' + (item.active ? ' active' : '')} title={item.label}>
        <span className="icon"><NavigationIcon item={item} minecraft={minecraft} /></span>
        <span className="nav-label"> {item.label}</span>
      </a>)}
    </React.Fragment>)}
  </>;
}

export function MobileTabs({ tabs, minecraft }) {
  return tabs.map(item => item.tab === 'apply'
    ? <a key={item.tab} href={item.url} data-mtab={item.tab} className="fab-tab" title={item.label}>+</a>
    : <a key={item.tab} href={item.url} data-mtab={item.tab} className={'tab-item' + (item.active ? ' active' : '')}>
      <span className="tab-icon"><NavigationIcon item={item} minecraft={minecraft} /></span>{item.label}
    </a>);
}

export function MoreNavigation({ more, minecraft }) {
  return more.map(section => <React.Fragment key={section.title}>
    {section.title && <div className="more-section-title">{section.title}</div>}
    {section.links.map(item => <a key={item.url} href={item.url} className={'more-item' + (item.active ? ' active' : '')}>
      <span className="more-icon"><NavigationIcon item={item} minecraft={minecraft} /></span><span>{item.label}</span>
    </a>)}
  </React.Fragment>);
}

export function GuestHeader({ loginUrl }) {
  return <header className="guest-header">
    <a href={loginUrl} className="guest-account" title="Войти в аккаунт">
      <span className="avatar-placeholder guest-avatar">👤</span>
      <span className="guest-account-text">
        <span className="guest-account-name">Гость</span>
        <span className="guest-account-hint">Войти в аккаунт</span>
      </span>
    </a>
    <div style={{ display: 'flex', gap: 10, alignItems: 'center' }}>
      <button type="button" className="btn secondary companion-guide-btn" id="companion-guide-btn"
        title="Показать гайд по платформе">🦆 Гайд</button>
      <a href={loginUrl} className="btn">Войти</a>
    </div>
  </header>;
}

export function GuestBanner({ loginUrl }) {
  return <>
    <div className="guest-banner">
      <span>Войдите, чтобы подавать заявки и вести свой профиль.</span>
      <a href={loginUrl} className="btn">Войти</a>
    </div>
    <div className="guest-banner-spacer" />
  </>;
}
