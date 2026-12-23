# DR-DK Core Kernel

## 👑 DIAMOND KING ASSISTANT — AI COLLABORATOR

<div align="center">

**DIAMOND KING ASSISTANT**

AI collaborator for TRTT VOYAGE, working under **ABU TAHER — Human Owner**.

Supports repository research, planning, documentation, implementation assistance, and evidence review within Owner-authorized scope. The human Owner retains final authority; the assistant does not claim human identity, self-approve, merge, or bypass repository rules, required reviews, or security controls.

**HUMAN LEADS. AI ASSISTS. GITHUB PROVES.**

[Collaboration charter and working boundaries](https://github.com/TRTT-VOYAGE/TRTT-LOOP-BOSS-CORE/pull/637)

</div>


**Project:** DR-DK SOVEREIGN AI OS  
**Role:** Shared policy, command-validation, task-state, and audit core.

## Mission

Turn an explicit owner command, already authenticated by a trusted adapter, into a deterministic, policy-checked task plan. Prevent spoofed identity, unauthorized scope, duplicate planning, unsafe execution, and false completion claims.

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

---

## Six-Hub README Image Gallery

These six official hub artwork previews link directly to the corresponding hub's own README. The images are visual identity assets used by the hubs, not full-page README screenshots and not proof of runtime integration.

<div align="center">
<table>
<tr>
<td align="center"><a href="https://github.com/TRTT-VOYAGE/TheRules/blob/main/README.md"><img src="https://raw.githubusercontent.com/TRTT-VOYAGE/TheRules/main/assets/brand/trtt-voyage-the-rules-banner.svg" alt="TheRules Governance README artwork" width="180"></a><br><sub>GOVERNANCE · TheRules</sub></td>
<td align="center"><a href="https://github.com/TRTT-VOYAGE/DR-DK-SOVEREIGN-AI-OS/blob/main/README.md"><img src="https://raw.githubusercontent.com/TRTT-VOYAGE/DR-DK-SOVEREIGN-AI-OS/main/assets/brand/hub-identities/01-sovereign-ai-os.svg" alt="Sovereign AI OS README artwork" width="180"></a><br><sub>FACTORY · DR-DK SOVEREIGN AI OS</sub></td>
<td align="center"><a href="https://github.com/TRTT-VOYAGE/TRTT-CLIENTFLOW/blob/main/README.md"><img src="https://raw.githubusercontent.com/TRTT-VOYAGE/DR-DK-SOVEREIGN-AI-OS/main/assets/brand/hub-identities/02-clientflow.svg" alt="ClientFlow README artwork" width="180"></a><br><sub>CRM PRODUCT · TRTT-CLIENTFLOW</sub></td>
</tr>
<tr>
<td align="center"><a href="https://github.com/TRTT-VOYAGE/TRTT-Voyage-Publishing-Website/blob/main/README.md"><img src="https://raw.githubusercontent.com/TRTT-VOYAGE/DR-DK-SOVEREIGN-AI-OS/main/assets/brand/hub-identities/03-publishing.svg" alt="Publishing Website README artwork" width="180"></a><br><sub>PUBLISHING · TRTT Voyage Publishing</sub></td>
<td align="center"><a href="https://github.com/TRTT-VOYAGE/TRTTVOYAG-BLOG-THEME-DESIGH-TEST-AND-DAILY-UPDATE-CENTER/blob/main/README.md"><img src="https://raw.githubusercontent.com/TRTT-VOYAGE/DR-DK-SOVEREIGN-AI-OS/main/assets/brand/hub-identities/04-blogger-theme.svg" alt="Blogger Theme Design README artwork" width="180"></a><br><sub>PRESENTATION · BLOG THEME DESIGN</sub></td>
<td align="center"><a href="https://github.com/TRTT-VOYAGE/GitHub-SEO-Spider-Web-/blob/main/README.md"><img src="https://raw.githubusercontent.com/TRTT-VOYAGE/DR-DK-SOVEREIGN-AI-OS/main/assets/brand/hub-identities/05-github-seo-spider-web.svg" alt="GitHub SEO Spider Web README artwork" width="180"></a><br><sub>DISCOVERY · GITHUB SEO SPIDER WEB</sub></td>
</tr>
</table>
</div>

> **HUMAN LEADS. AI ASSISTS. GITHUB PROVES.**


---

## Public Spider Web Connection

This repository is listed in the [TRTT Voyage public Spider Web directory](https://trtt-voyage.github.io/TRTT-Voyage-Publishing-Website/spider-web.html) as a DR-DK core-kernel workspace.

- **Relationship:** Public portfolio discovery and navigation only.
- **Technical dependency:** false.
- **Canonical public registry:** [public-spider-web-graph.json](https://github.com/TRTT-VOYAGE/TheRules/blob/main/registry/public-spider-web-graph.json).

This directory link does not assert a runtime, API, package, shared-data, deployment, or automated workflow integration. Implementation, external validation, production readiness, indexing, and search ranking are not established by this listing. This repository retains its own source history, purpose, licence, and technical boundaries.
