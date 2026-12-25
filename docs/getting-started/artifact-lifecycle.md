# Artifact lifecycle and storage

!!! note "Governance guidance"
    How to plan, keep, measure and clean up what a project produces. It extends the categories on
    [Project workspaces and artifacts](project-workspace.md) and works in the managed and the legacy layout. No devkit command
    cleans up or backs up anything.

Logs, evidence, release packages, databases, simulators and test environments grow quietly. The cheap moment to decide what
happens to them is when a script first creates them.

## Decide before creating

Answer these for every new kind of artifact, and record the answers in the project's documentation:

| Question | Example: end-to-end test logs |
|---|---|
| Who owns it? | the project maintainer |
| Where does it live? | `artifacts/e2e/`, given to the script as an argument |
| What is it for? | evidence for a release; diagnosis of a failure |
| Can it be regenerated? | the environment yes, the result of that run no |
| How long, or how many? | the last ten runs; runs cited by a release for good |
| What is pinned? | the run behind the current release; any unexplained failure |
| What triggers cleanup? | the release closeout |
| Is it backed up? | release evidence yes, the rest no |
| How is removal checked? | an inventory with sizes before and after |

```mermaid
flowchart TD
  new["New kind of artifact"] --> q1{"Private data or<br/>operational state?"}
  q1 -- "yes" --> keep["private/ or state/<br/>preserve and back up"]
  q1 -- "no" --> q2{"Evidence of a release<br/>or a rollback point?"}
  q2 -- "yes" --> rel["artifacts/<br/>three latest successful releases<br/>plus everything pinned"]
  q2 -- "no" --> q3{"Can it be<br/>regenerated?"}
  q3 -- "yes" --> cache["cache/ or ignored build output<br/>removable"]
  q3 -- "no" --> logs["artifacts/<br/>a stated count or period"]
```

## Retention

| Class | Default, unless the project records another approved policy |
|---|---|
| Private source data | kept and backed up; never deleted automatically |
| Operational state | kept, protected, part of recovery planning |
| Release evidence and packages | the three most recent successful releases, including the current one |
| Pinned, in progress, needed for recovery | kept until the reason ends, whatever its age |
| Validation and rehearsal runs | results, logs, hashes and the commit are saved **before** the environment is removed; the environment itself is disposable |
| Tool installations and database snapshots | the verified version in use; an old one is retired after its replacement is verified, and its receipt is kept |
| Installation media and provisioning caches | kept apart from the state of the machines they built |
| Routine logs and CI reports | a stated count or period |
| Caches and build output | removable at any time |

## Storage accountability

Before a cleanup, measure; afterward, measure again. The difference is the evidence that the cleanup did what it said.

```bash
du -sh ~/Developer/my-app/artifacts ~/Developer/my-app/cache    # what is there
docker system df                                                # what Docker holds, for all projects
xcrun simctl list devices                                       # simulators, for all projects
```

1. **Inventory** the paths with their sizes. An unexpected persistent path is a question, not a target.
2. **Check use**: what still reads it, and what would a recovery need?
3. **Decide** path by path. The owner approves what is removed.
4. **Remove** exactly those paths, with a tool that validates them.
5. **Inventory again**, and keep both lists with the project.

## Safe cleanup

- Name the path; never a wildcard over somebody else's data, and never `rm -r` by hand.
- Tools clean up after themselves better than you can: prefer `docker volume rm NAME` or `xcrun simctl delete UDID` to
  deleting their files. Never prune Docker, simulators or DerivedData as a whole; they belong to every project on the machine.
- Automate only the removal of a project's own regenerable output, under a policy its owner approved. Never automate the
  removal of private data, state or evidence. Nothing runs unattended against user files.

## Backup and recovery

| Part | Backup | Recovery |
|---|---|---|
| `repo/` | its Git remote | clone |
| `private/`, `state/` | yours, tested | restore, then start the application against the restored copy |
| release evidence in `artifacts/` | yours | restore what a rollback or an audit needs |
| `cache/`, build output, dependencies | none | regenerate |

A backup that was never restored is an assumption. Rehearse the restore once, into a disposable location.

## Related pages

- [Project workspaces and artifacts](project-workspace.md): the categories and where they live
- [Workspace governance](workspace-governance.md): what is enforced and what is an instruction
- [Recovery procedures](../upgrade/recovery.md)
