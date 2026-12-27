"""Build a UTF-8 Markdown snapshot without replacing a prior one on failure."""
import argparse
import os
from pathlib import Path
from tempfile import NamedTemporaryFile


def snapshot(source: Path, output: Path):
    source = source.resolve(strict=True)
    if not source.is_dir():
        raise NotADirectoryError(source)
    if source in output.resolve().parents or output.is_symlink():
        raise ValueError("Choose a regular output path outside the source directory")

    def fail(error):
        raise error

    count = 0
    stream = NamedTemporaryFile(dir=output.parent, mode="w", encoding="utf-8",
                            newline="\n", delete=False)
    temporary = Path(stream.name)
    try:
        with stream:
            for directory, dirs, names in os.walk(source, onerror=fail):
                dirs[:] = sorted(d for d in dirs if d not in {"node_modules", ".git"})
                for name in sorted(names):
                    path = Path(directory) / name
                    if not name.endswith(".md") or path.is_symlink():
                        continue
                    body = path.read_text(encoding="utf-8-sig")
                    stream.write(f"=== {source.name}/{path.relative_to(source).as_posix()} ===\n{body}\n\n")
                    count += 1
            if not count:
                raise ValueError("No Markdown files found")
        os.replace(temporary, output)
    finally:
        temporary.unlink(missing_ok=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        snapshot(args.source, args.output)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(args.output)
