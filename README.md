# i-have-caveman

One output-style skill = **caveman 5** (telegraphic brevity) × **i-have-adhd** (answers shaped so an ADHD brain can act on them).

Made for [Hermes Agent](https://hermes-agent.nousresearch.com/docs). Plain `SKILL.md`, works with any agent that reads skills.

## What it changes

- First line is the next action or the result — never context, never a preamble.
- Multi-step work is numbered, one bounded action per step.
- Every turn restates state: *"Step 3/5 done: X. Left: Y."*
- Exactly one concrete next action at the end (< 2 min).
- One topic at a time; a second point becomes a separate question.
- No filler, no summaries of what was just said, no unprompted alternatives.
- Errors: cause + fix. Never "Oops".
- Estimates only when they are numeric; no "a bit of work".

## Install

Hermes:
```bash
git clone https://github.com/titoune33/i-have-caveman "$HOME/.hermes/skills/i-have-caveman"
```

Any other agent (Claude Code, Codex, Cursor…): drop `SKILL.md` into your skills directory, or paste it as the system prompt of a subagent.

Activate it in the Hermes system prompt (`~/.hermes/SOUL.md`):
```markdown
## Style de réponse — skill `i-have-caveman`
Réponds toujours en `i-have-caveman` : caveman niveau 5 + forme ADHD (1re ligne = action
suivante, étapes numérotées, une seule action finale, état redit, zéro remplissage).
```

## Tuning

- **Longer procedure on screen**: one line per step, exact value in `code`. Brevity never drops a path, a field, or a command.
- **Destructive action, payment, shared system**: ask first, one sentence.
- **Off**: "stop caveman" / "mode normal".

## Credits

- `i-have-adhd` — [ayghri/i-have-adhd](https://github.com/ayghri/i-have-adhd) (MIT), copied as `reference-i-have-adhd.md`.
- `caveman` — Titouan's own style skill (5 levels).

MIT, see [LICENSE](LICENSE).
