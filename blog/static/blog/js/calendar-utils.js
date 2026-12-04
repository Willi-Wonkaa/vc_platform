/*
 * static/blog/js/calendar-utils.js
 * Единый источник истины для дат во всех календарях проекта (одиночный
 * data-datepicker и Date Range Picker). Раньше жил инлайном в <head> base.html —
 * вынесен, но по-прежнему подключается РАНО (в <head>), т.к. скрипты внутри
 * content дочерних шаблонов могут выполняться до основного JS в конце body.
 */
window.CalendarUtils = window.CalendarUtils || {
    MONTHS: ['Январь', 'Февраль', 'Март', 'Апрель', 'Май', 'Июнь', 'Июль', 'Август', 'Сентябрь', 'Октябрь', 'Ноябрь', 'Декабрь'],
    DOW: ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс'],
    parseISO: function (s) {
        if (!s) return null;
        var p = s.split('-');
        if (p.length !== 3) return null;
        return new Date(+p[0], +p[1] - 1, +p[2]);
    },
    toISO: function (d) { return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); },
    fmt: function (d) { return String(d.getDate()).padStart(2, '0') + '.' + String(d.getMonth() + 1).padStart(2, '0') + '.' + d.getFullYear(); },
    sameDay: function (a, b) { return a && b && a.getFullYear() === b.getFullYear() && a.getMonth() === b.getMonth() && a.getDate() === b.getDate(); },
    // Shared by the React calendar and the remaining Django widget adapter.
    monthGrid: function (view) {
        var year = view.getFullYear(), month = view.getMonth();
        var offset = (new Date(year, month, 1).getDay() + 6) % 7;
        var count = new Date(year, month + 1, 0).getDate();
        return {year: year, month: month, offset: offset,
            days: Array.from({length: count}, function (_, i) { return new Date(year, month, i + 1); })};
    },
    parseInput: function (raw) {
        var m = String(raw || '').trim().match(/^(\d{1,2})\.(\d{1,2})\.(\d{4})$/);
        var iso = String(raw || '').trim().match(/^(\d{4})-(\d{2})-(\d{2})$/);
        if (!m && !iso) return null;
        var year = +(m ? m[3] : iso[1]), month = +(m ? m[2] : iso[2]), day = +(m ? m[1] : iso[3]);
        var date = new Date(year, month - 1, day);
        return date.getFullYear() === year && date.getMonth() === month - 1 && date.getDate() === day ? date : null;
    },
    rangeClick: function (start, pickingEnd, date) {
        if (!pickingEnd) return {start: date, end: date, pickingEnd: true};
        return date < start ? {start: date, end: start, pickingEnd: false}
            : {start: start, end: date, pickingEnd: false};
    },
    timeOptions: function () {
        var options = [];
        for (var h = 0; h < 24; h++) {
            options.push(String(h).padStart(2, '0') + ':00', String(h).padStart(2, '0') + ':30');
        }
        return options;
    },
};
