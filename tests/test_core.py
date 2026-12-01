import unittest

from kernel.core import (
    Actor, CommandError, Policy, TaskState, authorize_actor, build_plan,
    parse_command, parse_plan_command, resolve_scope, transition_task,
)

OWNER = Actor("github", "112194363", "TRTT-VOYAGE")
POLICY = Policy(
    "112194363",
    "TRTT-VOYAGE",
    frozenset({"TRTT-VOYAGE/DR-DK-CORE-KERNEL", "TRTT-VOYAGE/DR-DK-SOVEREIGN-AI-OS"}),
)


class ParserTests(unittest.TestCase):
    def test_plan_command(self):
        command = parse_plan_command("/drdk plan kernel-foundation --repos TRTT-VOYAGE/DR-DK-CORE-KERNEL")
        self.assertEqual(command.task_slug, "kernel-foundation")
        self.assertEqual(command.repositories, ("TRTT-VOYAGE/DR-DK-CORE-KERNEL",))

    def test_status_command(self):
        self.assertEqual(parse_command("/drdk status task-0123456789abcdef").task_id, "task-0123456789abcdef")

    def test_run_is_disabled(self):
        with self.assertRaisesRegex(CommandError, "disabled"):
            parse_command("/drdk run task-0123456789abcdef")

    def test_unknown_command_rejected(self):
        with self.assertRaises(CommandError):
            parse_command("/drdk publish now")

    def test_multiline_rejected(self):
        with self.assertRaises(CommandError):
            parse_plan_command("/drdk plan x --repos TRTT-VOYAGE/DR-DK-CORE-KERNEL\n/drdk run x")

    def test_duplicate_targets_rejected(self):
        with self.assertRaisesRegex(CommandError, "Duplicate"):
            parse_plan_command("/drdk plan x --repos TRTT-VOYAGE/DR-DK-CORE-KERNEL,TRTT-VOYAGE/DR-DK-CORE-KERNEL")

    def test_malformed_target_rejected(self):
        with self.assertRaises(CommandError):
            parse_plan_command("/drdk plan x --repos https://github.com/TRTT-VOYAGE/DR-DK-CORE-KERNEL")


class PolicyTests(unittest.TestCase):
    def test_owner_identity_accepted(self):
        self.assertTrue(authorize_actor(OWNER, POLICY).allowed)

    def test_wrong_actor_id_rejected(self):
        self.assertFalse(authorize_actor(Actor("github", "999", "TRTT-VOYAGE"), POLICY).allowed)

    def test_owner_id_with_mismatched_login_rejected(self):
        self.assertFalse(authorize_actor(Actor("github", "112194363", "impostor"), POLICY).allowed)

    def test_wrong_provider_rejected(self):
        self.assertFalse(authorize_actor(Actor("gitlab", "112194363", "TRTT-VOYAGE"), POLICY).allowed)

    def test_unlisted_repository_blocked(self):
        decision = resolve_scope(["someone/private-repo"], POLICY)
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.status, "BLOCKED")

    def test_plan_is_deterministic_and_dry_run(self):
        command = parse_plan_command("/drdk plan kernel-foundation --repos TRTT-VOYAGE/DR-DK-CORE-KERNEL")
        first = build_plan(command, OWNER, POLICY)
        second = build_plan(command, OWNER, POLICY)
        self.assertEqual(first.task_id, second.task_id)
        self.assertEqual(first.idempotency_key, second.idempotency_key)
        self.assertFalse(first.side_effects)
        self.assertEqual(first.status, "PLAN_READY")


class StateMachineTests(unittest.TestCase):
    def test_valid_transition(self):
        self.assertEqual(
            transition_task(TaskState.RECEIVED, TaskState.IDENTITY_VERIFIED),
            TaskState.IDENTITY_VERIFIED,
        )

    def test_invalid_transition_rejected(self):
        with self.assertRaises(ValueError):
            transition_task(TaskState.RECEIVED, TaskState.MERGED)

    def test_merged_is_terminal(self):
        with self.assertRaises(ValueError):
            transition_task(TaskState.MERGED, TaskState.PLAN_READY)


if __name__ == "__main__":
    unittest.main()
