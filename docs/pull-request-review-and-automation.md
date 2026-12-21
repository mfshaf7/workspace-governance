# Pull Request Review And Automation

This is the primary operator surface for workspace-level pull-request review,
optional advisory review, PR flow, and the read-only daily control-plane
summary.

Use this procedure when you want workspace changes to be reviewable,
machine-checked, and repeatable instead of reconstructed from chat.

## Scope

This procedure covers:

- repo-level owner and pull-request review expectations
- bounded optional advisory review expectations
- the required PR flow for meaningful git-tracked changes
- the read-only workspace control-plane summary
- how repeated review/control failures feed the self-improvement loop

This procedure does not create a new governed AI runtime path and does not
replace owner-repo runbooks.

## Preflight

Before relying on workspace-level guidance, verify the local
`workspace-governance` checkout against `origin/main`:

```bash
python3 scripts/check_remote_alignment.py --workspace-root /home/mfshaf7/projects --repo-name workspace-governance --refresh-remote
```

If the checkout is behind or diverged, update the local repo before treating
the workspace control plane as fresh truth.

If the checkout is ahead on a feature branch, say that explicitly in the work
summary or PR because future sessions are no longer reading plain `main`.

## Repo Preparation Model

Pull-request review is only trustworthy after each active repo has:

- repo-specific `## Review guidelines` in the relevant `AGENTS.md`
- `CODEOWNERS`
- a PR template that captures governance evidence and optional advisory review
  disposition
- a validation workflow that can be used as a required status check

Those controls are validated from `workspace-governance` by:

```bash
python3 scripts/validate_pull_request_controls.py --workspace-root /home/mfshaf7/projects
```

## Standard PR Flow

1. Run the Landing Unit Decision Gate before source work starts:
   `feature_single_landing_unit`, `child_isolated_landing_unit`,
   `non_source_child`, or `defer_decision_blocked`.
2. Choose the Landing Unit: the smallest source change that should be
   reviewed, merged, deployed, and rolled back together. Default to one
   Feature-level Landing Unit when same-Feature children share owner repo,
   validation surface, security posture, deployment timing, and rollback
   boundary.
3. Create one repo branch for the Landing Unit, not one branch for every ART
   child item.
4. Update docs, contracts, or evidence in the owner repo at the same time as
   the code or workflow change.
5. Open a PR with the repo's required governance declaration, meaningful
   summary, and draft Review Packet coverage for the ART items it supports.
