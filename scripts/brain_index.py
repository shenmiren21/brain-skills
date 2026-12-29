"""Shared implementation for the two optional hooks. Uses only the standard library."""
import argparse
import json
import os
import stat
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile


def linked(path):
    # Path.is_junction() is only available starting with Python 3.12.
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    return (stat.S_ISLNK(info.st_mode) or
            bool(getattr(info, 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT))


def check_path(root):
    if linked(root):
        raise ValueError(f"Refusing linked brain directory: {root}")
    index = root / "index.md"
    if linked(index):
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
        dirs[:] = sorted(d for d in dirs if d != '.git' and not linked(Path(folder) / d)
                         and not (Path(folder) / d / '.git').exists())
        for name in sorted(files):
            path = Path(folder) / name
            if path == index or not name.lower().endswith(".md") or linked(path) or not path.is_file():
                continue
            with path.open(encoding="utf-8-sig") as note:
                title = next((line[2:].strip() for line in note if line.startswith("# ")), "")
                # Decode the rest too, before replacing a previously valid index.
                while note.read(65536):
                    pass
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


def workspace(event):
    paths = event.get('workspacePaths')
    if not isinstance(paths, list) or not paths or not all(
            isinstance(p, str) and Path(p).is_absolute() for p in paths):
        return None
    roots = {Path(p).resolve() for p in paths}
    raw = event.get('cwd')
    if not raw:
        return next(iter(roots)) if len(roots) == 1 else None
    if not isinstance(raw, str) or not Path(raw).is_absolute():
        return None
    cwd = Path(raw).resolve()
    if not cwd.is_dir():
        return None
    for folder in (cwd, *cwd.parents):
        if folder in roots:
            return folder
        if (folder / '.git').exists():
            break
    return None


def antigravity(event, action, budget):
    expected = 'SessionStart' if action == 'inject' else 'PostToolUse'
    if not isinstance(event, dict) or event.get('hookEventName') != expected or event.get('error'):
        return {}
    project = workspace(event)
    if project is None:
        return {}
    root = project / 'brain'
    if action == 'inject':
        text = inject(root, budget)
        return {'injectSteps': [{'systemMessage': {'systemMessage': text}}]} if text else {}
    tool = event.get('toolCall')
    if not isinstance(tool, dict) or tool.get('name') not in ('write_file', 'edit_file'):
        return {}
    args = tool.get('args')
    raw = args.get('Path') if isinstance(args, dict) else None
    if not isinstance(raw, str) or not Path(raw).is_absolute():
        return {}
    target = Path(raw).resolve()
    if (target.suffix.lower() == '.md' and target.is_relative_to(root)
            and target != root / 'index.md' and target.is_file()):
        rebuild(root)
    return {}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["inject", "rebuild"])
    parser.add_argument("brain", type=Path, nargs="?")
    parser.add_argument("--antigravity", action="store_true", help="Handle a JSON event on stdin")
    parser.add_argument("--max-chars", type=int, default=2400)
    args = parser.parse_args()
    if args.max_chars and args.max_chars < 128:
        parser.error("Use at least 128 characters or 0 for the full index")
    try:
        if args.antigravity:
            if args.brain is not None:
                parser.error('Host mode uses workspacePaths, omit the brain argument')
            event = json.loads(sys.stdin.buffer.read().decode('utf-8-sig'))
            result = antigravity(event, args.action, args.max_chars)
            sys.stdout.buffer.write(json.dumps(result, ensure_ascii=False).encode())
        elif args.action == "rebuild":
            rebuild(args.brain or Path('brain'))
        else:
            sys.stdout.buffer.write(inject(args.brain or Path('brain'), args.max_chars).encode())
    except (OSError, ValueError) as error:
        parser.error(str(error))
