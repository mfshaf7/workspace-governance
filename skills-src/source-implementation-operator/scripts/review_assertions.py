"""Review changed test assertions without importing or running candidate code."""
from __future__ import annotations

import argparse
import ast
import difflib
import json
import os
from pathlib import Path
import re
import subprocess
import sys


def git(root, *args):
    return subprocess.check_output(
        ["git", "-C", root, *args], stderr=subprocess.PIPE, encoding="utf-8"
    )


def is_test(path):
    return (
        any(part in {"test", "tests", "__tests__", "spec", "specs"} for part in path.parts[:-1])
        or re.search(r"^(?:test[_-]|verify-.*-browser\.)|[._-](?:test|spec)s?\.", path.name, re.I)
    )


JS = {".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".mts", ".cts"}


def changed_tests(root, base, head):
    if git(root, "rev-parse", "--show-prefix").strip():
        raise ValueError("select the root of the owner checkout")
    ref = git(root, "rev-parse", "--verify", "--end-of-options", base + "^{commit}").strip()
    tip = git(root, "rev-parse", "--verify", "--end-of-options", (head or "HEAD") + "^{commit}").strip()
    start = git(root, "merge-base", ref, tip).strip()
    names = git(root, "diff", "--name-only", "--no-renames", "-z", start, *([tip] if head else []))
    if not head:
        names += git(root, "ls-files", "-z", "--others", "--exclude-standard")
    for name in sorted(set(names.split("\0")) - {""}):
        path = Path(name)
        if not is_test(path):
            continue
        if path.suffix not in JS | {".py"}:
            yield path, None, None
            continue

        def version(rev):
            if not rev:
                local = root / path
                if local.resolve() != local:
                    raise ValueError(f"cannot inspect linked test {name}")
                return local.read_text(encoding="utf-8") if local.exists() else None
            mode = git(root, "--literal-pathspecs", "ls-tree", "-z", rev, "--", name)
            if not mode:
                return None
            if not mode.startswith("100"):
                raise ValueError(f"cannot inspect non-file test {name}")
            return git(root, "show", f"{rev}:{name}")
        yield path, version(start), version(tip if head else None)


def changed_lines(old, new):
    lines = set()
    before, after = old.splitlines(), new.splitlines()
    evidence = re.compile(
        r"^\s*(?:async def test|def test|(?:await |return )?(?:self\.)?"
        r"(?:assert\w*(?=[(. ])|expect\(|test\(|it\())"
    )

    def count(block):
        return sum(bool(evidence.match(line)) for line in block)

    removed = None
    for kind, a, b, start, end in difflib.SequenceMatcher(
        None, before, after, autojunk=False
    ).get_opcodes():
        if kind != "equal":
            lines.update(range(start + 1, end + 1))
            if not removed and count(before[a:b]) > count(after[start:end]):
                removed = min(start + 1, len(after))
    return lines, removed


def checked_rejections(tree):
    # A captured exception alone proves nothing. Recognize an adjacent check
    # of a particular error field, including a table-driven expected value.
    checked = set()
    for parent in ast.walk(tree):
        for _, body in ast.iter_fields(parent):
            if not isinstance(body, list):
                continue
            for guard, following in zip(body, body[1:]):
                if not isinstance(guard, ast.With):
                    continue
                if isinstance(following, ast.Assert) and isinstance(following.test, ast.Compare):
                    check = following.test
                elif (isinstance(following, ast.Expr) and isinstance(following.value, ast.Call)
                      and ast.unparse(following.value.func) in {
                          "self.assertEqual", "self.assertIn", "self.assertRegex"
                      } and len(following.value.args) >= 2):
                    check = following.value
                else:
                    continue
                for item in guard.items:
                    if not isinstance(item.optional_vars, ast.Name):
                        continue
                    for field in ast.walk(check):
                        if (isinstance(field, ast.Attribute) and field.attr in {"code", "validator", "reason", "errno"}
                                and isinstance(field.value, ast.Attribute) and field.value.attr in {"exception", "value"}
                                and isinstance(field.value.value, ast.Name) and field.value.value.id == item.optional_vars.id):
                            checked.add(item.context_expr)
    return checked


def python_checks(path, source, lines):
    tree = ast.parse(source, filename=str(path))
    checked = checked_rejections(tree)
    for node in ast.walk(tree):
        if isinstance(node, ast.Assert):
            name, args = "assert", [node.test]
        elif isinstance(node, ast.Call):
            name, args = ast.unparse(node.func), node.args
        else:
            continue
        if not any(i in lines for i in range(node.lineno, node.end_lineno + 1)):
            continue
        if name in {"assert", "self.assertTrue", "self.assertFalse"} and args:
            if isinstance(args[0], ast.Constant) and bool(args[0].value) == (name != "self.assertFalse"):
                yield "ERROR", node.lineno, "constant assertion always succeeds"
        if name in {"self.assertEqual", "self.assertIs", "assert"}:
            pair = args[:2]
            if name == "assert" and isinstance(args[0], ast.Compare):
                expr = args[0]
                if len(expr.ops) == 1 and isinstance(expr.ops[0], (ast.Eq, ast.Is)):
                    pair = [expr.left, expr.comparators[0]]
            if len(pair) == 2 and ast.dump(pair[0]) == ast.dump(pair[1]):
                certain = isinstance(pair[0], ast.Constant) and name != "self.assertIs"
                yield "ERROR" if certain else "REVIEW", node.lineno, "both sides have the same expression"
        if (name in {"self.assertRaises", "pytest.raises"} and node not in checked
                and not any(k.arg == "match" for k in node.keywords)):
            yield "REVIEW", node.lineno, "check the intended reason and protected state"
        if name in {"pytest.skip", "unittest.skip", "self.skipTest", "unittest.expectedFailure"}:
            yield "REVIEW", node.lineno, "explain the coverage change"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, required=True)
    parser.add_argument("--against-ref", required=True)
    parser.add_argument("--head", help="inspect a committed revision instead of the working tree")
    parser.add_argument("--typescript", type=Path, help="trusted typescript.js outside the candidate")
    args = parser.parse_args()
    issues, javascript = [], []
    total = 0
    for path, old, new in changed_tests(args.repo_root.resolve(), args.against_ref, args.head):
        total += 1
        if path.suffix not in JS | {".py"}:
            issues.append(("REVIEW", path, 1, "manual review only for this file type"))
            continue
        if new is None or not new.strip():
            issues.append(("REVIEW", path, 1, "removed or empty file, identify retired or replacement coverage"))
            continue
        lines, removed = changed_lines(old or "", new)
        if removed:
            issues.append(("REVIEW", path, removed, "check whether removed tests or assertions lost coverage"))
        if path.suffix == ".py":
            for level, line, message in python_checks(path, new, lines):
                issues.append((level, path, line, message))
        else:
            javascript.append([str(path), new, sorted(lines)])
    if javascript:
        if not args.typescript or not args.typescript.is_file():
            raise ValueError("use --typescript with a trusted typescript.js to inspect JS/TS tests")
        result = subprocess.run(
            ["node", str(Path(__file__).with_suffix(".cjs")), str(args.typescript.resolve())],
            input=json.dumps(javascript), text=True, capture_output=True, check=True,
            env={k: v for k, v in os.environ.items() if k not in {"NODE_OPTIONS", "NODE_PATH"}},
        )
        issues.extend(json.loads(result.stdout))
    for level, path, line, message in issues:
        print(f"{level} {path}:{line} {message}")
    errors = sum(i[0] == "ERROR" for i in issues)
    print(f"{total} test file(s), {errors} errors, {len(issues) - errors} for review")
    return int(errors > 0)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, SyntaxError, subprocess.CalledProcessError) as exc:
        print(f"cannot inspect changed tests: {exc}", file=sys.stderr)
        sys.exit(2)
