# Work-Home Routing Contract

This document explains the proportional work-home contract declared in
[`contracts/work-home-routing.yaml`](../contracts/work-home-routing.yaml).

The purpose is to prevent two opposite failures:

- meaningful accepted work being done without an ART home
- low-risk owner-repo maintenance being forced into unnecessary ART structure

The contract is intentionally about classification before execution. It does
not replace owner-repo change records, security evidence, or ART completion
evidence.

## Systems Of Record

- Workspace Delivery ART is the work-state home for accepted initiative work,
  blocker state, risk state, scope changes, and completion truth.
- Owner repos are the implementation home for code, docs, runtime artifacts,
  tests, repo-local change records, and review evidence.
- Workspace Proposals is the intake home for new ideas that are not accepted
  into delivery yet.
- Improvement candidates are the learning home for repeated workflow misses or
  control failures.

These records are not redundant. They answer different questions.

## Classification Order

Use the contract's `classification_order` before execution:

1. `active_incident_or_blocker`
2. `active_art_slice`
3. `meaningful_same_initiative_expansion`
4. `platform_or_workflow_plumbing`
5. `owner_repo_maintenance`
6. `new_business_or_architecture_idea`
7. `late_discovered_unclassified_work`

The order matters. A live blocker must be recorded before adjacent mutation
continues. If the blocked next step needs operator-side credentials, package
installation, sudo, a GUI action, approval, or account permission outside
Codex's safe tool boundary, prompt the operator immediately instead of silently
choosing a weaker proof path. Accepted initiative work must stay in ART even
when it feels like plumbing. Pure owner-repo maintenance should not create ART
noise.

## Proportionality Rule

Use the smallest home that still preserves real owner, review, and validation
boundaries.

- Absorb a tiny same-slice correction into the active ART item and mention it
  in completion evidence.
- Create a new ART child when the work has a distinct scope, owner repo,
  review path, risk, blocker, or validation proof. Choose the child's type from
  the work it represents; a repository or Landing Unit boundary does not make
  the child a Defect.
- Use owner-repo-only tracking when the work is local maintenance outside an
  accepted initiative and does not affect shared workflow, platform, security,
  or workspace governance behavior.
- Use Workspace Proposals before decomposing a new business or architecture
  idea.

## Defect Creation Gate

`Defect` means a concrete, independently provable failure against an accepted
contract or outcome. It is not a container for every repository, reviewer, or
repair step involved in restoring one failed outcome.

