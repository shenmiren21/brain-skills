"""Read-only three-way comparison for tracked skills. Only the cache is writable."""
import argparse
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
# cache name: repository, last imported commit, skill root, imported skill names
SOURCES = {
    "brainmaxxing": ("poteto/brainmaxxing", "ec4d8e43dee639d6f5d94aed3ca16af7b298ecfc",
                     ".agents/skills", "brain meditate plan reflect review ruminate"),
    "how": ("poteto/how", "b1ef42969ea7a2bb50aa26c2480274828a0385e7",
            "skills", "how"),
    "ibelick-skills": ("ibelick/skills", "301548b627b2415413756e85203f1cd1d47b77b4",
                       "skills", "extract-taste create-design-md"),
    "cursor-plugins": ("cursor/plugins", "3f7f415a493a0d5d42c8a178469f0146e8e7f6a1",
                       "pstack/skills", "create-verification-skill maintain-verification-skill blast-radius tdd why")
}
LICENSES = {"why": "pstack/LICENSE", "create-design-md": "LICENSE", "tdd": "pstack/LICENSE", "blast-radius": "pstack/LICENSE"}


PRINCIPLES = (
    "fix-root-causes", "prove-it-works", "make-operations-idempotent",
    "boundary-discipline", "subtract-before-you-add", "guard-the-context-window",
)


def compare_extras(folder, base, head, cache):
    if cache == "brainmaxxing":
        paths = [f"brain/principles/{name}.md" for name in PRINCIPLES] + ["LICENSE"]
    elif cache == "cursor-plugins":
        targets = {"architect": "plan", "correct": "reflect", "interrogate": "review"}
        paths = [f"pstack/skills/{skill}/SKILL.md" for skill in targets]
    else:
        return
    for path in paths:
        before = git(folder, "show", f"{base}:{path}")
        names = git(folder, "ls-tree", "-r", "--name-only", head, "--", path)
        after = git(folder, "show", f"{head}:{path}") if names.strip() else None
        if cache == "cursor-plugins":
            if before != after:
                target = targets[Path(path).parent.name]
                print(f"参考来源变化，复核 {target}  {path}")
            continue
        target = "brain/principles/LICENSE" if path == "LICENSE" else path
        file = ROOT / target
        local = file.read_bytes() if file.is_file() else None
        print(classify(*map(normalized, (before, local, after))), target)


def git(folder, *args):
    return subprocess.check_output(["git", "-C", str(folder), *args])


def upstream(folder, rev, prefix, name):
    path = f"{prefix}/{name}/"
    targets = [path]
    if name in LICENSES:
        targets.append(LICENSES[name])
    entries = git(folder, "ls-tree", "-rz", "--name-only", rev, "--", *targets)
    result = {}
    for file in entries.decode().split("\0"):
        if file:
            key = file[len(path):] if file.startswith(path) else "LICENSE"
            result[key] = git(folder, "show", f"{rev}:{file}")
    return result


def classify(base, local, remote):
    if local == remote:
        return "一致"
    if base == remote:
        return "本地适配"
    if base == local:
        return "上游变更"
    return "双方改动，需复核"


def normalized(data):
    return data.replace(b"\r\n", b"\n") if data and b"\0" not in data else data


def compare(folder, baseline, current, prefix, name):
    base = upstream(folder, baseline, prefix, name)
    new = upstream(folder, current, prefix, name)
    root = ROOT / "skills" / name
    local = {file.relative_to(root).as_posix(): file.read_bytes()
             for file in root.rglob("*") if file.is_file() and not file.is_symlink()
             and "__pycache__" not in file.parts}
    if "SKILL.md" not in base or "SKILL.md" not in local:
        raise ValueError(f"{name}: missing baseline or local skill")
    changes = 0
    for key in sorted(set(base) | set(local) | set(new)):
        status = classify(*(normalized(tree.get(key)) for tree in (base, local, new)))
        if status != "一致":
            changes += 1
            print(f"{status}  {name}/{key}")
    if not changes:
        print(f"一致  {name}")


def run(cache, source, offline):
    repo, base, prefix, names = source
    folder = ROOT / ".upstream-cache" / cache
    url = "https://github.com/" + repo
    if not offline:
        folder.mkdir(parents=True, exist_ok=True)
        if not (folder / ".git").is_dir():
            if any(folder.iterdir()):
                raise ValueError(f"unexpected non-empty cache: {folder}")
            git(folder, "init", "-q")
        git(folder, "fetch", "--depth=1", "--no-tags", url, "HEAD")
        head = git(folder, "rev-parse", "FETCH_HEAD").decode().strip()
        git(folder, "update-ref", "refs/brain-skills/latest", head)
        git(folder, "fetch", "--depth=1", "--no-tags", url, base)
        git(folder, "update-ref", "refs/brain-skills/base", base)
    if not (folder / ".git").is_dir():
        raise ValueError(f"missing cache: {folder}")
    head = git(folder, "rev-parse", "--verify", "refs/brain-skills/latest").decode().strip()
    print(f"{repo}  {base[:10]} -> {head[:10]}")
    compare_extras(folder, base, head, cache)
    for name in names.split():
        compare(folder, base, head, prefix, name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true", help="reuse previously fetched refs")
    args = parser.parse_args()
    errors = 0
    for cache, source in SOURCES.items():
        try:
            run(cache, source, args.offline)
        except (OSError, ValueError, subprocess.CalledProcessError) as exc:
            print(f"{cache}: {exc}", file=sys.stderr)
            errors += 1
    sys.exit(bool(errors))
