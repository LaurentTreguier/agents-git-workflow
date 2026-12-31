---
name: git-flow
description: Load this skill whenever the user mentions git-flow, wants to
  follow a git-flow branching workflow (feature, release, hotfix, develop,
  main/master branches), or asks to start/finish branches, cut a release, or
  apply a hotfix following the standard git-flow model.
---
# Git Flow

Follow the classic Vincent Driessen git-flow branching model. Never commit directly to `main`. All work flows through `develop` and short-lived supporting branches.

Use `git switch` (and `git switch -c` for new branches) instead of `git checkout` wherever possible. Only fall back to `git checkout` for operations `git switch` cannot do, such as detaching at a tag.

## Branches

- `main` (or `master`): production-ready code only. Every commit on `main` is a release, tagged with a version number (`vX.Y.Z`).
- `develop`: integration branch for the next release. Feature branches branch off and merge back here.
- `feature/*`: new features for the upcoming release. Branch from `develop`, merge back into `develop`. Never interact with `main`.
- `release/*`: preparation of a new production release with new features (MINOR or MAJOR bump). Branch from `develop`, merge into `main`; the resulting tag is merged into `develop`. Named after the target version (e.g. `release/1.2.0`).
- `hotfix/*`: urgent fixes for code already in production (PATCH bump). Branch from `main`, merge back into both `main` and `develop` (or the current release branch). Named after the fix version (e.g. `hotfix/1.2.1`).

## Versioning

Use semantic versioning. The version bump type determines which branch type to use:

| Bump | Example | Branch type | Branches from |
|------|---------|-------------|---------------|
| MAJOR | `1.2.0` → `2.0.0` | `release/*` | `develop` |
| MINOR | `1.2.0` → `1.3.0` | `release/*` | `develop` |
| PATCH | `1.2.0` → `1.2.1` | `hotfix/*` | `main` |

**Critical rule:** PATCH bumps (bug fixes to already-released code) MUST go through a `hotfix/*` branch branched from `main`, never through a `release/*` branch. Release branches are only for MINOR and MAJOR bumps (new features) and branch from `develop`.

## Workflow Rules

### Default behavior — stay on the current branch

**Do not create a feature branch unless the user explicitly asks for one.** By default, new work happens on the current branch:

- On `develop`: any work can be committed directly to `develop`.
- On a `feature/*` branch: new changes can be added as long as they belong to that feature's scope.
- On `main`: never commit directly. If the user asks for a fix to production code, use the hotfix workflow.

Only create a `feature/*` branch when the user explicitly requests it (e.g., "create a feature branch for X" or "start a feature for Y").

### Start a feature (only when explicitly requested)

1. `git switch develop && git pull`
2. `git switch -c feature/<name>`
3. Commit work on the feature branch. Rebase onto `develop` if it drifts.

### Finish a feature

1. Optionally rebase on latest `develop`.
2. `git switch develop`
3. `git merge --no-ff feature/<name>` — always use a merge commit (`--no-ff`) so the feature stays visible in history.
4. `git push origin develop`
5. Delete the feature branch: `git branch -d feature/<name>`

### Cut a release (MINOR or MAJOR bump — new features)

Use this for new feature releases. For PATCH bumps (bug fixes), use the hotfix workflow instead.

1. `git switch -c release/<version> develop`
2. On the release branch, only fix bugs and polish: version numbers, changelog, docs. No new features.
3. When ready: `git switch main && git merge --no-ff release/<version>`
4. Tag it: `git tag -a v<version> -m "Version <version>"` on `main`.
5. Merge the tag (not the release branch) into develop: `git switch develop && git merge --no-ff v<version>`
6. Push `main`, `develop`, and the tag: `git push origin main develop --follow-tags`.
7. Delete the release branch.

### Hotfix a production bug (PATCH bump — bug fix to released code)

Use this for urgent fixes to code already on `main`. Always branches from `main`, never from `develop`.

1. `git switch main && git switch -c hotfix/<new-version>`
2. Fix the bug and bump the PATCH version.
3. `git switch main && git merge --no-ff hotfix/<new-version>`
4. `git tag -a v<new-version> -m "Hotfix <new-version>"`
5. `git switch develop && git merge --no-ff v<new-version>` — merge the hotfix tag (not the branch). If a release branch is active, merge the hotfix branch into it too.
6. Push and delete the hotfix branch.

## Ground Rules

- `main` and `develop` are long-lived; every other branch is deleted after merging.
- **Do not create feature branches unless explicitly requested.** Default to committing on the current branch (`develop` or an existing `feature/*` branch when the changes belong to its scope).
- Use `--no-ff` merges into `main`, `develop`, and release branches.
- Never merge `main` into `develop`; hotfixes flow to `develop` via their tag.
- Do not mix features into a release or hotfix branch.
- **PATCH bumps use `hotfix/*` (from `main`); MINOR/MAJOR bumps use `release/*` (from `develop`).** Never use a release branch for a patch fix.
- Before creating any branch, sync: `git pull` on the source branch first.
- Prefer atomic, conventional commits on supporting branches.
- Prefer `git switch` / `git switch -c` over `git checkout`.

