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
import { GuestBanner, GuestHeader, MobileTabs, MoreNavigation, SidebarNavigation } from './pages/Navigation.jsx';
import { OwnProfile, PublicExperience } from './pages/VolunteerProfile.jsx';
import { PendingApplications, PoolTable } from './pages/Applications.jsx';
import StandaloneForm, { ExcelImport } from './pages/StandaloneForm.jsx';
import { PositionHeader, PositionShifts } from './pages/Position.jsx';
import { ManagementSettings, PersonalSettings, ReportViews, TechTools } from './pages/Hubs.jsx';
import GroupPositions from './pages/GroupPositions.jsx';

const pages = { 'public-events': PublicEvents, 'public-event': PublicEvent, dashboard: Dashboard,
  'event-list': EventList, 'personal-qr': PersonalQR, login: Login, register: Register,
  'complete-profile': CompleteProfile, 'profile-stats': ProfileStats, 'account-link': AccountLink,
  'organization-detail': Organization, 'organizer-detail': Organizer,
  'role-invitations': RoleInvitations, 'event-archive': EventArchive, achievements: Achievements,
  'event-roster': Roster, 'event-day': EventDashboard, users: Users,
  'sidebar-nav': SidebarNavigation, 'mobile-tabs': MobileTabs, 'more-nav': MoreNavigation,
  'guest-header': GuestHeader, 'guest-banner': GuestBanner,
  'own-profile': OwnProfile, 'public-experience': PublicExperience,
  'pending-applications': PendingApplications, 'pool-table': PoolTable,
  'standalone-form': StandaloneForm, 'excel-import': ExcelImport,
  'position-header': PositionHeader, 'position-shifts': PositionShifts,
  'personal-settings': PersonalSettings, 'management-settings': ManagementSettings,
  'report-views': ReportViews, 'tech-tools': TechTools, 'group-positions': GroupPositions };
const authWidgets = ['initPasswordToggle', 'initDatepickers', 'initPhoneMasks', 'initPasswordGenerator'];
const initializers = {
  login: authWidgets, register: authWidgets, 'complete-profile': authWidgets,
  'event-day': ['initDatepickers', 'initCategoryChips', 'initDayBars'],
  achievements: ['initAchievementPopup'],
  'own-profile': ['initExperienceCopy', 'initProfileCompletion'],
  'standalone-form': ['initCharCounters', 'initDatepickers', 'initTimepickers', 'initPhoneMasks'],
  'tech-tools': ['initCategoryChips'],
};
const hostSelector = '[data-react-page]';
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
  const page = host.dataset.reactPage;
  const Component = Object.prototype.hasOwnProperty.call(pages, page) ? pages[page] : undefined;
  const script = host.dataset.reactProps
    ? document.getElementById(host.dataset.reactProps)
    : host.querySelector(':scope > script[type="application/json"]');
  const fallback = host.querySelector(':scope > [data-react-fallback]');
  if (!Component || !script || !fallback) return;

  let root, target;
  try {
    const props = JSON.parse(script.textContent);
    if (!props || props.schema !== 1) return;
    target = document.createElement('div');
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
    // Старые контроллеры виджетов работают только внутри подключённого корня.
    for (const name of initializers[page] ?? []) {
      if (typeof window[name] === 'function') window[name](target);
    }
    host.dataset.reactMounted = 'true';
    active.set(host, root);
  } catch (error) {
    if (target?.parentNode === host) target.replaceWith(fallback);
    root?.unmount();
    console.error('RUNC React page could not mount; Django fallback retained.', error);
  }
}

// Django's shell and soft navigation remain in charge of routes and permissions.
// Reconcile on replacement of page content; unmount removed React roots.
function reconcile(records) {
  for (const [host, root] of active) {
    if (!host.isConnected) {
      root.unmount();
      active.delete(host);
    }
  }
  for (const { addedNodes } of records) {
    for (const node of addedNodes) {
      if (node.nodeType !== Node.ELEMENT_NODE || !node.isConnected) continue;
      if (node.matches(hostSelector)) mount(node);
      node.querySelectorAll(hostSelector).forEach(mount);
    }
  }
}

if (!window.__runcReactPages) {
  window.__runcReactPages = true;
  document.querySelectorAll(hostSelector).forEach(mount);
  const observer = new MutationObserver(reconcile);
  observer.observe(document.body, { childList: true, subtree: true });
}
