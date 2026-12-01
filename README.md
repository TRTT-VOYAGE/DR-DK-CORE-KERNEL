# DR-DK Core Kernel

**Project:** DR-DK SOVEREIGN AI OS  
**Role:** The policy, command-validation, task-state, and audit core shared by TRTT-VOYAGE automation projects.

## Mission

Provide a small, testable, provider-neutral kernel that turns an authenticated owner command into a validated task plan. The kernel must prevent fabricated identity, false completion claims, unauthorized actions, duplicate execution, and silent scope expansion.

## Current status

- Blueprint: proposed in [docs/CORE-KERNEL-BLUEPRINT.md](docs/CORE-KERNEL-BLUEPRINT.md).
- Runtime implementation: **not started**.
- GitHub comment-trigger automation: **not verified**.
- Cross-repository execution: **not implemented**.
- Production use: **not approved**.

## Design principles

1. Verify the actor from trusted GitHub event/API identity; never trust display names or comment text as proof.
2. Parse only explicit, versioned commands; ordinary discussion must not execute work.
3. Resolve the target repository against an owner-controlled allowlist.
4. Enforce least privilege, approval gates, idempotency, and one-task/one-PR discipline.
5. Record evidence and distinguish `PASS`, `FAIL`, `NOT TESTED`, `NOT VERIFIED`, and `BLOCKED`.
6. Never store or print secret values.
7. Keep provider adapters separate from policy decisions so GitHub, GitLab, Blogger, and Telegram cannot bypass the same controls.

## Delivery sequence

Blueprint → threat model → command schema → policy engine → audit/event model → unit tests → GitHub adapter pilot → owner-reviewed PRs.

No live automation is claimed until end-to-end tests prove it.
