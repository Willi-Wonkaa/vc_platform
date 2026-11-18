"""SessionStart-хук: памятка правил проекта в контекст каждого нового агента.

Полные правила — CLAUDE.md и documentation/agent-workflow.md; здесь только то, что
агенты чаще всего забывают. Соблюдение проверяет Stop-хук (stop_check.py).
"""
import sys

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

print("""ПРАВИЛА ПРОЕКТА (обязательны; Stop-хук проверяет git и work-history):
1. Git: работа только в ветке dev; в main — только по команде пользователя. Новые ветки не создавать.
   После каждой законченной задачи — коммит ТОЛЬКО своих файлов поимённо (git add <файлы>),
   сообщение по-русски «<область>: <что>», затем git push origin dev. Чужие незакоммиченные правки не трогать.
2. work-history.md: НЕ читать, только дописывать в конец после задачи (agent-workflow §7):
   промт → тудушник → вопросы/ответы → итог → коммиты (хеши) → токены.
   Токены: в начале каждой задачи из списка — `python .claude/scripts/tokens.py --mark`,
   в конце — `--since <метка>` (строка «Токены: …» в пункте задачи); последней строкой записи —
   токены на весь запрос с обсуждением: `python .claude/scripts/tokens.py --prompts N`
   (N — сколько промтов пользователя назад начался этот запрос).
3. Код: SDD+TDD (новое поведение — сначала REQ-… в documentation/specs/, тест ссылается на него, потом код); БД — через data_base/data_controller; без инлайновых <script>;
   перед правкой функции — `manage.py codemap --impact <имя>`; .py не читать целиком — `codemap --file`.
4. Перед ответом: точечные тесты + manage.py check; добавил статику — collectstatic.
5. Документация, связанная с кодом (documentation/docs-system.md): перед новым UI/функцией — каталог
   documentation/components/README.md (готовое не дублировать); изменил экран/доступ/переходы — обнови
   pages/<url-name>.md и узел в documentation/journeys/*.json; затем `manage.py docs sync` (Stop-хук проверяет).""")
