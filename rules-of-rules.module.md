# Rules of Rules — software-engineering module

> Module contribution (`MODULE-SPECIFICATION.md` §6.1): appended to the
> deployed `rules/Rules-of-Rules.md`, after the kernel's handbook, under
> `### From module software-engineering`. It never replaces kernel content.
> Its meta-rules are numbered in the module's namespace, `rr-SE-NNN`; the
> `rr-META-009`, `-010`, `-021` and `-022` they were before resolve to them
> through `module.yaml` `aliases:`, so what cites the old IDs stays valid.

This module's work is bugs (`BUG-`), requirements (`REQ-`), house-keeping
items (`HK-`) and tests (`TEST-`), each targeting the rules it serves;
features (`FEAT-`), roadmap items (`RM-`) and steps (`STEP-`) record ideas,
directions and work done, and target no rule of their own; decisions
(`ADR-`) record what was decided and name the rules they shape. Their fields,
statuses and files are the entity definitions' (`definitions/`) and
`ARTIFACT-LAYOUT.md`'s.

## The tier decides the artifact (SE-L1)

| Tier | When | What it needs |
|---|---|---|
| chore | no rule's behaviour changes: a typo, formatting, a comment, a dependency bump, a documentation fix | no artifact: one journal entry, `--tier chore`, no target |
| fix | restores the behaviour a documented rule describes | a `BUG-` targeting that rule; steps optional |
| feature | new or changed behaviour | a `REQ-` vetted against every rule document (`rr-META-001`), targeting or proposing rules; steps opened as the work happens, at least one before it closes; the tests its rules' test plans call for |

A house-keeping item records maintenance that may name "no rule" explicitly.
A bug never introduces a rule; new behaviour is always a requirement.

## 1. `rr-SE-001` Features are ideas; requirements are work

A `FEAT-` records a possible future capability — an idea, not a claim about
behaviour. It is never itself implemented or done. When work on it starts,
open a `REQ-` (never a `BUG-`) for the rules it needs; the feature records
which requirements came from it.

## 2. `rr-SE-002` Roadmap items decompose into requirements

An `RM-` row records a direction an outside source named. When it is worth
tracking, `/create-feature` opens a `FEAT-` for it; a roadmap item of real
size becomes several requirements, each with its own rules and steps,
rather than one oversized requirement. Its `Status` and `Linked` columns are
derived by `/show-backlog`, never a second source of truth. A named roadmap
whose rows are linked is retired, never deleted.

## 3. `rr-SE-003` Steps record the work as it happens

A `STEP-` is one concrete unit of work toward exactly one requirement or
bug (`Parent`): what was changed, run and verified. Open it when that work
starts, close it when it ends — never in advance, never backfilled. A step
inherits its parent's rules. A requirement or bug does not close while one
of its steps is open; a step is not `done` without its Verification, and
`abandoned` needs a reason there.

## 4. `rr-SE-004` Tests are grounded like requirements

A `TEST-` targets the rules it verifies, like a bug or a requirement, and
may name the requirements and steps it verifies (both optional, many to
many; `catalyst new` and `catalyst link` keep the back-references). A test
is not `Passing` without its Actual outcome from a real run; `Failing` and
`Disabled` say why there.

## 5. `rr-SE-005` Decisions are recorded, and superseded, never rewritten

A decision that shapes the project — a choice between alternatives that
someone later will ask about — is an `ADR-`: its context, the decision,
the alternatives weighed, its consequences, who took it (a person, never
an agent) and when, and the rules it shapes (`Rules`). A rule that a
decision introduces, changes or retires is named there, so the rule's
view shows the decision behind it. Once `Accepted` or `Rejected` a
decision is not rewritten: a change of mind is a new decision that names
it under `Supersedes`, and the old one becomes `Superseded`. A decision is
not work: it has no tier and no steps, and the work it calls for is a
requirement, a bug or a chore of its own.

## 6. `rr-SE-006` A requirement's tests answer its functional requirements one by one

Once a requirement's steps are done, its tests are written: comprehensive
tests that answer each functional requirement's acceptance criteria, one
functional requirement at a time, and run. Under each functional
requirement, a `- **Tests**:` item links them by their place in the code
(file and test name) and says when they last passed. A requirement is not
`Completed` while a functional requirement links no test (its guard,
requirements completed from 2026-12-10 on). A `TEST-` records, whenever it
can, where the test lives in the code (`Location`) and its last successful
run (`Last passed`); it is not `Passing` without the latter.

## Closing work: what `validate` cannot check

`catalyst validate` checks that a closed requirement names a step and that
each functional requirement links a test (rr-SE-006). The rest is judgment:
a requirement is `Completed` once its acceptance criteria and rule targets
are in the implementation and the linked tests pass, and a bug is `Closed` once its
test plan names the test covering the fix.
