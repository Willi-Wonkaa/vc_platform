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

    global.VCTableOrder = Object.freeze({nextDirection: nextDirection, sortRows: sortRows, hiddenRuns: hiddenRuns});
})(globalThis);
