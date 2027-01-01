# `test` — entity definition (v2)

| Field | Value |
|---|---|
| **Entity type** | `test` |
| **Version** | 2 |

## Description

A `TEST-NNNNNN` verifies that a targeted rule actually holds — a development
artifact like `BUG-`/`REQ-`/`HK-`, always carrying its own `Targets`/`Domain`
and subject to the same "no development without a targeted rule" gate. On top
of that, a test names the functional requirements (`FR-`) it verifies and may
name the steps it verifies — many to many: one functional requirement or step
may be verified by several tests, and one test may verify several of them.
Lives in `tests/`, created via `/create-test`.

States: `Draft`, `Active`, `Passing`, `Failing`, `Disabled`; closed:
`Passing`, `Disabled`. A `Disabled` test says why in its Actual outcome. It is
closed, so it leaves the backlog, but it verifies nothing: a functional
requirement is `Verified` only when all its tests are `Passing`.

(v2 corrects v1, which in projects deployed before module 5.3.0 names only
`Passing` as closed, and in older ones says a test names requirements where it
now names functional requirements.)
