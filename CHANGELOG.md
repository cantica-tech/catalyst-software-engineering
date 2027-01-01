# Changelog

What each version of the `software-engineering` module changes for a deployment. A version that changes an entity's
shape has a migration in [`migrations/`](migrations/migrations.md), which also records the versions before this
changelog started.

## 5.3.1 — 2027-01-01

Requires kernel `0.144.0`. No migration: no file changes shape.

- The `test` definition has a version 2, which says that a `Disabled` test is closed and verifies nothing. A project
  keeps the definition it has (INV-23) until `/migrate-definition test 2`; a new project gets version 2.

## 5.3.0 — 2027-01-01

Requires kernel `0.144.0`, for its `children_status` guard. No migration: no file changes shape.

- A `Disabled` test is closed: it leaves the backlog. It needs its Actual outcome written, saying why, to be moved
  there; tests disabled before are spared.
- A functional requirement is still `Verified` only when all its tests are `Passing`: a `Disabled` one does not count,
  closed or not.

## 5.2.1 — 2026-12-29

Requires kernel `0.139.0`. No migration: only the texts change.

- The module's texts say what its table of who decides each part of a requirement does from kernel `0.142.0`, once an
  admin turns it on with `catalyst merge on` (catalyst REQ-000149-yCNjAMXO). The table itself is the same.

## 5.2.0 — 2026-12-26

Requires kernel `0.139.0`. No migration: no file changes shape.

- The module declares who decides each part of a requirement when two people change it at once (`merge` in
  `module.yaml`, catalyst REQ-000145-yCNjAMXO, ADR-000053). It settles no merge yet: `catalyst merge table` shows it
  and `catalyst merge report` says what it would have decided. A criterion changes a line in its `IAM/merge.json`.
- A Stakeholder's reconciliation level is `propose`, no longer `none`: they may propose a change with `catalyst
  propose`, for others to decide. It reaches people once the roles are provisioned again in the identity provider.

## 5.1.0 — 2026-12-17

Requires kernel `0.134.0`; the change takes effect from kernel `0.138.0`. No migration: no file changes shape.

- `BUG` is marked `in_brief`, ranked by `Severity` (`brief_order`): `catalyst brief <file>` shows the bugs a file had
  before, the most severe first, without `--type` or `--order` (catalyst REQ-000142-yCNjAMXO).

## 5.0.3 — 2026-12-11

Requires kernel `0.134.0`. No migration: a deployment's roadmap rows keep their columns.

- A roadmap row's `Linked` may name a `BUG-`: a roadmap item can turn out to be a fix (SE-L1). `/show-backlog` counts
  it like a requirement: the row is `In progress` while the bug is open and `Done` once it is `Closed` or `WontFix`
  (catalyst BUG-000083-yCNjAMXO).

## 5.0.2 — 2026-12-11

Requires kernel `0.134.0`. Fixes the 0.134.0 migration script (catalyst BUG-000081-yCNjAMXO).

- A test written before 5.0.0, which keeps the retired `Requirements` row and has no `Functional requirements` row,
  gets that row renamed before the script links it, journaled; the link no longer fails.
- A re-run finishes a requirement a failed run left half-way. It reuses the functional requirements already made (by
  title), and the tests and links they already hold, instead of creating them again. A requirement counts as migrated
  once its section lists every functional requirement it has.

## 5.0.1 — 2026-12-11

Requires kernel `0.134.0`. Fixes the 0.134.0 migration script (catalyst BUG-000080-yCNjAMXO); re-run its preview if
you previewed with 5.0.0.

- A functional requirement's title reads its wrapped lines as one, and a title cut at 100 characters never leaves a
  code span open.
- A completed requirement's functional requirement is `Verified` only when the tests it names are all `Passing`, as
  its guard requires; otherwise it is `Specified`, its tests still to write.

## 5.0.0 — 2026-12-10

Requires kernel `0.134.0` (`parent_field`). Migration:
[`0.134.0/functional-requirement-entities.md`](migrations/0.134.0/functional-requirement-entities.md).

- **Functional requirements are entities** (`FR-NNNNNN`, `/create-fr`, catalyst REQ-000136-yCNjAMXO). Each belongs
  to one requirement, which lists it in `## Functional requirements`. Its states are `Draft`, `Specified`,
  `Verified`, `Not testable` and `Dropped`. A requirement completes only once its FRs are closed.
- **Tests verify functional requirements.** A test's `Requirements` field becomes `Functional requirements`, and it
  is shown under the first one (`parent_field`). A requirement's `Tests` field is retired.
- **`rr-SE-007`:** a functional requirement no test can verify closes `Not testable`, saying why in `## Why no test`.
  `rr-SE-004` and `rr-SE-006` are amended to match.
- **The migration script** `extract_functional_requirements.py` extracts every requirement's functional requirements,
  links their tests, and creates a `Draft` test for each FR that has none. It previews by default.
- **`/write-instructions` is declared in `module.yaml`** and granted to the tech lead and the developer (catalyst
  RM-000046-yCNjAMXO).
- The 0.133.0 migration names both templates it changes: `catalyst migrate --apply --template REQ --template TEST`
  (catalyst RM-000045-yCNjAMXO).

## 4.2.0 — 2026-12-10

Each functional requirement links its tests, and a test records its `Location` and `Last passed`
(catalyst REQ-000135-yCNjAMXO). Migration: [`0.133.0/functional-requirement-tests.md`](migrations/0.133.0/functional-requirement-tests.md).
