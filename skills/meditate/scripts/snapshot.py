"""Build a UTF-8 Markdown snapshot without replacing a prior one on failure."""
import argparse
import os
import stat
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile


def linked(path: Path) -> bool:
    # Path.is_junction() requires Python 3.12. Include junctions on 3.9+.
    return path.is_symlink() or bool(getattr(path.lstat(), "st_file_attributes", 0)
                                    & stat.FILE_ATTRIBUTE_REPARSE_POINT)


def snapshot(source: Path, output: Path):
    source = source.expanduser()
    if source.exists() and linked(source):
        raise ValueError('Choose the real source directory, not a link or junction')
    source = source.resolve(strict=True)
    if not source.is_dir():
        raise NotADirectoryError(source)
    if (source in output.resolve().parents or output.is_symlink()
            or (output.exists() and not output.is_file())):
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
                # Older Python versions may follow Windows junctions in os.walk.
                dirs[:] = sorted(d for d in dirs if d not in {"node_modules", ".git"}
                                 and not linked(Path(directory) / d)
                                 and not (Path(directory) / d / '.git').exists())
                for name in sorted(names):
                    path = Path(directory) / name
                    if path.suffix.lower() != ".md" or linked(path) or not path.is_file():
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
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        args.output = args.output.expanduser()
        snapshot(args.source, args.output)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(args.output)
