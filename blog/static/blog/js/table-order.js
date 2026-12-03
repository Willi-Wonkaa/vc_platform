/* Pure shared table operations. No DOM access; used by Django and React. */
(function (global) {
    'use strict';

    function nextDirection(current) {
        return current === 'asc' ? 'desc' : current === 'desc' ? null : 'asc';
    }

    function sortRows(rows, value, direction) {
        if (!direction) return Array.from(rows);
        var allNumeric = rows.every(function (row) {
            var v = String(value(row) ?? '');
            return v === '' || !isNaN(parseFloat(v));
        });
        return Array.from(rows).sort(function (a, b) {
            var va = String(value(a) ?? ''), vb = String(value(b) ?? '');
            var cmp = allNumeric
                ? (parseFloat(va) || 0) - (parseFloat(vb) || 0)
                : va.localeCompare(vb, 'ru');
            return direction === 'asc' ? cmp : -cmp;
        });
    }

    // One reveal control for each contiguous hidden run, at its visible edge.
    function hiddenRuns(length, isHidden) {
        var result = [];
        for (var i = 0; i < length;) {
            if (!isHidden(i)) { i++; continue; }
            var start = i;
            while (i < length && isHidden(i)) i++;
            var end = i - 1;
            var anchor = i < length ? i : start - 1;
            if (anchor >= 0) result.push({start: start, end: end, anchor: anchor,
                direction: i < length ? '◂' : '▸'});
        }
        return result;
    }

    function cellSet(value) {
        return String(value ?? '').split(',').map(function (s) { return s.trim(); }).filter(Boolean);
    }

    function filterActive(f) {
        if (f.type === 'number') return f.min !== null || f.max !== null;
        if (f.type === 'set') return f.picked.size > 0;
        return f.excluded.size > 0;
    }

    function passesFilter(value, f) {
        if (!filterActive(f)) return true;
        if (f.type === 'number') {
            var n = parseFloat(String(value ?? '').replace(/\s/g, '').replace(',', '.'));
            return !isNaN(n) && (f.min === null || n >= f.min) && (f.max === null || n <= f.max);
        }
        if (f.type === 'set') {
            var any = cellSet(value).some(function (v) { return f.picked.has(v); });
            return f.mode === 'exclude' ? !any : any;
        }
        return !f.excluded.has(String(value ?? '').trim());
    }

    global.VCTableOrder = Object.freeze({nextDirection: nextDirection, sortRows: sortRows, hiddenRuns: hiddenRuns, cellSet: cellSet, filterActive: filterActive, passesFilter: passesFilter});
})(globalThis);
