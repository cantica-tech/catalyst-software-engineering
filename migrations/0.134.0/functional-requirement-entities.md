# Migration 0.134.0 (module 5.0.0): functional requirements are entities, with their tests under them

> Applies when a deployment of this module is synchronized to module `5.0.0` (`4.2.x` → `5.0.0`). The module needs
> kernel `0.134.0` or later, for `parent_field`. Never re-run once applied.

## What changed

1. **A new type, `FR-NNNNNN` (functional requirement)**, in `functional-requirements/`, created by `/create-fr`. It
   belongs to one requirement (`Requirement`, which fills the requirement's `Functional requirements` back) and
   lists the tests that verify it (`Tests`). Its states are `Draft`, `Specified`, `Verified`, `Not testable` and
   `Dropped`. `Verified` needs at least one test, all of them closed. `Not testable` needs a `## Why no test` section
   (`rr-SE-007`).
2. **A requirement's `## Functional requirements` section** lists its FR entities, one line each
   (`` - `FR-NNNNNN` — <short title> ``), instead of holding their text. The requirement's `Tests` field is retired.
   Its `Completed` guard adds `children_closed: Functional requirements since 2026-12-10`, which replaces 4.2.0's
   `subsections_have`.
3. **A test's `Requirements` field is retired.** A test lists the functional requirements it verifies
   (`Functional requirements`, which fills each FR's `Tests` back). Through the kernel's `parent_field`, it is shown
   under the first one. A test still links its steps.
4. **`rr-SE-004` and `rr-SE-006` are amended, and `rr-SE-007` is new.** A test names functional requirements, never
   a whole requirement. Each functional requirement is verified by its passing tests. When no test can be written,
   the FR closes `Not testable` and says why.
5. **The requirement, test and FR templates** change, as the types' next template versions. Sync does not write
   them.

## Steps

1. **Refresh the module** the ordinary sync way (`/sync-framework`). Then add the new templates:
   `catalyst migrate --apply --template REQ --template TEST --template FR` (journaled).
2. **Preview the extraction.** From the criterion's root, run
   `python3 modules/software-engineering/migrations/0.134.0/extract_functional_requirements.py`. It lists, for every
   requirement with a `## Functional requirements` section, the FRs it will create and their tests. Show the preview
   to the user. Pass `--only REQ-NNNNNN` to limit it to some requirements, and `--as <userid>` to sign as someone
   other than the criterion's user.
3. **Apply it**, once the user agrees, with `--apply`. For each requirement, the script creates one FR per
   functional requirement (`/create-fr`), carrying its text and acceptance criteria. The FR's state follows the
   requirement's: `Draft`/`Proposed` give `Draft`, `Vetted`/`Active` give `Specified`, `Completed` gives `Verified`
   when the tests it names are all `Passing` (else `Specified`, its tests still to write), `Abandoned` gives
   `Dropped`. It links to each FR the tests its text names and the requirement's whole `Tests` list; a test older
   than 5.0.0 first gets its `Requirements` row renamed `Functional requirements` (5.0.2). An FR that names no test
   gets a `Draft` test, "Verify: &lt;title&gt;", with the requirement's targets and domain. It then drops the
   requirement's `Tests` row and its tests' `Requirements` rows, rewrites the section as the FR list, and journals the
   requirement's files. At the end it regenerates the indexes. A requirement that fails is reported and skipped; the
   others go on. Fix it and re-run with `--only`: since 5.0.2 the re-run reuses the FRs, tests and links the failed
   run already made (the preview says `reuse FR-…`), so nothing is duplicated.
4. **Review the generated tests.** Each `Draft` test is a placeholder. Write it, or close its FR `Not testable` with
   a `## Why no test` section.
5. **Version.** Record module `5.0.0` in `DEPLOYMENT.md`, and journal the files touched.
