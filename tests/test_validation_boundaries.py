from __future__ import annotations

import importlib.util
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import yaml


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_ROOT = REPO_ROOT / "scripts"
CATALOG_PATH = REPO_ROOT / "contracts" / "governance-validator-catalog.yaml"
WORK_HOME_PATH = REPO_ROOT / "contracts" / "work-home-routing.yaml"
LAYOUT_AUDIT_PATH = REPO_ROOT / "scripts" / "audit_workspace_layout.py"
BRANCH_AUDIT_PATH = REPO_ROOT / "scripts" / "audit_branch_lifecycle.py"
DEV_INTEGRATION_VALIDATOR_PATH = REPO_ROOT / "scripts" / "validate_developer_integration.py"
PULL_REQUEST_VALIDATOR_PATH = REPO_ROOT / "scripts" / "validate_pull_request_controls.py"


def load_catalog() -> dict:
    return yaml.safe_load(CATALOG_PATH.read_text())["governance_validator_catalog"]


def load_script_module(name: str, path: Path):
    if str(SCRIPTS_ROOT) not in sys.path:
        sys.path.insert(0, str(SCRIPTS_ROOT))
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"unable to load {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


class ValidationModeContractTests(unittest.TestCase):
    def test_modes_keep_distinct_source_and_scope_boundaries(self) -> None:
        modes = load_catalog()["validation_modes"]
        self.assertEqual(
            modes,
            {
                "owner-smoke": {
                    "description": modes["owner-smoke"]["description"],
                    "source_binding": "exact-active-worktree",
                    "invocation_authority": "owner-repo-direct",
                    "catalog_tier": "smoke",
                    "remote_reads_allowed": False,
                    "clean_workspace_required": False,
                    "cross_repo_scope": "none",
                },
                "landing-unit": {
                    "description": modes["landing-unit"]["description"],
                    "source_binding": "exact-pr-head-and-base",
                    "invocation_authority": "owner-repo-ci-equivalent",
                    "catalog_tier": "scoped",
                    "remote_reads_allowed": True,
                    "clean_workspace_required": False,
                    "cross_repo_scope": "affected-only",
                },
                "workspace-clean-state": {
                    "description": modes["workspace-clean-state"]["description"],
                    "source_binding": "canonical-workspace-heads",
                    "invocation_authority": "wgcf-catalog",
                    "catalog_tier": "scoped",
                    "remote_reads_allowed": True,
                    "clean_workspace_required": True,
                    "cross_repo_scope": "source-state-only",
                },
                "release": {
                    "description": modes["release"]["description"],
                    "source_binding": "reviewed-release-heads",
                    "invocation_authority": "wgcf-catalog-and-owner",
                    "catalog_tier": "release",
                    "remote_reads_allowed": True,
                    "clean_workspace_required": False,
                    "cross_repo_scope": "all-declared",
                },
            },
        )

    def test_component_smoke_selects_only_fast_owner_checks(self) -> None:
        entries = load_catalog()["entries"]
        selected = {
            entry_id
            for entry_id, payload in entries.items()
            if (invocation := payload.get("wgcf_invocation"))
            and invocation["enabled"]
            and invocation["validation_tier"] == "smoke"
            and "component:workspace-governance" in invocation["scopes"]
        }
        self.assertEqual(
            selected,
            {
                "repo-structure",
                "contract-model",
            },
        )

    def test_shadow_parity_is_scoped_cross_repo_proof(self) -> None:
        shadow = load_catalog()["entries"]["governance-engine-shadow-parity"]
        invocation = shadow["wgcf_invocation"]

        self.assertEqual(shadow["scope"], "workspace-cross-repo")
        self.assertEqual(shadow["safety_class"], "workspace-cross-repo-read")
        self.assertTrue(shadow["requires_workspace_root"])
        self.assertEqual(invocation["validation_tier"], "scoped")
        self.assertEqual(
            invocation["scopes"],
            ["component:workspace-governance", "authority:workspace-clean-state"],
        )

    def test_clean_state_scope_owns_branch_hygiene(self) -> None:
        entries = load_catalog()["entries"]
        branch = entries["branch-lifecycle"]["wgcf_invocation"]
        layout = entries["workspace-layout"]["wgcf_invocation"]

        self.assertEqual(branch["scopes"], ["authority:workspace-clean-state"])
        self.assertIn("--include-remote", branch["command"])
        self.assertIn("--check-clean", branch["command"])
        self.assertNotIn("--check-clean", layout["command"])

    def test_completed_source_work_requires_post_landing_cleanup(self) -> None:
        routing = yaml.safe_load(WORK_HOME_PATH.read_text())["work_home_routing"]
        cleanup = routing["landing_and_review_policy"]["cleanup_policy"]
        cleanup_text = "\n".join(cleanup)

        self.assertIn("Every completed source-backed Landing Unit", cleanup_text)
        self.assertIn(
            "python3 /home/mfshaf7/projects/workspace-governance/scripts/"
            "audit_branch_lifecycle.py --workspace-root /home/mfshaf7/projects "
            "--repo-root <owner-repo-root> --include-remote --check-clean",
            cleanup_text,
        )
        self.assertIn("Cleanup residue blocks final completion", cleanup_text)

    def test_defect_creation_requires_proof_and_does_not_follow_repo_boundaries(self) -> None:
        routing = yaml.safe_load(WORK_HOME_PATH.read_text())["work_home_routing"]
        defect_handling = routing["landing_and_review_policy"]["defect_handling"]
        defect_text = "\n".join(defect_handling)

        self.assertIn("archived development", defect_text)
        self.assertIn("supported legacy", defect_text)
        for skill in ("troubleshooting-preflight", "contract-drift-check"):
            text = (REPO_ROOT / "skills-src" / skill / "SKILL.md").read_text()
            self.assertIn("docs/troubleshooting-preflight.md", text)
            self.assertIn("Check support for the operation", text)
        self.assertIn("Before creating a Defect, prove", defect_text)
        self.assertIn("correct, reopen, or continue", defect_text)
        self.assertIn("one defect identity", defect_text)
        self.assertIn("do not create additional Defects", defect_text)
        self.assertIn("obtain explicit approval for the batch", defect_text)


