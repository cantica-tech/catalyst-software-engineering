# How to review an instruction file

*One-page checklist · {{agent}} · {{project}}*

> **GOAL**
> Every line must change what {{agent}} does. If it doesn't, cut it. For
> each rule, decide: **keep**, **rewrite**, **move**, or **delete**.

**Contents**

1. Where rules belong
2. Review each rule
3. Red flags
4. Test after editing
5. Reviewer rules

## 1. Where rules belong

- **Every-task rules** → Root `.github/copilot-instructions.md` or
  `AGENTS.md` (one, not both). Keep it tiny.
- **Area rules** → `.github/instructions/<topic>.instructions.md` with a
  quoted `applyTo` glob.
- **Procedures / checks** → Procedures → skills. Deterministic checks →
  linters, tests, hooks.
- **Personal preferences** → Your personal instructions, never the repo.

## 2. Review each rule

| Check | Ask | Fix |
|---|---|---|
| **Need** | What mistake does this rule prevent? Can the agent infer it from code? | Cut directory trees, stack lists copied from config, generic advice. |
| **Accuracy** | Do paths, commands, links, and examples still work? | Fix or delete. Remove stale rules and old model workarounds. |
| **Scope** | Useful on every task? For a scoped file: does `applyTo` match one intended path and skip one it shouldn't? | Move area rules to an `applyTo` file. `applyTo: "**"` → root file instead. |
| **Actionable** | Clear trigger and action you can verify in the diff? Why stated when non-obvious? | Turn statements into actions. Add the reason in one clause. |
| **Right layer** | Is this a procedure, a format rule, or a hard rule? | Procedure → skill. Format → linter. Must-never-happen → hook or branch protection. |
| **No conflicts** | Does it contradict or duplicate another line or file? | Edit or narrow the original rule. No "ignore/override" rule elsewhere. |

## 3. Red flags

| ✗ Avoid | ✓ Do instead |
|---|---|
| Role and prompt tricks: "You are a world-class engineer", "Think step by step". | Delete. They burn tokens on every request. |
| Vague rules: "Be smart", "Modern look". | State the exact choice: named fonts, template path, count. |
| Rule with no reason: "Never edit HTML by hand." | Add the why: "HTML is generated from MD; edits are overwritten." |
| Contradictions: "Delete outdated" + "Archive, never delete". | Pick one rule. State exceptions in that same rule. |
| Formatting rules: indentation, quotes, semicolons. | Linter or formatter config. |
| Situational rules: quizzes, deploy steps, slide styling. | A skill, template, or `applyTo` file. |
| Critical rules trusted to prose: "Never push to main". | Hook or branch protection. Instructions are guidance, not guarantees. |

## 4. Test after editing

1. Save. Open a fresh chat in the same folder.
2. Ask for a task that relies on the rule. Don't repeat the rule in the
   prompt.
3. Confirm the file loaded: check that {{agent}} lists it among the
   instructions or references it used (in VS Code: expand **Used N
   references**, or check Agent Debug Logs).
4. Check the diff or tool calls. Loaded does not mean followed.

## 5. Reviewer rules

- Don't nitpick a rule that works. Rewording a clear sentence changes
  nothing.
- When unsure, cut. Add it back if the agent starts making that mistake.
- Prefer one good file over two half-reviewed ones.
