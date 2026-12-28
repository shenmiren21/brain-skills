"""Shared implementation for the two optional hooks. Uses only the standard library."""
import argparse
import os
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile


def check_path(root):
    if root.is_symlink() or getattr(root, "is_junction", lambda: False)():
        raise ValueError(f"Refusing linked brain directory: {root}")
    index = root / "index.md"
    if index.is_symlink():
        raise ValueError(f"Refusing linked index: {index}")
    return index


def rebuild(root):
    index = check_path(root)
    if not root.is_dir():
        return
    lines = ["# Brain Index", ""]

    def fail(error):
        raise error

    for folder, dirs, files in os.walk(root, onerror=fail):
        dirs[:] = sorted(d for d in dirs if not (Path(folder) / d).is_symlink()
                         and not getattr(Path(folder) / d, "is_junction", lambda: False)())
        for name in sorted(files):
            path = Path(folder) / name
            if path == index or not name.endswith(".md") or path.is_symlink():
                continue
            with path.open(encoding="utf-8-sig") as note:
                title = next((line[2:].strip() for line in note if line.startswith("# ")), "")
            entry = path.relative_to(root).as_posix()
            lines.append(f"- {entry}" + (f" — {title}" if title else ""))
    data = ("\n".join(lines) + "\n").encode()
    if index.exists() and index.read_bytes() == data:
        return
    tmp = NamedTemporaryFile(dir=root, delete=False)
    try:
        with tmp:
            tmp.write(data)
        os.replace(tmp.name, index)
    finally:
        Path(tmp.name).unlink(missing_ok=True)


def inject(root, budget):
    index = check_path(root)
    if not index.exists():
        return ""
    text = index.read_text(encoding="utf-8-sig")
    if not budget or len(text) <= budget:
        return text
    # Keep topic entry points first. Never cut a link in half.
    lines = text.splitlines(keepends=True)
    tail = "\n… See brain/index.md for the full list.\n"
    result = ""
    for line in sorted(lines, key=lambda s: not (
            s.startswith("# ") or "/index.md" in s or s.startswith("- principles.md"))):
        if len(result) + len(line) + len(tail) <= budget:
            result += line
    return result + tail


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["inject", "rebuild"])
    parser.add_argument("brain", type=Path, nargs="?", default=Path("brain"))
    parser.add_argument("--max-chars", type=int, default=2400)
    args = parser.parse_args()
    if args.max_chars and args.max_chars < 128:
        parser.error("Use at least 128 characters or 0 for the full index")
    try:
        if args.action == "rebuild":
            rebuild(args.brain)
        else:
            sys.stdout.buffer.write(inject(args.brain, args.max_chars).encode())
    except (OSError, ValueError) as error:
        parser.error(str(error))
