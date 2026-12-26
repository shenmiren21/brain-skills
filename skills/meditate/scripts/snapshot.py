"""Build a complete UTF-8 snapshot; never replace a valid file on failure."""
import argparse
import os
from pathlib import Path
from tempfile import NamedTemporaryFile


def snapshot(root, output):
    root = root.resolve(strict=True)
    if not root.is_dir():
        raise NotADirectoryError(root)
    if output.is_symlink() or output.resolve().is_relative_to(root):
        raise ValueError("choose an output outside the input tree")
    def fail(error):
        raise error

    count = 0
    tmp = None
    try:
        with NamedTemporaryFile(mode="w", dir=output.parent, encoding="utf-8",
                                delete=False, newline="\n") as out:
            tmp = Path(out.name)
            for folder, dirs, files in os.walk(root, onerror=fail):
                dirs[:] = sorted(d for d in dirs if d not in ("node_modules", ".git")
                                 and not (Path(folder) / d).is_symlink())
                for name in sorted(files):
                    path = Path(folder) / name
                    if path.suffix != ".md" or path.is_symlink() or not path.is_file():
                        continue
                    body = path.read_text(encoding="utf-8-sig")
                    if body.strip():
                        out.write(f"=== {path.relative_to(root).as_posix()} ===\n{body}\n\n")
                        count += 1
            if not count:
                raise ValueError("no non-empty Markdown found")
        os.replace(tmp, output)
    finally:
        if tmp:
            tmp.unlink(missing_ok=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        snapshot(args.root, args.output)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(args.output)
