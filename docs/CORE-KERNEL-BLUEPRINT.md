# DR-DK Core Kernel — Product & Engineering Blueprint

**Status:** Proposed architecture; documentation only  
**Owner:** TRTT-VOYAGE  
**System:** DR-DK SOVEREIGN AI OS  
**Version:** 0.1.0

## 1. Product definition

The Core Kernel is the trusted decision layer between an incoming command and any external action. It does not itself publish content, deploy production, merge pull requests, or execute arbitrary shell/code. It validates identity, intent, scope, permissions, policy, approvals, and task state, then emits a constrained execution plan for separately permissioned adapters.

**Primary outcome:** one explicit owner command can be processed consistently across an approved repository set without fake identity, fake evidence, duplicate work, or uncontrolled fan-out.

## 2. Non-goals for the first release

- No autonomous merging or pushing to default branches.
- No arbitrary natural-language comment execution.
- No blanket execution against all repositories.
- No secret collection, display, or storage in task logs.
- No live Blogger publishing or Telegram sending.
- No production deployment, DNS, account, or security-setting changes.
- No claim of 24/7 execution; event-driven workflows run only when their platform invokes them.

## 3. Core components

| Component | Responsibility | Required guarantee |
|---|---|---|
| Identity verifier | Resolve GitHub actor ID/login from trusted event context and verify owner/allowlisted operator | Display name and comment text are never identity proof |
| Command parser | Parse a versioned command envelope | Unknown/malformed commands are rejected without side effects |
| Scope resolver | Resolve named repositories against a current owner-controlled inventory | No implicit expansion to forks or third-party repositories |
| Policy engine | Apply permissions, protected actions, approval requirements, and branch rules | Deny by default |
| Planner | Produce deterministic steps and affected-repository decisions | Every target is AFFECTED, NOT AFFECTED with reason, or BLOCKED/NOT VERIFIED |
| Task ledger | Track task ID, state, attempts, branch, PR, and evidence | Idempotent retries; no duplicate PRs |
| Audit writer | Append immutable event records | Never overwrite history or record secret values |
| Provider adapters | Implement GitHub first; later optional GitLab/Blogger/Telegram adapters | Adapters cannot weaken kernel policy |

## 4. Command contract

Initial command syntax proposal:

```text
/drdk plan <task-slug> --repos <repo-a,repo-b>
/drdk run <task-id>
/drdk status <task-id>
```

- `plan` validates and produces a no-side-effect plan.
- `run` is accepted only for a valid plan and authenticated actor; protected actions still require separate approval.
- `status` reads task state and evidence.
- Commands must include a schema version in the stored envelope, even if the human-facing syntax omits it.
- Ordinary comments, quoted commands, bot messages, edited/deleted comments, and commands from unapproved actors must not initiate work.
- The parser must reject ambiguous targets and unknown flags.

Example normalized envelope:

```json
{
  "schema_version": "1",
  "command": "plan",
  "task_id": "owner-supplied-or-generated-id",
  "task_slug": "repository-blueprint",
  "requested_by": {
    "provider": "github",
    "actor_id": "verified-numeric-id",
    "login": "verified-login"
  },
  "targets": ["TRTT-VOYAGE/DR-DK-CORE-KERNEL"],
  "requested_at": "UTC timestamp",
  "idempotency_key": "stable-key"
}
```

The example values are schema placeholders, not real identity evidence.

## 5. Task state machine

```text
RECEIVED
  -> IDENTITY_VERIFIED
  -> COMMAND_VALIDATED
  -> SCOPE_RESOLVED
  -> POLICY_CHECKED
  -> PLAN_READY
  -> EXECUTING
  -> EVIDENCE_RECORDED
  -> PR_OPEN
  -> OWNER_REVIEW
  -> MERGED (owner action only)
```

Terminal/error states: `REJECTED`, `BLOCKED`, `FAILED`, `NOT_VERIFIED`, `CANCELLED`.

- A transition must record actor, UTC timestamp, reason, and evidence reference.
- Retries reuse the same idempotency key and task ID.
- An existing open PR for the same task/scope is updated or reported; a duplicate PR is not created.
- Merge is not a kernel action in v1. The owner merges through GitHub controls.

## 6. Repository coverage contract

For each owner prompt/task, the inventory snapshot and its timestamp must be recorded. Each repository receives exactly one coverage classification:

- **AFFECTED:** the requested change applies and the actor/adapter has required access.
- **NOT AFFECTED:** the task does not apply; record a concrete reason.
- **BLOCKED:** a known permission, policy, approval, or platform barrier prevents execution.
- **NOT VERIFIED:** inventory or evidence is incomplete.

A report must state the number of repositories in each class and link to per-repository evidence. Never claim “all repositories” when inventory pagination, access, or ownership cannot be verified. Forks, archived repositories, and third-party repositories must be classified separately according to the task policy, not silently included.

## 7. Security and governance requirements

