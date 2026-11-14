"""PostToolUse-хук: после Edit/Write .py-файла ловит синтаксис и неопределённые имена.

Exit 2 + stderr → Claude видит ошибку и сразу чинит. Ruff берётся через uvx
(кэшируется после первого запуска); без uv — только py_compile.
"""
import json
import py_compile
import shutil
import subprocess
import sys

try:
    data = json.load(sys.stdin)
except ValueError:
    sys.exit(0)
path = (data.get("tool_input") or {}).get("file_path") or ""
if not path.endswith(".py") or "migrations" in path.replace("\\", "/"):
    sys.exit(0)

try:
    py_compile.compile(path, doraise=True)
except py_compile.PyCompileError as e:
    print(f"Синтаксическая ошибка: {e.msg}", file=sys.stderr)
    sys.exit(2)

uvx = shutil.which("uvx")
if uvx:
    # Только настоящие ошибки: неопределённые имена, переопределения, битые выражения.
    r = subprocess.run(
        [uvx, "ruff", "check", "--quiet", "--no-cache", "--output-format", "concise",
         "--select", "F821,F811,F823,F63,F7,E9", path],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
    if r.returncode == 1 and r.stdout.strip():
        print("ruff:\n" + r.stdout.strip(), file=sys.stderr)
        sys.exit(2)
sys.exit(0)
