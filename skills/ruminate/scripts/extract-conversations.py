#!/usr/bin/env python3
"""Extract user and assistant messages from conversation files (any tool).

Supports Claude, Codex, Antigravity, generic JSONL and tagged text exports.

Usage: extract-conversations.py <project-dir> <output-dir> [options]

Options:
  --batches N        Maximum batches per attribution group (default: 5)
  --from YYYY-MM-DD  Include conversations modified on or after this date
  --to YYYY-MM-DD    Include conversations modified on or before this date
  --min-size BYTES   Minimum file size in bytes (default: 0)

Date filters are composable:
  --from 2026-02-13 --to 2026-02-13   Exactly Feb 13
  --from 2026-02-13                    Feb 13 onwards
  --to 2026-02-13                      Up to and including Feb 13

Output:
  <output-dir>/sources.json — local provenance and extraction counts
  <output-dir>/000_<uuid>.txt  — extracted messages per conversation
  <output-dir>/batches/batch_0.txt ... batch_N.txt — file lists for each batch
"""

import argparse
import hashlib
import shutil
import tempfile
import threading
from collections import defaultdict, Counter
from contextlib import contextmanager
import json
import os
import re
import stat
import subprocess
import sys
from datetime import date, datetime
from pathlib import Path


def linked(path: Path) -> bool:
    # Path.is_junction() requires Python 3.12. Include junctions on 3.9+.
    return path.is_symlink() or bool(getattr(path.lstat(), "st_file_attributes", 0)
                                    & stat.FILE_ATTRIBUTE_REPARSE_POINT)


# Best-effort masking only. Extracted text and provenance remain private.
CREDENTIAL = re.compile(
    r'''(?ix)(["']?(?:\b(?:[a-z0-9]+[_-]){0,4}(?:api[_-]?key|token|password|passwd|secret|authorization)|密码|口令)["']?\s*[:=：]\s*|\bbearer\s+)[^\r\n]+''')
TOKEN = re.compile(r'\b(?:sk-|gh[pousr]_|github_pat_)[\w-]{12,}|://[^/\s@]+:[^/\s@]+@')


@contextmanager
def open_log(path, limit):
    if path.suffix.lower() != '.zstd':
        with path.open('rb') as stream:
            yield stream
        return
    if not shutil.which('zstd'):
        # Optional Python fallback for machines without the command line tool.
        try:
            import zstandard
        except ImportError:
            raise ValueError('Install zstd or the zstandard Python package') from None
        with tempfile.SpooledTemporaryFile(max_size=1024 * 1024) as decoded, path.open('rb') as src:
            frame = None
            try:
                while True:
                    chunk = src.read(1024)
                    if not chunk:
                        break
                    while chunk:
                        if frame is None or frame.eof:
                            frame = zstandard.ZstdDecompressor(max_window_size=64 * 1024 * 1024).decompressobj()
                        block = frame.decompress(chunk)
                        if decoded.tell() + len(block) > limit:
                            raise ValueError('Transcript exceeds --max-bytes')
                        decoded.write(block)
                        chunk = frame.unused_data
                if frame is None or not frame.eof:
                    raise ValueError('Incomplete compressed log')
            except zstandard.ZstdError as error:
                raise ValueError('Invalid compressed log') from error
            decoded.seek(0)
            yield decoded
        return
    with subprocess.Popen(['zstd', '-dc', str(path)], stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL) as proc:
        timer = threading.Timer(60, proc.kill)
        timer.start()
        try:
            yield proc.stdout
            if proc.wait():
                raise ValueError('Compressed log failed or timed out')
        finally:
            timer.cancel()
            if proc.poll() is None:
                proc.kill()


def records(path, limit, digest):
    # Bound the decompressed size too, including a single unterminated line.
    with open_log(path, limit) as stream:
        first = True
        while True:
            raw = stream.readline(limit + 1)
            if not raw:
                return
            limit -= len(raw)
            if limit < 0:
                raise ValueError('Transcript exceeds --max-bytes')
            digest.update(raw)
            yield raw.decode('utf-8-sig' if first else 'utf-8')
            first = False


