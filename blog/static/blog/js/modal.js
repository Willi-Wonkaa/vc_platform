/*
 * static/blog/js/modal.js
 * AJAX-модалки/bottom-sheet: openModal/closeModal, мягкая навигация, loadModal,
 * bindModalForm, initPageContent (навешивает все init* по data-атрибутам).
 *
 * Часть распила инлайнового JS base.html (см. static/blog/js/README.md).
 * Грузится обычным <script> (не модуль) — все init-функции и хелперы остаются в
 * глобальном scope, как раньше; initPageContent зовёт их через window[fn].
 */
    // The modal shell is a stable host for React roots and QR drafts. All
    // requests belong to an opening, not to a particular HTML form node.
    function createModalLifecycle() {
        var generation = 0, request = null, post = null;
        function invalidate() {
            if (request) request.abort();
            request = null;
            post = null;
            return ++generation;
        }
        return {
            open: invalidate, close: invalidate,
            current: function () { return generation; },
            isCurrent: function (id) { return id === generation; },
            get: function () {
                if (request) request.abort();
                request = new AbortController();
                return request;
            },
            beginPost: function (id) {
                if (id !== generation || post !== null) return false;
                post = id;
                return true;
            },
            endPost: function (id) { if (post === id) post = null; },
            posting: function () { return post !== null; },
        };
    }
    window.VCModalLifecycle = Object.freeze({create: createModalLifecycle});
    var modalLifecycle = createModalLifecycle();
    var modalRestoreFocus = null, modalPreviousOverflow = '';

    function openModal(title) {
        modalLifecycle.open();
        if (modalBackdrop.hidden) {
            modalRestoreFocus = document.activeElement;
            modalPreviousOverflow = document.body.style.overflow;
        }
        if (window.VCModalChrome) window.VCModalChrome.setTitle(title || '');
        else modalTitle.textContent = title || '';
        modalBackdrop.hidden = false;
        document.body.style.overflow = 'hidden';
    }

    function closeModal(force) {
        if (force !== true) {
            if (modalLifecycle.posting()) return false;
            var beforeClose = new CustomEvent('modal:before-close', {cancelable: true});
            modalBackdrop.dispatchEvent(beforeClose);
            if (beforeClose.defaultPrevented) return false;
        }
        modalLifecycle.close();
        modalBackdrop.hidden = true;
        modalBody.replaceChildren();
        document.body.style.overflow = modalPreviousOverflow;
        // Time-picker lists are appended to body, outside the modal root.
        document.querySelectorAll('.timepicker-list:not([data-react-timepicker])').forEach(function (el) { el.remove(); });
        modalBackdrop.dispatchEvent(new CustomEvent('modal:closed'));
        if (modalRestoreFocus && modalRestoreFocus.isConnected) modalRestoreFocus.focus();
        modalRestoreFocus = null;
        return true;
    }

    // ======================================================================
    // «Мягкая» навигация после успешной модалки — вместо window.location.href
    // (полная перезагрузка страницы, роняющая scroll и любое клиентское
    // состояние вроде развёрнутых таблиц). Модалка просто закрывается, а целевая
    // страница (success_redirect формы) подгружается AJAX'ом и подменяет только
    // #page-main — заголовок/сайдбар/подвал не перерисовываются, но данные внутри
    // страницы полностью свежие (это обычный GET той же вьюхи, не частичный патч).
    // Если целевой URL — текущая страница (та же модалка на месте) — скролл и хэш
    // сохраняются; если другая страница — history.pushState и скролл наверх.
    // ======================================================================
    function navigateSoft(url) {
        var target = new URL(url, window.location.origin);
        var samePage = target.pathname === window.location.pathname && target.search === window.location.search;

        // Без X-Requested-With намеренно: многие вьюхи по этому заголовку отдают
        // partial вместо полной страницы (is_ajax()) — soft-nav должен получить
        // ровно то же самое, что обычный переход по ссылке (полный HTML, из
        // которого мы вырезаем #page-main сами на клиенте).
        return fetch(target.pathname + target.search, { headers: { 'X-Soft-Nav': '1' } })
            .then(function (r) { return r.text().then(function (html) { return { ok: r.ok, html: html }; }); })
            .then(function (result) {
                if (!result.ok) { window.location.href = url; return; }
                var doc = new DOMParser().parseFromString(result.html, 'text/html');
                var newMain = doc.getElementById('page-main');
                var curMain = document.getElementById('page-main');
                if (!newMain || !curMain) { window.location.href = url; return; }
                curMain.innerHTML = newMain.innerHTML;
                var newTitle = doc.querySelector('title');
                if (newTitle) document.title = newTitle.textContent;
                if (!samePage) {
                    history.pushState(null, '', target.pathname + target.search + target.hash);
                }
                initPageContent(curMain);
                if (target.hash) {
                    var anchor = document.getElementById(target.hash.slice(1));
                    if (anchor) anchor.scrollIntoView({ behavior: 'smooth', block: 'start' });
                } else if (!samePage) {
                    window.scrollTo(0, 0);
                }
            })
            .catch(function () { window.location.href = url; });
    }

    // Переинициализация интерактивных компонентов внутри свежеподменённого блока
    // страницы (то же самое, что делается один раз при обычной загрузке страницы).
    function initPageContent(root) {
        if (window.VCReactMount) window.VCReactMount(root);
        ['initSortableTables', 'initHideableColumns', 'initTableFilter', 'initCharCounters',
         'bindConfirmForms', 'initCategoryChips', 'initShiftChips', 'initDatepickers',
         'initDateRangePair', 'initTimepickers', 'initInfiniteScroll',
         'bindRoleForms', 'initAttendanceButtons', 'initReserveToggles', 'initSubmitLocks',
         'initAttendanceHoursInputs', 'initPositionHandouts',
         'initPasswordToggle', 'initPasswordGenerator', 'initToasts', 'initExperienceCopy',
         'initAchievementPopup', 'initProfileCompletion', 'initMappingRows', 'initFapColumns', 'initRolePlans', 'initFunctionPoolSelect', 'initShiftRoles', 'initPhoneMasks', 'initRowToggles', 'initDayBars'].forEach(function (fn) {
            if (typeof window[fn] === 'function') window[fn](root);
        });
        // Контроллеры запускаются после подключения React. Сканер может
        // восстановить сессию, редактор писем — загрузить фон и шрифты.
        queueMicrotask(function () {
            if (!root.isConnected) return;
            if (typeof window.initQrScanner === 'function') window.initQrScanner(root);
            if (typeof window.initLetterEditor === 'function') window.initLetterEditor(root);
            if (typeof window.initMigrationJobs === 'function') window.initMigrationJobs(root);
        });
    }

    var boundModalForms = new WeakSet();

    function modalMessage(text, parent) {
        var message = parent.querySelector('[data-modal-request-error]');
        if (!message) {
            message = document.createElement('p');
            message.setAttribute('data-modal-request-error', '');
            message.setAttribute('role', 'alert');
            message.className = 'field-error';
            parent.appendChild(message);
        }
        message.textContent = text;
    }

    function readModalResponse(response) {
        if (response.redirected) return {redirect: response.url};
        var type = response.headers.get('content-type') || '';
        if (type.indexOf('application/json') !== -1) {
            if (!response.ok) throw new Error('Modal request failed');
            return response.json().then(function (data) { return {json: data}; });
        }
        // Bound Django forms may respond with validation HTML (200/400/422).
        if (!response.ok && response.status !== 400 && response.status !== 422)
            throw new Error('Modal request failed');
        return response.text().then(function (html) { return {html: html}; });
    }

    function bindModalForm(formUrl) {
        var form = modalBody.querySelector('[data-modal-form], form');
        if (!form || boundModalForms.has(form)) return;
        if (form.matches('[data-appearance-form]')) return;
        boundModalForms.add(form);
        var version = modalLifecycle.current();
        form.addEventListener('submit', function (event) {
            if (event.defaultPrevented) return;
            event.preventDefault();
            if (!modalLifecycle.beginPost(version)) return;
            var submitBtn = event.submitter || form.querySelector('button[type=submit]');
            // Build FormData before disabling the submitter; preserve multipart
            // upload, native form semantics and the existing CSRF field.
            var body = event.submitter ? new FormData(form, event.submitter) : new FormData(form);
            if (submitBtn) submitBtn.disabled = true;
            var previousError = form.querySelector('[data-modal-request-error]');
            if (previousError) previousError.remove();
            form.setAttribute('aria-busy','true');
            fetch(form.getAttribute('action') || formUrl, {
                method:'POST', headers:{'X-Requested-With':'XMLHttpRequest'}, body:body,
            })
            .then(readModalResponse)
            .then(function (result) {
                if (!modalLifecycle.isCurrent(version) || modalBackdrop.hidden) return;
                var redirect = result.redirect || (result.json && result.json.redirect);
                if (redirect) {
                    modalLifecycle.endPost(version);
                    if (closeModal()) navigateSoft(redirect);
                    return;
                }
                if (typeof result.html !== 'string') throw new Error('Unexpected modal response');
                document.querySelectorAll('.timepicker-list:not([data-react-timepicker])').forEach(function (el) { el.remove(); });
                modalBody.innerHTML = result.html;
                initModalFormContent(formUrl, true);
            })
            .catch(function () {
                if (modalLifecycle.isCurrent(version) && form.isConnected) {
                    modalMessage('Не удалось отправить форму. Проверьте соединение и повторите попытку.', form);
                }
            })
            .finally(function () {
                modalLifecycle.endPost(version);
                if (form.isConnected) {
                    form.removeAttribute('aria-busy');
                    if (submitBtn) submitBtn.disabled = false;
                }
            });
        });
    }

    function initModalFormContent(formUrl, initializeRolePlans) {
        var content = modalBody.firstChild;
        var version = modalLifecycle.current();
        function initialize() {
            if (!modalLifecycle.isCurrent(version) || modalBody.firstChild !== content) return;
            initCharCounters(modalBody);
            initEventForm(modalBody);
            if (initializeRolePlans && typeof window.initRolePlans === 'function') window.initRolePlans(modalBody);
            if (initializeRolePlans && typeof window.initFunctionPoolSelect === 'function') window.initFunctionPoolSelect(modalBody);
            bindModalForm(formUrl);
        }
        if (window.VCReactMount) {
            window.VCReactMount(modalBody);
            initialize();
        } else if (modalBody.querySelector('[data-react-page]')) {
            queueMicrotask(initialize);
        } else {
            initialize();
        }
    }

    var pendingProfileRedirect = Object.create(null);

    function loadModal(url, title) {
        if (!modalBackdrop.hidden && !closeModal()) return;
        openModal(title);
        var version = modalLifecycle.current(), controller = modalLifecycle.get();
        modalBody.innerHTML = '<p style="color:var(--text-secondary);">Загрузка…</p>';
        fetch(url, {headers:{'X-Requested-With':'XMLHttpRequest'},signal:controller.signal})
            .then(readModalResponse)
            .then(function (result) {
                if (!modalLifecycle.isCurrent(version) || modalBackdrop.hidden) return;
                if (result.redirect) { closeModal(); navigateSoft(result.redirect); return; }
                if (result.json && result.json.profile_incomplete) {
                    var target = new URL(result.json.profile_url, window.location.origin);
                    if (target.origin !== window.location.origin) throw new Error('Unexpected redirect');
                    if (pendingProfileRedirect[url]) {
                        window.location.href = target.href;
                        return;
                    }
                    pendingProfileRedirect[url] = target.href;
                    // Treat server message as text, never as interpolated HTML.
                    var text = document.createElement('p');
                    text.style.marginTop = '0';
                    text.textContent = result.json.message || 'Заполните профиль, чтобы подать заявку.';
                    var link = document.createElement('a');
                    link.href = target.href;
                    link.className = 'btn';
                    link.textContent = 'Перейти в личный кабинет';
                    modalBody.replaceChildren(text, link);
                    return;
                }
                if (typeof result.html !== 'string') throw new Error('Unexpected modal response');
                document.querySelectorAll('.timepicker-list:not([data-react-timepicker])').forEach(function (el) { el.remove(); });
                modalBody.innerHTML = result.html;
                initModalFormContent(url, true);
            })
            .catch(function(error) {
                if (error.name === 'AbortError' || !modalLifecycle.isCurrent(version) || modalBackdrop.hidden) return;
                modalBody.replaceChildren();
                modalMessage('Не удалось загрузить окно. Закройте его и попробуйте снова.', modalBody);
            });
    }

    document.addEventListener('click', function (event) {
        var trigger = event.target.closest('[data-modal]');
        if (!trigger) return;
        event.preventDefault();
        loadModal(trigger.getAttribute('href'), trigger.getAttribute('data-modal-title') || trigger.textContent.trim());
    });

    modalClose.addEventListener('click', closeModal);
    modalBackdrop.addEventListener('click', function (event) {
        if (event.target === modalBackdrop) closeModal();
    });
    document.addEventListener('keydown', function (event) {
        if (event.key === 'Escape' && !modalBackdrop.hidden) closeModal();
    });

    // ======================================================================
    // Форма мероприятия: инициализация чип-виджетов (категории/тим-лидеры) и
    // date-picker'ов. Вызывается при загрузке формы в модалку и на обычной странице.
    // ======================================================================
