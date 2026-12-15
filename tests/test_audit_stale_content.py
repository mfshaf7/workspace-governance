from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import audit_stale_content as audit  # noqa: E402


class ActiveMarkdown(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.workspace = Path(temporary.name)
        self.repo = self.workspace / "app"
        self.repo.mkdir()
        self.git("init", "-q")

    def git(self, *args):
        subprocess.run(["git", "-C", self.repo, *args], check=True)

    def write(self, name, content="active"):
        path = self.repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)
        return path

    def test_tracked_exceptions_drafts_archives_external_links_and_nested_checkout(self):
        self.write(".gitignore", ".art/*\nnode_modules/\n")
        self.write(".art/README.md")
        self.git("add", "-f", ".art/README.md")
        self.write("README.md")
        self.write("docs/archive/old.md")
        self.write("docs/new draft.md")
        self.write("node_modules/package/README.md")
        self.write(".art/copy/README.md")
        self.git("init", "-q", ".art/copy")
        self.git("add", "README.md", "docs/archive/old.md")
        self.write("removed.md")
        self.git("add", "removed.md")
        (self.repo / "removed.md").unlink()
        outside = self.workspace / "external.md"
        outside.write_text("old text")
        (self.repo / "linked.md").symlink_to(outside)
        self.assertEqual({p.relative_to(self.repo).as_posix() for p in audit.iter_markdown_files(self.repo)},
                         {"README.md", "docs/new draft.md", ".art/README.md"})

    def test_repository_without_git_metadata_cannot_pass(self):
        with self.assertRaisesRegex(ValueError, "missing Git checkout"):
            list(audit.iter_markdown_files(self.workspace))

    def test_active_rules_still_fail_and_scan_once(self):
        self.write(".gitignore", ".art/\n")
        self.write(".art/old.md", "retired")
        self.write("draft.md", "retired [invalid](/home/mfshaf7/projects/example)")
        self.write("workspace-root/example.md", "[allowed](/home/mfshaf7/projects/example)")
        terms = [{"id": "old", "pattern": "retired", "repo_names": ["app"]},
                 {"id": "excluded", "pattern": "retired", "repo_names": ["app"],
                  "exclude_paths": ["/draft.md"]}]
        contracts = {"vocabulary": {"retired_terms": terms}, "repo_rules": {}}
        with patch.object(audit, "active_repo_names", return_value=["app"]), \
             patch.object(audit, "load_contracts", return_value=contracts), \
             patch.object(audit, "iter_markdown_files", wraps=audit.iter_markdown_files) as scan, \
             patch.object(sys, "argv", ["audit", "--workspace-root", str(self.workspace)]), \
             self.assertRaises(SystemExit) as result:
            audit.main()
        scan.assert_called_once_with(self.repo)
        self.assertEqual(str(result.exception).count("draft.md:"), 2)
        self.assertNotIn("excluded", str(result.exception))
        self.assertNotIn(".art", str(result.exception))
        self.assertNotIn("workspace-root/example.md", str(result.exception))
