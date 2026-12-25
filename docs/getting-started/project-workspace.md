# Project workspaces and artifacts

!!! note "Release status"
    The managed layout (`devkit new --workspace`) and the workspace rules in generated `AGENTS.md` files were introduced
    in devkit 0.9.0, web-core-template 0.7.2 and native-ios-template 0.1.2. Projects created with earlier releases use the
    legacy layout described below and need no change. The authoritative standard is `docs/workspace-standard.md` in
    the developer-platform repository.

A project keeps everything it produces in one place, and keeps what must never be published out of its Git repository.

## Project workspace structure

```text
~/Developer/my-app/         the project workspace
├── repo/                   the Git repository: source, tests, docs, version-controlled configuration templates
├── private/                private source data, non-versioned project configuration
├── state/                  persistent operational state: installed controllers, release manifests
├── artifacts/              logs, reports, CI evidence, release packages, diagnostics
└── cache/                  regenerable build output and disposable files
```

- Only `repo/` is a Git repository. The siblings are never committed and never initialized as repositories.
- A new workspace contains only `repo/`. Create a sibling when the project first needs it, not before.
- `~/Developer` is an example. Any directory works, including one on an external volume, and paths may contain spaces.
- Every template layer lives in `repo/`: the web application, `ios/`, and both Copier answers files.

## Managed versus legacy generation

| | Managed | Legacy (the default) |
|---|---|---|
| Command | `uv run devkit new my-app --workspace --output-dir ~/Developer` | `uv run devkit new my-app --output-dir ~/Developer` |
| Repository | `~/Developer/my-app/repo` | `~/Developer/my-app` |
| Created by devkit | `my-app/` and `my-app/repo/` | `my-app/` |
| Where non-versioned material goes | the workspace siblings | a location you choose, outside Git |

Both layouts refuse an existing destination of any kind (directory, empty directory, file, symlink). The managed layout
also refuses an output directory inside a Git repository, a generated project or another workspace, so a workspace is
never nested in another project. `--dry-run` prints the workspace and repository paths and creates nothing.

Which path each command takes:

| Command | Path |
|---|---|
| `devkit new --workspace` | `--output-dir` is the directory that will contain the workspace |
| `git`, `npm`, `sh ios/scripts/…`, `copier update` | run inside `~/Developer/my-app/repo` |
| `devkit upgrade`, `devkit status`, `devkit native add` | `~/Developer/my-app/repo` |

Giving `upgrade`, `status` or `native add` the workspace instead of `repo/` is refused with a message that names `repo/`.

```bash
uv run devkit new my-app --workspace --output-dir ~/Developer --dry-run
uv run devkit new my-app --workspace --output-dir ~/Developer
cd ~/Developer/my-app/repo
git init && git add -A && git commit -m "chore: initial commit"
npm ci && npm run check
```

A project created directly with Copier (`copier copy … ~/Developer/my-app/repo`) gets the same files and rules; the
templates do not depend on devkit.

## AI agent instruction inheritance

| File | Carries |
|---|---|
| `repo/AGENTS.md` | the "Project workspace and artifacts" section: both layouts, where each kind of file goes, script and log rules, the lifecycle |
| `repo/CLAUDE.md` | `@AGENTS.md`, so Claude Code reads the same rules |
| `repo/ios/AGENTS.md` | a self-contained native section: the layer shares the project's repository and workspace, build products stay in `ios/.derived-data/`, Xcode, simulators, signing and the Keychain stay in their own locations, `PROJECT_ARTIFACTS_DIR` for end-to-end logs |
| `repo/README.md`, `repo/ios/README.md` | the same layout, for people |

Agents read these from the repository, so the rules hold whether the repository sits in a workspace or alone. They tell
agents to ask before creating anything outside the repository and never to move existing project data.

## Daily development workflow

- Work inside `repo/` exactly as in the [daily workflow](daily-workflow.md).
- Point log-producing scripts at the workspace: `PROJECT_ARTIFACTS_DIR=../artifacts node ios/scripts/e2e.mjs` writes a
  timestamped log directory into `artifacts/` (create `artifacts/` first) and prints its path. The script checks only
  that the directory exists, not where it is: pointing it at the workspace's `artifacts/` is your responsibility.
- Save the project's reports in `artifacts/`, and AI-generated output in the folder the owner chose for the assignment (without one, `artifacts/`); keep private inputs in `private/`.
- Commit only what belongs in Git. `git status` in `repo/` never shows workspace material.

## Artifact classification and lifecycle

| Category | Where | Lifecycle |
|---|---|---|
| Private source data | `private/` | Preserve and back up; never deleted automatically |
| Persistent operational state | `state/` | Preserve, protect, include in recovery planning |
| Release and rollback evidence | `artifacts/` | Retain according to the project's release policy |
| Routine logs and CI reports | `artifacts/` | Configurable retention; safe cleanup after review |
| AI-generated reports and transfer copies | a folder per assignment that the owner chooses; without one, `artifacts/` | What becomes part of the project goes into it; avoid redundant copies |
| Caches and temporary files | `cache/`, ignored build output in `repo/`, the system temporary directory | Regenerable; safely removable |

How to decide the lifetime of a new kind of artifact, how many releases to keep, and how to measure a cleanup is on
[Artifact lifecycle and storage](artifact-lifecycle.md).

## Backup and recovery responsibilities

| Part | Backed up by | Recovery |
|---|---|---|
| `repo/` | its Git remote | clone into `repo/` |
| `private/`, `state/` | **you** (they are not in Git) | restore from your backup |
| `artifacts/` | you, when it holds release evidence | restore what the release policy requires |
| `cache/`, `node_modules/`, `.next/`, `ios/.derived-data/` | nobody | regenerate |

A workspace whose siblings are missing still works as a checkout; only the material in them is lost.

## Supported exceptions

- Tool-managed storage stays where its tool keeps it: Homebrew, Docker, Xcode DerivedData, Swift Package Manager caches,
  simulators, SSH, the Keychain, AI tool configuration.
- Repository-local, ignored build output (`node_modules/`, `.next/`, `.venv/`, `ios/.derived-data/`) stays in `repo/`.
- Hosted CI evidence stays with the CI provider; download it into `artifacts/` only when needed.
- Disposable test runs use the system temporary directory.
- Legacy projects keep their layout.

## Safe cleanup

- Every removal is scoped to a named path inside the workspace, checked before it runs, and recorded.
- Safe to remove: `cache/`, ignored build output in `repo/`, and reviewed logs or reports past their retention that are
  not release evidence.
- Never remove automatically: `private/`, `state/`, release evidence, anything not yet reviewed.
- Nothing runs unattended. The platform's own rule for scratch space applies: never `rm -r` by hand; developer-platform's
  `tools/scratch.py clean` removes only what is provably inside a scratch workspace it created.

## Existing project compatibility

- Existing projects are never moved or rewritten by devkit, and the standard does not require migrating them.
- `devkit upgrade`, `devkit status` and `devkit native add` work on existing repositories in either layout, given the
  repository path.
- Upgrading an existing project to web-core-template 0.7.2 or native-ios-template 0.1.2 merges the new workspace
  sections into its `AGENTS.md` and README files like any other template change; review them in `git diff`.
- Moving an existing project into a workspace is a manual, deliberate step for its owner: create the workspace, move
  the repository into `repo/` with its history intact, and move non-versioned material into the matching siblings.
