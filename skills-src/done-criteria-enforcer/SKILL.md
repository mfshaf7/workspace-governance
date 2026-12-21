---
name: done-criteria-enforcer
description: Use when deciding whether work is actually complete, especially for cross-repo, production-impacting, or architecture-relevant changes that require evidence, review, or follow-up artifacts.
---

# Done Criteria Enforcer

Use this skill before closing work that changed architecture, delivery, runtime,
or live governed state.

## Read First

- `contracts/change-classes.yaml`
- `contracts/evidence-obligations.yaml`
- `contracts/review-obligations.yaml`
- `contracts/products.yaml`
- `docs/instruction-and-skill-governance.md`

## Workflow

1. Identify the real change class.
2. Check the product or repo workflow maturity.
3. List the minimum evidence that should exist.
4. Classify remaining work before creating or continuing source resources.
5. After source-backed work lands, run the post-landing cleanup gate before reporting final completion.
6. If you are about to recommend a restart or session close, run the restart-readiness gate first.
7. Call out what is still missing instead of implying completion.

## Remaining Work Gate

Use the Project Delivery Operator classifications when recovery or stale
evidence is involved. Require an identified behavior and file delta before
calling the remaining work source-backed. If implementation is already merged
and only current operating proof, superseded historical evidence, or ART
completion remains, do not create a branch, worktree, credential, pull request,
or successor session. After fresh proof passes, reclassify before taking any
further source action.

## Post-Landing Cleanup Gate

After every completed source-backed Landing Unit, including owner-repo
maintenance:

- retire its extra worktrees after merged source and rollback evidence are durable
- return the primary checkout to canonical `main` and remove the local branch
- remove the remote branch unless it still backs an open PR or documented exception
- run the exact owner-repo cleanup check before reporting final completion:
  `python3 /home/mfshaf7/projects/workspace-governance/scripts/audit_branch_lifecycle.py --workspace-root /home/mfshaf7/projects --repo-root <owner-repo-root> --include-remote --check-clean`
- fail closed when residue remains; preserve dirty or unique work and record a
  blocker or exception instead of deleting unproven state

This is a post-landing closeout gate, not an implementation feedback loop.

## Restart-Readiness Gate

Before telling the operator that a restart is safe or recommended:

- check for meaningful workspace-level local-only state that would be lost or harder to rediscover after a restart
- treat pending architecture/workflow discussion, local-only review or handoff notes, and unlanded workspace-level state as handoff-worthy by default
- if that state exists, create or refresh the single local-only `docs/archive/session-handoff-current.md` record first
- keep zero or one session handoff at a time; remove stale `docs/archive/session-handoff-*.md` records instead of accumulating dated files
- only after the handoff is current should you say the restart is ready
- if the workspace is being described as clean or restart-ready, the WGCF
  clean-state scope must pass so branch lifecycle, repo structure, and
  workspace layout are checked through the current catalog path
- do not wait for the operator to ask whether a handoff is needed

## Minimum Checks

- owner repo change exists
- every newly created source resource is justified by an identified remaining
  behavior and file delta; evidence refresh and ART-only completion do not
  masquerade as source work
- post-landing branch and worktree cleanup is complete for source-backed work,
  and the exact owner-repo cleanup check passes before final completion is reported
- for changed behavior or tests, use “Check changed behavior and tests” in
  `source-implementation-operator`. Confirm the observable result, rejection
  reason and protected state where relevant, before/after proof or explicit
  limits for repairs, and the reason for any lost coverage. A passing scan
  alone cannot prove behavior. Unrelated historical tests stay outside scope.
- validation ran at the owning layer
- docs changed when behavior or ownership changed
- one primary operator instruction surface exists when operator workflow shape changed
- operator-facing docs use the correct renderer-safe link model for their audience
- cross-repo dependency order is accounted for when one repo's validation depends on another repo landing first
- if the work is meant to land in Git, a Landing Unit exists with a repo branch
  and meaningful PR summary unless the user explicitly approved direct landing
  or the repo's documented workflow says otherwise
- if source-backed ART items are being closed, a finalized Review Packet maps
  the landed source evidence to each covered item
- if non-source ART items are being closed, the completion evidence explicitly
  states the non-source proof instead of inventing merge evidence
- if a Feature or Epic is being closed, every child is covered by a finalized
  Review Packet or explicitly marked as non-source evidence only
- if optional advisory review was requested for a PR, the PR records its
  provider, scope, finding disposition, and verification result; advisory
  review is not required when owner review and deterministic proof are enough
- skills are reinstalled and live-skill sync is verified when skill source or registry changed
- instruction-and-skill governance validation is complete when AGENTS, skill
  source, skill registry, or installed skill behavior changed
- if the user is being asked to restart and meaningful workspace-level pending items remain, `docs/archive/session-handoff-current.md` exists and is current
- if a restart is being recommended, the session handoff was refreshed before the recommendation rather than only after the operator asked about it
- if the work was proven in `dev-integration`, the active profile's
  `stage_handoff.required_checks` and `devint-promote-check` still match the
  landed workflow surface before calling the handoff ready
- if the work is being described as closed after `dev-integration`, the
  documented handoff path is complete too; source landing alone is not closure
  when governed `stage` rehearsal is still required
- security review is referenced when identity, secrets, delivery, runtime, or
  AI controls changed
- live evidence exists when the change affected governed runtime state

If any of those are missing, say the work is not complete yet.
