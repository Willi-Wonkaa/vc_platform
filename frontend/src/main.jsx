import React from 'react';
import { createRoot } from 'react-dom/client';
import { flushSync } from 'react-dom';
import { mountModalChrome } from './components/ModalChrome.jsx';
import PublicEvents from './pages/PublicEvents.jsx';
import PublicEvent from './pages/PublicEvent.jsx';
import Dashboard from './pages/Dashboard.jsx';

import EventList from './pages/EventList.jsx';
import PersonalQR, { PersonalQRModal } from './pages/PersonalQR.jsx';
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
import StandaloneForm, { ExcelImport, ModalForm } from './pages/StandaloneForm.jsx';
import { PositionHeader, PositionShifts } from './pages/Position.jsx';
import { ManagementSettings, PersonalSettings, ReportViews, TechTools } from './pages/Hubs.jsx';
import GroupPositions from './pages/GroupPositions.jsx';
import { ImportMismatch, ImportPreview } from './pages/ImportPreview.jsx';
import Scanner from './pages/Scanner.jsx';
import StaffProfile from './pages/StaffProfile.jsx';
import Recruitment from './pages/Recruitment.jsx';
import { ParticipantFeedback, PositionComments, PositionOverview } from './pages/PositionDetails.jsx';
import { CategoriesPanel, HardBanPanel, ReferencePanel, RequirementsPanel, RolesPanel, SeasonPanel } from './pages/SettingsPanels.jsx';
import { GroupHQ, GroupToolbar, PoolFilters } from './pages/GroupOperations.jsx';
import { ProfileConflicts, ProfileEditor } from './pages/ProfileEditor.jsx';
import ReportScope from './pages/ReportScope.jsx';
import { DobroReport, ReportDashboard, ReportTables } from './pages/ReportPanels.jsx';
import { GroupWishes, Wishes } from './pages/Wishes.jsx';
import { AppearanceSettings, ApproveAll, Captcha, CaptchaModal, ExternalExperienceForm, GoogleSheetsSettings, HardBanned,
  InvitationCreated, InvitationCreatedModal, InvitationDetail, InvitationStatus, ProfileCommentForm } from './pages/FlowPages.jsx';
import { ApplicationCancel, CloseEventGroup, ClosePosition } from './pages/Confirmations.jsx';
import { ApplicationForm, ConstantForm, FunctionPoolForm, ManualApplication, OrganizationForm,
  OrganizerForm, PoolRequestForm, WishForm } from './pages/OperationalForms.jsx';
import { EventGroupEditor, EventShiftEditor, PositionEditor } from './pages/EventEditors.jsx';
import { AccountArchive, AccountMerge, Notifications, Ports } from './pages/AdminPages.jsx';
import { EventSheet, EventSheetImport } from './pages/EventSheet.jsx';
import LetterEditor from './pages/LetterEditor.jsx';
import { AnalyticsDashboard, AnalyticsJourneys } from './pages/AnalyticsPages.jsx';
import { MigrationBase, MigrationGroup, MigrationHub, MigrationJob } from './pages/MigrationPages.jsx';
import QrResult from './pages/QrResult.jsx';

