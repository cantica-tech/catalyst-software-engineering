# Migration 0.126.0 (module 3.9.0): the module's default pull-request gates

> Applies when a deployment of this module is synchronized to module `3.9.0` (`3.8.x` → `3.9.0`). Kernel `0.126.0`
> or later applies the rules (`catalyst gate`, fw-STRUCTURE-000031); an older kernel ignores them. Never re-run once
> applied.

## What changed

1. `module.yaml` declares `pull_requests` (design 35 §4, REQ-000127). Its `block` rules: `cites-an-artifact`, every
   commit cites an artifact or rule ID, or is a `chore:`; and `no-finished-artifact`, no cited artifact was already
   finished or turned down when the commit was made (REQ and FEAT `Completed` or `Abandoned`, STEP `done` or
   `abandoned`, BUG `Closed` or `WontFix`, HK `Completed`, ADR `Rejected` or `Superseded`). A `Draft` artifact never
   blocks.
2. Its `propose` rules: a merge proposes a cited STEP → `done` (`step-done`) and a cited BUG → `Fixed`
   (`bug-fixed`), for the artifact's owner to confirm. A REQ is closed by hand.
3. The kernel reads them from the installed module each time. Nothing is copied into the deployment, and
   `IAM/gates.json` holds only the project's own changes.

## Steps

1. **Refresh the module** the ordinary sync way (`/sync-framework`).
2. **Judgment, with the Admin:** run `catalyst gate --rules` to see the rules in force. To change one, add a rule
   with its `id` to `IAM/gates.json`'s `pull_requests` section; to turn one off, list its `id` under `off`.
   `catalyst check` reports a malformed rule.
3. **Judgment:** to make the gate a required check, run `catalyst gate <base>..<head>` in the product repository's CI
   on each pull request. Until it runs there, nothing is enforced.
4. **Version.** Record module `3.9.0` in `DEPLOYMENT.md`, and journal the files touched.
