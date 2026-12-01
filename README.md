# DR-DK Core Kernel

**Project:** DR-DK SOVEREIGN AI OS  
**Role:** Shared policy, command-validation, task-state, and audit core.

## Mission

Turn an authenticated, explicit owner command into a deterministic, policy-checked task plan. Prevent spoofed identity, unauthorized scope, duplicate planning, unsafe execution, and false completion claims.

## Current implementation

- **Pure Python policy core:** implemented in `kernel/core.py`.
- **Command contract:** strict one-line `/drdk plan` and `/drdk status` parsing.
- **Identity gate:** requires configured numeric GitHub actor ID; login is a consistency check, not identity proof.
- **Scope gate:** explicit repository targets must exist in the configured allowlist.
- **Planner:** deterministic task ID/idempotency key; plan generation has no side effects.
- **State machine:** validates allowed task transitions and rejects invalid/terminal-state changes.
- **Tests:** unit tests in `tests/test_core.py`; GitHub Actions workflow in `.github/workflows/kernel-tests.yml`.
- **Threat model:** initial risks and remaining adapter controls in `docs/THREAT-MODEL.md`.

## Safety boundary

- `/drdk run` is intentionally disabled.
- No webhook receiver, GitHub App adapter, durable task database, scheduler, cross-repository execution, or 24/7 agent exists yet.
- No merge, deploy, deletion, DNS/security change, Blogger publication, or Telegram send is implemented.
- The Actor object must be populated by a future trusted adapter; the library itself does not authenticate GitHub events.
- Production use is **not approved** until adapter, persistence, replay, and end-to-end security tests pass.

## Run locally

```bash
python -m compileall -q kernel tests
python -m unittest discover -s tests -v
```

## Next milestones

1. Versioned JSON Schemas for command, task, and audit envelopes.
2. Durable append-only task ledger with concurrency-safe idempotency.
3. Trusted GitHub webhook/App adapter with signature and actor verification.
4. Dry-run pilot in one explicitly approved repository.
5. Owner-reviewed feature branches and PRs; no autonomous merge.

No live automation is claimed until end-to-end evidence proves it.
