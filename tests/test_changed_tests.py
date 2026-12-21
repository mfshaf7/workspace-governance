"""Run the skill entry point against disposable Git history."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CHECK = ROOT / "skills-src/source-implementation-operator/scripts/review_assertions.py"
TYPESCRIPT = os.environ.get("TEST_REVIEW_TYPESCRIPT")


class ChangedTestChecks(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
        self.git("init", "-q")
        self.git("config", "user.name", "Local test")
        self.git("config", "user.email", "tests@example.invalid")
        self.write("test_before.py", "assert True\n")
        self.write("test_remove.py", "assert result == expected\n")
        self.git("add", ".")
        self.git("commit", "-qm", "base")
        self.base = self.git("rev-parse", "HEAD")

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.repo, env=self.env, text=True).strip()

    def write(self, name, source):
        path = self.repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(source)

    def check(self, expected, *args, base=None):
        result = subprocess.run(
            [sys.executable, str(CHECK), "--repo-root", str(self.repo),
             "--against-ref", base or self.base, *args],
            env=self.env, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def test_changed_assertions_only_including_staged_and_untracked(self):
        self.write("test_before.py", "assert True\nassert got == expected\n")
        self.write("example.py", "assert True\n")
        self.write("tests/a sample.py", 'print("assert True")\n# assert True\nassert True\n')
        self.git("add", ".")
        self.write("scripts/test_example.py", "self.assertTrue(\n    True\n)\n")
        report = self.check(1)
        self.assertIn("tests/a sample.py:3", report)
        self.assertIn("scripts/test_example.py:1", report)
        self.assertNotIn("test_before.py:", report)
        self.assertEqual(report.count("ERROR "), 2)

    def test_committed_check_uses_commit_even_if_working_copy_repaired(self):
        self.write("test_before.py", "assert True\nself.assertEqual(1, 1)\n")
        self.git("commit", "-qam", "broken")
        self.write("test_before.py", "assert True\nself.assertEqual(result, 1)\n")
        self.assertIn("test_before.py:2", self.check(1, "--head", "HEAD"))
        self.assertIn("0 errors", self.check(0))

    def test_deletion_and_ambiguous_rejection_need_judgment(self):
        self.git("rm", "test_remove.py")
        self.write("test_policy.py", "with self.assertRaises(ValueError):\n    save()\n")
        report = self.check(0)
        self.assertIn("REVIEW test_remove.py", report)
        self.assertIn("REVIEW test_policy.py:1", report)
        self.assertIn("0 errors", report)

    def test_rejection_must_be_checked_and_identify_a_reason(self):
        self.write("test_guard.py", """with self.assertRaises(Failure) as rejected:
    save()
self.assertEqual(rejected.exception.code, "denied")
with pytest.raises(Failure) as denied:
    save()
assert denied.value.code == "denied"
with self.assertRaises(Failure) as missing:
    save()
self.assertIsNotNone(missing.exception)
with self.assertRaises(Failure) as unchecked:
    save()
print(unchecked.exception.code)
""")
        report = self.check(0)
        self.assertEqual(report.count("REVIEW "), 2, report)
        self.assertIn("test_guard.py:7", report)
        self.assertIn("test_guard.py:10", report)

    def test_lost_assertion_warns_but_removed_comment_does_not(self):
        self.write("test_change.py", "# header\nvalidate()\nassert saved == expected\n")
        self.git("add", ".")
        self.git("commit", "-qm", "original")
        base = self.git("rev-parse", "HEAD")
        self.write("test_change.py", "validate()\nassert saved == expected\n")
        self.assertNotIn("REVIEW ", self.check(0, base=base))
        self.write("test_change.py", "validate()\nprint(saved)\n")
        self.assertIn("REVIEW test_change.py", self.check(0, base=base))

    def test_missing_base_and_invalid_syntax_never_pass(self):
        self.assertIn("cannot inspect", self.check(2, base="missing-ref"))
        self.write("test_bad.py", "assert (\n")
        self.assertIn("test_bad.py", self.check(2))

    def test_missing_compiler_and_linked_test_are_incomplete(self):
        self.write("tests/path.test.ts", "assert.ok(true)")
        self.assertIn("trusted typescript.js", self.check(2))
        path = self.repo / "tests/path.test.ts"
        path.unlink()
        path.symlink_to(self.repo / "test_remove.py")
        self.assertIn("linked test", self.check(2))

    def test_working_copy_is_never_executed(self):
        self.write("tests/safe.py", "raise RuntimeError('do not import me')\nassert saved == expected\n")
        self.assertIn("1 test file", self.check(0))

    @unittest.skipUnless(TYPESCRIPT, "set TEST_REVIEW_TYPESCRIPT to the trusted compiler")
    def test_javascript_and_typescript_distinguish_awaited_assertions(self):
        self.write("tests/retry.spec.mjs", """import {expect} from '@playwright/test'
await expect(status).toBeVisible()
expect(status).toBeHidden()
const example = 'expect(status).toBeHidden()'
""")
        self.write("src/read.test.ts", """import assert from 'node:assert/strict'
const num: number = 1
assert.equal(num, num)
assert.rejects(action)
await assert.rejects(action, {code: 'denied'})
assert.equal(42, 42)
""")
        report = self.check(1, "--typescript", str(TYPESCRIPT))
        self.assertIn("ERROR tests/retry.spec.mjs:3", report)
        self.assertIn("ERROR src/read.test.ts:4", report)
        self.assertIn("REVIEW src/read.test.ts:3", report)
        self.assertIn("ERROR src/read.test.ts:6", report)
        self.assertEqual(report.count("ERROR "), 3)
