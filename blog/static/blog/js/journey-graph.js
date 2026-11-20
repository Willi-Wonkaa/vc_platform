/* REQ-STAT-002/003: граф пользовательских путей (страница /analytics/journeys/, техадмин).
 * Без библиотек: SVG рисуется здесь. Цвета — только классы (CSS-переменные в journey-graph.css).
 *
 * Разметка:
 *   [data-journey-graph] data-url-graph / data-url-person / data-url-refresh
 *     form[data-jg-form] — chip-select роль/площадка, select[name=gap] (порог сессии), период;
 *     [data-jg-frame] — рамка графа (на весь экран): [data-jg-canvas], кнопки [data-jg-zoom=in|out|fit],
 *       [data-jg-fullscreen]; [data-jg-summary] — сводка; [data-jg-refresh], [data-jg-status];
 *     form[data-jg-person-form] (user-picker) → [data-jg-person] — графы по сессиям человека.
 * Раскладка: колонки — глубина от «Входа» (BFS), полосы — «Telegram-бот» сверху, «Сайт» снизу;
 * «Вход»/«Выход» — по центру слева/справа. Обратные переходы — дугой наружу полосы.
 * Масштаб: кнопки, Ctrl+колесо (в полноэкранном — просто колесо); перетаскивание — мышью/пальцем. */
