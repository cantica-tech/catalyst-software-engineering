# Migration 0.130.0 (module 4.0.0): the module declares and owns its roles

> Applies when a deployment of this module is synchronized to module `4.0.0` (`3.10.x` → `4.0.0`). The module needs
> kernel `0.130.0` or later (fw-IDENTITY-000020, catalyst REQ-000134). Never re-run once applied.

## What changed

1. **Its roles are its own.** `module.yaml` `roles` declares Product Owner, Scrum Master / Delivery Lead,
   Tech Lead / Architect, Developer, QA / Tester and Stakeholder, under the provider ids they already had
   (`product-owner`, `scrum-master`, `tech-lead`, `developer`, `qa`, `stakeholder`). Nobody is reassigned.
2. **They grant only this module's commands**: the `/create-…` commands of its types, `/roadmap` and
   `/show-backlog`. The commands the catalyst kernel owns are granted by the kernel's roles, which this module does
   not name.

## Steps

1. **Refresh the module** the ordinary sync way (`/sync-framework`). `catalyst sync apply` rewrites the criterion's
   roles template so that each role is held under its owner (the kernel's migration `0.130.0`).
2. **Judgment, with the provider's admin and the user's assent:** provision the roles again
   (`catalyst role document > roles.json`, then `catalyst-users roles provision roles.json`). It adds this module's
   grants and deletes nothing.
3. **Judgment, with the provider's admin and the user's assent:** before this release, these roles also held the
   kernel's commands. Give each person the kernel role that matches what they do, then remove those grants from
   these roles in the provider. The kernel's migration `0.130.0` lists the kernel's roles and their commands.
4. **Version.** Record module `4.0.0` in `DEPLOYMENT.md`, and journal the files touched.
