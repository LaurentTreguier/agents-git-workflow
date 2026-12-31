---
name: git-commit
description: Load this skill whenever creating a git commit or writing a commit
  message. Enforces conventional commit format, strictly succinct messages,
  and a correctly formatted "Assisted-by" trailer.
---
# Git Commit

When creating a commit or drafting a commit message, follow these rules. They are strict — do not improvise.

## 1. Conventional commits

Use the conventional commit format for the subject line: `type(scope): imperative summary`.

Allowed types: `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `chore`.

Examples:
- `feat(auth): add OAuth2 login flow`
- `fix(api): handle empty webhook payload`
- `docs: update installation instructions`

**Existing style check:** Before committing, look at recent history (`git log --oneline -5`). If the existing commits do NOT follow conventional commit style, **ask the user** which style to use: "I notice recent commits don't follow conventional commit format. Should I match the existing style or use conventional commits?" Do not assume — ask.

## 2. Succinct messages — strict rules

**Subject line:**
- **MUST be 72 characters or fewer.** Count the characters before committing. If it's too long, shorten it — do not move content to the body.
- Lowercase, no trailing period.
- Use the imperative mood: "add feature" not "added feature" or "adding feature".

**Body:**
- **Default to NO body.** The subject line alone is sufficient in the vast majority of cases.
- Only add a body when the change is genuinely non-obvious and cannot be understood from the subject alone (e.g., a tricky workaround, a breaking change).
- If you add a body, keep it to 1-3 sentences maximum. No bullet points, no essay.
- **Wrap body lines at 72 characters.** This is the standard for git commit messages. Hard-wrap each line — do not let lines run long.

**Bad vs good:**

```
# BAD — too long (85 chars), verbose
feat(user-auth): implement the new OAuth2 authentication flow with token refresh

# GOOD — 48 chars, succinct
feat(auth): add OAuth2 login flow
```

```
# BAD — unnecessary body
fix(api): handle empty webhook payload

This commit adds a check for empty webhook payloads in the API endpoint
to prevent downstream processing errors when no data is received.

# GOOD — subject says it all, no body needed
fix(api): handle empty webhook payload
```

## 3. Assisted-by trailer — strict format

Every commit MUST end with an `Assisted-by:` trailer. The format is exactly:

```
Assisted-by: ToolName (ModelName)
```

- `ToolName` — the AI tool, capitalized (e.g., `Vibe`)
- `ModelName` — the model, in parentheses, exactly as the user/model provider names it (e.g., `Mistral 5 Flash`)
- Both parts are required. No exceptions.

**If you cannot reliably determine the tool name or model name, ASK THE USER before committing.** Do not guess, do not infer, do not use a placeholder. Ask: "What tool and model should I put in the Assisted-by trailer?"

**Correct examples:**
```
Assisted-by: Vibe (Mistral 5 Flash)
Assisted-by: Vibe (Mistral Large 4)
```

**Wrong examples (do not do these):**
```
Assisted-by: Vibe                         # missing model name
Assisted-by: vibe (mistral 5 flash)       # wrong case
Assisted-by: Mistral Vibe                 # missing parentheses and model
Assisted-by: Vibe (unknown)               # placeholder — ask the user instead
Assisted-by: AI                           # too vague
```

**Never use `Co-Authored-By:` for an AI tool.** Reserve it for human co-authors only. When amending someone else's commit, keep their existing trailers and add yours.

## Complete example

```
fix(api): handle empty webhook payload

Assisted-by: Vibe (Mistral 5 Flash)
```

That's it. Subject line, blank line, trailer. No body unless truly necessary.
