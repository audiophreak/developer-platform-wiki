# Workspace governance and the future workflow

!!! note "Release status"
    Applies from devkit 0.9.0, web-core-template 0.7.2 and native-ios-template 0.1.2. The standard itself is
    [Project workspaces and artifacts](project-workspace.md); this page is how it is applied, enforced and changed.

The workspace standard is an inherited engineering guardrail. Some of it is enforced by programs, some is carried as
instructions that people and AI agents follow, and some is reserved for the owner's review. Knowing which is which
tells you what you can rely on and what you still have to check.

## Enforcement levels

| Level | Meaning | Examples |
|---|---|---|
| **Enforced** | A program refuses, or a test fails, without anyone having to remember the rule | `devkit new` refusals; Git ignore rules; `devkit upgrade` and `native add` refusing a dirty tree; template tests; the cleanup validator |
| **Inherited instruction** | Written into every generated `AGENTS.md` / `CLAUDE.md` / README; its *presence* is enforced by template tests, its *observance* is behavioral | where logs and reports go; ask before creating directories outside the repository; no unattended deletion |
| **Owner review** | A decision only the owner makes; nothing automates it | projects root; artifact destinations given to scripts; exceptions; migrations; backups; retention; approving cleanups; upload safety of reports |

### What is enforced, and by what

| Control | Mechanism |
|---|---|
| A new workspace never overwrites anything (directory, empty directory, file, symlink) | `devkit new --workspace` refuses; tests in developer-platform |
| No workspace inside a repository, a generated project or another workspace, including through symlinks | `devkit new --workspace` resolves the output directory and refuses |
| No path traversal in the project name | `devkit new` accepts only one safe path segment |
| devkit creates only `NAME/` and `NAME/repo/`; a dry run creates nothing | devkit tests |
| A failed generation leaves no empty workspace and never deletes partial output | devkit removes only the empty directory it created (`os.rmdir`) |
| Only `repo/` is a Git repository; workspace material never appears in it | Git: the siblings are outside the repository; tool output inside it is ignored |
| A log or report misplaced inside `repo/` is noticed | `git status` shows it; `devkit upgrade` and `devkit native add` refuse until it is moved |
| Commands that need the repository are not run on the workspace | `upgrade`, `status`, `native add` refuse and name `repo/` |
| Layers stay in one repository and never touch the siblings | `native add` writes only `ios/` and its answers file; template tests |
| Every generated project carries the rules | template tests in every supported configuration |
| A configured end-to-end log destination is an existing directory | `ios/scripts/e2e.mjs` refuses any other `PROJECT_ARTIFACTS_DIR` value before doing anything. *Where* that directory is, is not checked: approving it is an owner decision and keeping it inside the workspace is an inherited instruction; nothing prevents an external destination |
| Cleanup removes only what is provably inside a scratch workspace | `tools/scratch.py` validator (refuses symlinks and `..` escapes) |

Everything else in the standard is an inherited instruction or an owner decision. No background service, filesystem
monitor or policy engine watches the workspace.

## The future development workflow

```mermaid
flowchart TD
  new["devkit new NAME --workspace --output-dir ROOT"] --> repo["ROOT/NAME/repo: git init, first commit"]
  repo --> work["Work inside repo/ (AGENTS.md rules apply)"]
  work --> out{"Producing output?"}
  out -- "logs, reports, evidence" --> art["ROOT/NAME/artifacts/"]
  out -- "private inputs" --> priv["ROOT/NAME/private/"]
  out -- "operational state" --> st["ROOT/NAME/state/"]
  out -- "regenerable" --> cache["cache/ or ignored build output"]
  work --> upg["devkit upgrade ROOT/NAME/repo"]
  upg --> review["git diff, npm run check, commit"]
```

1. **Create** the application in managed mode: `uv run devkit new my-app --workspace --output-dir ~/Developer`
   (preview with `--dry-run`). Initialize Git in `~/Developer/my-app/repo`.
2. **Confirm the boundary.** `git -C ~/Developer/my-app/repo rev-parse --show-toplevel` names `repo/`; the workspace
   itself is not in any repository. `AGENTS.md` has a "Project workspace and artifacts" section and `CLAUDE.md` is
   `@AGENTS.md`.
3. **Work** inside `repo/`. Create `private/`, `state/`, `artifacts/` or `cache/` beside it the first time the project
   needs one. Point log-producing scripts at `artifacts/` with their arguments or `PROJECT_ARTIFACTS_DIR`.
4. **Keep the tree clean.** If `git status` shows a log or report, move it into `artifacts/`; upgrades refuse until you do.
5. **Add or upgrade layers** with the repository path: `devkit upgrade ~/Developer/my-app/repo …`,
   `devkit native add ~/Developer/my-app/repo`. The workspace and its siblings are never moved or changed.
6. **Clean up deliberately**: remove only `cache/` content or reviewed logs past retention, by named path.

7. **Decide lifetimes early.** When a script starts to produce something new, record who owns it, how long it is kept and what
   is pinned: [Artifact lifecycle and storage](artifact-lifecycle.md).

## How new applications inherit the standard

- The templates render the rules into `AGENTS.md`, `ios/AGENTS.md` and both READMEs in every configuration, whether
  the project is created with devkit or with plain Copier.
- `CLAUDE.md` imports `AGENTS.md`, so Claude Code and agents that read `AGENTS.md` follow the same rules.
- The rules are written for both layouts and assume no particular user or directory, so they are safe in public repositories.
- Repository rules **supplement** a developer's global agent instructions; where both apply, the stricter wins
  (see [Instruction hierarchy](../ai-workflow/instruction-hierarchy.md)).

## How existing applications receive compatible improvements

- Template improvements arrive through ordinary upgrades: `devkit upgrade PROJECT` (web) and
  `devkit upgrade PROJECT --layer native` merge new releases into the project's files, including `AGENTS.md` and the
  READMEs. Review the merge with `git diff` and commit it.
- Upgrades work on the repository wherever it is. A legacy project stays legacy; nothing is moved or wrapped in a workspace.
- Moving a legacy project into a workspace is an owner-authorized migration, done by hand (see
  [Existing project compatibility](project-workspace.md#existing-project-compatibility)).

- A repository that the templates did not make adopts the same rules by hand:
  [Adopting governance in a repository](../ai-workflow/adopting-governance.md).

## How exceptions are authorized

1. **Identify** the exception before implementation: what is stored where, why the standard does not fit, and for how long.
2. **Authorize**: the owner approves it explicitly. An AI agent never grants itself an exception.
3. **Record** it in the project's own `AGENTS.md` (or README for people), so every later session and agent sees it.
   A repository rule that relaxes a broader control without such a record is invalid.
4. **Review** it when the project is upgraded or released; remove it when it is no longer needed.

The supported exceptions that need no individual approval are listed on
[Project workspaces and artifacts](project-workspace.md#supported-exceptions).

## Demonstrating compliance

The platform's own validation shows these controls working: developer-platform's test suite (refusals, nesting,
symlinks, failure handling, upgrades on `repo/`), the templates' `tests/test_workspace_rules.py`, and an end-to-end
run on a disposable reference application that generates it in managed mode, checks the Git boundary and inherited
instructions, places representative private data, state, logs, evidence and regenerable output, provokes each
refusal, adds the native layer and upgrades an older application. Each check in such a run is labeled enforced,
inherited instruction or owner review.