class AuditBoundaryTests(unittest.TestCase):
    def test_workspace_layout_audit_does_not_orchestrate_other_controls(self) -> None:
        source = LAYOUT_AUDIT_PATH.read_text()
        forbidden = (
            "--check-clean",
            "audit_branch_lifecycle.py",
            "validate_contracts.py",
            "validate_cross_repo_truth.py",
            "validate_intake.py",
            "validate_security_bindings.py",
            "validate_review_coverage.py",
            "validate_learning_closure.py",
            "install_skills.py",
        )
        for token in forbidden:
            with self.subTest(token=token):
                self.assertNotIn(token, source)

    def test_branch_clean_state_detects_dirty_worktree(self) -> None:
        branch_audit = load_script_module("audit_branch_lifecycle", BRANCH_AUDIT_PATH)
        with tempfile.TemporaryDirectory() as temp_dir:
            repo_root = Path(temp_dir)
            subprocess.run(
                ["git", "init", "--quiet", str(repo_root)],
                check=True,
                text=True,
                capture_output=True,
            )
            self.assertFalse(branch_audit.worktree_is_dirty(repo_root))
            (repo_root / "untracked.txt").write_text("dirty\n")
            self.assertTrue(branch_audit.worktree_is_dirty(repo_root))

    def test_branch_cleanup_can_target_one_exact_owner_repo(self) -> None:
        branch_audit = load_script_module("audit_branch_lifecycle", BRANCH_AUDIT_PATH)
        with tempfile.TemporaryDirectory() as temp_dir:
            workspace_root = Path(temp_dir)
            selected = workspace_root / "selected"
            unrelated = workspace_root / "unrelated"
            for repo_root in (selected, unrelated):
                subprocess.run(
                    ["git", "init", "--quiet", str(repo_root)],
                    check=True,
                    text=True,
                    capture_output=True,
                )

            self.assertEqual(
                branch_audit.select_repos(workspace_root, selected),
                [selected.resolve()],
            )


