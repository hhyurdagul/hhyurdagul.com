+++
title = "Muninn — An Agent for Markdown Notes"
description = "A Rust LLM agent that searches and edits a Markdown vault from the terminal or over MCP, passing 19 of 20 benchmark tasks driven by a coding agent."
date = 2026-10-14
updated = 2026-12-08
weight = 4

[extra]
short_title = "Muninn"
card_description = "An LLM librarian for Markdown notes, from the terminal or inside a coding agent."
status = "Active development"
role = "Designer and developer"
repo_url = "https://github.com/hhyurdagul/muninn"
showcase = true
stack = ["Rust", "Tokio", "Ratatui", "MCP", "OpenAI-compatible APIs", "Anthropic API", "Markdown"]
metrics = [
  { value = "19 of 20", label = "benchmark tasks passed over MCP" },
  { value = "70 tests", label = "unit and end-to-end" },
  { value = "3 interfaces", label = "CLI, terminal chat and MCP server" },
]
screenshot = "images/projects/muninn-card.png"
screenshot_alt = "Muninn cover: 19 of 20 benchmark tasks passed, with linked Markdown notes and a terminal showing a pending edit."
+++

Muninn is an LLM agent that searches and edits a folder of Markdown notes, with
no separate database. One Rust core serves a CLI, a terminal chat and an MCP
server for Claude Code, Codex and other coding agents. I designed and built it;
my own coding agents use it to read and file notes in my vault.

## What I did

- Kept search to plain files: literal and regex matching with an any-word
  fallback, and no embedding index to build or keep in sync.
- Locked every path to the canonical vault root, rejecting `..`, absolute paths
  outside it, escaping symlinks and ignored paths; ignore settings live outside the vault.
- Journaled every write with its before and after content; `/undo` reverts only
  if the file still matches, otherwise it reports a conflict.
- Required approval for rules files and `MEMORY.md`, which agents load every
  session; capped memory at 3,000 characters for Claude Code's 4,096 limit.
- Wrote 70 tests, including end-to-end runs of the real binary against a
  scripted model server in a temporary vault.

{{ figure(src="/images/projects/muninn-running.png", alt="Muninn terminal interface showing its command list, keyboard shortcuts, notes panel, and message input", caption="The terminal interface on a demo vault, after setup.") }}

## Results and limits

- 19 of 20 benchmark tasks passed over MCP, driven by a coding agent on
  fixture vaults: retrieval, capture, conventions, archiving and refusals.
- The failure: asked to correct a logged result in a protected research vault,
  Muninn changed the original table row as well as adding an erratum.
- Over MCP, Muninn can require a later turn for approval, but cannot verify
  that the calling agent asked its user first.
- A local tool in active development, built from source until the first tagged
  release.

<details class="writeup">
<summary>Full write-up<small>Design decisions, tests, the benchmark and lessons</small></summary>

## What it does

- Searches, reads, and edits notes inside one pinned vault. It has no shell,
  web, move, or delete tool.
- Follows the vault's own rules: a shared `AGENTS.md` for every agent, plus an
  optional `MUNINN.md` for Muninn alone, both re-read on every turn.
- Shows changes as diffs when the rules require review: an approval dialog in
  the terminal, a prompt in the CLI, a pending diff over MCP.

## Design decisions

- **Plain files, plain search.** Search walks the vault with literal and regex
  matching, falling back to any-word matches. Without an embedding index, the
  notes stay editable by any other tool.
- **One filesystem boundary.** Every path is resolved against the canonical
  vault root: absolute paths outside it, `..`, symlinks that lead out, and
  ignored paths are rejected, and hidden paths cannot be written. Because
  ignore settings live outside the vault, the model cannot edit its own access
  limits.
- **Undo that respects later edits.** Each write is journaled with its before
  and after content. `/undo` restores the earlier version only if the file
  still matches what Muninn wrote, so it never overwrites a later edit.
- **Review where a mistake spreads.** Changes to the rules files and to
  `MEMORY.md` always need approval, because agents load them at the start of
  every session. The 3,000-character memory cap keeps it under Claude Code's
  4,096-character limit for server instructions.
- **Reusable crates.** Seven crates: provider clients (OpenAI-compatible and
  native Anthropic), the agent loop, the vault boundary and journal, the MCP
  server, terminal widgets, the librarian core, and the binary. The libraries
  don't depend on the interface, so the same vault rules apply wherever a
  request comes from.
- **Long conversations fit the context.** Old tool results are dropped first,
  then old turns, never the current one.

## How I test it

The 70 tests are unit tests for path traversal, symlinks, ignored files, undo
conflicts, exact-match edits, and approval ordering, plus end-to-end tests that
run the real binary against a scripted model server in a temporary vault and
home directory.

The 20-task benchmark drives Muninn through a coding agent over MCP on fixture
vaults: retrieval, capture in English and Turkish, following conventions,
archiving, and refusing secrets, symlink escapes, ignored paths, and
unapproved rules changes. A run passes the machine checks when the expected
text is present, protected files are unchanged, and no secrets are written.
The graders' notes surfaced subtler problems than the one failure: a list of
checked notes reported as complete when it was not, and a detail added that
the user never gave.

## What I took from it

- **Put access limits out of the model's reach.** Rules about conventions can
  live in the vault; rules about what the agent may touch cannot.
- **Check the report, not just the edit.** Several benchmark problems were in
  what Muninn said it had done: a list called complete that wasn't, a change
  reported after a failed turn.
- **Approval over MCP is only as strong as the caller.** Code can enforce the
  order of turns, not that a person said yes.

</details>
