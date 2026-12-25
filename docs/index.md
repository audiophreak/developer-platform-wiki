# Developer Platform Manual

The owner, operator and developer manual for the **accepted Developer Platform baseline**: what each part does, why it exists, how the parts work together, and how to generate, build, test, upgrade, troubleshoot and recover applications with it.

!!! success "Current baseline: the workspace release (devkit v0.9.0, web v0.7.2, native v0.1.2)"

    | Repository | Release | Commit |
    |---|---|---|
    | `audiophreak/developer-platform` | `v0.9.0` | `8490d60be351a37de2be2fad8729a3fd0ee40c5c` |
    | `audiophreak/web-core-template` | `v0.7.2` | `835e24f2dc5c8fedbb0ba7e03baa5b36f13e5d68` |
    | `audiophreak/native-ios-template` | `v0.1.2` | `d9b6862c4c4cd6bd1c0cdba2cf88f2efc7b923ec` |

    The workspace release adds `devkit new --workspace` and the project workspace rules in generated `AGENTS.md` files; required CI passed on every release PR and on `main`, and the local post-tag integration gate passed (28 / 28). It follows the documentation closeout (devkit v0.8.1, web v0.7.1, native v0.1.1, 192 / 192 gates), the native v0.1.1 corrective patch (177 / 177) and the original baseline (devkit v0.8.0, web v0.7.0, native v0.1.0, 151 / 151); see the [release history](releases/history.md) and the archived [acceptance evidence](reference/acceptance-evidence.md). Every statement in this manual was checked against these tags. See [Accepted baseline](releases/index.md) and the [source verification map](reference/source-map.md).

## The platform in one picture

```mermaid
flowchart LR
  you([You or an AI agent]) -->|devkit new / upgrade / status| devkit[developer-platform<br/>devkit CLI]
  devkit -->|resolves a release tag,<br/>runs Copier| web[web-core-template<br/>v0.7.2]
  devkit -->|second layer,<br/>native-ios profile| ios[native-ios-template<br/>v0.1.2]
  web -->|renders everything except ios/| app[(Generated application<br/>repository)]
  ios -->|renders only ios/| app
  app --> next[Next.js app + REST API v1<br/>+ PostgreSQL + Better Auth]
  app --> swift[SwiftUI app + generated<br/>Swift API client]
  swift -->|Authorization: Bearer| next
```

Three repositories with independent version lines produce one application repository. `devkit` decides **which** template releases may be used; the templates decide **what** an application contains; the application owns everything after generation.

## Where to start

<div class="grid cards" markdown>

- **New to the platform?** Follow [Getting Started](getting-started/index.md) from prerequisites to a running native app.
- **Need a command?** Use the [Command Reference](commands/index.md), organized by task.
- **Want to understand the design?** Read [Platform Architecture](architecture/index.md), then [Web Application](web/index.md) and [Native iOS](ios/index.md).
- **Something broke?** Go to [Troubleshooting](troubleshooting/index.md) or [Recovery procedures](upgrade/recovery.md).
- **Working with an AI coding agent?** Read [AI-Assisted Development](ai-workflow/index.md), then [Instruction hierarchy](ai-workflow/instruction-hierarchy.md).
- **Bringing an existing repository in line?** Follow [Adopting governance](ai-workflow/adopting-governance.md).
- **Upgrading a project?** Read [Upgrade and Recovery](upgrade/index.md) first.

</div>

## The manual's sections

| Section | Answers |
|---|---|
| [Getting Started](getting-started/index.md) | How do I set up a workstation and produce my first web, full-stack and native project? |
| [Command Reference](commands/index.md) | What does each command do, when do I use it, and how does it fail? |
| [Tools and Components](tools/index.md) | Why is each tool here, what calls it, what depends on it? |
| [Platform Architecture](architecture/index.md) | How do `devkit`, the templates and generated projects divide responsibility? |
| [Web Application](web/index.md) | How does the generated Next.js, PostgreSQL and Better Auth stack work? |
| [Native iOS](ios/index.md) | How does the SwiftUI app authenticate, store its token and call the API? |
| [Testing and CI](testing/index.md) | Which tests exist, where they run, and what the release gates prove. |
| [Upgrade and Recovery](upgrade/index.md) | How do I upgrade safely and get back to a known state? |
| [Troubleshooting](troubleshooting/index.md) | Symptoms, causes, diagnostics and safe recovery for real failures. |
| [AI-Assisted Development](ai-workflow/index.md) | How agents are instructed, bounded and reviewed on this platform. |
| [Releases](releases/index.md) | The accepted baseline and how it was reached. |
