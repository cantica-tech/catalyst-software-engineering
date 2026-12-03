# Migration 0.129.0 (module 3.10.0): the instruction-files guide

> Applies when a deployment of this module is synchronized to module `3.10.0` (`3.9.x` → `3.10.0`). Requires kernel
> `0.129.0` or later, which reads a module's guides (fw-STRUCTURE-000039). Never re-run once applied.

## What changed

1. `module.yaml` declares the guide `instruction-files` (REQ-000132): how to write an agent's instruction files,
   `**/*.instructions.md`, `**/copilot-instructions.md` and `**/AGENTS.md`. Its v1 template is
   `guides/instruction-files/TEMPLATE-GUIDE-INSTRUCTION-FILES-v1.md`; `{{agent}}` names the deployment's agent.
2. The §4 command `/write-instructions <path> [<intent>]` writes or revises one such file against the guide, and
   refuses any other file.

## Steps

1. **Refresh the module** the ordinary sync way (`/sync-framework`). `catalyst sync apply` renders the guide into
   the criterion's `guides/instruction-files.md`; nothing is written into the project.
2. **Judgment:** an instruction file the project already has may be revised with `/write-instructions <path>`; the
   guide asks for each rule whether to keep, rewrite, move or delete it. Nothing is changed without the user's yes.
3. **Version.** Record module `3.10.0` in `DEPLOYMENT.md`, and journal the files touched.
