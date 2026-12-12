# update_mods.py — обновляет моды на GitHub одной командой.
# Что делает по порядку:
#   1) запускает build_modpack.py (копирует моды из CurseForge, составляет modpack.json)
#      и build_strongmine.py (бета-сборка StrongMine: мод Minecraft Stronghold, папка strongmine);
#   2) git add + commit — сохраняет «снимок» изменений;
#   3) git push — отправляет его на GitHub.
# Запуск: py update_mods.py   (или двойной щелчок по файлу)

import os
import sys
import subprocess

GIT = r"C:\Program Files\Git\cmd\git.exe"                  # где лежит git
PACK_DIR = os.path.dirname(os.path.abspath(__file__))       # папка сборки (там же, где этот файл)


def run(command):
    # Запускаем команду в папке сборки и возвращаем её код: 0 — всё хорошо
    return subprocess.run(command, cwd=PACK_DIR).returncode


def finish(text):
    # Пишем итог и ждём Enter, чтобы окно не закрылось сразу (если запуск двойным щелчком)
    print()
    print(text)
    input("Нажми Enter, чтобы закрыть окно...")
    sys.exit(0)


# 1) Собираем сборку
print("=== 1. Собираю сборку ===")
if run([sys.executable, "build_modpack.py"]) != 0:
    finish("ОШИБКА: build_modpack.py не сработал. На GitHub ничего не отправлено.")
# Бета-сборка StrongMine (мод Minecraft Stronghold) — папка strongmine
print()
print("=== 1б. Собираю бета-сборку StrongMine ===")
if run([sys.executable, "build_strongmine.py"]) != 0:
    finish("ОШИБКА: build_strongmine.py не сработал. На GitHub ничего не отправлено.")

# 2) Сохраняем изменения
print()
print("=== 2. Сохраняю изменения ===")
run([GIT, "add", "-A"])
# diff --cached --quiet возвращает 0, если сохранять нечего
if run([GIT, "diff", "--cached", "--quiet"]) == 0:
    finish("Моды не поменялись — отправлять нечего.")
run([GIT, "commit", "-m", "Обновил моды"])

# 3) Отправляем на GitHub
print()
print("=== 3. Отправляю на GitHub ===")
if run([GIT, "push"]) != 0:
    finish("ОШИБКА: не получилось отправить на GitHub. Проверь интернет и запусти ещё раз.")

finish("Готово! Друзья получат новые моды при следующем нажатии «Играть».")
