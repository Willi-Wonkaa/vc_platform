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

    function layout(data, selected) {
        var fns = data.functions.filter(function (fn) { return selected.indexOf(String(fn.id)) !== -1; });
        var groupW = SERIES.length * BAR_W + (SERIES.length - 1) * BAR_GAP;
        var width = fns.length * groupW + (fns.length + 1) * GROUP_GAP;
        var height = TOP + PLOT_H + BOTTOM;
        var max = 1;
        fns.forEach(function (fn) { SERIES.forEach(function (s) { max = Math.max(max, fn[s.key] || 0); }); });

        return {
            width: width, height: height, baseline: TOP + PLOT_H,
            groups: fns.map(function (fn, gi) {
                var gx = GROUP_GAP + gi * (groupW + GROUP_GAP);
                return {id: fn.id, label: fn.label, lines: labelLines(fn.label), center: gx + groupW / 2,
                    bars: SERIES.map(function (s, si) {
                        var value = fn[s.key] || 0, h = Math.round(value / max * PLOT_H);
                        return {key: s.key, x: gx + si * (BAR_W + BAR_GAP),
                            y: value ? TOP + PLOT_H - h : TOP + PLOT_H - 1,
                            width: BAR_W, height: value ? h : 1, value: value,
                            labelY: TOP + PLOT_H - h - 5, tip: tipText(fn, s)};
                    })};
            })
        };
    }

    window.VCDayBars = Object.freeze({layout: layout});

    function render(box, data, selected) {
        var model = layout(data, selected);
        box.innerHTML = '';
        if (!model.groups.length) {
            var empty = document.createElement('p');
            empty.className = 'event-dash-muted';
            empty.textContent = 'Выберите хотя бы одну функцию.';
            box.appendChild(empty);
            return;
        }
        var svg = el('svg', {viewBox:'0 0 '+model.width+' '+model.height,width:model.width,height:model.height,role:'img','aria-label':'Ожидается, пришли и поели по функциям'});
        svg.appendChild(el('line',{x1:0,x2:model.width,y1:model.baseline,y2:model.baseline,'class':'daybars-axis'}));
        var tip = document.createElement('div');
        tip.className = 'daybars-tip';
        tip.hidden = true;
        model.groups.forEach(function (item) {
            var group = el('g', {'class':'daybars-group'});
            item.bars.forEach(function (b) {
                var bar = el('rect',{x:b.x,y:b.y,width:b.width,height:b.height,rx:3,'class':'daybars-bar daybars-bar--'+b.key,tabindex:0});
                bar.appendChild(el('title',{},b.tip));
                function show(evt) {
                    tip.textContent=b.tip; tip.hidden=false;
                    var rect=box.getBoundingClientRect(), r=bar.getBoundingClientRect();
                    var point=evt && evt.clientX!==undefined ? {x:evt.clientX,y:evt.clientY}:{x:r.left+r.width/2,y:r.top};
                    tip.style.left=(point.x-rect.left+box.scrollLeft+12)+'px';
                    tip.style.top=(point.y-rect.top+box.scrollTop-10)+'px';
                }
                function hide(){tip.hidden=true;}
                bar.addEventListener('mousemove',show);bar.addEventListener('mouseleave',hide);
                bar.addEventListener('focus',function(){show();});bar.addEventListener('blur',hide);
                group.appendChild(bar);
                group.appendChild(el('text',{x:b.x+b.width/2,y:b.labelY,'text-anchor':'middle','class':'daybars-value'},String(b.value)));
            });
            var label=el('text',{x:item.center,y:model.baseline+16,'text-anchor':'middle','class':'daybars-label'});
            item.lines.forEach(function(line,i){label.appendChild(el('tspan',{x:item.center,dy:i?14:0},line));});
            label.appendChild(el('title',{},item.label));group.appendChild(label);svg.appendChild(group);
        });
        box.appendChild(svg);box.appendChild(tip);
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
