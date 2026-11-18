/* REQ-STAT-002: граф пользовательских путей (аналитика техадмина). Без библиотек, SVG.
 * Разметка: [data-journey-graph] с data-url-graph/person/refresh; форма [data-jg-form]
 * (chip-select роль/площадка + период), [data-jg-person-form] (user-picker), [data-jg-refresh]. */
(function () {
    'use strict';
    var NS = 'http://www.w3.org/2000/svg';
    var NW = 170, NH = 28, GX = 90, GY = 14, PAD = 16, MAXC = 20;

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

    // Слоистая раскладка: слой = кратчайшее расстояние от входных шагов (без входящих рёбер).
    function layout(data) {
        var inc = {}, out = {}, layer = {};
        data.nodes.forEach(function (n) { inc[n.id] = 0; out[n.id] = []; });
        data.edges.forEach(function (e) { inc[e.to]++; out[e.from].push(e.to); });
        var queue = data.nodes.filter(function (n) { return inc[n.id] === 0; }).map(function (n) { return n.id; });
        if (!queue.length && data.nodes.length) {
            var top = data.nodes.slice().sort(function (a, b) { return out[b.id].length - out[a.id].length; })[0];
            queue = [top.id];
        }
        queue.forEach(function (id) { layer[id] = 0; });
        for (var i = 0; i < queue.length; i++) {
            out[queue[i]].forEach(function (t) {
                if (layer[t] === undefined) { layer[t] = layer[queue[i]] + 1; queue.push(t); }
            });
        }
        data.nodes.forEach(function (n) { if (layer[n.id] === undefined) layer[n.id] = 0; });
        var cols = {};
        data.nodes.forEach(function (n) { (cols[layer[n.id]] = cols[layer[n.id]] || []).push(n); });
        var pos = {}, width = 0, height = 0;
        Object.keys(cols).forEach(function (c) {
            cols[c].forEach(function (n, i) {
                pos[n.id] = { x: PAD + c * (NW + GX), y: PAD + i * (NH + GY) };
                width = Math.max(width, pos[n.id].x + NW + PAD);
                height = Math.max(height, pos[n.id].y + NH + PAD);
            });
        });
        return { pos: pos, width: width, height: height };
    }

    function draw(canvas, data) {
        canvas.innerHTML = '';
        if (!data.nodes.length) {
            canvas.innerHTML = '<div class="jg-empty">Нет переходов за период для выбранных фильтров. Нажмите «Пересчитать новые логи».</div>';
            return;
        }
        var L = layout(data);
        var svg = el('svg', { width: L.width, height: L.height, role: 'img', 'aria-label': 'Граф пользовательских путей' }, canvas);
        var defs = el('defs', {}, svg);
        ['', '--cross'].forEach(function (m) {
            var mk = el('marker', { id: 'jg-arrow' + m, viewBox: '0 0 10 10', refX: 9, refY: 5, markerWidth: 6, markerHeight: 6, orient: 'auto-start-reverse' }, defs);
            el('path', { d: 'M0,0 L10,5 L0,10 z', 'class': 'jg-arrow' + (m ? ' jg-arrow--cross' : '') }, mk);
        });
        var max = Math.max.apply(null, data.edges.map(function (e) { return e.count; }));
        data.edges.forEach(function (e) {
            var a = L.pos[e.from], b = L.pos[e.to];
            var back = b.x <= a.x;
            var x1 = a.x + (back ? 0 : NW), y1 = a.y + NH / 2, x2 = b.x + (back ? NW : 0), y2 = b.y + NH / 2;
            var dx = back ? -60 : Math.max(30, (x2 - x1) / 2);
            var path = el('path', {
                d: 'M' + x1 + ',' + y1 + ' C' + (x1 + dx) + ',' + y1 + ' ' + (x2 - dx) + ',' + y2 + ' ' + x2 + ',' + y2,
                'class': 'jg-edge' + (e.cross ? ' jg-edge--cross' : ''),
                'stroke-width': (1 + 5 * e.count / max).toFixed(1),
                'marker-end': 'url(#jg-arrow' + (e.cross ? '--cross' : '') + ')'
            }, svg);
            el('title', {}, path).textContent = e.from + ' → ' + e.to + ': ' + e.count;
        });
        data.nodes.forEach(function (n) {
            var p = L.pos[n.id];
            var g = el('g', { 'class': 'jg-node jg-node--' + n.source, transform: 'translate(' + p.x + ',' + p.y + ')' }, svg);
            el('rect', { width: NW, height: NH, rx: 6 }, g);
            var t = el('text', { x: 8, y: NH / 2 + 4 }, g);
            t.textContent = n.label.length > MAXC + 6 ? n.label.slice(0, MAXC + 5) + '…' : n.label;
            el('title', {}, g).textContent = (n.source === 'bot' ? 'Бот: ' : 'Сайт: ') + n.label;
        });
    }

    function init(root) {
        var box = root.querySelector('[data-journey-graph]');
        if (!box || box.dataset.jgInit) return;
        box.dataset.jgInit = '1';
        var form = box.querySelector('[data-jg-form]');
        var canvas = box.querySelector('[data-jg-canvas]');
        var status = box.querySelector('[data-jg-status]');

        function load() {
            fetch(box.dataset.urlGraph + '?' + qs(form).toString(), { headers: { 'X-Requested-With': 'XMLHttpRequest' } })
                .then(function (r) { return r.json(); })
                .then(function (d) { draw(canvas, d); })
                .catch(function () { canvas.innerHTML = '<div class="jg-empty">Не удалось загрузить граф.</div>'; });
        }
        form.addEventListener('submit', function (e) { e.preventDefault(); load(); });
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
        var list = box.querySelector('[data-jg-person]');
        pform.addEventListener('submit', function (e) {
            e.preventDefault();
            var p = qs(pform);
            ['date_from', 'date_to'].forEach(function (k) { var v = new FormData(form).get(k); if (v) p.set(k, v); });
            fetch(box.dataset.urlPerson + '?' + p.toString(), { headers: { 'X-Requested-With': 'XMLHttpRequest' } })
                .then(function (r) { return r.json(); }).then(function (d) {
                    list.innerHTML = '';
                    if (!d.steps.length) { var li = document.createElement('li'); li.textContent = 'Шагов за период нет.'; list.appendChild(li); return; }
                    d.steps.forEach(function (s) {
                        var li = document.createElement('li');
                        li.textContent = s.at + ' — ' + (s.source === 'bot' ? 'бот: ' : 'сайт: ') + s.step;
                        list.appendChild(li);
                    });
                });
        });
        load();
    }

    window.initJourneyGraph = init;
    init(document);
})();
