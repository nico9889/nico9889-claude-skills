# Release workflow (GitHub Actions)

Started by hand on the main branch. It computes the version, tags the commit and builds the
release from it. The tag is pushed with the workflow's own token, so it works even when the
person's environment cannot push tags. Tags pushed with `GITHUB_TOKEN` do not trigger other
workflows, so nothing builds twice.

Replace the build step with the project's own (and its signing secrets, if any).

```yaml
name: Release

on:
  workflow_dispatch:

permissions:
  contents: write

jobs:
  release:
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    steps:
      # The whole history and the tags: the version is computed from them.
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0

      # Gradle projects: ./gradlew --no-daemon -q :app:releaseVersion | tail -n 1
      # Other projects: python3 scripts/next_version.py --release (copy the script into the repo)
      - name: Tag the release
        id: version
        run: |
          version="$(python3 scripts/next_version.py --release)"
          if git rev-parse -q --verify "refs/tags/v$version" >/dev/null; then
            echo "v$version already exists" >&2
            exit 1
          fi
          git config user.name "github-actions[bot]"
          git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
          git tag -a "v$version" -m "Release $version"
          git push origin "v$version"
          echo "version=$version" >> "$GITHUB_OUTPUT"

      - name: Build
        run: ./build-release.sh   # the project's tests and release build, now on a tagged commit

      - uses: actions/upload-artifact@v4
        with:
          name: release-${{ steps.version.outputs.version }}
          path: dist/
          retention-days: 90
```

Notes:
- The bot identity keeps personal names and emails out of the tag metadata.
- Every other CI workflow that builds the project also needs `fetch-depth: 0`.
- To release, run the workflow from the Actions tab (or `gh workflow run release.yml --ref main`).