const pages = { 'public-events': PublicEvents, 'public-event': PublicEvent, dashboard: Dashboard,
  'event-list': EventList, 'personal-qr': PersonalQR, 'personal-qr-modal': PersonalQRModal, login: Login, register: Register,
  'complete-profile': CompleteProfile, 'profile-stats': ProfileStats, 'account-link': AccountLink,
  'organization-detail': Organization, 'organizer-detail': Organizer,
  'role-invitations': RoleInvitations, 'event-archive': EventArchive, achievements: Achievements,
  'event-roster': Roster, 'event-day': EventDashboard, users: Users,
  'sidebar-nav': SidebarNavigation, 'mobile-tabs': MobileTabs, 'more-nav': MoreNavigation,
  'guest-header': GuestHeader, 'guest-banner': GuestBanner,
  'own-profile': OwnProfile, 'public-experience': PublicExperience,
  'pending-applications': PendingApplications, 'pool-table': PoolTable,
  'standalone-form': StandaloneForm, 'modal-form': ModalForm, 'excel-import': ExcelImport,
  'position-header': PositionHeader, 'position-shifts': PositionShifts,
  'personal-settings': PersonalSettings, 'management-settings': ManagementSettings,
  'report-views': ReportViews, 'tech-tools': TechTools, 'group-positions': GroupPositions,
  'import-preview': ImportPreview, 'import-mismatch': ImportMismatch, 'qr-scanner': Scanner,
  'staff-profile': StaffProfile, 'position-recruitment': Recruitment,
  'position-overview': PositionOverview, 'position-feedback': ParticipantFeedback, 'position-comments': PositionComments,
  'settings-locations': ReferencePanel, 'settings-organizations': ReferencePanel, 'settings-organizers': ReferencePanel,
  'settings-perks': ReferencePanel, 'settings-letters': ReferencePanel, 'settings-constants': ReferencePanel,
  'settings-seasons': SeasonPanel, 'group-hq': GroupHQ, 'group-toolbar': GroupToolbar, 'pool-filters': PoolFilters,
  'profile-editor': ProfileEditor, 'profile-conflicts': ProfileConflicts, 'report-scope': ReportScope,
  'report-dashboard': ReportDashboard, 'report-dobro': DobroReport, 'report-tables': ReportTables,
  'wishes': Wishes, 'group-wishes': GroupWishes, captcha: Captcha, 'invitation-created': InvitationCreated,
  'invitation-detail': InvitationDetail, 'invitation-status': InvitationStatus, 'hard-banned': HardBanned,
  'approve-all': ApproveAll, 'appearance-settings': AppearanceSettings, 'profile-comment-form': ProfileCommentForm,
  'external-experience-form': ExternalExperienceForm, 'google-sheets-settings': GoogleSheetsSettings,
  'close-position': ClosePosition, 'close-event-group': CloseEventGroup, 'application-cancel': ApplicationCancel,
  'application-form': ApplicationForm, 'manual-application': ManualApplication, 'pool-request-form': PoolRequestForm,
  'organization-form': OrganizationForm, 'organizer-form': OrganizerForm, 'function-pool-form': FunctionPoolForm,
  'constant-form': ConstantForm, 'event-group-editor': EventGroupEditor,
  'event-shift-editor': EventShiftEditor, 'position-editor': PositionEditor,
  'account-archive': AccountArchive, 'account-merge': AccountMerge, 'port-health': Ports, 'notification-queue': Notifications,
  'event-sheet': EventSheet, 'event-sheet-import': EventSheetImport, 'wish-form': WishForm, 'letter-editor': LetterEditor,
  'analytics-dashboard': AnalyticsDashboard, 'analytics-journeys': AnalyticsJourneys,
  'settings-categories': CategoriesPanel, 'settings-hard-ban': HardBanPanel, 'settings-requirements': RequirementsPanel,
  'settings-managers': RolesPanel, 'settings-team-leaders': RolesPanel,
  'migration-hub': MigrationHub, 'migration-base': MigrationBase, 'migration-group': MigrationGroup,
  'migration-job': MigrationJob, 'qr-result': QrResult, 'captcha-modal': CaptchaModal,
  'invitation-created-modal': InvitationCreatedModal };