(function () {
    'use strict';
    var NS = 'http://www.w3.org/2000/svg';
    var NW = 184, NH = 34, COLW = NW + 116, ROWH = NH + 24, LANE_PAD = 46, GUTTER = 104, PAD = 18;
    var LANES = [['bot', 'Telegram-бот'], ['web', 'Сайт']];
    var ENTRY = '__entry__', EXIT = '__exit__';

    function el(name, attrs, parent) {
        var n = document.createElementNS(NS, name);
        Object.keys(attrs || {}).forEach(function (k) { n.setAttribute(k, attrs[k]); });
        if (parent) parent.appendChild(n);
        return n;
    }
    function qs(form) {
        var p = new URLSearchParams();
        new FormData(form).forEach(function (v, k) { if (v !== '') p.append(k, v); });
        return p;
    }
    function getCookie(name) {
        var m = document.cookie.match('(^|;\\s*)' + name + '=([^;]*)');
        return m ? decodeURIComponent(m[2]) : '';
    }
    function getJson(url) {
        return fetch(url, { headers: { 'X-Requested-With': 'XMLHttpRequest' } }).then(function (r) {
            if (!r.ok) throw new Error(r.status);
            return r.json();
        });
    }
    function empty(node, text) {
        node.innerHTML = '';
        var d = document.createElement('div');
        d.className = 'jg-empty';
        d.textContent = text;
        node.appendChild(d);
    }
    function fmtGap(sec) {
        if (sec < 60) return '+' + sec + ' с';
        if (sec < 3600) return '+' + Math.round(sec / 60) + ' мин';
        return '+' + (sec / 3600).toFixed(1).replace('.0', '') + ' ч';
    }
    function shortLabel(text, maxChars) {
        return text.length > maxChars ? text.slice(0, maxChars - 1) + '…' : text;
    }

    // ---------------------------------------------------------------- раскладка
    function layout(data) {
        var nodes = {}, out = {}, inc = {};
        data.nodes.forEach(function (n) { nodes[n.id] = n; out[n.id] = []; inc[n.id] = []; });
        data.edges.forEach(function (e) {
            if (!nodes[e.from] || !nodes[e.to]) return;
            out[e.from].push(e); inc[e.to].push(e);
        });
        // Ранг: заданный (путь человека) или кратчайшая глубина от «Входа».
        var rank = {}, maxRank = 0;
        var explicit = data.nodes.some(function (n) { return n.rank !== undefined; });
        if (explicit) {
            data.nodes.forEach(function (n) { rank[n.id] = n.rank; });
        } else {
            // Циклы: DFS от «Входа» (тяжёлые рёбра — первыми) помечает обратные рёбра; по остальным
            // (это DAG) — ранг = длиннейший путь от «Входа», так цепочка A → B → C идёт слева направо.
            var state = {}, back = [];
            var dfs = function (id) {
                state[id] = 1;
                out[id].slice().sort(function (a, b) { return b.count - a.count; }).forEach(function (e) {
                    if (e.to === EXIT) return;
                    if (state[e.to] === 1) back.push(e);
                    else if (!state[e.to]) dfs(e.to);
                });
                state[id] = 2;
            };
            if (nodes[ENTRY]) dfs(ENTRY);
            data.nodes.slice().sort(function (a, b) { return (b.count || 0) - (a.count || 0); }).forEach(function (n) {
                if (n.kind === 'step' && !state[n.id]) dfs(n.id);
            });
            var indeg = {}, queue = [];
            data.nodes.forEach(function (n) { indeg[n.id] = 0; });
            data.edges.forEach(function (e) {
                if (nodes[e.from] && nodes[e.to] && e.to !== EXIT && back.indexOf(e) < 0) indeg[e.to]++;
            });
            data.nodes.forEach(function (n) {
                if (n.kind !== 'exit' && indeg[n.id] === 0) { queue.push(n.id); rank[n.id] = n.kind === 'entry' ? 0 : 1; }
            });
            for (var i = 0; i < queue.length; i++) {
                out[queue[i]].forEach(function (e) {
                    if (e.to === EXIT || back.indexOf(e) >= 0) return;
                    rank[e.to] = Math.max(rank[e.to] || 0, rank[queue[i]] + 1);
                    if (--indeg[e.to] === 0) queue.push(e.to);
                });
            }
            data.nodes.forEach(function (n) {
                if (n.kind === 'step' && rank[n.id] === undefined) rank[n.id] = 1;
            });
        }
        data.nodes.forEach(function (n) { if (n.kind === 'step') maxRank = Math.max(maxRank, rank[n.id]); });
        if (!explicit) rank[EXIT] = maxRank + 1;
        else if (rank[EXIT] !== undefined) maxRank = Math.max(maxRank, rank[EXIT] - 1);
        var lastCol = maxRank + 1;

        // Ряды внутри (колонка, полоса): упорядочиваем по барицентру предшественников.
        var cells = {}, rowOf = {}, laneRows = { bot: 0, web: 0 };
        data.nodes.forEach(function (n) {
            if (n.kind !== 'step') return;
            var key = rank[n.id] + '|' + n.source;
            (cells[key] = cells[key] || []).push(n);
        });
        var metric = {};
        metric[ENTRY] = 0.5;
        for (var c = 1; c <= maxRank; c++) {
            LANES.forEach(function (lane, li) {
                var list = cells[c + '|' + lane[0]] || [];
                list.forEach(function (n) {
                    var sw = 0, sy = 0;
                    inc[n.id].forEach(function (e) {
                        if (metric[e.from] !== undefined && rank[e.from] < c) { sw += e.count; sy += e.count * metric[e.from]; }
                    });
                    n._bary = sw ? sy / sw : 99;
                });
                list.sort(function (a, b) { return a._bary - b._bary || (b.count || 0) - (a.count || 0); });
                list.forEach(function (n, r) {
                    rowOf[n.id] = r;
                    metric[n.id] = li + r / Math.max(list.length, 1);
                });
                laneRows[lane[0]] = Math.max(laneRows[lane[0]], list.length);
            });
        }

        var lanes = LANES.filter(function (l) { return laneRows[l[0]] > 0; });
        if (!lanes.length) lanes = [LANES[1]];
        var laneBox = {}, y = PAD;
        lanes.forEach(function (l) {
            var h = LANE_PAD * 2 + Math.max(1, laneRows[l[0]]) * ROWH - (ROWH - NH);
            laneBox[l[0]] = { top: y, h: h, label: l[1] };
            y += h;
        });
        var height = y + PAD;
        var width = GUTTER + (lastCol + 1) * COLW - (COLW - NW) + PAD;
        var pos = {};
        data.nodes.forEach(function (n) {
            if (n.kind === 'entry' || n.kind === 'exit') {
                var col = n.kind === 'entry' ? 0 : lastCol;
                pos[n.id] = { x: GUTTER + col * COLW, y: (PAD + y) / 2 - NH / 2 };
                return;
            }
            var box = laneBox[n.source] || laneBox[lanes[0][0]];
            pos[n.id] = { x: GUTTER + rank[n.id] * COLW, y: box.top + LANE_PAD + rowOf[n.id] * ROWH };
        });
        return { pos: pos, rank: rank, lanes: laneBox, width: width, height: height, inc: inc, out: out };
    }

    // ---------------------------------------------------------------- рисование
    function draw(svgParent, data, opts) {
        var L = layout(data);
        var nodesById = {};
        data.nodes.forEach(function (n) { nodesById[n.id] = n; });
        var defs = el('defs', {}, svgParent.ownerSVGElement || svgParent);
        var uid = 'jg' + Math.random().toString(36).slice(2, 8);
        ['', 'entry', 'cross'].forEach(function (m) {
            var mk = el('marker', { id: uid + '-arrow' + m, viewBox: '0 0 10 10', refX: 9, refY: 5,
                markerWidth: 9, markerHeight: 9, markerUnits: 'userSpaceOnUse', orient: 'auto' }, defs);
            el('path', { d: 'M0,0 L10,5 L0,10 z', 'class': 'jg-arrow' + (m ? ' jg-arrow--' + m : '') }, mk);
        });

        // Полосы
        Object.keys(L.lanes).forEach(function (k, i) {
            var b = L.lanes[k];
            el('rect', { x: 0, y: b.top, width: L.width, height: b.h, 'class': 'jg-lane jg-lane--' + k, opacity: 0.55 }, svgParent);
            if (i > 0) el('line', { x1: 0, x2: L.width, y1: b.top, y2: b.top, 'class': 'jg-lane-sep' }, svgParent);
            var t = el('text', { x: 12, y: b.top + 22, 'class': 'jg-lane-label jg-lane-label--' + k }, svgParent);
            t.textContent = b.label;
        });

        // Порты: входящие/исходящие рёбра распределяются по высоте узла.
        function portY(nodeId, edge, dir) {
            var list = (dir === 'in' ? L.inc : L.out)[nodeId].filter(function (e) {
                var other = dir === 'in' ? e.from : e.to;
                return L.pos[other] && !isBack(e);
            });
            list.sort(function (a, b) {
                return L.pos[dir === 'in' ? a.from : a.to].y - L.pos[dir === 'in' ? b.from : b.to].y;
            });
            var i = list.indexOf(edge);
            return L.pos[nodeId].y + NH * (i + 1) / (list.length + 1);
        }
        function isBack(e) {
            return e.from !== ENTRY && e.to !== EXIT && L.rank[e.to] <= L.rank[e.from];
        }

        var max = 1;
        data.edges.forEach(function (e) { max = Math.max(max, e.count); });
        var edgeLayer = el('g', {}, svgParent), labelLayer = el('g', {}, svgParent), nodeLayer = el('g', {}, svgParent);
        var byNode = {};
        function link(id, elem) { (byNode[id] = byNode[id] || []).push(elem); }

        data.edges.forEach(function (e) {
            var a = L.pos[e.from], b = L.pos[e.to];
            if (!a || !b) return;
            var p0, p1, p2, p3;
            var sameLane = nodesById[e.from].kind === 'step' && nodesById[e.to].kind === 'step' &&
                nodesById[e.from].source === nodesById[e.to].source && L.lanes[nodesById[e.from].source];
            if (!isBack(e)) {
                var y1 = portY(e.from, e, 'out'), y2 = portY(e.to, e, 'in');
                var x1 = a.x + NW, x2 = b.x - 1, dx = Math.max(40, (x2 - x1) * 0.45);
                p0 = [x1, y1]; p1 = [x1 + dx, y1]; p2 = [x2 - dx, y2]; p3 = [x2, y2];
                if (sameLane && L.rank[e.to] - L.rank[e.from] > 1) {
                    // Длинный переход внутри полосы — по внешнему краю полосы, не сквозь узлы между.
                    var ln = L.lanes[nodesById[e.from].source];
                    var outer = nodesById[e.from].source === 'bot' || Object.keys(L.lanes).length === 1;
                    var yo = outer ? ln.top + 8 : ln.top + ln.h - 8;
                    var ycc = (yo - 0.25 * (y1 + y2) / 2) / 0.75;
                    p1 = [x1 + 50, ycc]; p2 = [x2 - 50, ycc];
                }
            } else {
                var sa = nodesById[e.from].source, sb = nodesById[e.to].source;
                if (sa === sb && L.lanes[sa]) {
                    var lane = L.lanes[sa], up = sa === 'bot' || Object.keys(L.lanes).length === 1;
                    var ya = up ? a.y : a.y + NH, yb = up ? b.y : b.y + NH;
                    var target = up ? lane.top + 10 : lane.top + lane.h - 10;
                    var yc = (target - 0.25 * (ya + yb) / 2) / 0.75;
                    p0 = [a.x + NW * 0.4, ya]; p1 = [a.x + NW * 0.4, yc]; p2 = [b.x + NW * 0.6, yc]; p3 = [b.x + NW * 0.6, yb];
                } else {
                    p0 = [a.x, a.y + NH / 2]; p1 = [a.x - 70, a.y + NH / 2];
                    p2 = [b.x + NW + 70, b.y + NH / 2]; p3 = [b.x + NW + 1, b.y + NH / 2];
                }
            }
            var w = opts.fixedWidth || Math.min(6, 1.5 + 4.5 * Math.log(1 + e.count) / Math.log(1 + Math.max(max, 2)));
            var kind = e.kind === 'entry' || e.kind === 'exit' ? e.kind : '';
            var cls = 'jg-edge' + (kind ? ' jg-edge--' + kind : '') + (e.cross ? ' jg-edge--cross' : '') + (isBack(e) ? ' jg-edge--back' : '');
            var marker = e.cross ? 'cross' : (kind ? 'entry' : '');
            var path = el('path', {
                d: 'M' + p0 + ' C' + p1 + ' ' + p2 + ' ' + p3, 'class': cls,
                'stroke-width': w.toFixed(2), 'marker-end': 'url(#' + uid + '-arrow' + marker + ')'
            }, edgeLayer);
            var fromN = nodesById[e.from], toN = nodesById[e.to];
            el('title', {}, path).textContent = fromN.label + ' → ' + toN.label + ': ' + (e.title || e.count);
            link(e.from, path); link(e.to, path);

            var text = e.label !== undefined ? e.label : String(e.count);
            if (text) {
                var mx = (p0[0] + 3 * p1[0] + 3 * p2[0] + p3[0]) / 8, my = (p0[1] + 3 * p1[1] + 3 * p2[1] + p3[1]) / 8;
                var lw = 7 * text.length + 10;
                var g = el('g', { 'class': 'jg-edge-label' + (e.cross ? ' jg-edge-label--cross' : ''),
                    transform: 'translate(' + (mx - lw / 2).toFixed(1) + ',' + (my - 17).toFixed(1) + ')' }, labelLayer);
                el('rect', { width: lw, height: 15, rx: 7 }, g);
                var tt = el('text', { x: lw / 2, y: 11, 'text-anchor': 'middle' }, g);
                tt.textContent = text;
                link(e.from, g); link(e.to, g);
            }
        });

        var svgRoot = svgParent.ownerSVGElement, nodeEls = {};
        data.nodes.forEach(function (n) {
            var p = L.pos[n.id];
            var kindCls = n.kind === 'step' ? n.source : n.kind;
            var g = el('g', { 'class': 'jg-node jg-node--' + kindCls, transform: 'translate(' + p.x + ',' + p.y + ')' }, nodeLayer);
            el('rect', { width: NW, height: NH, rx: n.kind === 'step' ? 6 : NH / 2 }, g);
            var badge = n.badge !== undefined ? n.badge : (n.count ? '×' + n.count : '');
            var room = NW - 16 - (badge ? badge.length * 6.5 + 8 : 0);
            var t = el('text', { x: n.kind === 'step' ? 9 : NW / 2 - (badge ? badge.length * 3.2 : 0), y: NH / 2 + 4,
                'text-anchor': n.kind === 'step' ? 'start' : 'middle' }, g);
            t.textContent = shortLabel(n.label, Math.floor(room / 6.6));
            if (badge) {
                var bt = el('text', { x: NW - 8, y: NH / 2 + 4, 'text-anchor': 'end', 'class': 'jg-node-count' }, g);
                bt.textContent = badge;
            }
            var place = n.kind === 'step' ? (n.source === 'bot' ? 'Telegram-бот: ' : 'Сайт: ') : '';
            el('title', {}, g).textContent = place + n.label + (n.title ? '\n' + n.title : (n.count ? '\nРаз: ' + n.count : ''));
            link(n.id, g);
            g.addEventListener('mouseenter', function () {
                svgRoot.classList.add('jg-focus');
                g.classList.add('jg-hl');
                (byNode[n.id] || []).forEach(function (x) { x.classList.add('jg-hl'); });
                data.edges.forEach(function (e) {
                    var other = e.from === n.id ? e.to : e.to === n.id ? e.from : null;
                    if (other && nodeEls[other]) nodeEls[other].classList.add('jg-hl');
                });
            });
            g.addEventListener('mouseleave', function () {
                svgRoot.classList.remove('jg-focus');
                svgRoot.querySelectorAll('.jg-hl').forEach(function (x) { x.classList.remove('jg-hl'); });
            });
            nodeEls[n.id] = g;
        });
        return L;
    }

    // ---------------------------------------------------------------- масштаб/перетаскивание/весь экран
    function isFull(frame) {
        return document.fullscreenElement === frame || frame.classList.contains('jg-frame--full');
    }

    function mount(frame, data, opts) {
        opts = opts || {};
        var canvas = frame.querySelector('[data-jg-canvas]');
        canvas.innerHTML = '';
        var svg = el('svg', { role: 'img', 'aria-label': opts.aria || 'Граф пользовательских путей' }, canvas);
        var vp = el('g', { 'class': 'jg-viewport' }, svg);
        var L = draw(vp, data, opts);
        var st = { k: 1, x: 0, y: 0 };
        function apply() { vp.setAttribute('transform', 'translate(' + st.x.toFixed(1) + ',' + st.y.toFixed(1) + ') scale(' + st.k.toFixed(3) + ')'); }
        function fit() {
            var cw = canvas.clientWidth || 800;
            if (!isFull(frame)) {
                // Высота рамки — по содержимому (не выше 75% окна): нет пустых полей сверху/снизу.
                var kw = Math.max(0.55, Math.min(1, (cw - 16) / L.width));
                canvas.style.height = Math.round(Math.max(160, Math.min(L.height * kw + 16, window.innerHeight * 0.75))) + 'px';
            } else {
                canvas.style.height = '';
            }
            var ch = canvas.clientHeight || 500;
            st.k = Math.max(0.55, Math.min(1, (cw - 16) / L.width, (ch - 16) / L.height));
            if (isFull(frame)) st.k = Math.max(0.3, Math.min(1.4, (cw - 16) / L.width, (ch - 16) / L.height));
            st.x = Math.max(8, (cw - L.width * st.k) / 2);
            st.y = Math.max(8, (ch - L.height * st.k) / 2);
            apply();
        }
        function zoomAt(f, px, py) {
            var k = Math.max(0.2, Math.min(3, st.k * f));
            st.x = px - (px - st.x) * k / st.k;
            st.y = py - (py - st.y) * k / st.k;
            st.k = k;
            apply();
        }
        frame._jg = { fit: fit, zoom: function (f) { zoomAt(f, canvas.clientWidth / 2, canvas.clientHeight / 2); } };
        fit();

        canvas.onwheel = function (e) {
            if (!e.ctrlKey && !isFull(frame)) return;
            e.preventDefault();
            var r = canvas.getBoundingClientRect();
            zoomAt(Math.exp(-e.deltaY * 0.0015), e.clientX - r.left, e.clientY - r.top);
        };
        var drag = null;
        canvas.onpointerdown = function (e) {
            if (e.button !== 0) return;
            drag = { x: e.clientX, y: e.clientY, sx: st.x, sy: st.y };
            canvas.setPointerCapture(e.pointerId);
            canvas.classList.add('jg-dragging');
        };
        canvas.onpointermove = function (e) {
            if (!drag) return;
            st.x = drag.sx + e.clientX - drag.x;
            st.y = drag.sy + e.clientY - drag.y;
            apply();
        };
        canvas.onpointerup = canvas.onpointercancel = function () {
            drag = null;
            canvas.classList.remove('jg-dragging');
        };
    }

    function bindFrameControls(frame) {
        if (frame.dataset.jgControls) return;
        frame.dataset.jgControls = '1';
        frame.addEventListener('click', function (e) {
            var z = e.target.closest('[data-jg-zoom]');
            if (z && frame._jg) {
                var v = z.dataset.jgZoom;
                if (v === 'fit') frame._jg.fit(); else frame._jg.zoom(v === 'in' ? 1.25 : 0.8);
            }
            var fs = e.target.closest('[data-jg-fullscreen]');
            if (fs) toggleFull(frame, fs);
        });
    }

    function toggleFull(frame, btn) {
        if (isFull(frame)) {
            if (document.fullscreenElement) document.exitFullscreen();
            else frame.classList.remove('jg-frame--full');
        } else if (frame.requestFullscreen) {
            frame.requestFullscreen().catch(function () { frame.classList.add('jg-frame--full'); });
        } else {
            frame.classList.add('jg-frame--full');
        }
        setTimeout(function () {
            if (btn) btn.textContent = isFull(frame) ? 'Свернуть' : 'На весь экран';
            if (frame._jg) frame._jg.fit();
        }, 120);
    }

    document.addEventListener('fullscreenchange', function () {
        document.querySelectorAll('[data-jg-frame]').forEach(function (f) {
            var b = f.querySelector('[data-jg-fullscreen]');
            if (b) b.textContent = isFull(f) ? 'Свернуть' : 'На весь экран';
            if (f._jg) setTimeout(f._jg.fit, 50);
        });
    });
    document.addEventListener('keydown', function (e) {
        if (e.key !== 'Escape') return;
        document.querySelectorAll('.jg-frame--full').forEach(function (f) { toggleFull(f, f.querySelector('[data-jg-fullscreen]')); });
    });

    function frameMarkup(title) {
        var frame = document.createElement('div');
        frame.className = 'jg-frame';
        frame.setAttribute('data-jg-frame', '');
        var bar = document.createElement('div');
        bar.className = 'jg-toolbar';
        var t = document.createElement('span');
        t.className = 'jg-toolbar-title';
        t.textContent = title;
        bar.appendChild(t);
        [['in', '+', 'Крупнее'], ['out', '−', 'Мельче'], ['fit', '⤢', 'Вписать']].forEach(function (z) {
            var b = document.createElement('button');
            b.type = 'button'; b.dataset.jgZoom = z[0]; b.textContent = z[1]; b.title = z[2];
            bar.appendChild(b);
        });
        var fs = document.createElement('button');
        fs.type = 'button'; fs.setAttribute('data-jg-fullscreen', ''); fs.textContent = 'На весь экран';
        bar.appendChild(fs);
        var canvas = document.createElement('div');
        canvas.className = 'jg-canvas jg-canvas--chain';
        canvas.setAttribute('data-jg-canvas', '');
        frame.appendChild(bar); frame.appendChild(canvas);
        bindFrameControls(frame);
        return frame;
    }

    // ---------------------------------------------------------------- путь человека
    function sessionGraph(sess) {
        var nodes = [{ id: ENTRY, kind: 'entry', source: '', label: 'Вход', rank: 0, badge: '' }];
        var edges = [];
        var prev = ENTRY;
        sess.steps.forEach(function (s, i) {
            var id = 'p' + i;
            nodes.push({ id: id, kind: 'step', source: s.source, label: s.step, rank: i + 1,
                badge: s.at.slice(11, 16), title: s.at });
            var pe = i ? sess.steps[i - 1] : null;
            edges.push({ from: prev, to: id, count: 1, kind: i ? 'step' : 'entry',
                cross: !!pe && pe.source !== s.source,
                label: i ? fmtGap(s.sec - pe.sec) : s.at.slice(11, 16), title: i ? fmtGap(s.sec - pe.sec) : 'начало ' + s.at });
            prev = id;
        });
        nodes.push({ id: EXIT, kind: 'exit', source: '', label: 'Выход', rank: sess.steps.length + 1, badge: '' });
        edges.push({ from: prev, to: EXIT, count: 1, kind: 'exit', label: '', title: 'конец ' + sess.end });
        return { nodes: nodes, edges: edges };
    }

    function renderPerson(box, d) {
        box.innerHTML = '';
        if (!d.sessions.length) { empty(box, 'Шагов за период нет.'); return; }
        if (d.truncated) {
            var w = document.createElement('p');
            w.className = 'jg-summary jg-summary--warn';
            w.textContent = 'Показаны первые шаги периода — сузьте период, чтобы увидеть остальные.';
            box.appendChild(w);
        }
        d.sessions.forEach(function (sess, i) {
            var wrap = document.createElement('section');
            wrap.className = 'jg-session';
            var h = document.createElement('h3');
            var dur = sess.minutes ? ', ' + sess.minutes + ' мин' : '';
            h.textContent = 'Сессия ' + (i + 1) + ': ' + sess.start + ' — ' + sess.end.slice(11) + dur + ', шагов: ' + sess.steps.length;
            wrap.appendChild(h);
            var frame = frameMarkup('Над стрелкой — пауза до следующего шага');
            wrap.appendChild(frame);
            var det = document.createElement('details');
            var sum = document.createElement('summary');
            sum.textContent = 'Список событий';
            det.appendChild(sum);
            var ol = document.createElement('ol');
            sess.steps.forEach(function (s) {
                var li = document.createElement('li');
                li.textContent = s.at + ' — ' + (s.source === 'bot' ? 'Telegram-бот: ' : 'Сайт: ') + s.step;
                ol.appendChild(li);
            });
            det.appendChild(ol);
            wrap.appendChild(det);
            box.appendChild(wrap);
            mount(frame, sessionGraph(sess), { fixedWidth: 2, aria: 'Путь человека, сессия ' + (i + 1) });
        });
    }

    // ---------------------------------------------------------------- страница
    function init(root) {
        var box = (root || document).querySelector('[data-journey-graph]');
        if (!box || box.dataset.jgInit) return;
        box.dataset.jgInit = '1';
        var form = box.querySelector('[data-jg-form]');
        var frame = box.querySelector('[data-jg-frame]');
        var canvas = box.querySelector('[data-jg-canvas]');
        var summary = box.querySelector('[data-jg-summary]');
        var status = box.querySelector('[data-jg-status]');
        bindFrameControls(frame);

        function load() {
            empty(canvas, 'Загрузка…');
            getJson(box.dataset.urlGraph + '?' + qs(form).toString()).then(function (d) {
                summary.classList.toggle('jg-summary--warn', !!d.truncated);
                summary.textContent = 'Сессий: ' + d.sessions + ' · шагов: ' + d.steps + ' · порог разрыва: ' + d.gap_min + ' мин' +
                    (d.truncated ? ' · показаны последние шаги периода — сузьте период' : '');
                if (!d.edges.length) {
                    frame._jg = null;
                    empty(canvas, 'Нет переходов за период для выбранных фильтров. Нажмите «Пересчитать новые логи».');
                    return;
                }
                mount(frame, d);
            }).catch(function () { empty(canvas, 'Не удалось загрузить граф.'); });
        }
        form.addEventListener('submit', function (e) { e.preventDefault(); load(); });
        var gap = form.querySelector('select[name="gap"]');
        if (gap) gap.addEventListener('change', function () { load(); if (person.dataset.loaded) loadPerson(); });

        box.querySelector('[data-jg-refresh]').addEventListener('click', function () {
            status.textContent = 'Пересчёт…';
            fetch(box.dataset.urlRefresh, {
                method: 'POST', headers: { 'X-CSRFToken': getCookie('csrftoken'), 'X-Requested-With': 'XMLHttpRequest' }
            }).then(function (r) { return r.json(); }).then(function (d) {
                status.textContent = 'Обработано событий: ' + d.processed;
                load();
            }).catch(function () { status.textContent = 'Ошибка пересчёта'; });
        });

        var pform = box.querySelector('[data-jg-person-form]');
        var person = box.querySelector('[data-jg-person]');
        function loadPerson() {
            var p = qs(pform);
            if (!p.get('user')) { empty(person, 'Выберите человека.'); return; }
            var main = new FormData(form);
            ['date_from', 'date_to', 'gap'].forEach(function (k) { var v = main.get(k); if (v) p.set(k, v); });
            empty(person, 'Загрузка…');
            getJson(box.dataset.urlPerson + '?' + p.toString()).then(function (d) {
                person.dataset.loaded = '1';
                renderPerson(person, d);
            }).catch(function () { empty(person, 'Не удалось загрузить путь.'); });
        }
        pform.addEventListener('submit', function (e) { e.preventDefault(); loadPerson(); });
        load();
    }

    window.initJourneyGraph = init;
    init(document);
})();