class PullRequestControlTests(unittest.TestCase):
    def setUp(self) -> None:
        self.validator = load_script_module(
            "validate_pull_request_controls",
            PULL_REQUEST_VALIDATOR_PATH,
        )

    def test_bounded_optional_advisory_section_is_valid(self) -> None:
        section = """
Optional; leave blank when not requested.
Provider:
Scope:
fix-now:
separate-work:
reject-with-reason:
"""

        self.assertEqual(self.validator.advisory_review_issues(section), [])

    def test_advisory_section_rejects_automatic_review_path(self) -> None:
        section = """
Optional advisory review requested.
Provider:
Scope:
fix-now:
separate-work:
reject-with-reason:
Automatic review enabled.
"""

        issues = self.validator.advisory_review_issues(section)

        self.assertEqual(len(issues), 1)
        self.assertIn("automatic review", issues[0])

    def test_operator_guidance_rejects_obsolete_provider_specific_review(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            repo_root = Path(temp_dir)
            subprocess.run(["git", "init", "--quiet", str(repo_root)], check=True)
            guidance = repo_root / "docs" / "operator.md"
            guidance.parent.mkdir(parents=True)
            guidance.write_text(
                "Follow the workspace-level Codex review and PR procedure.\n"
            )
            subprocess.run(
                ["git", "add", "docs/operator.md"],
                cwd=repo_root,
                check=True,
            )

            issues = self.validator.stale_provider_review_reference_issues(repo_root)

            self.assertEqual(len(issues), 1)
            self.assertIn("codex review", issues[0])

    def test_historical_evidence_can_name_the_previous_review_control(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            repo_root = Path(temp_dir)
            subprocess.run(["git", "init", "--quiet", str(repo_root)], check=True)
            evidence = repo_root / "reviews" / "improvement-candidates" / "record.md"
            evidence.parent.mkdir(parents=True)
            evidence.write_text("The former workspace-level Codex review caused a loop.\n")
            subprocess.run(
                ["git", "add", "reviews/improvement-candidates/record.md"],
                cwd=repo_root,
                check=True,
            )

            issues = self.validator.stale_provider_review_reference_issues(repo_root)

            self.assertEqual(issues, [])


class SecurityReviewRefTests(unittest.TestCase):
    def setUp(self) -> None:
        self.validator = load_script_module(
            "validate_developer_integration",
            DEV_INTEGRATION_VALIDATOR_PATH,
        )

    def test_pinned_review_ref_uses_declared_commit_content(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            repo_root = Path(temp_dir)
            subprocess.run(["git", "init", "--quiet", str(repo_root)], check=True)
            subprocess.run(
                ["git", "config", "user.email", "validation@example.invalid"],
                cwd=repo_root,
                check=True,
            )
            subprocess.run(
                ["git", "config", "user.name", "Validation Test"],
                cwd=repo_root,
                check=True,
            )
            review_path = Path("docs/review.md")
            absolute_review_path = repo_root / review_path
            absolute_review_path.parent.mkdir(parents=True)
            committed_content = b"approved review\n"
            absolute_review_path.write_bytes(committed_content)
            subprocess.run(["git", "add", str(review_path)], cwd=repo_root, check=True)
            subprocess.run(
                ["git", "commit", "--quiet", "-m", "Add review"],
                cwd=repo_root,
                check=True,
            )
            source_commit = subprocess.check_output(
                ["git", "rev-parse", "HEAD"],
                cwd=repo_root,
                text=True,
            ).strip()
            subprocess.run(
                ["git", "update-ref", "refs/remotes/origin/main", source_commit],
                cwd=repo_root,
                check=True,
            )
            ref = {
                "path": review_path.as_posix(),
                "source_commit": source_commit,
                "content_sha256": hashlib.sha256(committed_content).hexdigest(),
            }

            absolute_review_path.write_text("mutable checkout changed\n")

            self.assertEqual(
                self.validator.validate_security_review_ref(repo_root, ref),
                [],
            )

    def test_pinned_review_ref_rejects_digest_for_other_content(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            repo_root = Path(temp_dir)
            subprocess.run(["git", "init", "--quiet", str(repo_root)], check=True)
            subprocess.run(
                ["git", "config", "user.email", "validation@example.invalid"],
                cwd=repo_root,
                check=True,
            )
            subprocess.run(
                ["git", "config", "user.name", "Validation Test"],
                cwd=repo_root,
                check=True,
            )
            review_path = Path("docs/review.md")
            absolute_review_path = repo_root / review_path
            absolute_review_path.parent.mkdir(parents=True)
            absolute_review_path.write_text("approved review\n")
            subprocess.run(["git", "add", str(review_path)], cwd=repo_root, check=True)
            subprocess.run(
                ["git", "commit", "--quiet", "-m", "Add review"],
                cwd=repo_root,
                check=True,
            )
            source_commit = subprocess.check_output(
                ["git", "rev-parse", "HEAD"],
                cwd=repo_root,
                text=True,
            ).strip()
            subprocess.run(
                ["git", "update-ref", "refs/remotes/origin/main", source_commit],
                cwd=repo_root,
                check=True,
            )
            ref = {
                "path": review_path.as_posix(),
                "source_commit": source_commit,
                "content_sha256": hashlib.sha256(b"different review\n").hexdigest(),
            }

            errors = self.validator.validate_security_review_ref(repo_root, ref)

            self.assertEqual(len(errors), 1)
            self.assertIn("security review digest mismatch", errors[0])

    def test_pinned_review_ref_reports_missing_checkout(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            missing_repo = Path(temp_dir) / "security-architecture"
            ref = {
                "path": "docs/review.md",
                "source_commit": "a" * 40,
                "content_sha256": "b" * 64,
            }

            errors = self.validator.validate_security_review_ref(missing_repo, ref)

            self.assertEqual(
                errors,
                [f"security review repo checkout missing: {missing_repo}"],
            )

    def test_pinned_review_ref_rejects_unmerged_commit(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            repo_root = Path(temp_dir)
            subprocess.run(["git", "init", "--quiet", str(repo_root)], check=True)
            subprocess.run(
                ["git", "config", "user.email", "validation@example.invalid"],
                cwd=repo_root,
                check=True,
            )
            subprocess.run(
                ["git", "config", "user.name", "Validation Test"],
                cwd=repo_root,
                check=True,
            )
            (repo_root / "README.md").write_text("main\n")
            subprocess.run(["git", "add", "README.md"], cwd=repo_root, check=True)
            subprocess.run(
                ["git", "commit", "--quiet", "-m", "Establish main"],
                cwd=repo_root,
                check=True,
            )
            main_commit = subprocess.check_output(
                ["git", "rev-parse", "HEAD"],
                cwd=repo_root,
                text=True,
            ).strip()
            subprocess.run(
                ["git", "update-ref", "refs/remotes/origin/main", main_commit],
                cwd=repo_root,
                check=True,
            )
            review_path = Path("docs/review.md")
            absolute_review_path = repo_root / review_path
            absolute_review_path.parent.mkdir(parents=True)
            review_content = b"unmerged review\n"
            absolute_review_path.write_bytes(review_content)
            subprocess.run(["git", "add", str(review_path)], cwd=repo_root, check=True)
            subprocess.run(
                ["git", "commit", "--quiet", "-m", "Add unmerged review"],
                cwd=repo_root,
                check=True,
            )
            source_commit = subprocess.check_output(
                ["git", "rev-parse", "HEAD"],
                cwd=repo_root,
                text=True,
            ).strip()
            ref = {
                "path": review_path.as_posix(),
                "source_commit": source_commit,
                "content_sha256": hashlib.sha256(review_content).hexdigest(),
            }

            errors = self.validator.validate_security_review_ref(repo_root, ref)

            self.assertEqual(len(errors), 1)
            self.assertIn("is not landed on origin/main", errors[0])


if __name__ == "__main__":
    unittest.main()
