#!/usr/bin/env python3
"""Extract user and assistant messages from conversation files (any tool).

Supports Claude, Codex, Antigravity, generic JSONL and tagged text exports.

Usage: extract-conversations.py <project-dir> <output-dir> [options]

Options:
  --batches N        Number of batch manifests to create (default: 5)
  --from YYYY-MM-DD  Include conversations modified on or after this date
  --to YYYY-MM-DD    Include conversations modified on or before this date
  --min-size BYTES   Minimum file size in bytes (default: 500)

Date filters are composable:
  --from 2026-02-13 --to 2026-02-13   Exactly Feb 13
  --from 2026-02-13                    Feb 13 onwards
  --to 2026-02-13                      Up to and including Feb 13

Output:
  <output-dir>/000_<uuid>.txt  — extracted messages per conversation
  <output-dir>/batches/batch_0.txt ... batch_N.txt — file lists for each batch
"""

import argparse
import io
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


def extract_messages(fpath: str) -> list[str]:
    """Extract user and assistant text messages from a conversation file."""
    messages = []
    path = Path(fpath)
    if path.suffix.lower() in (".md", ".txt"):
        text = path.read_text(encoding="utf-8-sig")
        parts = re.split(r"(?m)^(?:\[(USER|ASSISTANT)\]|(用户|助手)[:：])\s*", text)
        # parts: [pre, tag1, tag2, body, tag1, tag2, body, ...]
        for i in range(1, len(parts) - 2, 3):
            tag = parts[i] or ("USER" if parts[i+1] == "用户" else "ASSISTANT")
            body = (parts[i+2] or "").strip()
            if len(body) > 10:
                messages.append(f"[{tag}]: {body[:3000 if tag=='USER' else 800]}")
        return messages
    if path.suffix.lower() == ".zstd":
        raw = subprocess.run(["zstd", "-dc", fpath], capture_output=True, timeout=60, check=True)
        stream = io.StringIO(raw.stdout.decode("utf-8-sig"))
    else:
        stream = path.open(encoding="utf-8-sig")
    with stream as f:
        for line in f:
            try:
                d = json.loads(line)
            except (json.JSONDecodeError, ValueError):
                continue

            # Codex rollout: {"type":"response_item","payload":{"type":"message","role":...,"content":[{"type":"output_text"/"input_text","text":...}]}}
            if not isinstance(d, dict):
                continue
            payload = d.get("payload") if isinstance(d.get("payload"), dict) else {}
            if payload.get("type") == "message" and payload.get("role") in ("user", "assistant"):
                content = payload.get("content")
                if not isinstance(content, list):
                    continue
                texts = [c.get("text", "") for c in content
                         if isinstance(c, dict) and c.get("type") in ("input_text", "output_text", "text")]
                t = "\n".join(x for x in texts if isinstance(x, str)).strip()
                if len(t) > 10:
                    tag = "USER" if payload["role"] == "user" else "ASSISTANT"
                    messages.append(f"[{tag}]: {t[:3000 if tag=='USER' else 800]}")
                continue
            # Antigravity transcript: {"source": "USER_EXPLICIT"/"MODEL", "content": "...", ...}
            src = str(d.get("source", ""))
            if src and isinstance(d.get("content"), str):
                t = d["content"].strip()
                if len(t) > 10 and ("USER" in src or "MODEL" in src):
                    tag = "USER" if "USER" in src else "ASSISTANT"
                    messages.append(f"[{tag}]: {t[:3000 if tag=='USER' else 800]}")
                continue
            #  JSONL: {"role": ..., "content": ...}
            if d.get("role") in ("user", "assistant") and isinstance(d.get("content"), str):
                t = d["content"].strip()
                if len(t) > 10:
                    tag = "USER" if d["role"] == "user" else "ASSISTANT"
                    messages.append(f"[{tag}]: {t[:3000 if tag=='USER' else 800]}")
                continue
            msg_type = d.get("type", "")
            msg = d.get("message", {})
            if not isinstance(msg, dict):
                continue

            content = msg.get("content", "")
            texts = []
            if isinstance(content, str):
                texts.append(content)
            elif isinstance(content, list):
                for c in content:
                    if isinstance(c, dict) and c.get("type") == "text":
                        texts.append(c.get("text", ""))

            for t in texts:
                if not isinstance(t, str):
                    continue
                clean = t.strip()
                if not clean or len(clean) <= 10:
                    continue
                # Skip system-reminder-only messages
                if clean.startswith("<system-reminder>") and clean.endswith("</system-reminder>"):
                    continue

                if msg_type == "user" and not d.get("isMeta"):
                    messages.append(f"[USER]: {t[:3000]}")
                elif msg_type == "assistant":
                    messages.append(f"[ASSISTANT]: {t[:800]}")

    return messages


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
    parser.add_argument("--batches", type=int, default=5, help="Number of batch manifests (default: 5)")
    parser.add_argument("--from", dest="from_date", type=date.fromisoformat,
                        help="Include conversations modified on or after this date (YYYY-MM-DD)")
    parser.add_argument("--to", dest="to_date", type=date.fromisoformat,
                        help="Include conversations modified on or before this date (YYYY-MM-DD)")
    parser.add_argument("--min-size", type=int, default=500,
                        help="Minimum file size in bytes (default: 500)")

    args = parser.parse_args()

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

    output.mkdir(parents=True, exist_ok=True)
    if any(output.iterdir()):
        parser.error("Use a new empty output directory to avoid mixing runs")

    def fail(error):
        raise error

    # Include hidden Antigravity logs without descending into linked projects.
    candidates = set()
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
                    candidates.add(current / name)

    files = []
    for path in sorted(candidates):
        if linked(path) or not path.is_file() or path.stat().st_size < args.min_size:
            continue
        modified = file_mod_date(str(path))
        if args.from_date and modified < args.from_date:
            continue
        if args.to_date and modified > args.to_date:
            continue
        files.append(str(path.resolve()))
    files = list(dict.fromkeys(files))
    files.sort(key=os.path.getmtime, reverse=True)

    date_desc = ""
    if args.from_date and args.to_date:
        date_desc = f" (from {args.from_date} to {args.to_date})"
    elif args.from_date:
        date_desc = f" (from {args.from_date})"
    elif args.to_date:
        date_desc = f" (to {args.to_date})"
    print(f"Found {len(files)} candidate conversations{date_desc}", file=sys.stderr)

    # Extract messages
    extracted = []
    for idx, fpath in enumerate(files):
        path = Path(fpath)
        fname = path.with_suffix("").stem if path.suffix.lower() == ".zstd" else path.stem
        out_path = output / f"{idx:03d}_{fname}.txt"
        messages = extract_messages(fpath)
        if messages:
            with open(out_path, "w", encoding="utf-8") as out:
                out.write("\n\n".join(messages))
            extracted.append(str(out_path))

    print(f"Extracted {len(extracted)} conversations with content", file=sys.stderr)

    # Create batch manifests
    batch_dir = output / "batches"
    os.makedirs(batch_dir, exist_ok=True)
    batch_size = max(1, (len(extracted) + args.batches - 1) // args.batches)

    for b in range(min(args.batches, len(extracted))):
        batch_files = extracted[b * batch_size : (b + 1) * batch_size]
        if not batch_files:
            continue
        manifest = batch_dir / f"batch_{b}.txt"
        with open(manifest, "w", encoding="utf-8") as mf:
            mf.write("\n".join(batch_files) + "\n")
        print(f"Batch {b}: {len(batch_files)} conversations", file=sys.stderr)

    # Print output dir for the caller
    print(output)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    try:
        main()
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        sys.exit(f"Extraction failed: {error}")