def messages(path, lines, counts, sessions):
    if path.suffix.lower() in ('.md', '.txt'):
        role, body = None, []
        for line in lines:
            tag = re.match(r'^(?:\[(USER|ASSISTANT)\]:?|(用户|助手)[:：])\s*', line)
            if tag:
                if role:
                    yield role, ''.join(body)
                role = tag[1] or ('USER' if tag[2] == '用户' else 'ASSISTANT')
                body = [line[tag.end():]]
            elif role:
                body.append(line)
        if role:
            yield role, ''.join(body)
        return
    for line in lines:
        try:
            d = json.loads(line)
        except ValueError:
            counts['malformed'] += 1
            continue
        if not isinstance(d, dict) or d.get('isMeta'):
            counts['filtered'] += 1
            continue
        payload = d.get('payload')
        session = d.get('sessionId') or d.get('session_id')
        if d.get('type') == 'session_meta' and isinstance(payload, dict):
            session = payload.get('id')
        if isinstance(session, str) and session.strip():
            sessions.add(hashlib.sha256(session.encode()).hexdigest())
        if isinstance(payload, dict) and payload.get('type') == 'message':
            role, content = payload.get('role'), payload.get('content')
        elif d.get('role') in ('user', 'assistant'):
            role, content = d['role'], d.get('content')
        elif isinstance(d.get('message'), dict):
            role, content = d.get('type'), d['message'].get('content')
        else:
            src = str(d.get('source', ''))
            role = 'user' if 'USER' in src else 'assistant' if 'MODEL' in src else None
            content = d.get('content')
        if isinstance(content, list):
            content = '\n'.join(c['text'] for c in content if isinstance(c, dict)
                                and c.get('type') in ('input_text', 'output_text', 'text')
                                and isinstance(c.get('text'), str))
        if role in ('user', 'assistant') and isinstance(content, str):
            yield role.upper(), content
        else:
            counts['filtered'] += 1


def extract(path, dest, limit, counts):
    digest = hashlib.sha256()
    lines = records(path, limit, digest)
    sessions = set()
    written = False
    with dest.open('w', encoding='utf8') as out:
        for role, body in messages(path, lines, counts, sessions):
            text = body.strip()
            if not text or (text.startswith('<system-reminder>') and text.endswith('</system-reminder>')):
                counts['filtered'] += 1
                continue
            if any(marker in text for marker in (':', '=', '：')) or 'bearer' in text.lower():
                text, n = CREDENTIAL.subn(r'\1[REDACTED]', text)
                counts['redactions'] += n
            if any(marker in text for marker in ('sk-', 'gh', '://')):
                text, n = TOKEN.subn('[REDACTED]', text)
                counts['redactions'] += n
            cutoff = 3000 if role == 'USER' else 800
            if len(text) > cutoff:
                counts['truncated'] += 1
                text = text[:cutoff] + ' [TRUNCATED]'
            if written:
                out.write('\n\n')
            out.write(f'[{role}]: {text}')
            written = True
            counts['messages'] += 1
    if not written:
        dest.unlink()
        return None
    return digest.hexdigest(), sorted(sessions)


def publish(files, output, args, counts):
    groups = defaultdict(list)
    sources = []
    with tempfile.TemporaryDirectory(dir=output.parent) as temp:
        stage = Path(temp) / 'result'
        stage.mkdir(mode=0o700)
        for idx, (path, root) in enumerate(files):
            stem = path.with_suffix('').stem if path.suffix.lower() == '.zstd' else path.stem
            dest = stage / f'{idx:03d}_{stem}.txt'
            if any(c in str(output / dest.name) for c in '\r\n'):
                raise ValueError('Line break in manifest path')
            result = extract(path, dest, args.max_bytes, counts)
            if not result:
                continue
            digest, sessions = result
            rel = path.relative_to(root)
            project = None
            attribution = 'selected'
            if args.project_dir == 'auto':
                if root == (Path.home() / '.claude/projects').resolve() and len(rel.parts) > 1:
                    project = rel.parts[0]
                attribution = 'candidate' if project else 'unknown'
            if len(sessions) > 1:
                attribution, project = 'unknown', None
            group = (attribution, project)
            groups[group].append(str(output / dest.name))
            sources.append(dict(output=dest.name, source=str(path), project=project,
                                attribution=attribution, digest=digest, sessions=sessions))
        # Do not count repeated exports as independent evidence. Keep all files
        # so that a later export with additional corrections is still readable.
        seen = set()
        for item in sources:
            identity = tuple(item['sessions']) or (item['digest'],)
            key = (item['attribution'], item['project'], identity)
            item['repeat'] = key in seen
            seen.add(key)
        batches = stage / 'batches'
        batches.mkdir()
        batch = 0
        for entries in groups.values():
            size = (len(entries) + args.batches - 1) // args.batches
            for start in range(0, len(entries), size):
                (batches / f'batch_{batch}.txt').write_text(
                    '\n'.join(entries[start:start+size]) + '\n', encoding='utf8')
                batch += 1
        (stage / 'sources.json').write_text(json.dumps(dict(counts=counts, sources=sources),
                                                       ensure_ascii=False, indent=2), encoding='utf8')
        # Windows cannot replace an empty directory. Never remove a nonempty one.
        existing = output.exists()
        if existing:
            output.rmdir()
        try:
            stage.rename(output)
        except BaseException:
            if existing:
                output.mkdir(exist_ok=True)
            raise