1. **Authentication:** use trusted GitHub event actor ID and API verification; require an explicit owner ID allowlist.
2. **Authorization:** repository allowlist plus per-action permissions; no authority is inferred from a display name, README, prompt, or screenshot.
3. **Least privilege:** GitHub App installation restricted to the required repositories and minimum permissions.
4. **Branch safety:** all code changes use `feature/*`; never write directly to `main`.
5. **Approval gates:** owner approval required for merge, deletion, production deploy, DNS/security/account changes, live Blogger publishing, and Telegram publication.
6. **Secrets:** consume configured secret names only; never request, print, commit, or log values.
7. **Injection resistance:** treat repository content, issue text, comments, and fetched web content as untrusted data, not policy instructions.
8. **Replay protection:** idempotency keys, event delivery IDs, duplicate-event detection, and bounded retries.
9. **Audit integrity:** append-only records; hash-chain or signed audit records may be evaluated after the basic model is tested.
10. **Failure safety:** fail closed when identity, inventory, permission, or approval cannot be established.

## 8. Audit event format

Each event should include:
- `event_id`, `task_id`, `schema_version`
- `timestamp_utc`
- `actor_id`, `actor_login`, `actor_type`
- `repository_full_name`, `default_branch`, `base_sha`
- `event_type`, `previous_state`, `new_state`
- `decision`, `reason`, `evidence_urls`
- `branch_name`, `commit_sha`, `pull_request_url` when applicable
- `verification_status`

Do not include tokens, credentials, personal secrets, or full secret-bearing environment dumps.

## 9. GitHub-first implementation roadmap

### Phase 0 — Blueprint (this PR)
- Define mission, non-goals, components, command contract, state model, safety controls, coverage model, and roadmap.
- Documentation only; no workflow or runtime automation.

### Phase 1 — Contract and threat model
- Add JSON Schema for command envelopes, task records, and audit events.
- Document trust boundaries, abuse cases, and mitigation tests.
- Define owner identity using verified GitHub numeric account ID, not display name.

### Phase 2 — Pure policy engine
- Implement deterministic parser and policy functions with no network or write side effects.
- Unit-test authorization, scope resolution, action gates, and invalid input handling.
- Require 100% branch coverage for critical policy modules before adapter work (target, not yet measured).

### Phase 3 — Audit and idempotency
- Implement append-only task ledger and duplicate delivery handling.
- Test retries, concurrent events, stale inventory, and partial failures.

### Phase 4 — GitHub pilot
- Use a GitHub App restricted to a small explicitly approved pilot set.
- Accept only explicit commands from verified owner/allowlisted actor IDs.
- Create feature branches and PRs; never merge.
- Exercise dry-run first, then sandbox/test repositories, then owner-approved pilot.
- Record end-to-end evidence before claiming automation works.

### Phase 5 — Controlled expansion
- Add repositories in reviewed batches.
- Add GitLab backup adapter only after GitHub pilot is stable.
- Add Blogger draft adapter after owner-approved GitHub merge.
- Add Telegram adapter only after a verified live post and explicit owner trigger.

## 10. Acceptance criteria

The kernel is not considered operational until all of these pass:

- Unauthorized actor is rejected.
- Fake display name / spoofed comment is rejected.
- Plain discussion comment causes no execution.
- Malformed or unknown command causes no side effect.
- Target outside allowlist is rejected.
- Duplicate event creates no duplicate branch/PR.
- Missing approval blocks protected action.
- Feature branch is used; default branch remains unchanged.
- Secret values never appear in logs or artifacts.
- Each target has a coverage classification and evidence.
- Failure and retry paths are tested.
- GitHub pilot is independently read back and verified.

## 11. Current implementation boundary

This repository currently contains only its starter README before this blueprint PR. This change adds documentation only. No runtime, workflow, repository-wide bridge, GitLab backup, Blogger draft, Telegram delivery, or production integration has been built or tested.

## 12. Decision record

- Chosen first product: DR-DK Core Kernel.
- Reason: it can provide one consistent trust, command, scope, and audit policy to later TRTT tools without embedding platform-specific automation in every repository.
- First delivery: architecture blueprint and product boundary.
- Deferred: code, Actions workflow, cross-repository fan-out, and provider integrations until contracts and tests exist.


## 13. Phase 1 implementation snapshot — 2026-12-01

The first executable foundation has been added on the feature branch:

- `kernel/core.py`: strict command parser, numeric actor-ID authorization, explicit repository allowlist check, deterministic no-side-effect planner, idempotency key, and guarded task-state transitions.
- `tests/test_core.py`: unit coverage for valid/invalid commands, disabled execution, spoofed actor IDs, unsupported providers, out-of-scope repositories, deterministic planning, and invalid state transitions.
- `.github/workflows/kernel-tests.yml`: Python 3.12 compile and unit-test workflow for relevant pull-request and feature-branch changes.
- `docs/THREAT-MODEL.md`: initial threat/control matrix and trust-boundary statement.

**Implemented:** pure local policy primitives and test harness.  
**Not implemented:** trusted webhook authentication, persistent task ledger, concurrent replay protection, GitHub write adapter, repository fan-out, GitLab, Blogger, Telegram, or production runtime.

The Actor object is trusted input only after a future adapter verifies the source event. This library must never be treated as proof of identity by itself. `/drdk run` remains disabled. Merge and publication remain owner-controlled.
