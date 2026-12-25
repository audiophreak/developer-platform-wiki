# Verifying governance

!!! note "Governance guidance"
    These checks need only standard tools and work with any release. They read files and change nothing.

Rules help only if agents receive them. Three questions cover it: is the rule written where it belongs, does the agent
load it in full, and is it followed? The first two are checks. The third is review.

```mermaid
flowchart LR
  change["Policy or repository<br/>changed"] --> written["1. Written<br/>files, imports, copies"]
  written --> loaded["2. Loaded<br/>fresh session quotes headings<br/>and the end marker"]
  loaded --> followed["3. Followed<br/>diff, report, review"]
  written -- "missing or drifted" --> fix["Correct the source,<br/>regenerate the copy"]
  loaded -- "cut or shadowed" --> fix
  followed -- "not followed" --> control["Turn the rule into a test<br/>or a refusal"]
  fix --> written
```

## Check a repository

Run these in the repository root:

```bash
test -f AGENTS.md && echo "AGENTS.md: present"
cat CLAUDE.md                                   # exactly: @AGENTS.md
wc -c AGENTS.md                                 # well below 32768
grep -n -i "stricter" AGENTS.md                 # the precedence rule
grep -n "Project-specific relaxation" AGENTS.md # every one has an approver and a date
find . -name AGENTS.override.md -not -path "./node_modules/*"
```

For a project with a native layer, do the same in `ios/`, and add the two sizes: an agent working in `ios/` receives
both files, and [the limit applies to the sum](instruction-hierarchy.md#size-limits-and-truncation). Then read the file
once: does it say how work is validated, what is never committed, how long artifacts are kept, what a review looks like,
and what needs approval?

## Compare a generated copy with its master

An import needs no check beyond its one line. A generated copy, such as Codex's, does:

```bash
MASTER=~/Developer/governance/AGENTS.md
COPY=~/.codex/AGENTS.md
tail -c "$(wc -c < "$MASTER" | tr -d ' ')" "$COPY" | cmp - "$MASTER" && echo "in sync"
```

| Result | Meaning | Do |
|---|---|---|
| in sync | the copy ends with exactly the master's text | nothing |
| differs, and you changed the master | the copy is **stale** | regenerate it |
| differs, and you did not change the master | the copy has **drifted**: something edited it | read the difference, carry anything wanted into the master, then regenerate |

Never let a script overwrite drift unseen: the difference may be the only record of something you wanted.

## Prove that an agent loads everything

Start a **new** session in the repository and ask:

> Quote the section headings and the last line of your global instructions, then of this repository's instructions.

- All headings and the end marker: the whole text arrived.
- The headings stop early, or the marker is missing: it was cut. Shorten the file or raise the agent's limit.
- The global headings are missing: the import or the copy is not in place, or an override file shadows it.

A test session is an ordinary session. If you use hooks that record sessions or checkpoints, point them at a throwaway
location first, and confirm afterward that your real records are unchanged.

## Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| The agent ignores a rule you just wrote | the session started before the change | start a new session |
| Claude Code does not know the repository's rules | `CLAUDE.md` is missing, or its import is inside a code block | make `CLAUDE.md` exactly `@AGENTS.md` |
| Claude Code and Codex behave differently | the generated copy is stale, or a rule was written in one agent's file | compare with the master; move the rule there |
| Codex ignores the end of a long file | the file passes `project_doc_max_bytes` | shorten it; move detail into `docs/` and link it |
| Codex ignores the end of `ios/AGENTS.md`, which is short | the root file and this one together pass the limit | shorten either one; the sum counts |
| Codex ignores the whole file | an `AGENTS.override.md` beside it | remove it if nobody approved it |
| Two files state the same rule differently | a policy was copied | keep one, make the other an import or a reference |
| A rule is loaded and still not followed | it is one of many, vague, or contradicts another | make it specific; better, make it a test |
| A repository seems to relax a global rule | an unrecorded exception | the stricter rule holds until the owner approves and records it |

## Related pages

- [Instruction hierarchy](instruction-hierarchy.md)
- [Adopting governance in a repository](adopting-governance.md)
- [How to diagnose](../troubleshooting/index.md)
