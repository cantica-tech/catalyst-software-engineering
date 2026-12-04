# Migration 0.130.0 (module 4.1.0): the instruction-files guide covers CLAUDE.md, GEMINI.md and QWEN.md

> Applies when a deployment of this module is synchronized to module `4.1.0` (`4.0.x` → `4.1.0`). The module needs
> kernel `0.130.0` or later, as `4.0.0` did. Never re-run once applied.

## What changed

1. **Wider globs.** The guide `instruction-files` applies to `**/CLAUDE.md`, `**/GEMINI.md` and `**/QWEN.md` as well
   as `**/*.instructions.md`, `**/copilot-instructions.md` and `**/AGENTS.md`: the context files Claude Code, Gemini
   CLI and Qwen Code load on their own are instruction files too. `catalyst guide for <path>` now serves the guide
   for them, and `/write-instructions` accepts them.
2. **Same guide.** Its version stays `1`; the deployed `guides/instruction-files.md` is not re-rendered. Nothing is
   written into the project.

## Steps

1. **Refresh the module** the ordinary sync way (`/sync-framework`): the globs are read from the deployed module.
2. **Judgment:** a `CLAUDE.md`, `GEMINI.md` or `QWEN.md` the project already has may be revised with
   `/write-instructions <path>`; nothing is changed without the user's yes.
3. **Version.** Record module `4.1.0` in `DEPLOYMENT.md`, and journal the files touched.
