# Migration 0.133.0 (module 4.2.0): each functional requirement links its tests

> Applies when a deployment of this module is synchronized to module `4.2.0` (`4.1.x` → `4.2.0`). The module needs
> kernel `0.133.0` or later, for the `subsections_have` guard and guards that apply from a date. Never re-run once
> applied.

## What changed

1. **`rr-SE-006`.** Once a requirement's steps are done, its tests are written, answering its functional
   requirements one by one, and run. Under each functional requirement, `- **Tests**:` links them by their place in
   the code and says when they last passed.
2. **A requirement's `Completed` guard** adds `subsections_have: "Functional requirements / Tests since
   2026-12-10"`: `catalyst status set` refuses `Completed` while a `### ` of `## Functional requirements` links no
   test. `catalyst check` does not flag a requirement completed before 2026-12-10, or one whose journal never
   records its completion.
3. **The requirement template** ends each functional requirement with `- **Tests**:`, as the type's next template
   version. Sync does not write it: add it with `catalyst migrate --apply --template REQ --template TEST` (both
   templates change), or record that you do not want it with `catalyst migrate --decline REQ`. Existing requirements
   keep their text.
4. **A test's `Location` and `Last passed`** (optional fields): where the test lives in the code, and its last
   successful run. A test is not `Passing` without `Last passed` (`nonempty: Last passed since 2026-12-10`: a test
   already `Passing` before then is not flagged).

## Steps

1. **Refresh the module** the ordinary sync way (`/sync-framework`): the guards and fields are read from the deployed
   module. Then add the new templates: `catalyst migrate --apply --template REQ --template TEST` (journaled).
2. **Open requirements:** a requirement not yet `Completed` gets a `- **Tests**:` item under each functional
   requirement once its steps are done; nothing is backfilled for completed ones.
3. **Version.** Record module `4.2.0` in `DEPLOYMENT.md`, and journal the files touched.
