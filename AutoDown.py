from pathlib import Path
import shutil


DOWNLOADS_DIR = Path(r"C:\Users\산성최속\Downloads")

EXTENSION_TO_FOLDER = {
    ".jpg": "images",
    ".jpeg": "images",
    ".csv": "data",
    ".xlsx": "data",
    ".txt": "docs",
    ".doc": "docs",
    ".pdf": "docs",
    ".zip": "archive",
}


def main() -> None:
    if not DOWNLOADS_DIR.is_dir():
        raise FileNotFoundError(f"다운로드 폴더를 찾을 수 없습니다: {DOWNLOADS_DIR}")

    destination_dirs = {
        folder_name: DOWNLOADS_DIR / folder_name
        for folder_name in set(EXTENSION_TO_FOLDER.values())
    }
    for destination_dir in destination_dirs.values():
        destination_dir.mkdir(exist_ok=True)

    moved_count = 0
    for source_path in DOWNLOADS_DIR.iterdir():
        if not source_path.is_file():
            continue

        folder_name = EXTENSION_TO_FOLDER.get(source_path.suffix.lower())
        if folder_name is None:
            continue

        destination_dir = destination_dirs[folder_name]
        destination_path = destination_dir / source_path.name
        duplicate_number = 1
        while destination_path.exists():
            destination_path = destination_dir / (
                f"{source_path.stem} ({duplicate_number}){source_path.suffix}"
            )
            duplicate_number += 1

        shutil.move(str(source_path), str(destination_path))
        print(f"이동 완료: {source_path.name} -> {destination_path}")
        moved_count += 1

    print(f"정리 완료: {moved_count}개 파일을 이동했습니다.")


if __name__ == "__main__":
    main()
