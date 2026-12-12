# build_strongmine.py — собирает бета-сборку StrongMine для лаунчера (папка strongmine).
# Что делает:
#   1) берёт свежий файл мода Minecraft Stronghold из папки проекта (build\libs);
#   2) кладёт его в strongmine\mods (старые файлы оттуда сначала убирает);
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

# 3) Список файлов с отпечатками. Пути — относительно папки strongmine ("mods/stronghold-0.1.0.jar"):
#    лаунчер качает их из strongmine/ и кладёт в свою папку игры StrongMine.
files = []
for name in sorted(os.listdir(mods_dir)):
    full_path = os.path.join(mods_dir, name)
    files.append({"path": "mods/" + name, "sha1": sha1_of_file(full_path), "size": os.path.getsize(full_path)})

modpack = {
    "minecraft": MC_VERSION,
    "neoforge": NEOFORGE_VERSION,
    "files": files,
    "optional": [],
}
with open(os.path.join(PACK_DIR, "modpack.json"), "w", encoding="utf-8") as f:
    json.dump(modpack, f, indent=2, ensure_ascii=False)

print("Готово! StrongMine: файлов в сборке:", len(files))
