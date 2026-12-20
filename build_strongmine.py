# build_strongmine.py — собирает бета-сборку StrongMine для лаунчера (папка strongmine).
# Что делает:
#   1) берёт свежий файл мода Minecraft Stronghold из папки проекта (build\libs);
#   2) кладёт его в strongmine\mods (старые файлы оттуда сначала убирает),
#      а рядом — дополнительные моды из списка EXTRA_MODS (берутся из папки mods основной сборки);
#   3) записывает strongmine\modpack.json: версии Minecraft и NeoForge и список файлов с «отпечатками».
# Лаунчер показывает эту сборку кнопкой «Играть StrongMine (бета)», когда включён бета-режим.
# Запускать после того, как мод собран заново (gradlew build в папке проекта).
# update_mods.py запускает этот файл сам.

import os
import json
import shutil
import hashlib

# ---------- Настройки ----------
MOD_BUILD_DIR = r"C:\Users\user\Documents\minecraft-stronghold\build\libs"   # где лежит собранный мод
MC_VERSION = "1.21.1"
NEOFORGE_VERSION = "21.1.268"   # мод собран под эту версию NeoForge (основная сборка — на 21.1.265)

# Дополнительные моды для StrongMine: имена файлов из папки aetherium-pack\mods.
#   lanserverproperties — "Открыть для сети": свой порт и вход без лицензии (только у игрока, не на сервере).
#   aetherium_guard     — в мир можно зайти только через лаунчер Aetherium.
#   xaerominimap, xaeroworldmap — мини-карта и большая карта (Stronghold дорабатывает их под себя).
EXTRA_MODS = [
    "lanserverproperties-1.13.2-neoforge.jar",
    "aetherium_guard-1.0.0.jar",
    "xaerominimap-neoforge-1.21.1-26.4.2.jar",
    "xaeroworldmap-neoforge-1.21.1-1.44.2.jar",
]
MAIN_MODS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mods")

# Свои файлы для StrongMine (сейчас — настройки карт Xaero): всё из папки strongmine_files
# кладётся в сборку как есть (strongmine_files\config\... -> config\... в папке игры).
EXTRA_FILES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "strongmine_files")

# Папка этой сборки: aetherium-pack\strongmine
PACK_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "strongmine")


def sha1_of_file(path):
    # Тот же «отпечаток», что в build_modpack.py: читаем кусками по 1 МБ
    h = hashlib.sha1()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


# 1) Находим файл мода: stronghold-<версия>.jar (без "-sources" и подобных добавок)
jars = [name for name in os.listdir(MOD_BUILD_DIR)
        if name.startswith("stronghold-") and name.endswith(".jar") and name.count("-") == 1]
if not jars:
    raise SystemExit("ОШИБКА: в " + MOD_BUILD_DIR + " нет файла stronghold-*.jar — сначала собери мод")
# Если файлов несколько — берём самый свежий
jar = max(jars, key=lambda name: os.path.getmtime(os.path.join(MOD_BUILD_DIR, name)))

# 2) Кладём его в strongmine\mods (старые файлы убираем)
mods_dir = os.path.join(PACK_DIR, "mods")
if os.path.exists(mods_dir):
    shutil.rmtree(mods_dir)
os.makedirs(mods_dir)
shutil.copy2(os.path.join(MOD_BUILD_DIR, jar), mods_dir)
print("Скопирован мод:", jar)
for extra in EXTRA_MODS:
    source = os.path.join(MAIN_MODS_DIR, extra)
    if not os.path.exists(source):
        raise SystemExit("ОШИБКА: нет файла " + source + " — дополнительный мод для StrongMine")
    shutil.copy2(source, mods_dir)
    print("Скопирован дополнительный мод:", extra)

# 3) Список файлов с отпечатками. Пути — относительно папки strongmine ("mods/stronghold-0.1.0.jar"):
#    лаунчер качает их из strongmine/ и кладёт в свою папку игры StrongMine.
files = []
for name in sorted(os.listdir(mods_dir)):
    full_path = os.path.join(mods_dir, name)
    files.append({"path": "mods/" + name, "sha1": sha1_of_file(full_path), "size": os.path.getsize(full_path)})

# Свои файлы (настройки): старые копии в сборке убираем, кладём свежие из strongmine_files.
for top in os.listdir(EXTRA_FILES_DIR) if os.path.isdir(EXTRA_FILES_DIR) else []:
    old = os.path.join(PACK_DIR, top)
    if os.path.isdir(old):
        shutil.rmtree(old)
    shutil.copytree(os.path.join(EXTRA_FILES_DIR, top), old)
    for folder, _, names in os.walk(old):
        for name in sorted(names):
            full_path = os.path.join(folder, name)
            rel = os.path.relpath(full_path, PACK_DIR).replace(os.sep, "/")
            files.append({"path": rel, "sha1": sha1_of_file(full_path), "size": os.path.getsize(full_path)})
            print("Добавлен файл настроек:", rel)

modpack = {
    "minecraft": MC_VERSION,
    "neoforge": NEOFORGE_VERSION,
    "files": files,
    "optional": [],
}
with open(os.path.join(PACK_DIR, "modpack.json"), "w", encoding="utf-8") as f:
    json.dump(modpack, f, indent=2, ensure_ascii=False)

print("Готово! StrongMine: файлов в сборке:", len(files))
