/*
 * Дашборд дня мероприятия (REQ-EVT-006): сгруппированные столбики по функциям.
 *
 * <div data-day-bars="<id json_script>" data-day-bars-select="<id select multiple>">
 * Данные — json_script {functions: [{id, label, expected, arrived, ate, meals: [{title, ate}]}]}.
 * Блок на функцию, в нём столбики «ожидается / пришли / поели» — цвет показателя общий
 * для всех блоков (CSS-классы daybars-bar--*, цвета — переменные темы). Число над
 * столбиком, подпись функции снизу, подсказка при наведении/фокусе. Выбор функций —
 * общий chip-select (selects.js шлёт chips:change), перерисовка без перезагрузки.
 */
(function () {
    'use strict';

    var SVG_NS = 'http://www.w3.org/2000/svg';
    var SERIES = [
        { key: 'expected', title: 'Ожидается' },
        { key: 'arrived', title: 'Пришли (чек-ин)' },
        { key: 'ate', title: 'Поели' },
    ];
    var BAR_W = 22, BAR_GAP = 4, GROUP_GAP = 28, PLOT_H = 200, TOP = 22, BOTTOM = 46, LABEL_CHARS = 16;

    function el(name, attrs, text) {
        var node = document.createElementNS(SVG_NS, name);
        Object.keys(attrs || {}).forEach(function (k) { node.setAttribute(k, attrs[k]); });
        if (text !== undefined) node.textContent = text;
        return node;
    }

    // Подпись функции — до двух строк по словам, остаток — многоточием (полное имя — в <title>).
    function labelLines(text) {
        var words = String(text).split(/\s+/), lines = [''];
        words.forEach(function (w) {
            var cur = lines[lines.length - 1];
            if (!cur) lines[lines.length - 1] = w;
            else if ((cur + ' ' + w).length <= LABEL_CHARS) lines[lines.length - 1] = cur + ' ' + w;
            else lines.push(w);
        });
        if (lines.length > 2) { lines = lines.slice(0, 2); lines[1] += '…'; }
        return lines.map(function (l) { return l.length > LABEL_CHARS + 2 ? l.slice(0, LABEL_CHARS) + '…' : l; });
    }

    function tipText(fn, series) {
        var text = fn.label + '\n' + series.title + ': ' + fn[series.key];
        if (series.key === 'ate' && fn.meals && fn.meals.length > 1) {
            text += fn.meals.map(function (m) { return '\n  ' + m.title + ': ' + m.ate; }).join('');
        }
        return text;
    }

    function render(box, data, selected) {
        var fns = data.functions.filter(function (fn) { return selected.indexOf(String(fn.id)) !== -1; });
        box.innerHTML = '';
        if (!fns.length) {
            var empty = document.createElement('p');
            empty.className = 'event-dash-muted';
            empty.textContent = 'Выберите хотя бы одну функцию.';
            box.appendChild(empty);
            return;
        }
        var groupW = SERIES.length * BAR_W + (SERIES.length - 1) * BAR_GAP;
        var width = fns.length * groupW + (fns.length + 1) * GROUP_GAP;
        var height = TOP + PLOT_H + BOTTOM;
        var max = 1;
        fns.forEach(function (fn) { SERIES.forEach(function (s) { max = Math.max(max, fn[s.key] || 0); }); });

        var svg = el('svg', { viewBox: '0 0 ' + width + ' ' + height, width: width, height: height, role: 'img',
            'aria-label': 'Ожидается, пришли и поели по функциям' });
        svg.appendChild(el('line', { x1: 0, x2: width, y1: TOP + PLOT_H, y2: TOP + PLOT_H, 'class': 'daybars-axis' }));
        var tip = document.createElement('div');
        tip.className = 'daybars-tip';
        tip.hidden = true;

        fns.forEach(function (fn, gi) {
            var gx = GROUP_GAP + gi * (groupW + GROUP_GAP);
            var group = el('g', { 'class': 'daybars-group' });
            SERIES.forEach(function (s, si) {
                var value = fn[s.key] || 0;
                var h = Math.round(value / max * PLOT_H);
                var x = gx + si * (BAR_W + BAR_GAP), y = TOP + PLOT_H - h;
                var bar = el('rect', { x: x, y: value ? y : TOP + PLOT_H - 1, width: BAR_W, height: value ? h : 1, rx: 3,
                    'class': 'daybars-bar daybars-bar--' + s.key, tabindex: 0 });
                bar.appendChild(el('title', {}, tipText(fn, s)));
                function show(evt) {
                    tip.textContent = tipText(fn, s);
                    tip.hidden = false;
                    var rect = box.getBoundingClientRect();
                    var point = evt && evt.clientX !== undefined ? { x: evt.clientX, y: evt.clientY } : (function () {
                        var r = bar.getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top };
                    })();
                    tip.style.left = (point.x - rect.left + box.scrollLeft + 12) + 'px';
                    tip.style.top = (point.y - rect.top + box.scrollTop - 10) + 'px';
                }
                function hide() { tip.hidden = true; }
                bar.addEventListener('mousemove', show);
                bar.addEventListener('mouseleave', hide);
                bar.addEventListener('focus', function () { show(); });
                bar.addEventListener('blur', hide);
                group.appendChild(bar);
                group.appendChild(el('text', { x: x + BAR_W / 2, y: (value ? y : TOP + PLOT_H) - 5, 'text-anchor': 'middle',
                    'class': 'daybars-value' }, String(value)));
            });
            var label = el('text', { x: gx + groupW / 2, y: TOP + PLOT_H + 16, 'text-anchor': 'middle', 'class': 'daybars-label' });
            labelLines(fn.label).forEach(function (line, li) {
                label.appendChild(el('tspan', { x: gx + groupW / 2, dy: li ? 14 : 0 }, line));
            });
            label.appendChild(el('title', {}, fn.label));
            group.appendChild(label);
            svg.appendChild(group);
        });
        box.appendChild(svg);
        box.appendChild(tip);
    }

    function initDayBars(root) {
        (root || document).querySelectorAll('[data-day-bars]').forEach(function (box) {
            if (box.dataset.dayBarsInit) return;
            var source = document.getElementById(box.getAttribute('data-day-bars'));
            if (!source) return;
            box.dataset.dayBarsInit = '1';
            var data;
            try { data = JSON.parse(source.textContent); } catch (e) { return; }
            var select = document.getElementById(box.getAttribute('data-day-bars-select'));
            function selected() {
                if (!select) return data.functions.map(function (fn) { return String(fn.id); });
                return Array.prototype.filter.call(select.options, function (o) { return o.selected; })
                    .map(function (o) { return o.value; });
            }
            function redraw() { render(box, data, selected()); }
            if (select) {
                select.addEventListener('chips:change', redraw);
                select.addEventListener('change', redraw);
            }
            redraw();
        });
    }

    window.initDayBars = initDayBars;
    initDayBars(document);
})();
