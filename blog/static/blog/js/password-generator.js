/* Single generator for registration forms, including React-hosted Django widgets. */
function initPasswordGenerator(root) {

    // Генератор пароля на клиенте (без похода на сервер) — 8 символов, буквы разного
    // регистра, цифры и спецсимволы; заполняет оба поля пароля сразу.
    var genBtn = root.querySelector('[data-password-generate]');
    if (!genBtn || genBtn.dataset.generatorInit) return;
    genBtn.dataset.generatorInit = '1';
    var form = genBtn.closest('form');
    var pass1 = form.querySelector('[name=password]');
    var pass2 = form.querySelector('[name=password2]');

    function generatePassword() {
        var lower = 'abcdefghijkmnpqrstuvwxyz';
        var upper = 'ABCDEFGHJKLMNPQRSTUVWXYZ';
        var digits = '23456789';
        var special = '!@#$%^&*';
        var all = lower + upper + digits + special;
        var randomIndex = function (length) {
            var limit = 256 - (256 % length);
            var byte = new Uint8Array(1);
            do { crypto.getRandomValues(byte); } while (byte[0] >= limit);
            return byte[0] % length;
        };
        var pick = function (chars) { return chars[randomIndex(chars.length)]; };
        // Гарантируем хотя бы по одному символу каждого типа, остальное — случайно.
        var chars = [pick(lower), pick(upper), pick(digits), pick(special)];
        while (chars.length < 8) chars.push(pick(all));
        // Перемешиваем, чтобы обязательные символы не всегда стояли в начале.
        for (var i = chars.length - 1; i > 0; i--) {
            var j = randomIndex(i + 1);
            var tmp = chars[i]; chars[i] = chars[j]; chars[j] = tmp;
        }
        return chars.join('');
    }

    if (!form || !pass1 || !pass2) return;
    genBtn.addEventListener('click', function () {
        var generated = generatePassword();
        pass1.value = generated;
        pass2.value = generated;
        pass1.type = 'text';
        pass2.type = 'text';
    });
}
initPasswordGenerator(document);
