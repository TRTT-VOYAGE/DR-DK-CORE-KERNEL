"""Pure, deterministic policy primitives for the DR-DK Core Kernel.

No network, filesystem, GitHub, or provider actions occur in this module.
Actor facts must come from a trusted provider adapter.
"""
from dataclasses import asdict, dataclass
from enum import Enum
import hashlib
import json
import re
import shlex

SCHEMA_VERSION = "1"
_REPO = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
_SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
_TASK = re.compile(r"^task-[a-f0-9]{16}$")


class CommandError(ValueError):
    pass


class TaskState(str, Enum):
    RECEIVED = "RECEIVED"
    IDENTITY_VERIFIED = "IDENTITY_VERIFIED"
    COMMAND_VALIDATED = "COMMAND_VALIDATED"
    SCOPE_RESOLVED = "SCOPE_RESOLVED"
    POLICY_CHECKED = "POLICY_CHECKED"
    PLAN_READY = "PLAN_READY"
    EXECUTING = "EXECUTING"
    EVIDENCE_RECORDED = "EVIDENCE_RECORDED"
    PR_OPEN = "PR_OPEN"
    OWNER_REVIEW = "OWNER_REVIEW"
    MERGED = "MERGED"
    REJECTED = "REJECTED"
    BLOCKED = "BLOCKED"
    FAILED = "FAILED"
    NOT_VERIFIED = "NOT_VERIFIED"
    CANCELLED = "CANCELLED"


_TRANSITIONS = {
    TaskState.RECEIVED: {TaskState.IDENTITY_VERIFIED, TaskState.REJECTED},
    TaskState.IDENTITY_VERIFIED: {TaskState.COMMAND_VALIDATED, TaskState.REJECTED},
    TaskState.COMMAND_VALIDATED: {TaskState.SCOPE_RESOLVED, TaskState.REJECTED},
    TaskState.SCOPE_RESOLVED: {TaskState.POLICY_CHECKED, TaskState.BLOCKED},
    TaskState.POLICY_CHECKED: {TaskState.PLAN_READY, TaskState.BLOCKED},
    TaskState.PLAN_READY: {TaskState.EXECUTING, TaskState.CANCELLED},
    TaskState.EXECUTING: {TaskState.EVIDENCE_RECORDED, TaskState.FAILED, TaskState.BLOCKED},
    TaskState.EVIDENCE_RECORDED: {TaskState.PR_OPEN, TaskState.OWNER_REVIEW, TaskState.BLOCKED},
    TaskState.PR_OPEN: {TaskState.OWNER_REVIEW, TaskState.FAILED},
    TaskState.OWNER_REVIEW: {TaskState.MERGED, TaskState.CANCELLED},
}


@dataclass(frozen=True)
class Actor:
    provider: str
    actor_id: str
    login: str


@dataclass(frozen=True)
class Command:
    name: str
    task_slug: str = ""
    task_id: str = ""
    repositories: tuple = ()


@dataclass(frozen=True)
class Policy:
    owner_actor_id: str
    owner_login: str
    allowed_repositories: frozenset


@dataclass(frozen=True)
class PolicyDecision:
    allowed: bool
    status: str
    reason: str


@dataclass(frozen=True)
class TaskPlan:
    schema_version: str
    command: str
    task_id: str
    idempotency_key: str
    requested_by: dict
    targets: tuple
    status: str = "PLAN_READY"
    side_effects: bool = False

    def to_dict(self):
        value = asdict(self)
        value["targets"] = list(self.targets)
        return value


