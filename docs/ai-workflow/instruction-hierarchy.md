# Instruction hierarchy

Several layers of instructions reach an AI coding agent. Keeping one owner for each policy, and one place where it is
written, is what keeps them from drifting apart.

## The layers

| Layer | File | Owner | Loaded by |
|---|---|---|---|
| Global personal policy (canonical) | `~/.codex/AGENTS.md` (`$CODEX_HOME/AGENTS.md` if `CODEX_HOME` is set) | the developer | Codex as its global instructions; Claude Code through the import below |
| Claude Code user instructions | `~/.claude/CLAUDE.md` | the developer | Claude Code, every session |
| Repository rules | `AGENTS.md` at the repository root, with `CLAUDE.md` = `@AGENTS.md` | the repository's maintainers | Codex (from the Git root down to the working directory); Claude Code (through `CLAUDE.md`) |
| Native layer rules | `ios/AGENTS.md`, with `ios/CLAUDE.md` = `@AGENTS.md` | the native template | when working in `ios/` |
| Conversational assistants | ChatGPT Custom Instructions | the developer | ChatGPT conversations only |

`~/.claude/CLAUDE.md` starts with the line `@~/.codex/AGENTS.md`, Claude Code's import syntax, and then holds only
what is specific to Claude Code (for example how it monitors background work and how it reports completion). The
global policy is therefore written once and read by both agents.

```mermaid
flowchart TD
  canon["~/.codex/AGENTS.md (canonical global policy)"] --> codex["Codex"]
  canon -- "@~/.codex/AGENTS.md" --> claudeuser["~/.claude/CLAUDE.md (+ Claude-specific rules)"] --> claude["Claude Code"]
  repo["repository AGENTS.md"] --> codex
  repo -- "CLAUDE.md: @AGENTS.md" --> claude
  canon -. "summarized by hand" .-> chatgpt["ChatGPT Custom Instructions"]
```

## Precedence

- Repository rules **supplement** the global policy with project-specific requirements. Where both apply, the
  stricter one wins. Every platform repository and every generated `AGENTS.md` says so.
- A repository may relax a global control only with the owner's explicit approval, recorded in its `AGENTS.md`.
- When it is unclear which of two conflicting instructions is stricter, the agent stops and asks.
- Instructions never override enforcement: tests, validators, branch protection and required checks stay in force.

## Policy ownership

| Policy | Lives in |
|---|---|
| Workspace and artifact lifecycle, Git and CI authorization, security, destructive commands, evidence, approval boundaries | the global policy (personal), with the reusable engineering standard in developer-platform's `docs/workspace-standard.md` (public) |
| Agent runtime behaviour (monitoring, continuation, completion report format) | that agent's own user file |
| Project commands, architecture rules, feature-specific secure coding | the repository's `AGENTS.md` |
| The workspace rules every generated project carries | the templates (`template/AGENTS.md.jinja`, `template/ios/AGENTS.md.jinja`) |

Personal policies and filesystem details stay in the personal files; the public repositories contain only the
generic standard.

## Update procedure

1. Change the global policy only in the canonical `AGENTS.md`. Back it up first.
2. Keep agent-specific rules out of it, and keep global policy out of the agent-specific files.
3. Check: `CLAUDE.md` imports the canonical file exactly once and imports nothing else; no section or line is
   maintained in both files; no `AGENTS.override.md` shadows the canonical file; the file ends with its end marker
   and stays well under Codex's instruction size limit.
4. Start a fresh session of each agent and ask it to quote the headings and the last line of the instructions it
   received; this proves discovery and catches a missing import or truncation.
   A test session's reply is an ordinary session: local hooks (for example a transcript or checkpoint exporter) record
   it like any other, and may update a project's "latest" pointers. Point such hooks at a disposable output location
   for test sessions (most exporters accept an output-root setting or environment variable), and confirm afterwards
   that the real pointers are unchanged.
5. If the change affects conversational use, update the ChatGPT Custom Instructions summary by hand.
6. A change to the public standard goes through developer-platform (and, for generated projects, a template release);
   existing projects receive it through `devkit upgrade`.

## Enforcement limitations

- Instructions are guidance for the model, not enforcement. Only tests, validators and the tools' own refusals
  enforce anything; the [governance page](../getting-started/workspace-governance.md) lists which controls are which.
- Codex combines instruction files up to a byte limit (`project_doc_max_bytes`, 32 KiB by default); text beyond it is
  dropped. Keep each file small and put an end marker last so truncation is visible.
- Codex reads an `AGENTS.override.md` in place of `AGENTS.md` in the same directory; an unexpected one silently
  replaces the rules.
- Claude Code expands `@path` imports only outside code spans and code blocks, follows a limited import depth, and
  may ask once before loading an import from outside the project.
- ChatGPT Custom Instructions have a small character limit and are not synchronized automatically.
- Agents read instructions when a session starts; a change applies to new sessions.
