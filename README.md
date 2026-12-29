# Software Engineering Process Module

Standard software engineering process module for Catalyst.

This module declares entity types, template artifacts, and slash-command specifications for managing software engineering processes within a Catalyst deployment.

## Contents

- **`module.yaml`**: The module in catalyst's module format v3: its metadata, tiers, default pull-request gates, the namespace `SE` of its meta-rules (`rr-SE-NNN`) and invariants (`INV-SE-n`) with `aliases:` for the IDs they had before, and its entity types (`BUG`, `REQ`, `HK`, `TEST`, `STEP`, `FEAT`, `ADR`, `RM`) — fields, states, guards, sections and definitions — from which catalyst generates each type's item template and definition.
- **`version.txt`**: Module version indicator, the same as `module.yaml`'s `version`.
- **`templates/`**: The templates catalyst does not generate: the backlog, a named roadmap's file, and the requirements and features indexes.
- **`code-of-conduct.module.md`**: The module's document types and slash commands (`create-req` and its alias `create-requirement`, `create-bug`, `create-test`, `create-feature`, `create-step`, `create-adr`, `show-backlog`, `write-instructions`, `roadmap` (its old `roadmap-add|remove|update|merge` kept as aliases)), composed into the deployed `CODE-OF-CONDUCT.md` §4; agents get them as prompts of the `catalyst mcp` server, and no command file is written into a project.
- **`guides/`**: The module's writing guides (kernel `MODULE-SPECIFICATION.md` §6.7, fw-STRUCTURE-000039), each a versioned template declared under `guides:` in `module.yaml`: `instruction-files` says how to write an agent's instruction files (`**/*.instructions.md`, `**/copilot-instructions.md`, `**/AGENTS.md`, `**/CLAUDE.md`, `**/GEMINI.md`, `**/QWEN.md`). Catalyst renders it once into the criterion's `guides/`, `{{agent}}` and `{{project}}` filled from the deployment, and `catalyst guide for <path>` serves it only for those files, never for code; `/write-instructions <path>` writes one against it.
- **`definitions/`**: The backlog's frozen, versioned definition (`MODULE-SPECIFICATION.md` §6.3); the entity types' definitions are generated from `module.yaml`.
- **`migrations/`**: One-time migrations for the module's entity shapes, indexed in `migrations/migrations.md`.
- **`INVARIANTS.module.md`**: The module's invariants (INV-5/16/26 module parts, INV-SE-1, INV-SE-2, INV-SE-3, INV-SE-4, INV-SE-5), read together with the kernel's `INVARIANTS.md`.

## The development-artifact layer

The module supplies the dev-artifact layer of catalyst's chain
(work items → dev artifacts → rules → rules of rules). Its grounding type
is `rule`: `REQ-`/`BUG-`/`HK-`/`TEST-` artifacts each target (or propose) a
rule, which belongs to a domain.

- **Ceremony tiers.** Every change is a **chore** (no rule's behaviour
  changes: one journal entry, no artifact), a **fix** (a `BUG-` restoring
  a documented rule, steps optional) or a **feature** (a `REQ-` with at
  least one step before it closes). The agent states the tier before
  starting and escalates if the change grows (INV-SE-4).
- **Features and roadmaps.** Sitting above the chain, `FEAT-NNNNNN`
  feature entries (`features/`) are a separate, optional,
  **non-rule-linked** layer — a place to write down new or future app
  functionality before it's ready to be measured. A feature is never
  itself implemented: when work on one starts, that work is tracked as a
  `REQ-NNNNNN` (never a `BUG-NNNNNN`), vetted against every rule, assigned
  a domain, and measured (INV-SE-1). Features can be bulk-populated from
  named roadmaps (`development/roadmaps/<name>.md`, one file per external
  source ingested via `/roadmap add|update|merge`, retired via
  `/roadmap remove`), which hold `RM-NNNNNN` items triaged into a `FEAT-`
  when someone decides one's worth tracking. A roadmap row's `Linked`
  field names every `FEAT-`/`REQ-`/`BUG-` associated with it — a roadmap item of
  real size decomposes into more than one requirement (INV-SE-3).
- **Steps.** Below a requirement or a bug, `STEP-NNNNNN` records
  (`steps/`) are one concrete unit of implementation work — files touched,
  commands run, how it was verified — created via `/create-step` as work
  happens. A requirement needs at least one before it closes; a bug's are
  optional. Neither reaches a closed state until every step opened
  against it is done or abandoned (INV-SE-4).
- **Functional requirements.** Each functional requirement of a requirement
  is an `FR-NNNNNN` record (`functional-requirements/`), created with it via
  `/create-fr`, listed in the requirement's `## Functional requirements`
  section and inheriting its rule target. It is `Verified` once its tests
  all pass, or `Not testable` with the reason none can be written; a
  requirement is not `Completed` while one is open (rr-SE-006, rr-SE-007).
