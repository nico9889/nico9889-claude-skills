---
name: commit-versioning
description: Compute a project's version automatically from its Conventional Commits history and git tags, and cut releases by tagging. Major +1 if at least one breaking commit since the last release, minor +1 if at least one feat, patch +1 for every other commit, "-dev" for untagged builds, build number = commit count. Use this skill whenever the user asks what version the next release will be, wants to set up or explain automatic/semantic versioning from commits, wants to cut, tag or build a release, asks why a build shows "-dev", wires versionName/versionCode (Android/Gradle) or a package version to git, or adds a release workflow to CI — even if they just say "make a release", "bump the version" or "how do we number versions".
---

# Commit-based versioning

The version is never written by hand. It is computed from git: the last release tag plus the
Conventional Commits made since. A release is a tag on the main branch, created by a release
workflow, never by editing a version string. This keeps every build traceable to a commit and
removes "forgot to bump the version" mistakes.

## The rules

Start from the last release tag `vX.Y.Z` reachable from HEAD (from `0.0.0` while there is none,
so the first release counts the whole history). Look at the non-merge commits since that tag:

1. **Major + 1** if *at least one* commit is breaking: `type!:` / `type(scope)!:` in the header,
   or a `BREAKING CHANGE:` (or `BREAKING-CHANGE:`) footer. Minor and patch restart from zero.
2. **Minor + 1** if *at least one* commit is a `feat` — once per release, however many features
   there are. The patch restarts from zero.
3. **Patch + 1 for every other commit** (`fix`, `chore`, `docs`, `refactor`, `perf`, `ci`, `build`,
   messages outside the format…) — counted one by one, *also* in a release that has features.
4. A breaking commit counts for the major only, a `feat` for the minor only; neither adds to the patch.
5. Merge commits do not count (the merged commits already do).

So the patch number tells how much maintenance went into a release, while major and minor only say
whether something broke or appeared. Examples from `1.2.3`:

| Commits since `v1.2.3`              | Next version |
|-------------------------------------|--------------|
| fix, fix                            | `1.2.5`      |
| feat, feat, fix                     | `1.3.1`      |
| feat!, feat, fix, fix               | `2.1.2`      |
| fix + `BREAKING CHANGE:` footer, docs | `2.0.1`    |
| none (building the tagged commit)   | `1.2.3`      |

**Name shown by builds:** the computed version, plus `-dev` on any commit that is not itself a
release tag (`1.3.1-dev`). This shows at a glance that a build is not a release, and how big the
release would be if cut now.

**Build number / Android `versionCode`:** the number of commits on HEAD (`git rev-list --count HEAD`).
It only grows along the main branch, so every build installs over the previous one.

## Computing it

Run the bundled script from inside the repository:

```bash
python3 <skill-dir>/scripts/next_version.py            # 1.3.1-dev, or 1.3.1 on the tagged commit
python3 <skill-dir>/scripts/next_version.py --release  # what a release of HEAD would be: 1.3.1
python3 <skill-dir>/scripts/next_version.py --json     # version, release, code, base tag, bump counts
```

When the user asks "what will the next release be?", run `--json` and explain the result with the
counts (e.g. "1.3.1: one feature since v1.2.3, so minor + 1, and one other commit").

The history must be complete: in a shallow clone the count and the base tag are wrong, so the
script (and any build integration) refuses instead of guessing. In CI, check out with
`fetch-depth: 0`.

## Cutting a release

A release = tag `v<version>` on the main branch + a build of that tagged commit.

- Prefer a **release workflow started by hand** on main: it computes the version, refuses if the tag
  exists, creates and pushes the tag with the CI token, then builds the release artifacts. This works
  even where the person's tooling cannot push tags (some sandboxes only allow pushing a work branch).
  A GitHub Actions template is in `references/release-workflow.md`.
- Tag by hand only if no workflow exists: `git tag -a v<version> -m "<Project> <version>" <commit>`
  then `git push origin v<version>`.
- The tagged commit is usually a merge commit; merges do not count, so tagging it does not change
  the version.
- Commits that only exist to tag or to bump nothing are not needed: there is no version file to edit.

## Wiring it into a build

- **Gradle / Android**: `references/gradle.md` — a `buildSrc` implementation (the same rules in
  Kotlin, read through `providers.exec`, configuration-cache friendly), the `versionName` /
  `versionCode` wiring and a `releaseVersion` task for the release workflow.
- **Anything else** (npm, Python, Rust, CMake…): call `scripts/next_version.py` from the build or
  the release workflow and pass the result to the tool's version field; keep the version out of
  committed files, or overwrite it at build time.

## Pitfalls seen in practice

- A `.gitignore` rule like `build/` also ignores a *source* package directory called `build`
  (e.g. `src/main/kotlin/<project>/build/`). Name the package `versioning` or similar, and check that
  the files are really committed (`git show --stat HEAD`) before pushing.
- `[skip ci]` in a merge commit message also skips the push-triggered build of a tag pushed on that
  commit; start the release build explicitly (workflow_dispatch) instead of relying on the tag push.
- Commit types are only as good as the commits: if the project follows Conventional Commits, keep
  one logical change per commit, since every non-feature commit adds one to the patch.
