#!/usr/bin/env python3
"""Compute a project's version from its git history (see SKILL.md for the rules).

Usage, from anywhere inside the repository:
    python3 next_version.py            # 1.4.12-dev, or 1.4.12 on a tagged release commit
    python3 next_version.py --release  # the version a release of HEAD would get (no -dev)
    python3 next_version.py --json     # {"version": ..., "release": ..., "code": ..., "base": ..., "bumps": {...}}

Needs the whole history and the tags: a shallow clone is refused.
"""
import argparse
import json
import re
import subprocess
import sys

TAG = re.compile(r"v(\d+)\.(\d+)\.(\d+)")
HEADER = re.compile(r"^(\w+)(\([^)]*\))?(!)?:")


def git(*args, check=True):
    result = subprocess.run(["git", *args], capture_output=True, text=True)
    if check and result.returncode != 0:
        sys.exit(f"git {' '.join(args)} failed: {result.stderr.strip()}")
    return result.returncode, result.stdout.strip()


def bump_of(message):
    """MAJOR, MINOR or PATCH for one commit message (Conventional Commits 1.0.0)."""
    lines = message.strip().splitlines() or [""]
    header = HEADER.match(lines[0])
    breaking = (header is not None and header.group(3) == "!") or any(
        line.startswith(("BREAKING CHANGE:", "BREAKING-CHANGE:")) for line in lines[1:]
    )
    if breaking:
        return "MAJOR"
    if header is not None and header.group(1) == "feat":
        return "MINOR"
    return "PATCH"


def next_version(base, messages):
    """The version after release `base` (major, minor, patch) with `messages` committed since."""
    bumps = [bump_of(m) for m in messages]
    patches = bumps.count("PATCH")
    feature = "MINOR" in bumps
    major, minor, patch = base
    if "MAJOR" in bumps:
        return (major + 1, 1 if feature else 0, patches), bumps
    if feature:
        return (major, minor + 1, patches), bumps
    return (major, minor, patch + patches), bumps


def main():
    parser = argparse.ArgumentParser(description="Version from the git history")
    parser.add_argument("--release", action="store_true", help="print the release version, without -dev")
    parser.add_argument("--json", action="store_true", help="print every detail as JSON")
    args = parser.parse_args()

    if git("rev-parse", "--is-shallow-repository")[1] == "true":
        sys.exit("shallow clone: fetch the whole history and the tags (git fetch --unshallow --tags)")
    status, tag = git("describe", "--tags", "--abbrev=0", "--match", "v[0-9]*.[0-9]*.[0-9]*", check=False)
    match = TAG.fullmatch(tag) if status == 0 else None
    base = tuple(int(x) for x in match.groups()) if match else (0, 0, 0)
    rev_range = f"{tag}..HEAD" if match else "HEAD"
    log = git("log", "--no-merges", "--format=%B%x00", rev_range)[1]
    messages = [m.strip() for m in log.split("\0") if m.strip()]
    version, bumps = next_version(base, messages)
    text = ".".join(str(x) for x in version)
    released = match is not None and not messages
    shown = text if (released or args.release) else f"{text}-dev"
    code = int(git("rev-list", "--count", "HEAD")[1])

    if args.json:
        print(json.dumps({
            "version": shown,
            "release": text,
            "code": code,
            "base": tag if match else None,
            "bumps": {k: bumps.count(k) for k in ("MAJOR", "MINOR", "PATCH")},
        }))
    else:
        print(shown)


if __name__ == "__main__":
    main()