- **Tests.** `TEST-NNNNNN` records (`tests/`) are a fourth rule-targeting
  dev-artifact type, created via `/create-test` with their own
  `Targets`/`Domain`. A test names the `(0,n)` functional requirements and
  `(0,n)` steps it verifies, and is shown under the first functional
  requirement; the other side's `Tests` field is back-filled automatically
  (INV-SE-5). At least one test is planned for each functional requirement
  when it is created.
- **Backlog.** `development/BACKLOG.md` is seeded from
  `templates/backlog.template.md` and overwritten in full by
  `/show-backlog` on every run, which also refreshes every roadmap's
  Status/Linked columns — never hand-edited, not an artifact type, no
  `templates/` of its own (INV-SE-2).

Every dev artifact, step, feature, and roadmap item carries a
`Signed-off-by` field, and every ID carries its signer's `userid` suffix
(INV-16, INV-26).

## Deployed layout

Each entity type gets the kernel's uniform artifact-type shape (kernel
`ARTIFACT-LAYOUT.md`, INV-20: a versioned `templates/` subdirectory, a
`README.md`, and a catalog):

```
    requirements/      requirements.md   TEMPLATE-REQUIREMENT-vN.md
    functional-requirements/ functional-requirements.md TEMPLATE-FUNCTIONAL-REQUIREMENT-vN.md
    steps/             steps.md          TEMPLATE-STEP-vN.md
    tests/             tests.md          TEMPLATE-TEST-vN.md
    features/          features.md       TEMPLATE-FEATURE-vN.md
    development/
        roadmaps/      roadmaps.md       TEMPLATE-ROADMAP-vN.md
        bugs/          bugs.md           TEMPLATE-BUG-vN.md
        house-keeping/ house-keeping.md  TEMPLATE-HOUSE-KEEPING-vN.md
        BACKLOG.md     # generated by /show-backlog (INV-SE-2)
```

## Roles

This module declares and owns its roles (`roles` in `module.yaml`,
fw-IDENTITY-000020, kernel `0.130.0` or later). Each grants only this
module's commands; `catalyst role document` composes them for the provider.

| Role (`id`) | What it does here | Reconciliation |
|---|---|---|
| Product Owner (`product-owner`) | approve and prioritize requirements, `/create-req`, `/create-feature`, `/roadmap`, `/show-backlog` | `propose` |
| Scrum Master / Delivery Lead (`scrum-master`) | review the open work, `/roadmap`, `/show-backlog` | `propose` |
| Tech Lead / Architect (`tech-lead`) | vet a requirement's rule target(s), `/create-adr`, `/create-req`, `/create-step` | `full` |
| Developer (`developer`) | implement requirements and bugs, `/create-bug`, `/create-req`, `/create-step`, `/create-test` | `propose` |
| QA / Tester (`qa`) | verify a rule's test coverage, `/create-bug`, `/create-test` | `propose` |
| Stakeholder (`stakeholder`) | propose feature ideas and roadmap items | `propose` |

## Who decides each part of a requirement

`merge` in `module.yaml` (catalyst ADR-000053, kernel `0.139.0` or later) says
which role decides each part of a requirement, and which may write it.
`catalyst merge table REQ` shows it. It decides nothing until an admin of the
criterion turns it on with `catalyst merge on` (kernel `0.142.0` or later).
From then on:

- who decides a part changes it directly;
- who may write it proposes a change, which goes to who decides;
- anyone else's change to it waits as a proposal, or is refused.

It settles no merge: two people who both decide a part and change it at once
are asked. `catalyst merge report` says what it would have decided.

| Part | Decides | May write |
|---|---|---|
| Title, `Feature`, Summary | Product Owner | Developer, Tech Lead |
| `Targets` (a list: both sides' changes apply), `Domain` | Tech Lead | |
| Design / implementation plan | Tech Lead | Developer |
| Test plan | QA | Developer |
| `Assignee` | Scrum Master | Developer, Tech Lead |
| Every other part | an admin | |

A line gives the right to its part, and to nothing else. A criterion replaces
a line in its `IAM/merge.json`.

## Pull-request gates

From kernel `0.126.0`, `catalyst gate <range>` checks a product pull
request's commits against this module's default rules (`pull_requests`
in `module.yaml`, design 35 §4):

- every commit cites an artifact or rule ID, or is a `chore:`;
- no cited artifact was already finished or turned down when the commit
  was made: REQ and FEAT `Completed` or `Abandoned`, STEP `done` or
  `abandoned`, BUG `Closed` or `WontFix`, HK `Completed`, ADR `Rejected`
  or `Superseded`. A `Draft` artifact never blocks.

A merge proposes a cited STEP → `done` and a cited BUG → `Fixed`, for the
artifact's owner to confirm; a REQ is closed by hand. A project changes
these rules in its `IAM/gates.json` (`catalyst gate --rules` lists them).

## License

Apache License 2.0 — see `LICENSE`. Contribution and security policies are
those of the [catalyst](https://github.com/cantica-tech/catalyst) repository.