def file_mod_date(fpath: str) -> date:
    """Return the modification date of a file."""
    return datetime.fromtimestamp(os.path.getmtime(fpath)).date()


def main():
    parser = argparse.ArgumentParser(
        description="Extract messages from conversation files (Claude Code JSONL, generic role/content JSONL, or md/txt transcripts)."
    )
    parser.add_argument("project_dir",
                        help="Transcript directory or auto for all supported tools")
    parser.add_argument("output_dir", help="Directory to write extracted conversations")
    parser.add_argument("--batches", type=int, default=5, help="Maximum batches per attribution group (default: 5)")
    parser.add_argument("--from", dest="from_date", type=date.fromisoformat,
                        help="Include conversations modified on or after this date (YYYY-MM-DD)")
    parser.add_argument("--to", dest="to_date", type=date.fromisoformat,
                        help="Include conversations modified on or before this date (YYYY-MM-DD)")
    parser.add_argument("--min-size", type=int, default=0,
                        help="Minimum file size in bytes (default: 0)")

    parser.add_argument('--max-bytes', type=int, default=64 * 1024 * 1024,
                        help='Maximum decompressed bytes per file (default 64 MiB)')
    args = parser.parse_args()
    if args.max_bytes < 1:
        parser.error('Require positive --max-bytes')

    if args.batches < 1 or args.min_size < 0:
        parser.error("Require positive batches and non-negative min-size")
    if args.from_date and args.to_date and args.from_date > args.to_date:
        parser.error("--from must not exceed --to")

    output = Path(args.output_dir).expanduser()
    if output.is_symlink() or (output.exists() and linked(output)):
        parser.error('Choose a regular output directory')
    output = output.resolve()
    if args.project_dir == "auto":
        roots = [Path.home() / name for name in (
            ".claude/projects", ".codex/sessions", ".dsh/sessions",
            ".gemini/antigravity/brain", ".gemini/antigravity-ide/brain",
        )]
    else:
        roots = [Path(args.project_dir).expanduser()]
        if not roots[0].is_dir() or linked(roots[0]):
            parser.error("Choose an existing transcript directory, not a link or junction")

    if any(output == r.resolve() or r.resolve() in output.parents for r in roots):
        parser.error('Output must be outside the source')
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists() and (not output.is_dir() or any(output.iterdir())):
        parser.error("Use a new empty output directory to avoid mixing runs")

    def fail(error):
        raise error

    # Include hidden Antigravity logs without descending into linked projects.
    candidates = {}
    counts = Counter(messages=0, filtered=0, truncated=0, redactions=0, malformed=0, excluded_files=0)
    for root in roots:
        if not root.is_dir() or linked(root):
            continue
        root = root.resolve(strict=True)
        for directory, dirs, names in os.walk(root, onerror=fail):
            current = Path(directory)
            dirs[:] = [d for d in dirs if d != '.git' and not linked(current / d)
                       and not (current / d / '.git').exists()]
            for name in names:
                if name.lower().endswith((".jsonl", ".jsonl.zstd")) or (
                        current == root and args.project_dir != "auto"
                        and name.lower().endswith((".md", ".txt"))):
                    candidates[current / name] = root

    files = []
    for path, root in candidates.items():
        if linked(path) or not path.is_file() or path.stat().st_size < args.min_size:
            continue
        modified = file_mod_date(str(path))
        if args.from_date and modified < args.from_date:
            continue
        if args.to_date and modified > args.to_date:
            continue
        files.append((path, root))
    files.sort(key=lambda pair: (-pair[0].stat().st_mtime_ns, pair[0]))
    counts['excluded_files'] = len(candidates) - len(files)
    publish(files, output, args, counts)
    print(json.dumps(counts), file=sys.stderr)
    print(output)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    try:
        main()
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        sys.exit(f"Extraction failed: {error}")
