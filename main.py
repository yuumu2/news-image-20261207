"""Author: yuumu2 / Mei build lane."""

import os
from pathlib import Path
from shutil import copyfile


def main():
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    output_dir.mkdir(parents=True, exist_ok=True)
    copyfile(Path(__file__).resolve().with_name("entry_image.jpg"), output_dir / "entry.png")


if __name__ == "__main__":
    main()
