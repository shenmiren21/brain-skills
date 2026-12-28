---
name: ruminate
description: "Mine past agent conversations for uncaptured patterns, corrections, and knowledge. Cross-references with existing brain content. Triggers: \"ruminate\", \"mine my history\". 挖掘历史会话。"
---

# Ruminate

Mine only the selected history. Count independent sessions per project, collapse retries and duplicate exports, and report uncertain attribution separately. For repeated corrections propose the earliest check and evidence. Never promote one project’s conventions to another. Keep shared skill edits and bulk rewrites on a tested branch. Require explicit approval for global replacement, irreversible deletion or publication.

Mine conversation history for brain-worthy knowledge that was never captured. Complements `reflect` (current session) and `meditate` (brain vault audit) by looking at the full archive of past conversations.

## Process

### 1. Read the brain

Read the active project's brain/index.md and relevant linked notes. If absent,
start with an empty topic list. No other skill is required. Keep project-specific
findings scoped to their source project.

### 2. Locate conversations

Use the requested transcript directory as SOURCE. Use auto only for an
explicit cross-project search. If scope is unclear, confirm it before extraction.

One skill set, many tools: history is scattered across tool dirs.
Pass `auto` to the extraction script to probe this machine and mine
all of them; formats are auto-detected:
- Claude Code: `~/.claude/projects/<project>/*.jsonl`
- Codex: `~/.codex/sessions/YYYY/MM/DD/rollout-*.jsonl`
- dsh: `~/.dsh/sessions/<project>/<session>/session.vN.jsonl.zstd` (needs zstd)
- Antigravity: `~/.gemini/antigravity/brain/<session>/.system_generated/logs/transcript.jsonl`
- Generic `{"role","content"}` JSONL and md/txt transcripts also work
Pass a directory path instead of `auto` to mine one location only.

Mined content may contain secrets: keep it local, never publish it.

### 3. Extract conversations

Resolve SKILL_DIR from this loaded SKILL.md, independent of the working
directory. Create a new empty OUT_DIR via Python tempfile.mkdtemp(). Substitute
absolute paths below (Python 3.9+, Windows: py -3). Stop on extraction failure.

```bash
python3 "$SKILL_DIR/scripts/extract-conversations.py" "$SOURCE" "$OUT_DIR" --batches N
```

Choose N based on the number of conversations found: ~1 batch per 20 conversations, minimum 2, maximum 10.

### 4. Spawn analysis team

Use only manifests actually produced. If none exist, report no matches and clean up. Spawn one analysis agent per manifest in parallel if the tool supports subagents; otherwise process batches sequentially. Do not hardcode model IDs; use the current session model.

Each agent's prompt should include:

- The batch manifest path (`$OUT_DIR/batches/batch_N.txt`)
- The output path (`$OUT_DIR/findings_N.md`)
- The list of topics **already captured** in the brain (compiled from step 1) — so agents skip known knowledge
- Instructions to extract from each conversation:
  - **User corrections**: times the user corrected the assistant's approach, code, or understanding
  - **Recurring preferences**: things the user explicitly asked for or pushed back on repeatedly
  - **Technical learnings**: codebase-specific knowledge, gotchas, patterns discovered
  - **Workflow patterns**: how the user prefers to work
  - **Frustrations**: friction points, wasted effort, things that went wrong
  - **Skills wished for**: capabilities the user expressed wanting

Agents write structured findings to their output files.

### 5. Synthesize

After all agents complete, read all findings files. Cross-reference with existing brain content. Deduplicate across batches.

**Filter by frequency and impact.** Most findings won't be worth adding. Apply these filters before presenting:

- **Frequency**: Did this come up in multiple conversations, or was the user correcting the same mistake repeatedly? One-off corrections are usually not worth a brain entry — the brain should capture *patterns*, not incidents.
- **Factual accuracy**: Is something in the brain now wrong? These are always worth fixing regardless of frequency.
- **Impact**: Would failing to capture this cause repeated wasted effort in future sessions?

**Discard aggressively.** It's better to present 3 high-signal findings than 9 that include noise.

### 6. Present and apply

Present findings to the user in a table with columns: finding, frequency/evidence, and proposed action. Be honest about which findings are one-offs vs. recurring patterns — let the user decide what's worth adding.

**Route skill-specific learnings.** Check if any findings are about how a specific skill should work — its process, prompts, edge cases, or troubleshooting. Propose a source patch for approval. Read the skill first to avoid duplicating or contradicting existing content.

Apply only the changes the user approves. Follow brain writing conventions:

- One topic per file, organized in directories
- Use `[[wikilinks]]` to connect related notes
- Update `brain/index.md` after all changes
- Default to updating existing notes over creating new ones

### 7. Clean up

On every exit remove only the temporary directory created for this run. Never remove the source directory.

## Guidelines

- **Filter aggressively.** Most conversations will have low signal — automated tasks, trivial exchanges, already-captured knowledge. Only surface what's genuinely new and impactful.
- **Prefer reduction.** If a finding is a special case of an existing brain principle, update the existing note rather than creating a new one.
- **Quote the user.** When a finding stems from a direct user correction, include the user's words — they carry the most signal about what matters.
- **Shut down agents** when analysis is complete. Don't leave them idle.
