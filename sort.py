"""Сортування каталогу з мотлохом за типами файлів.

Запуск:
    python sort.py /user/Desktop/Мотлох
"""

import gzip
import shutil
import sys
from pathlib import Path

# Категорії: назва цільового каталогу -> розширення (у верхньому регістрі)
CATEGORIES = {
    "images": ("JPEG", "PNG", "JPG", "SVG"),
    "video": ("AVI", "MP4", "MOV", "MKV"),
    "documents": ("DOC", "DOCX", "TXT", "PDF", "XLSX", "PPTX"),
    "audio": ("MP3", "OGG", "WAV", "AMR"),
    "archives": ("ZIP", "GZ", "TAR"),
}
OTHER = "other"
TARGET_FOLDERS = set(CATEGORIES) | {OTHER}

EXT_TO_CATEGORY = {
    ext: category for category, exts in CATEGORIES.items() for ext in exts
}

# Транслітерація кирилиці (українська + російська)
CYRILLIC = "абвгґдеєжзиіїйклмнопрстуфхцчшщьюяёъыэ"
LATIN = (
    "a", "b", "v", "h", "g", "d", "e", "ie", "zh", "z", "y", "i", "i", "i",
    "k", "l", "m", "n", "o", "p", "r", "s", "t", "u", "f", "kh", "ts", "ch",
    "sh", "shch", "", "iu", "ia", "e", "", "y", "e",
)

TRANS = {}
for cyr, lat in zip(CYRILLIC, LATIN):
    TRANS[ord(cyr)] = lat
    TRANS[ord(cyr.upper())] = lat.capitalize()


def normalize(name: str) -> str:
    """Транслітерує кирилицю та замінює все, крім латиниці й цифр, на '_'."""
    result = []
    for char in name.translate(TRANS):
        if char.isascii() and char.isalnum():
            result.append(char)
        else:
            result.append("_")
    return "".join(result)


# Результати сортування для звіту
found_files = {category: [] for category in TARGET_FOLDERS}
known_extensions = set()
unknown_extensions = set()


def unique_path(path: Path) -> Path:
    """Додає до імені суфікс _1, _2..., якщо такий файл уже існує."""
    if not path.exists():
        return path
    counter = 1
    while True:
        candidate = path.with_name(f"{path.stem}_{counter}{path.suffix}")
        if not candidate.exists():
            return candidate
        counter += 1


def move_file(file: Path, root: Path, category: str) -> Path:
    """Переносить файл до root/category з нормалізованим іменем."""
    target_dir = root / category
    target_dir.mkdir(exist_ok=True)
    # Розширення лишаємо як є, разом із регістром
    new_name = normalize(file.stem) + file.suffix
    target = unique_path(target_dir / new_name)
    shutil.move(str(file), str(target))
    found_files[category].append(target.name)
    return target


def handle_image(file: Path, root: Path) -> None:
    move_file(file, root, "images")


def handle_video(file: Path, root: Path) -> None:
    move_file(file, root, "video")


def handle_document(file: Path, root: Path) -> None:
    move_file(file, root, "documents")


def handle_audio(file: Path, root: Path) -> None:
    move_file(file, root, "audio")


def handle_other(file: Path, root: Path) -> None:
    move_file(file, root, OTHER)


def handle_archive(file: Path, root: Path) -> None:
    """Розпаковує архів до root/archives/<ім'я_архіву> і видаляє оригінал."""
    archives_dir = root / "archives"
    archives_dir.mkdir(exist_ok=True)
    target_dir = unique_path(archives_dir / normalize(file.stem))
    target_dir.mkdir()

    ext = file.suffix.upper()
    try:
        if ext == ".GZ" and not file.stem.lower().endswith(".tar"):
            # Одиночний файл, стиснутий gzip
            with gzip.open(file, "rb") as src, open(
                target_dir / normalize(file.stem), "wb"
            ) as dst:
                shutil.copyfileobj(src, dst)
        else:
            formats = {".ZIP": "zip", ".TAR": "tar", ".GZ": "gztar"}
            shutil.unpack_archive(str(file), str(target_dir), formats[ext])
    except (shutil.ReadError, OSError, EOFError) as error:
        # Пошкоджений архів не розпаковуємо, а кладемо до other
        print(f"Не вдалося розпакувати {file.name}: {error}")
        shutil.rmtree(target_dir, ignore_errors=True)
        handle_other(file, root)
        return

    file.unlink()
    found_files["archives"].append(target_dir.name)


HANDLERS = {
    "images": handle_image,
    "video": handle_video,
    "documents": handle_document,
    "audio": handle_audio,
    "archives": handle_archive,
}


def sort_folder(folder: Path, root: Path) -> None:
    """Рекурсивно обходить каталог і розкладає файли за категоріями."""
    for item in list(folder.iterdir()):
        if item.is_dir():
            # Цільові каталоги в корені не чіпаємо
            if folder == root and item.name in TARGET_FOLDERS:
                continue
            sort_folder(item, root)
            # Після сортування порожні каталоги видаляємо
            if not any(item.iterdir()):
                item.rmdir()
            continue

        ext = item.suffix[1:].upper()
        category = EXT_TO_CATEGORY.get(ext)
        if category:
            known_extensions.add(ext)
            HANDLERS[category](item, root)
        else:
            if ext:
                unknown_extensions.add(ext)
            handle_other(item, root)


def print_report() -> None:
    for category in sorted(found_files):
        files = found_files[category]
        if files:
            print(f"{category} ({len(files)}): {', '.join(sorted(files))}")
    print("Відомі розширення:", ", ".join(sorted(known_extensions)) or "-")
    print("Невідомі розширення:", ", ".join(sorted(unknown_extensions)) or "-")


def main() -> None:
    if len(sys.argv) != 2:
        print("Використання: python sort.py <шлях_до_каталогу>")
        sys.exit(1)

    root = Path(sys.argv[1]).resolve()
    if not root.is_dir():
        print(f"Каталог не знайдено: {root}")
        sys.exit(1)

    sort_folder(root, root)
    print_report()


if __name__ == "__main__":
    main()