6. Fill the Review Packet with `open_pr` evidence, changed-surface
   explanations, applicable tests, mandatory validations, rollback boundary,
   and item-level completion mapping.
   For code or test changes, [review the affected tests](#reviewing-changed-tests).
7. Fetch the PR base and run the local command or command set that is
   CI-equivalent for the changed surface before merge. If CI runs a validator
   with a base ref, such as `--against-ref origin/main`, the local proof must
   use the same base-ref shape after `git fetch`.
8. Record the CI-equivalent command, base ref, and result in the Review Packet
   validation evidence. Do not substitute "CI will catch it" for local proof
   unless the operator explicitly accepts that as a blocker or exception.
9. Run `npm run art -- review-packet readiness <packet.json>` before merge.
   Do not merge while readiness fails; fix the same PR or explicitly split the
   Landing Unit.
10. Request one advisory review only when the operator decides that a stable
    candidate head benefits from it. Advisory review is not a merge authority.
11. Triage every advisory finding against reachability, the accepted trust
    model, owner boundary, Landing Unit scope, architecture compatibility, and
    severity. Record `fix-now`, `separate-work`, or `reject-with-reason`.
12. Allow at most one advisory pass and one verification pass. If a new
    architecture dimension appears after that, stop and reopen architecture or
    Landing Unit scope instead of continuing a patch loop.
13. Merge only after readiness, repo-local checks, required owner review, and
    required governance checks pass. Do not re-request advisory review merely
    because the commit changed.
14. After merge, finalize the Review Packet with PR, commit, validation, and
   rollback evidence before closing covered source-backed ART items.
15. After closeout, retire the Landing Unit's temporary worktrees and local
   branch, then remove its remote branch unless an open PR or documented
   exception still requires it.
16. Before reporting final completion, run the branch-lifecycle audit in strict
   mode against the completed work's exact owner repo. Residue blocks
   completion; preserve unique or dirty work and record a blocker or exception
   instead of deleting unproven state. Use the workspace-wide WGCF clean-state
   scope only when claiming that the entire workspace is clean or restart-ready.

## Landing Units And Review Packets

A Landing Unit may cover one ART item, several child items, one Feature, or a
small cohesive Epic. It should split when the work has separate repo ownership,
review path, security impact, validation burden, deployment timing, or rollback
scope.

The Landing Unit Decision Gate must happen before branch creation or source
implementation. Use `feature_single_landing_unit` for same-Feature children
that share owner repo, validation, security posture, deployment timing, and
rollback boundary. Use `child_isolated_landing_unit` only with a recorded split
reason. Use `non_source_child` for planning, risk, live verification, and
metadata work. Use `defer_decision_blocked` when the context is not yet known
well enough to pick safely.

The Review Packet is the evidence bridge from Git or live work back to ART. It
records:

- covered ART items
- repo branches and PRs
- final commit SHAs or direct-land evidence
- validation results
- rollback scope
- live-only or non-source exceptions

Source-backed ART children should close only after a finalized Review Packet
covers them. Several children can close from the same packet. Analysis,
planning, risk handling, live verification, or ART metadata repair can close
with non-source evidence instead of merge evidence.

Pre-merge readiness is separate from post-merge finalization. Use `open_pr`
evidence and `npm run art -- review-packet readiness <packet.json>` while the
PR is still open. After merge, update the packet to `merged_pr`, add the merge
commit, and finalize it.

CI-equivalent proof is also pre-merge evidence. Run the same local validator
shape that the required GitHub check will run for the changed surface, including
the same base-ref semantics after fetching the base branch. If the exact check
cannot run locally because it requires operator-side credentials, packages,
sudo, a GUI action, or account permission, stop and prompt the operator
immediately. Record the blocker or the operator-approved exception in the
Review Packet before merge instead of relying on GitHub CI as the first proof.

Direct-to-main landing is allowed only when the operator explicitly approves it
or the owning repo documents it. Record that exception in the Review Packet;
do not pretend it followed the PR path.

The Review Packet template lives at:

- `templates/review-packet/TEMPLATE.md`

## Reviewing changed tests

For maintenance and ART changes, start with the behavior being changed. Review
the affected existing tests even when the patch only changes production code.
Use the evidence section already in the PR or Review Packet. Related cases may
share an explanation. Leave unrelated historical tests alone.

1. Describe an observable outcome and a mistake the test would catch. Reuse
   existing coverage when it proves that outcome. Check the actual returned
   values, persisted state, or user interaction at the layer making the claim.
   For example, two pages can both have 25 rows and still repeat a record.
   Compare the ordered IDs against the expected records across the boundary.
2. Exercise a real decision with controlled inputs. Fixtures can isolate a
   dependency. A mock returning the expected decision only proves the mock.
   Source and configuration checks can prove a packaging rule. Claims about
   runtime behavior require execution. Keep manual or live proof separate.
3. For a refusal, supply otherwise valid inputs and verify the specific reason
   the contract promises. Prefer a stable code over exact prose. If an operation
   must leave state intact, inspect the protected state or external calls after
   the refusal. Check an allowed case where a blanket refusal would also pass.
4. For a repair, demonstrate the test failing for the intended reason before
   the fix and passing after it. A disposable copy with a controlled fault is
   suitable when the old version cannot run. Never damage live state. If this
   is unsafe or unavailable, record the precise limit and alternative evidence.
   Keep any required unverified result open.
5. Explain distinct coverage and identify any test removed, skipped or weakened
   and its replacement or the reason it no longer applies. A quiet repository,
   a large suite or a passing command alone tells us little about relevance.
   Documentation or setup work without a behavior change uses the applicable
   owner checks. Do not manufacture a test to meet a count.

### Running the changed-test check

From the owner checkout, use the installed source implementation skill and the
actual fetched PR base. Run first on the working copy, then on the exact reviewed
commit. The example uses the trusted Console compiler already installed in the
workspace. Omit the compiler option for Python-only changes.

```bash
checker="$HOME/.codex/skills/source-implementation-operator/scripts/review_assertions.py"
compiler="$HOME/projects/governance-operations-console/node_modules/typescript/lib/typescript.js"
python3 "$checker" --repo-root . --against-ref origin/main --typescript "$compiler"
python3 "$checker" --repo-root . --against-ref origin/main --typescript "$compiler" --head HEAD
```

The first command includes staged, unstaged and untracked files. The second
reads the specified commit even if local files differ. Neither executes the
tests. Use trusted tools outside the proposed change. Review custom test
locations, unsupported frameworks, skipped cases and helper changes directly.
The checker recognizes common test directories, file names and browser scripts
in Python, JavaScript and TypeScript. It cannot determine what a feature promises.

- Exit 1 flags errors such as a constant passing assertion or an unawaited
  asynchronous check. Resolve the finding and rerun.
- Exit 2 means inspection could not finish. Correct the base, parser or input
  problem before reporting a successful check.
- Exit 0 can include review notes. Check the affected code and explain material
  findings together in the existing validation evidence. A note alone does not
  establish a defect. Zero matching files does not establish adequate coverage.

The Workspace Governance validation workflow also runs the check against the
PR base and head revisions. Other owners use the local review step unless their
own CI explicitly includes this check.

Record the actual base, revision, checks and remaining limits. Rerun after
further edits. Continue with the owner's tests and CI-equivalent validation.

## Optional Advisory Review

AI-assisted review is an optional evidence source. It is not an owner,
security authority, architecture authority, approval gate, or substitute for
deterministic validation.

Keep automatic AI reviews disabled. GitHub Codex automatic review is an
external repository preference, not a repo-owned control: turn off
**Automatic reviews** for each governed repository in
[Codex code review settings](https://chatgpt.com/codex/settings/code-review).
The workspace validator rejects stale mandatory-provider instructions, but it
cannot attest that external setting.

When advisory review is useful, request it once against a stable candidate
head and give it a bounded question. The request must name the accepted
architecture, trust model, and Landing Unit scope that constrain the review.

Before implementing a finding, classify it:

- `fix-now`: reproducible or reachable under the accepted trust model, owned by
  the current Landing Unit, and material to its acceptance criteria
- `separate-work`: valid, but owned by another repo, rollback boundary,
  architecture decision, or ART item
- `reject-with-reason`: unreachable, based on a rejected threat model, already
  covered by an authoritative control, or incorrect

One verification pass may confirm `fix-now` corrections. A new architecture
dimension discovered after that pass stops the Landing Unit for replanning. It
does not start another review-and-patch cycle.

The repo-specific `## Review guidelines` describe material failure classes for
human or optional advisory reviewers. They do not grant a review provider
decision authority.

## Read-Only Control-Plane Summary

Use the read-only summary to check workspace control-plane health without
mutating contracts, repos, or environments:

```bash
python3 scripts/workspace_control_plane_summary.py --workspace-root /home/mfshaf7/projects --refresh-remote
```

The summary checks:

- remote freshness for the local `workspace-governance` control plane
- workspace-root sync state
- live skill install sync
- pull-request control compliance
- stale-content drift
- branch lifecycle hygiene, including stale remote branches that no longer back
  an open PR
- workspace audit
- deterministic improvement-signal audit
- improvement-candidate validity
- learning-closure validity

The summary is findings-only. It does not open PRs, change contracts, write
generated artifacts, or touch governed environments.

The branch lifecycle portion expects authenticated `gh` access so it can tell
an open-PR remote branch from stale remote residue.

## Self-Improvement Route

If the control-plane summary or repo review controls uncover a repeated failure
class, update the improvement system instead of leaving the lesson in chat.

Use:

```bash
python3 scripts/record_improvement_candidate.py --workspace-root /home/mfshaf7/projects --slug <candidate-slug>
```

Then validate the learning layers:

```bash
python3 scripts/validate_improvement_candidates.py --workspace-root /home/mfshaf7/projects
python3 scripts/validate_learning_closure.py --workspace-root /home/mfshaf7/projects
```

## Out Of Scope

This wave does not include:

- a new governed AI runtime path
- broad new skill creation beyond startup-skill wiring
- new control planes
- write-capable automation
- pretending OpenProject already has its own governed promotion flow