Check [support for this operation](troubleshooting-preflight.md#check-support-for-the-operation)
before reporting a failure. A documented, unsupported development detail
alone does not warrant a Defect. A broken supported read or a current
dependency on that detail still requires investigation.

Before creating a Defect:

1. State the expected behavior and the exact contract or accepted outcome.
2. Prove the observed failure with live truth or the smallest faithful
   reproduction.
3. Run troubleshooting preflight and rule out a missing approval, permission,
   credential, configuration value, feature flag, or other prerequisite.
4. Check whether an existing ART item already owns the outcome or was closed
   with incorrect evidence. Correct, reopen, or continue that item first.
5. Create a new Defect only when an independently scoped failure still remains.

One independently provable failure has one defect identity. Multiple owner
repos, Security review, Platform activation, separate pull requests, or
separate Landing Units may be required to repair and prove that failure, but
those boundaries do not create additional Defects by themselves.

Before creating more than one ART item from one discovery, show the operator
the proposed subjects, types, violated contracts, and reason each item is
independent. Create the batch only after explicit operator approval.

## Landing Units And Review Packets

ART decomposition, Git branches, and completion evidence are related, but they
are not one-to-one.

- An ART item tracks delivery intent, work state, blockers, risks, and
  completion truth.
- A Landing Unit tracks the source change that should be reviewed, merged,
  deployed, and rolled back together.
- A Review Packet binds landed or explicitly accepted evidence back to one or
  more ART items.

Branch by Landing Unit, not by ART child and not automatically by Epic. One
Landing Unit can cover one story, several stories, a Feature, or a small
cohesive Epic when review and rollback boundaries are shared. Split the Landing
Unit when the work crosses repos, owners, security posture, validation burden,
or rollback boundaries.

Before source-backed implementation starts, make the Landing Unit Decision
explicit. This is a hard pre-work gate, not a closeout cleanup step.

Allowed decisions:

- `feature_single_landing_unit`: the active Feature's executable children share
  the same owner repo, review path, validation surface, deployment timing,
  security posture, and rollback boundary. Use one branch, one PR, and one
  Review Packet that maps all covered children.
- `child_isolated_landing_unit`: one child must be reviewed, merged, deployed,
  validated, or rolled back independently. Record the split reason before
  creating a separate branch or PR.
- `non_source_child`: the child is planning, risk disposition, live
  verification, metadata repair, or another non-source evidence item. Close it
  with non-source evidence, not fake merge evidence.
- `defer_decision_blocked`: the owner, sibling scope, validation surface, or
  rollback boundary is not understood well enough to proceed. Stop and gather
  the missing ART/repo context before implementation continues.

When same-Feature children share the same owner repo, rollback boundary,
validation surface, deployment timing, and security posture, default to
`feature_single_landing_unit`. Per-child PRs are the exception and need a real
reason such as a repo/owner split, independent rollback, distinct security
boundary, materially different validation, urgent blocker, unreviewable diff
size, or explicit operator-approved split.

Security-evidenced owner-repo change records create a dependent security
landing unit. If a change record declares `security_evidence`, the generated
`security-architecture/registers/security-change-record-index.yaml` update must
be checked and landed in the cross-repo sequence before workspace closure is
claimed clean.

Source-backed ART children should not be marked `done` until they are covered
by a finalized Review Packet with merged PR evidence, approved direct-land
evidence, or an equivalent durable landing record. Multiple children may close
from the same Review Packet. Non-source children, such as planning, risk
disposition, live verification, or metadata repair, close with the relevant
non-source evidence instead of fake merge evidence.

For long-running work, push an early draft PR when useful for backup, CI, or
review visibility. That does not make the work done. It remains open until the
Landing Unit is landed or the operator explicitly accepts a direct-land or
non-source exception.

For source-backed work, create or refresh the draft Review Packet while the PR
is still open. It must carry `landing_unit.evidence_kind: open_pr`, the PR URL,
concrete changed-surface explanations, test and validation evidence, rollback
boundary, and one completion mapping per covered ART item. Then run:

```bash
npm run art -- review-packet readiness <packet.json>
```

Do this after the PR is open and before it is merged. A readiness failure means
the Landing Unit is not ready to merge; fix the same PR or deliberately split
the Landing Unit instead of planning a corrective PR after merge.

Before merge, fetch the PR base and run the local command or command set that
is CI-equivalent for the changed surface. When the repo CI uses a base-aware
validator, the local proof must use the same base-ref shape, such as
`--against-ref origin/main`, after fetching the base. Record the command, base
ref, and result in Review Packet validation evidence. If the proof cannot run
because it needs operator-side credentials, package installation, sudo, a GUI
action, approval, or account permission, stop and prompt the operator
immediately; do not silently replace it with weaker CI-only proof.

Generated ART payloads, Review Packets, and source-backed evidence artifacts
must remain reviewable as file diffs. Edit them through a patchable path such as
`apply_patch` or an equivalent reviewed file patch. Do not use ad hoc heredocs,
raw shell redirection, or one-off script overwrites as the final edit path
unless the generator itself is the reviewed control and its output is
validated before use.

After merge, change the packet to `merged_pr`, add the merge commit, finalize
the packet, and use the finalized digest in ART completion evidence.

Parent closeout must prove coverage, not duplicate every child record. A
Feature or Epic can close only when every child is covered by a finalized Review
Packet or explicitly marked as non-source evidence only.

Use [`templates/review-packet/TEMPLATE.md`](../templates/review-packet/TEMPLATE.md)
when a packet needs a durable artifact outside the ART completion note.

## Plumbing Work

Plumbing is classified by impact, not by name.

Examples:

- Fixing the platform observability stack is platform plumbing. If it is part
  of an accepted initiative, it needs an ART item with `platform-engineering`
  as owner. If it is not accepted yet, it starts in Workspace Proposals or
  architecture discussion.
- Fixing a broker ART adapter during active #362 work is same-initiative
  expansion. It should become a Defect or User story under the active ART
  Feature before adjacent work continues.
- Fixing a small typo in one README outside accepted work is owner-repo
  maintenance. A normal owner-repo PR is enough unless the repo rules require
  extra evidence.

When plumbing is proposed because an existing workflow appears insufficient,
run the recommendation preflight first:

- [recommendation-preflight.md](recommendation-preflight.md)

That preflight decides whether the right posture is `reuse`, `extend`,
`replace`, or `new` before another control surface is invented.

## Dev-Integration Live Misses

When a workflow has an active `dev-integration` profile and a failure appears
only after local proof, do not keep patching in the live/shared runtime by
default.

Use `contracts/developer-integration-policy.yaml` `live_miss_escalation` to
choose one of three routes:

- return to `dev-integration` when workflow shape, operator inputs, or backend
  write semantics are still changing and the profile can reproduce the issue
- route to the platform or backend boundary when local workflow proof already
  passed and the remaining failure is identity, networking, persistence, form
  writability, or platform projection behavior
- continue governed rehearsal only when reviewed commits and handoff evidence
  exist and blocker, defect, or risk state has been recorded where needed

## Runtime-Lane Decision Gate

Do not assume every new project needs a `dev-integration` profile. Do require
every new repo or component to make a runtime-lane decision before source
implementation proceeds far enough to create API, worker, database, service,
operator workflow, or deployment assumptions.

Allowed decisions:

- `no-runtime`: governance docs, schemas, policy records, or static contracts
  with no executable runtime.
- `local-only`: local CLI or library tooling with no shared service or backend
  integration lane.
- `dev-integration-required`: API, worker, database-backed component, operator
  workflow, broker adapter, cross-repo runtime, or evolving topology that needs
  fast local proof before governed stage.
- `stage-direct`: rare exception where the component already has mature
  platform deployment, security review, smoke, rollback, runbook, and release
  ownership before implementation proceeds.

Runtime/control-plane repos do not get to skip this as "just source work".
When the repo class requires dev-integration, the repo must have a registered
profile in `contracts/developer-integration-profiles.yaml` with at least
`proposed` lifecycle, or a recorded runtime-lane waiver with a review date.

`proposed` means the lane is not self-serve launchable and has not yet
authorized service-mode implementation. It records the intended runtime shape
early enough to keep implementation from drifting. `build-admitted` means
platform and security gates authorize bounded owner-repo service implementation
while `up`, `access`, and shared-runner smoke still fail closed. `active` is
reserved for profiles that have platform activation, required security review,
owner repo commands, and runnable smoke behavior.

## Late Discovery

If a human operator or agent already performed important work without applying
the contract, do not throw away the change and do not pretend the miss did not
happen.

Reconcile it by applying the same classes after discovery:

- attach it to the active ART item if it is truly same-slice
- create a compensating ART item if it has independent scope or evidence
- route it as owner-repo maintenance if it is outside accepted ART work
- record an improvement candidate if the missed classification is a repeated
  control failure

Late reconciliation preserves useful work while still making the skipped
classification visible.

## Backfill And Bypass Reconciliation

Backfill is selective and evidence-driven. Do not recreate all historical work
as ART items just because the rule now exists.

Mandatory reconciliation applies when late-discovered work affects:

- the active initiative
- an active blocker or risk
- source or runtime state needed for current completion
- security posture or auditability
- a repeated control miss

Closed historical work is reconciled only when it is needed to explain current
state, security evidence, auditability, or an active follow-up.

Human/operator bypass is allowed as urgent containment when the system is down
or safety would be worse if work waited for full routing. That bypass is not a
normal delivery path. Reconcile it before adjacent planned ART mutation
continues when the bypass affects scope, blocker state, risk state, security
posture, or completion evidence.

Use these resolution paths:

- `attach_to_active_item`: same-slice work with the same owner and validation
  boundary; record it in the active item's evidence.
- `create_compensating_art_item`: independent scope, owner repo, review path,
  blocker, risk, validation proof, or completion evidence; create or use the
  smallest honest ART item.
- `route_owner_repo_maintenance`: local maintenance outside accepted ART scope;
  keep it in the owner repo with normal validation and PR evidence.
- `create_workspace_proposal`: new business or architecture work not yet
  accepted; route it to intake before execution decomposition.
- `record_improvement_candidate`: repeated, operator-called-out, or
  machine-visible missed gate; capture the control failure with owner and due
  date.
- `open_defect_or_risk`: active broken-control or exposure state; record the
  blocker, defect, or risk before continuing adjacent mutation.

When a defect is discovered during active ART work, contain the immediate drift
or runtime issue first if needed, then classify it before fixing it:

- `immediate_blocker`: safe continuation is impossible because quality remains
  unhealthy, the next mutation would corrupt state, evidence cannot be trusted,
  the runtime path is down, or an open security/trust exposure exists.
- `deferred_defect`: containment restored safe continuation, so record the
  defect or follow-up and continue the active committed front.
- `absorbed_same_slice_fix`: same cause, owner, validation, review, and rollback
  boundary as the active Landing Unit.
- `risk`: exposure is broader than one work item or needs ROAM handling.

Do not treat every real defect as an immediate blocker after containment.
Conversely, do not continue when the exact next committed ART step remains
unsafe or blocked.

Every reconciliation decision should record:

- when it was discovered
- who discovered it
- who or what made the original change
- what changed
- authoritative evidence refs
- classification result
- selected resolution path
- owner repo
- ART, proposal, candidate, defect, or risk refs
- whether security or risk review is needed
- operator acceptance when required

Forbidden outcomes:

- backdating ART or pretending approval existed before it did
- discarding useful work solely because classification was late
- hiding accepted initiative work in an owner-repo-only note
- closing active work while known unclassified work still affects scope, risk,
  blocker state, or completion evidence
- treating urgent human bypass as normal process instead of reconciling it

## Boundary With Later Doctrine

This contract defines the machine-readable routing model. Operator-facing
doctrine and AGENTS guidance should point at this contract, but that publication
step is separate from the contract definition work.