def parse_plan_command(raw: str) -> Command:
    if not isinstance(raw, str) or not raw or "\n" in raw or "\r" in raw:
        raise CommandError("Command must be one non-empty line.")
    try:
        parts = shlex.split(raw, posix=True)
    except ValueError as exc:
        raise CommandError("Invalid command quoting.") from exc
    if len(parts) != 5 or parts[:2] != ["/drdk", "plan"] or parts[3] != "--repos":
        raise CommandError("Usage: /drdk plan <task-slug> --repos <owner/repo[,owner/repo]>")
    slug, raw_targets = parts[2], parts[4]
    if not _SLUG.fullmatch(slug):
        raise CommandError("Task slug must use lowercase letters, digits, and single hyphens.")
    targets = tuple(raw_targets.split(","))
    if any(not _REPO.fullmatch(target) for target in targets):
        raise CommandError("Every target must be an explicit owner/repository name.")
    if len(set(targets)) != len(targets):
        raise CommandError("Duplicate repository targets are not allowed.")
    return Command("plan", task_slug=slug, repositories=targets)


def parse_command(raw: str) -> Command:
    if not isinstance(raw, str) or not raw or "\n" in raw or "\r" in raw:
        raise CommandError("Command must be one non-empty line.")
    try:
        parts = shlex.split(raw, posix=True)
    except ValueError as exc:
        raise CommandError("Invalid command quoting.") from exc
    if len(parts) >= 2 and parts[:2] == ["/drdk", "plan"]:
        return parse_plan_command(raw)
    if len(parts) == 3 and parts[:2] == ["/drdk", "status"] and _TASK.fullmatch(parts[2]):
        return Command("status", task_id=parts[2])
    if len(parts) >= 2 and parts[:2] == ["/drdk", "run"]:
        raise CommandError("run is disabled in this first safe kernel slice.")
    raise CommandError("Unsupported command. Supported commands: plan, status.")


def authorize_actor(actor: Actor, policy: Policy) -> PolicyDecision:
    if actor.provider != "github":
        return PolicyDecision(False, "REJECTED", "Only the configured GitHub identity provider is accepted.")
    if not actor.actor_id or actor.actor_id != policy.owner_actor_id:
        return PolicyDecision(False, "REJECTED", "Actor ID is not on the owner allowlist.")
    if actor.login.casefold() != policy.owner_login.casefold():
        return PolicyDecision(False, "REJECTED", "Actor ID and verified login do not match configured owner.")
    return PolicyDecision(True, "IDENTITY_VERIFIED", "Verified owner actor ID and login.")


def resolve_scope(repositories, policy: Policy) -> PolicyDecision:
    targets = tuple(repositories)
    if not targets:
        return PolicyDecision(False, "BLOCKED", "No explicit repository targets were supplied.")
    unknown = sorted(set(targets) - set(policy.allowed_repositories))
    if unknown:
        return PolicyDecision(False, "BLOCKED", "Target outside allowlist: " + ", ".join(unknown))
    return PolicyDecision(True, "SCOPE_RESOLVED", "All explicit targets are allowlisted.")


def build_plan(command: Command, actor: Actor, policy: Policy) -> TaskPlan:
    if command.name != "plan" or not command.task_slug:
        raise CommandError("Only validated plan commands can produce a task plan.")
    identity = authorize_actor(actor, policy)
    if not identity.allowed:
        raise PermissionError(identity.reason)
    scope = resolve_scope(command.repositories, policy)
    if not scope.allowed:
        raise PermissionError(scope.reason)
    canonical = {
        "schema_version": SCHEMA_VERSION,
        "command": command.name,
        "task_slug": command.task_slug,
        "actor_id": actor.actor_id,
        "targets": list(command.repositories),
    }
    encoded = json.dumps(canonical, sort_keys=True, separators=(",", ":")).encode("utf-8")
    key = hashlib.sha256(encoded).hexdigest()
    return TaskPlan(
        schema_version=SCHEMA_VERSION,
        command="plan",
        task_id="task-" + key[:16],
        idempotency_key=key,
        requested_by={"provider": actor.provider, "actor_id": actor.actor_id, "login": actor.login},
        targets=command.repositories,
    )


def transition_task(current: TaskState, new: TaskState) -> TaskState:
    if new not in _TRANSITIONS.get(current, set()):
        raise ValueError(f"Invalid task transition: {current.value} -> {new.value}")
    return new
