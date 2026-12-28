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
import json
import os
import sys
from pathlib import Path
from datetime import date, datetime


def extract_messages(fpath: str) -> list[str]:
    """Extract user and assistant text messages from a conversation file."""
    messages = []
    if fpath.endswith(".zstd"):
        import subprocess, tempfile
        try:
            raw = subprocess.run(["zstd", "-dc", fpath], capture_output=True, timeout=60)
            if raw.returncode != 0:
                return messages
            with tempfile.NamedTemporaryFile("wb", suffix=".jsonl", delete=False) as tf:
                tf.write(raw.stdout); tmp = tf.name
            try:
                return extract_messages(tmp)
            finally:
                os.unlink(tmp)
        except (FileNotFoundError, subprocess.TimeoutExpired):
            print(f" {fpath}： zstd ", file=sys.stderr)
            return messages
    if fpath.endswith((".md", ".txt")):
        import re
        text = open(fpath, encoding="utf-8-sig").read()
        parts = re.split(r"(?m)^(?:\[(USER|ASSISTANT)\]|(用户|助手)[:：])\s*", text)
        # parts: [pre, tag1, tag2, body, tag1, tag2, body, ...]
        for i in range(1, len(parts) - 2, 3):
            tag = parts[i] or ("USER" if parts[i+1] == "用户" else "ASSISTANT")
            body = (parts[i+2] or "").strip()
            if len(body) > 10:
                messages.append(f"[{tag}]: {body[:3000 if tag=='USER' else 800]}")
        return messages
    with open(fpath, encoding="utf-8-sig") as f:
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
                texts = [c.get("text", "") for c in (payload.get("content") or [])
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
    parser.add_argument("project_dir", nargs="?", default="auto",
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

    output = Path(args.output_dir).resolve()
    output.mkdir(parents=True, exist_ok=True)
    if any(output.iterdir()):
        parser.error("Use a new empty output directory to avoid mixing runs")

    if args.project_dir == "auto":
        roots = [Path.home() / name for name in (
            ".claude/projects", ".codex/sessions", ".dsh/sessions",
            ".gemini/antigravity/brain", ".gemini/antigravity-ide/brain",
        )]
    else:
        roots = [Path(args.project_dir).expanduser()]
        if not roots[0].is_dir():
            parser.error("Transcript directory does not exist")

    # Path.rglob includes Antigravity's hidden .system_generated directory.
    candidates = set()
    for root in roots:
        if not root.is_dir():
            continue
        for pattern in ("*.jsonl", "*.jsonl.zstd"):
            candidates.update(root.rglob(pattern))
        if args.project_dir != "auto":
            candidates.update(root.glob("*.md"))
            candidates.update(root.glob("*.txt"))

    files = []
    for path in sorted(candidates):
        if path.is_symlink() or not path.is_file() or path.stat().st_size < args.min_size:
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
        fname = os.path.splitext(os.path.basename(fpath).replace(".jsonl.zstd", ""))[0]
        out_path = f"{args.output_dir}/{idx:03d}_{fname}.txt"
        messages = extract_messages(fpath)
        if messages:
            with open(out_path, "w", encoding="utf-8") as out:
                out.write("\n\n".join(messages))
            extracted.append(out_path)

    print(f"Extracted {len(extracted)} conversations with content", file=sys.stderr)

    # Create batch manifests
    batch_dir = f"{args.output_dir}/batches"
    os.makedirs(batch_dir, exist_ok=True)
    batch_size = max(1, (len(extracted) + args.batches - 1) // args.batches)

    for b in range(args.batches):
        batch_files = extracted[b * batch_size : (b + 1) * batch_size]
        if not batch_files:
            continue
        manifest = f"{batch_dir}/batch_{b}.txt"
        with open(manifest, "w", encoding="utf-8") as mf:
            mf.write("\n".join(batch_files) + "\n")
        print(f"Batch {b}: {len(batch_files)} conversations", file=sys.stderr)

    # Print output dir for the caller
    print(args.output_dir)


if __name__ == "__main__":
    main()
