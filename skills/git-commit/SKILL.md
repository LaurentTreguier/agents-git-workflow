---
name: git-commit
description: Load this skill whenever creating a git commit or writing a commit
  message. Enforces conventional commit format, succinct messages, and an
  "Assisted-by" trailer.
---
# Git Commit

When creating a commit or drafting a commit message, follow these rules:

1. **Conventional commits.** Use the conventional commit format for the subject line: `type(scope): imperative summary`, e.g. `fix(auth): validate token expiry`. Allowed types include `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `chore`.
2. **Succinct messages.** Keep the subject line under 72 characters, lowercase, no trailing period. Only add a body when the change needs explanation beyond the subject; keep it brief and factual.
3. **Always add the trailer.** End every commit message with an `Assisted-by:` trailer naming the AI tool used, e.g.:
   ```
   Assisted-by: Vibe (GLM 5.3)
   ```
   Never use `Co-Authored-By:` for an AI tool; reserve it for human co-authors. Keep any existing trailers when amending someone else's commit and add yours.

Example:

```
fix(api): handle empty webhook payload

Assisted-by: Vibe (GLM 5.3)
```
