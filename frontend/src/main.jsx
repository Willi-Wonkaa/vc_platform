import React from 'react';
import { createRoot } from 'react-dom/client';
import { flushSync } from 'react-dom';
import PublicEvents from './pages/PublicEvents.jsx';
import PublicEvent from './pages/PublicEvent.jsx';
import Dashboard from './pages/Dashboard.jsx';

import EventList from './pages/EventList.jsx';
import PersonalQR from './pages/PersonalQR.jsx';
import { Login, Register } from './pages/Auth.jsx';
import { CompleteProfile, ProfileStats, AccountLink } from './pages/ProfileExtras.jsx';
import { Organization, Organizer } from './pages/Directory.jsx';
import { RoleInvitations, EventArchive } from './pages/AdminLists.jsx';

import Achievements from './pages/Achievements.jsx';

import { Roster, EventDashboard } from './pages/EventDay.jsx';

import Users from './pages/Users.jsx';

const pages = { 'public-events': PublicEvents, 'public-event': PublicEvent, dashboard: Dashboard,
  'event-list': EventList, 'personal-qr': PersonalQR, login: Login, register: Register,
  'complete-profile': CompleteProfile, 'profile-stats': ProfileStats, 'account-link': AccountLink,
  'organization-detail': Organization, 'organizer-detail': Organizer,
  'role-invitations': RoleInvitations, 'event-archive': EventArchive, achievements: Achievements,
  'event-roster': Roster, 'event-day': EventDashboard, users: Users };
const active = new Map();
const attempted = new WeakSet();

class RenderBoundary extends React.Component {
  state = { failed: false };
  static getDerivedStateFromError() { return { failed: true }; }
  componentDidCatch(error) { this.props.onError(error); }
  render() { return this.state.failed ? null : this.props.children; }
}

// Render in a detached root first. Do not remove the Django fallback unless
// React successfully renders; only one copy of interactive controls stays in DOM.
function mount(host) {
  if (attempted.has(host)) return;
  attempted.add(host);
  const Component = pages[host.dataset.reactPage];
  const script = host.querySelector('script[type="application/json"]');
  const fallback = host.querySelector('[data-react-fallback]');
  if (!Component || !script || !fallback) return;

  let root;
  try {
    const props = JSON.parse(script.textContent);
    if (!props || props.schema !== 1) return;
    const target = document.createElement('div');
    target.style.display = 'contents';
    root = createRoot(target);
    let failed = false;
    flushSync(() => root.render(
      <RenderBoundary onError={() => { failed = true; }}><Component {...props} /></RenderBoundary>
    ));
    if (failed || !target.hasChildNodes()) {
      root.unmount();
      return;
    }
    fallback.replaceWith(target);
    host.dataset.reactMounted = 'true';
    active.set(host, root);
    if (host.dataset.reactPage === 'event-day') {
      for (const name of ['initDatepickers', 'initCategoryChips', 'initDayBars']) {
        if (typeof window[name] === 'function') window[name](target);
      }
    }
    if (host.dataset.reactPage === 'achievements' && typeof window.initAchievementPopup === 'function') window.initAchievementPopup(target);
    // Attach existing widget controllers only after the root is connected.
    // Other React pages own their own table/list DOM; no legacy initialization.
    if (['login', 'register', 'complete-profile'].includes(host.dataset.reactPage)) {
      for (const name of ['initPasswordToggle', 'initDatepickers', 'initPhoneMasks', 'initPasswordGenerator']) {
        if (typeof window[name] === 'function') window[name](target);
      }
    }
  } catch (error) {
    root?.unmount();
    console.error('RUNC React page could not mount; Django fallback retained.', error);
  }
}

// Django's shell and soft navigation remain in charge of routes and permissions.
// Reconcile on replacement of page content; unmount removed React roots.
function reconcile() {
  for (const [host, root] of active) {
    if (!host.isConnected) {
      root.unmount();
      active.delete(host);
    }
  }
  document.querySelectorAll('[data-react-page]').forEach(mount);
}

if (!window.__runcReactPages) {
  window.__runcReactPages = true;
  reconcile();
  const observer = new MutationObserver(reconcile);
  observer.observe(document.body, { childList: true, subtree: true });
}
