---
name: conventional-commit
description: Write Conventional Commits messages and create the git commit. Use when the user asks to commit changes, write or improve a commit message, or review staged changes before committing.
---

# Conventional Commit

Write a commit message that follows the Conventional Commits 1.0.0 specification
(https://www.conventionalcommits.org/en/v1.0.0/#specification), then create the commit.

## Workflow

1. Run `git status` to see which files changed.
2. Inspect the changes: `git diff --cached` for staged changes, `git diff` for unstaged ones.
3. If nothing is staged, stage the relevant files with `git add <file>`. Stage only files that belong to a single logical change. If the diff mixes unrelated changes, propose splitting it into several commits.
4. Compose the message using the format below.
5. Show the proposed message to the user and wait for confirmation. Skip the confirmation only if the user explicitly asked you to commit without asking.
6. Run `git commit` with the message. Use multiple `-m` flags (one per paragraph) for body and footer, for example:

   ```
   git commit -m "feat(parser): add array support" -m "Longer explanation of what and why." -m "Closes #123"
   ```

7. Run `git log -1 --stat` to confirm the commit was created, and report the result.

Never push, amend, or rewrite history unless the user asks.

## Message format

```
<type>(<scope>): <summary>

<body>

<footer>
```

- Only `type` and `summary` are required. `scope`, `body` and `footer` are optional.
- Separate the header, body and footer with a blank line.

### Type

Must be one of:

| Type | Use for |
| --- | --- |
| `feat` | A new feature |
| `fix` | A bug fix |
| `docs` | Documentation only |
| `style` | Formatting, whitespace, semicolons (no logic change) |
| `refactor` | Code change that neither fixes a bug nor adds a feature |
| `perf` | Performance improvement |
| `test` | Adding or correcting tests |
| `build` | Build system or dependencies |
| `ci` | CI configuration and scripts |
| `chore` | Maintenance that does not touch src or tests |
| `revert` | Reverts a previous commit |

### Scope

Optional but recommended. A short noun in parentheses naming the area affected, for example `parser`, `ui`, `auth`. Omit it when the change is global or no single area fits.

### Summary

The summary is the text after `type(scope): `.

- It must complete the sentence **"Applying this commit will …"**. Write it in the imperative mood: `add`, `fix`, `remove`, not `added`, `fixes`, `adding`.
- It must **not contain issue references** (no `#123`, `JIRA-456`, `fixes #7`, or issue URLs). Put those in the footer.
- Keep the whole header at 72 characters or fewer.
- Start in lowercase and do not end with a period.

Check: "Applying this commit will add ability to parse arrays." reads correctly, so `feat(parser): add ability to parse arrays` is valid. "Applying this commit will fixed the bug" does not, so rewrite it.

### Body

Optional. Explain what changed and why, not how. Wrap lines at about 72 characters. Use it when the summary alone does not give enough context.

### Footer

Optional. Use it for:

- Issue references: `Closes #123`, `Refs #456`
- Breaking changes: `BREAKING CHANGE: description of what breaks and how to migrate`
- Co-authors or other trailers

### Breaking changes

Mark a breaking change with `!` after the type or scope (`feat(api)!: remove v1 endpoints`), a `BREAKING CHANGE:` footer, or both.

## Examples

```
feat(parser): add ability to parse arrays
```

```
fix(ui): correct button alignment
```

```
docs: update README with usage instructions
```

```
refactor: simplify data processing pipeline
```

```
chore: update dependencies
```

```
feat(auth)!: require email verification on registration

Users must now confirm their email address before they can log in.
This reduces spam accounts and enables password recovery.

BREAKING CHANGE: accounts created before this release must verify their
email at next login.
Closes #482
```

## Validation checklist

Before committing, verify:

- [ ] The type is one of the allowed types.
- [ ] The summary completes "Applying this commit will …" and is in imperative mood.
- [ ] The summary contains no issue references.
- [ ] The header is 72 characters or fewer.
- [ ] Issue references and breaking-change notes are in the footer.
- [ ] The commit contains one logical change.
