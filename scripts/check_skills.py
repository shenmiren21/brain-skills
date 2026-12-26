"""Validate this library's simple, one-line metadata format without dependencies."""
import json
from pathlib import Path
import re
import shutil
import sys

from upstream import ROOT, SOURCES, LICENSES, PRINCIPLES

MANUAL = {"why", "blast-radius", "tdd", "create-verification-skill", "maintain-verification-skill"}
REQUIRED = {
    "meditate": ["scripts/snapshot.py", "scripts/snapshot.sh"],
    "ruminate": ["scripts/extract-conversations.py"],
    "extract-taste": ["measure.mjs", "canvas/index.html", "canvas/canvas.js", "canvas/annotate.js"],
    "create-verification-skill": ["references/feature-map-example/README.md"],
}


def check(folder, readme):
    name = folder.name
    text = (folder / "SKILL.md").read_text(encoding="utf-8-sig")
    if not text.startswith("---\n") or "\n---\n" not in text[4:]:
        raise ValueError("missing YAML delimiters")
    header, body = text[4:].split("\n---\n", 1)
    fields = {}
    for line in header.splitlines():
        key, sep, value = line.partition(": ")
        if not sep or key in fields or key not in {"name", "description", "disable-model-invocation"}:
            raise ValueError(f"unsupported or duplicate metadata: {key}")
        fields[key] = value
    if fields.get("name") != name or not re.fullmatch("[a-z0-9]+(?:-[a-z0-9]+)*", name):
        raise ValueError("directory/name mismatch")
    description = json.loads(fields.get("description", '""'))
    if not isinstance(description, str) or not description.strip() or not body.strip():
        raise ValueError("missing description or body")
    if fields.get("disable-model-invocation", "false") != ("true" if name in MANUAL else "false"):
        raise ValueError("unexpected invocation mode")
    if readme.split("## 组成", 1)[-1].split("\n## ", 1)[0].count(f"| `{name}` |") != 1:
        raise ValueError("README entry missing or duplicated")
    required = set(REQUIRED.get(name, []))
    required.update(re.findall(r"`(references/[\w.-]+\.md)`", body))
    if name in LICENSES:
        required.add("LICENSE")
    for item in sorted(required):
        if not (folder / item).is_file():
            raise ValueError(f"missing {item}")


def check_principles(root):
    index = (root / "brain/principles.md").read_text(encoding="utf-8")
    links = re.findall(r"\[\[principles/([a-z0-9-]+)\]\]", index)
    for slug in (*PRINCIPLES, "encode-lessons-in-structure"):
        if links.count(slug) != 1:
            raise ValueError(f"principle missing or duplicated: {slug}")
    for slug in links:
        if not (root / "brain/principles" / (slug + ".md")).read_text(encoding="utf-8").strip():
            raise ValueError(f"empty principle: {slug}")
    if not (root / "brain/principles/LICENSE").is_file():
        raise ValueError("missing principles license")


def main():
    skills = ROOT / "skills"
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    expected = [n for source in SOURCES.values() for n in source[3].split()]
    actual = {p.name for p in skills.iterdir() if p.is_dir() and not p.name.startswith(".")}
    errors = []
    try:
        check_principles(ROOT)
    except (ValueError, OSError) as exc:
        errors.append(str(exc))
    if len(set(expected)) != len(expected) or set(expected) != actual:
        errors.append(f"check upstream mappings: {sorted(set(expected) ^ actual)}")
    for name in sorted(actual):
        try:
            check(skills / name, readme)
        except (OSError, ValueError) as exc:
            errors.append(f"{name}: {exc}")
    for issue in errors:
        print(issue, file=sys.stderr)
    for tool in ("git", "node"):
        if not shutil.which(tool):
            print(f"optional tool unavailable: {tool}")
    print(f"{len(actual)} skills, {len(errors)} errors")
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
