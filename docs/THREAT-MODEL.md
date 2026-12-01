# DR-DK Core Kernel — Initial Threat Model

**Status:** Initial implementation guardrails; review required before production use.

| Threat | Control in this slice | Remaining work |
|---|---|---|
| Display-name or login spoofing | Authorization requires the configured numeric GitHub actor ID; login is a consistency check | A GitHub adapter must obtain actor facts from a verified webhook/API response |
| Ordinary comment triggers work | Only exact versioned plan/status commands parse | Webhook adapter must ignore edited/deleted comments, bot actors, and discussion |
| Unknown or ambiguous command | Strict one-line parser; unknown actions and malformed flags are rejected | Add signed/versioned event envelope validation |
| Repository scope expansion | Every target must be explicit and in an allowlist | Load a reviewed inventory snapshot and classify all requested repositories |
| Duplicate plan submission | Canonical plan hash creates deterministic task ID/idempotency key | Durable unique constraint and concurrent delivery protection are not implemented |
| Unauthorized execution | This slice only emits a no-side-effect plan; run is disabled | Add reviewed execution adapter with approval and permission gates |
| Unauthorized merge or publication | No provider action, merge, or publish function exists | Keep merge, deploy, Blogger live publish, and Telegram send owner-gated |
| Secret leakage | No secret input or environment logging exists | Secret-scanning and adapter-specific redaction tests remain required |

## Trust boundary

The Actor object is not self-authenticating. The caller must populate it from a trusted provider event/API response. Constructing it from untrusted comment text does not establish identity. The pure kernel validates supplied facts; it does not fetch or verify GitHub identities itself.

## Production boundary

This is a deterministic policy library only. It is not a webhook service, GitHub App, durable task database, scheduler, or 24/7 agent. It cannot perform repository changes, PR creation, deployment, publication, or external actions.
