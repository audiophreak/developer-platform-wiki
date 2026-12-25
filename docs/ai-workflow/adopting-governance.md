# Adopting governance in a repository

!!! note "Governance guidance"
    How a repository takes on the instruction, workspace and review standards, whether devkit made it or not. Projects
    generated with web-core-template 0.7.2 and native-ios-template 0.1.2 already contain the precedence and workspace rules.
    The walkthrough, retention and American English rules below are newer than those releases; add them to the project's own
    `AGENTS.md`.

## The path

```mermaid
flowchart TD
  look["Look first: owner, open work,<br/>existing instructions"] --> owned{"Do you maintain it?"}
  owned -- "no, upstream does" --> outside["Keep your rules in the global master;<br/>change nothing in the repository"]
  owned -- "yes" --> made{"Made by the templates?"}
  made -- "yes" --> upgrade["devkit upgrade PROJECT,<br/>review the merge"]
  made -- "no" --> write["Write AGENTS.md;<br/>CLAUDE.md = @AGENTS.md"]
  upgrade --> add["Add what the release does not carry"]
  write --> add
  add --> verify["Verify, then run the project's gate"]
  verify --> commit["Commit through the normal review"]
```

1. **Look before editing.** Who owns the repository? Is somebody's work in progress in it? What do its instructions
   already say? A repository that is maintained upstream does not get your working rules.
2. **Keep what is there.** Commands, safeguards, layouts and approved exceptions stay as they are. If the rules are in
   `CLAUDE.md`, move them to `AGENTS.md` unchanged and leave `@AGENTS.md` behind.
3. **Add what is missing**, in the project's own words.
4. **[Verify](governance-verification.md)**, then run the project's gate.

An existing layout stays. Adopting the instructions never requires moving a project into a workspace.

## What a repository's instructions cover

| Topic | What `AGENTS.md` has to say |
|---|---|
| Precedence | it supplements global instructions; the stricter rule wins; a relaxation needs approval |
| Workspace | what is not source stays out of Git; ask before creating a location elsewhere |
| [Artifact lifecycle](../getting-started/artifact-lifecycle.md) | the lifetime is decided when an artifact is added; private data, state and release evidence are kept; no unattended deletion |
| [Owner walkthroughs](interactive-walkthroughs.md) | reviews are local and interactive, with a decision checklist that can be copied back |
| Validation | one named gate decides when work is done; locally first; failures are reported |
| Publication | commits, pushes, tags and releases need authorization; history is not rewritten |
| Destructive commands | no recursive or forced removal by hand |
| [American English](american-english.md) | everything written is American English; contracts and quotations stay exact |
| Secrets | secrets and personal data never reach Git, logs or reports |

## A starting text

For a project made without the templates. Replace the gate and describe how its own reviews run.

```markdown
# Project rules

One paragraph: what this repository is.

## Commands

- `make check`: every check; the gate for all changes

## Working agreement

- These rules supplement any global agent instructions. Where both apply, follow the stricter one; nothing here relaxes a
  broader control unless its owner explicitly approved that.
- Plan first for anything beyond a trivial fix, including where new files will live.
- Do not commit, push, tag, publish, deploy or rewrite history unless explicitly asked.
- Work is not done until `make check` passes. Validate locally first. Report actual results, including failures.
- Never run recursive or forced removal by hand. Never commit or log secrets or personal data.
- Write American English in everything. Keep the exact form of contracts, identifiers, quotations and records.

## Workspace and artifacts

- Logs, reports, private data and operational state are never committed. Ask before creating a location elsewhere.
- Decide the lifecycle when you add a kind of artifact: owner, location, retention, what is pinned, cleanup, backup.
- Keep private data, state, and the evidence of the three most recent successful releases. Take an inventory with sizes
  before and after a cleanup. No unattended deletion.

## Owner walkthroughs

- Every owner review is one local interactive walkthrough: working examples, current and proposed side by side and each alone,
  selectable size and theme without a rebuild, notes that can be hidden, and one decision checklist whose result can be
  copied back. Verify every control before handoff; never touch production data. Screenshots or text do not replace
  it; a substitute needs the owner's explicit approval.
```

## How a change travels

```mermaid
flowchart LR
  policy["Personal policy"] --> master["Global master"] --> agents["Agents, next session"]
  standard["Portable standard"] --> platform["developer-platform docs/"]
  platform --> templates["Templates, in their own words"]
  templates --> release["Template release"]
  release --> newp["New projects"]
  release --> upg["Existing projects:<br/>devkit upgrade"]
  platform --> other["Other repositories:<br/>reviewed change"]
```

Nothing propagates by itself. Every step is a reviewed change, so a rule never appears in a project that nobody looked at.
Templates carry the rules in their own words and never refer to devkit, so a generated project is complete in itself. The
web and native layers are upgraded separately; see [Two-layer projects](../upgrade/layers.md).

## Exceptions

An exception is identified before the work, approved explicitly by the owner, recorded with its date in the repository's
`AGENTS.md`, and reviewed at the next release. An agent never grants one to itself. The full procedure is on
[Workspace governance](../getting-started/workspace-governance.md#how-exceptions-are-authorized).

## Related pages

- [Instruction hierarchy](instruction-hierarchy.md) and [verification](governance-verification.md)
- [Upgrading the web layer](../upgrade/web.md)