const authWidgets = ['initPasswordToggle', 'initDatepickers', 'initPhoneMasks', 'initPasswordGenerator'];
const eventFormWidgets = ['initEventForm', 'initCharCounters', 'initPhoneMasks'];
const initializers = {
  login: authWidgets, register: authWidgets, 'complete-profile': authWidgets,
  'event-day': ['initDatepickers'],
  'own-profile': ['initExperienceCopy', 'initProfileCompletion'],
  'standalone-form': ['initCharCounters', 'initDatepickers', 'initTimepickers', 'initPhoneMasks'],
  'modal-form': ['initCharCounters', 'initDatepickers', 'initTimepickers', 'initPhoneMasks'],
  'tech-tools': ['initCategoryChips'],
  'position-recruitment': ['initSortableTables', 'initAttendanceButtons', 'initReserveToggles',
    'initSubmitLocks', 'initAttendanceHoursInputs', 'initPositionHandouts', 'initShiftRoles'],
  'position-feedback': ['initCharCounters'],
  'position-comments': ['initCharCounters'],
  'settings-seasons': ['initDatepickers'],
  'group-hq': ['initCategoryChips'],
  'profile-editor': ['initCharCounters', 'initDatepickers', 'initPhoneMasks', 'initProfileCompletion'],
  'profile-conflicts': ['initSubmitLocks'],
  'report-scope': ['initDateRangePair'],
  'profile-comment-form': ['initCharCounters'],
  'external-experience-form': ['initCharCounters', 'initDatepickers'],
  'application-form': eventFormWidgets,
  'manual-application': eventFormWidgets,
  'pool-request-form': eventFormWidgets,
  'organization-form': eventFormWidgets,
  'organizer-form': eventFormWidgets,
  'function-pool-form': eventFormWidgets,
  'event-group-editor': eventFormWidgets,
  'event-shift-editor': [...eventFormWidgets, 'initRolePlans'],
  'position-editor': [...eventFormWidgets, 'initRolePlans', 'initFunctionPoolSelect'],
  'account-merge': ['initCategoryChips'],
  'notification-queue': ['initCategoryChips', 'initDatepickers', 'initTimepickers'],
  'wish-form': eventFormWidgets,
  'analytics-journeys': ['initCategoryChips', 'initDatepickers'],
  'settings-requirements': ['initCategoryChips'],
  'settings-managers': ['initCategoryChips', 'bindRoleForms'],
  'settings-team-leaders': ['initCategoryChips', 'bindRoleForms'],
  'migration-base': ['initCategoryChips', 'initDatepickers', 'initFapColumns'],
  'migration-group': ['initDatepickers', 'initMappingRows'],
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

// Render in a detached root first so controllers only see a complete view.
function mount(host) {
  if (!host.isConnected || attempted.has(host)) return;
  const page = host.dataset.reactPage;
  const Component = Object.prototype.hasOwnProperty.call(pages, page) ? pages[page] : undefined;
  const script = host.dataset.reactProps
    ? document.getElementById(host.dataset.reactProps)
    : host.querySelector(':scope > script[type="application/json"]');
  const fallback = host.querySelector(':scope > [data-react-fallback]');
  if (!Component || !script) return;
  attempted.add(host);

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
    if (failed) throw new Error('Component render failed: ' + page);
    if (fallback && !target.hasChildNodes()) {
      root.unmount();
      return;
    }
    if (fallback) fallback.replaceWith(target);
    else host.append(target);
    // Старые контроллеры виджетов работают только внутри подключённого корня.
    for (const name of initializers[page] ?? []) {
      if (typeof window[name] === 'function') window[name](target);
    }
    host.dataset.reactMounted = 'true';
    active.set(host, root);
  } catch (error) {
    root?.unmount();
    if (target?.parentNode === host) {
      if (fallback) target.replaceWith(fallback);
      else target.remove();
    }
    if (!fallback) {
      const message = document.createElement('p');
      message.setAttribute('role', 'alert');
      message.textContent = 'Не удалось загрузить интерфейс. Обновите страницу.';
      host.append(message);
    }
    console.error('RUNC React page could not mount.', error);
  }
}

// Django's shell and soft navigation remain in charge of routes and permissions.
// Reconcile on replacement of page content; unmount removed React roots.
function unmountDetached() {
  for (const [host, root] of active) {
    if (!host.isConnected) {
      root.unmount();
      active.delete(host);
    }
  }
}

function mountWithin(container) {
  unmountDetached();
  if (container.matches?.(hostSelector)) mount(container);
  container.querySelectorAll(hostSelector).forEach(mount);
}

function reconcile(records) {
  unmountDetached();
  for (const { addedNodes } of records) {
    for (const node of addedNodes) {
      if (node.nodeType !== Node.ELEMENT_NODE || !node.isConnected) continue;
      const containingHost = node.closest(hostSelector);
      if (containingHost) mount(containingHost);
      mountWithin(node);
    }
  }
}

if (!window.__runcReactPages) {
  window.__runcReactPages = true;
  window.VCReactMount = mountWithin;
  mountModalChrome();
  mountWithin(document);
  const observer = new MutationObserver(reconcile);
  observer.observe(document.body, { childList: true, subtree: true });
}
