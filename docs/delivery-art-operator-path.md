# Delivery ART Operator Path

The connected normal Console procedure is
[`console-operational-capabilities.md`](console-operational-capabilities.md).
This document governs its Delivery authority and evidence boundaries. The
[Console-complete lifecycle design](delivery-art-console-complete-lifecycle.md)
retains the architecture lineage and recovery model.

## Purpose

Define the workspace-level governance shape for the normal `Workspace Delivery
ART` operator workflow.

This is not the primary route-by-route operator runbook. That remains the
broker-owned surface in
[`operator-orchestration-service`](https://github.com/mfshaf7/operator-orchestration-service/blob/main/docs/operations/delivery-workflow-operator-surface.md).

This document governs the cross-repo boundary instead:

- which entrypoint is canonical
- which reads come first
- which writes are guided intents
- when fallback is allowed
- what success looks like

Machine-readable companion contract:

- [contracts/delivery-art-operator-path.yaml](../contracts/delivery-art-operator-path.yaml)

## Canonical Entrypoint

Normal ART work starts in Console → Delivery → Execution. Use Open Work Item
for an exact target, Prepare Session for its owner-bound Landing Unit decision,
and the current source-authorization and work-session controls. Genuine
non-source outcomes use the separate Non-source completion path. The
[Console procedure](https://github.com/mfshaf7/governance-operations-console/blob/main/docs/product/delivery-execution-work-sessions.md)
describes the exact current controls.

For engineering diagnostics or recovery, the existing broker CLI remains:

```bash
cd /home/mfshaf7/projects/operator-orchestration-service
npm run art -- bootstrap
```

That means:

- the broker owns the normal ART read and write path
- normal sessions do not start from direct Rails query
- normal sessions do not start from raw `kubectl exec ... node -e ...`

When accepted work is first entering `Workspace Delivery ART`, use the
OpenProject start-here planning surface first:

- [platform-engineering OpenProject start-delivery-initiative](https://github.com/mfshaf7/platform-engineering/blob/main/products/openproject/runbooks/start-delivery-initiative.md)

## Work-Home Classification

### System Context Before Work Breakdown

In Console Work Design, Context Session explains the system being designed;
Build Tree describes the work required to realize it. Inspect the relevant
contracts, code and runtime evidence before presenting architectural facts.
Reuse accepted architecture and describe the change rather than redrawing
unrelated systems. Identify responsibilities, interactions, relevant boundaries
and unknowns; non-runtime work can describe rules and information handoffs.

A runtime request/data/response sequence may explain architecture. A list of
ART steps such as design, implement, test and review does not establish that
understanding. The Work Design application itself is the subject only when
the accepted work is about that application. Review architectural meaning at
the existing brief checkpoint; no diagram notation, node count or keyword gate
is required. Saved snapshots establish custody, not architectural truth.

The [Console Work Design procedure](https://github.com/mfshaf7/governance-operations-console/blob/main/docs/product/work-design-live-integration.md#context-session-understand-the-system)
owns the operator-facing instructions. Advisor drafting stays explicitly
requested and finalization remains an operator decision.

Before doing meaningful work that is not already covered by the active ART
item, classify its home through the workspace work-home routing contract:

- [workspace-governance work-home routing contract](work-home-routing-contract.md)

Use that contract before execution, not as a retrospective clean-up step.

The normal decisions are:

- keep accepted initiative work, blockers, risks, scope changes, and
  completion truth in `Workspace Delivery ART`
- absorb a tiny same-slice correction into the active item and record it in
  completion evidence
- create a new ART child when the work has a distinct owner repo, scope,
  review path, risk, blocker, or validation proof
- use owner-repo tracking only for local maintenance outside accepted ART work
- use `Workspace Proposals` before decomposing a new business or architecture
  idea
- record an improvement candidate when the missed classification is a repeated
  control failure

Plumbing work is classified by impact, not by name. Platform observability
plumbing, broker ART adapter repair, security-review plumbing, and
workspace-control plumbing can land in different homes depending on whether
they are accepted initiative work, owner-repo maintenance, or a new idea.

If important work was already done without classification, reconcile it after
discovery. Do not throw away useful work, and do not leave the skipped
classification invisible.

## Initiative Architecture Preflight

Before source implementation begins for an architecture-shaping initiative,
cross-repo protocol, or control-plane change, reconstruct the whole initiative
once. Do not start from one child item and discover the architecture through
successive implementation reviews.

The preflight must use authoritative ART and merged owner-repo truth to produce
one bounded architecture packet containing:

- the complete descendant and owner map
- the ART work-readiness dependencies
- the source Landing Units and their landing sequence
- required human gates and the transitions they block
- the lifecycle and state model
- the authorization, session, scenario, and execution model
- evidence and owner-receipt handoffs
- runtime boundaries and prohibited actions
- rollback, cleanup, and terminal completion conditions
- contradictions and unresolved decisions
- the positive and negative conformance cases that later implementation must
  prove, including the required fidelity class for each case

Discuss that packet with the operator and lock the execution sequence before
child implementation starts. The only valid outcomes are `architecture-ready`
or
`blocked-pending-architecture-decision`. Reopen the preflight if an owner
boundary, protocol, lifecycle, or evidence handoff materially changes.

`architecture-ready` records the approved decision; it does not by itself
claim durable custody. An approved candidate may validate while it remains a
local draft so that persistence can evaluate the exact candidate. Work-start
may reference the packet only after WGCF has persisted it with durable custody
and a receipt.

The descendant owner map covers every declared work item exactly once. Parent
links form a rooted acyclic forest, every graph endpoint resolves, and the
source snapshot contains exactly one revision for every declared owner repo.
Every lifecycle transition endpoint must be a declared lifecycle state. These
invariants are semantic checks in addition to JSON Schema shape.

Architecture packet v1 retains `dependency_merge_dag` and repo-level
`merge_order` as bounded compatibility. Its relation vocabulary still has
explicit precedence: the target precedes the source for `depends_on`; the
source precedes the target for `blocks` and `must_merge_before`.

Architecture packet v2 replaces that mixed graph with four independent
structures:

- `work_dependency_graph` records ART readiness only. Every edge is written
  unambiguously from `prerequisite_work_item_id` to
  `dependent_work_item_id`.
- `landing_units` assigns every covered work item exactly once to a stable
  Landing Unit identity, owner repo, and explicit source-backed posture.
- `source_landing_graph` orders only source-backed Landing Unit identities. It
  is acyclic, but it is not inferred from or compared with ART work readiness.
- `required_human_gates` binds each gate to its authority work item and owner,
  affected Landing Units, blocked transition, and required evidence.

The v2 human-gate field is always present. An empty array is the explicit
decision that no human gate applies; omitting the field is invalid.

These structures have separate meanings, but they are not validated in
isolation. The semantic validator projects cross-Landing-Unit work
prerequisites, source-landing edges, and `before_implementation` or
`before_source_merge` human-gate authority edges into one schedule and rejects
cycles. A gate authority therefore cannot be ordered after the source merge it
must unlock. Later `before_runtime_activation` and `before_operating_ready`
gates remain outside that pre-source schedule because their evidence is
intentionally produced after source landing.

This separation permits contract, implementation, independent Security review,
and later activation to follow their real authorities without pretending they
are one dependency or merge graph.

Architecture packet v3 replaces `work_dependency_graph` with one
`work_item_execution_plan`. Every covered item declares the work that must
close before it starts, the work that must close before it can close, and the
human gates it emits. Each human gate separately declares the work items whose
evidence it requires. Dependents are derived rather than stored as a second
inverse list.

The v3 semantic validator combines start and close prerequisites into one
schedule and rejects cycles. It also requires every gate to be emitted exactly
once by its authority work item, requires gate evidence prerequisites to be
represented in that authority item's execution prerequisites, and requires
every Security-owned architecture descendant to emit an explicit human gate.
This rejects a plan where one Security item must close to unblock
implementation but must also remain open for evidence produced by that
implementation. Split pre-implementation and post-conformance decisions use
separate authority work items instead.

V3 also binds every evidence or receipt handoff to a unique handoff id, exact
producer and consumer work items, their Landing Units, and the named consumer
integration point. The declared repositories must own those Landing Units, the
work items must belong to them, and the source landing graph must order the
producer before the consumer. Descriptive producer and consumer names alone do
not constitute an executable cross-repo acceptance contract.

Workspace Governance validates schema versions 1 through 6. V6 is the current
authoring shape for a new work start. Its activation record binds the exact
merged OOS and WGCF consumer changes, Security delta review, and non-pristine
session inventory. Schema acceptance alone is not activation authority.

V6 adds an explicit
`runtime_activation_chains` record for every `before_runtime_activation` human
gate. Each chain must say whether the source-owned activation prerequisite is
already ready or requires a separate owner-repo source Landing Unit. When a
source change is required, validation binds the exact source owner and Landing
Unit. The evidence revision must equal that owner's commit in the packet's
source snapshot, so evidence cannot cite a different source generation. The
same validation proves the order `human authority -> source activation ->
runtime commissioning` in both the source graph and work-item execution plan. This
prevents Platform commissioning from being planned as though it could change
an embedded activation gate owned by another repository.

V5 introduced the separation of
two meanings that earlier versions overloaded. `applies_to_work_item_ids`
declares the outcomes whose acceptance depends on a case.
`evidence_owner_landing_unit_id` declares the one Landing Unit accountable for
producing that atomic case. If more than one Landing Unit must independently
prove an outcome, author separate cases. The evidence-owner Landing Unit must
exist, and its work must be causally ordered before each external applicable
outcome through execution prerequisites followed by zero or more
child-to-parent closure steps. A parent Feature may therefore depend on proof
owned by a child Landing Unit without assigning that proof obligation to every
supporting child.

V6 retains the v5 evidence-owner semantics alongside the activation chain.
V1 through v5 remain immutable, read-only historical evidence, and activation
must not rewrite any earlier packet. Historical prose runtime boundaries remain
valid and are never inferred into capability ids.

An already-started session may continue against its pinned v1-v5 packet while
fresh ART truth confirms that material architecture semantics are unchanged.
Historical compatibility never permits a new start or a replacement write in
an old version. Before the current architecture pointer moved to v6, the
operator inventoried non-pristine sessions so the format cutover did not strand
active work. The durable v3 packet recorded in contract activation remains
historical proof of the earlier activation; it is not rewritten as a later version.

Every architecture packet records whether it changes a cross-repo protocol and
why. When protocol conformance applies, the packet must include every mandated
dimension in its executable conformance plan. It must cover command acknowledgement,
deterministic identity and idempotency, state-mutation ordering, retry, cancel,
replay and recovery semantics, bounded failure mapping, authorization integrity,
session and scenario-execution binding, complete owner receipts, immutable
restore evidence, lifecycle matrices, cross-artifact timelines, and shared
validator compatibility.

Architecture readiness proves that this plan is complete and operator-approved;
it does not pretend implementation tests have already run. Each case names the
dimensions and outcomes it proves, required plans preserve positive and
negative coverage, and every mandated protocol dimension has positive and
negative `merge-ready` cases. A synthetic resolver may support unit tests, but
it cannot prove a claim about real Git history. The packet therefore declares
the exact applicable dimensions for each work item, and Git-causality claims
separately name the work items and dimensions that require `real-git` fidelity.

For v5 and v6, readiness evidence is selected by
`evidence_owner_landing_unit_id`, not by overlap with outcome applicability.
The owner must pass its `merge-ready` cases before source merge and must acquire
its `operating-ready` cases after merge before finalization. V6 additionally
requires exact source-activation ownership and ordering. Outcome
applicability still drives acceptance coverage; it does not make every
applicable work item an evidence producer. V1 through v4 retain their immutable
historical interpretation.

The machine schema is
[`delivery-art-architecture-packet.schema.json`](../contracts/schemas/delivery-art-architecture-packet.schema.json).
V6 authoring uses the standard installation runtime boundaries for ordinary
work. Record explicit lifecycle or authorization models when the project adds
those requirements. Record evidence handoffs when another repository needs
the result. Plans still bind the exact scope, prerequisites, rollback,
applicable approvals, and verification cases.

OOS and WGCF must prove identical owner-and-phase selection against
[`architecture-packet-v6-activation-parity-vectors.valid.json`](../contracts/fixtures/delivery-art-workflow/architecture-packet-v6-activation-parity-vectors.valid.json)
for current v6 activation; the v5 vector remains historical compatibility proof.

## Readiness Levels

ART readiness is four separate decisions, not one overloaded `ready` flag:

1. `architecture-ready`: design, ownership, execution sequence, boundaries,
   and conformance plan are explicit and operator-approved.
2. `implementation-ready`: one Landing Unit is bound to exact ART and owner-repo
   source truth through a durable work-start record.
3. `merge-ready`: the exact open-PR source head, or an explicitly authorized
   direct-land head, has passing tests when applicable, mandatory validations,
   acceptance mapping, and a concrete rollback boundary.
4. `operating-ready`: merged or explicitly accepted evidence is finalized,
   content-addressed, durably stored, and includes any live, runtime, security,
   or restore proof required by the change class.

Each decision is bound to a source snapshot and scope fingerprint. The
architecture fingerprint is recomputed from Delivery scope, covered work,
source snapshot, architecture, conformance plan, and decision status. The
work-start fingerprint is recomputed from Delivery scope, covered work,
Landing Unit, architecture binding, source snapshot, and the complete
invalidation set. Operator-provided arbitrary digests are invalid. A material
ART dependency, owner boundary, base revision, architecture decision, or
validation obligation change invalidates the affected later decision instead
of silently mutating earlier evidence.

The active owner runtime implements the persistent work-session command family
in `dev-integration`. Its OOS capability manifest remains source authority; the
Workspace Governance machine contract carries an exact projection and rejects
drift in commands, state storage, human gates, versions, or normal-path status.
Use:

```bash
npm run art -- work start <work-item-id>
npm run art -- work status <work-item-id>
npm run art -- work continue <work-item-id>
npm run art -- work merge <work-item-id>
npm run art -- work close <work-item-id>
npm run art -- work --help
```

The `delivery_art_work_session` is reconstructable operator coordination. It
resolves authoritative ART, Git, WGCF, and Review Packet truth, advances only
safe mechanical transitions, and stops at declared human gates. Review Packet
v2, durable work-start, readiness, finalization, and closeout are normal.
Lifecycle plans, direct artifact commands, and Review Packet v1 are recovery or
compatibility surfaces only. This activation does not grant stage or production
authority.

The machine contract also carries a proof-obligation registry. Every Boolean
claim under readiness rules, work-start, evidence integrity, and architecture
preflight is mapped exactly once as:

- `active-local`, with an executed positive and negative validation case
- `active-owner-runtime`, with owner ART evidence bound to activation
- `pending-owner`, with its activation ART item
- `doctrine`, with an explicit rationale and no false runtime proof

Adding a true claim without that mapping, mapping one claim twice, or naming a
validation case that did not execute fails the contract validator.

## Active Work-Session Lifecycle

The v2 work-session contract is `active-dev-integration`. OOS implementation
work item `963`, Security review work item `962`, and Workspace Governance
activation work item `964` establish the governed activation sequence:

```bash
npm run art -- work start <work-item-id>
npm run art -- work status <work-item-id>
npm run art -- work continue <work-item-id>
npm run art -- work merge <work-item-id>
npm run art -- work close <work-item-id>
npm run art -- work --help
```

`start` resolves the initiative and active leaf, collects or stops at Landing
Unit and architecture decisions, authors durable work-start evidence, and
returns one exact next action. `status` is read-only. `continue` performs only
safe mechanical reconciliation and stops at the next human gate. `close`
requires explicit operator closeout intent and retires the session only after
durable completion succeeds.

Work-session state is reconstructable operator coordination, not a canonical
database. By default it lives under
`${XDG_STATE_HOME:-${HOME}/.local/state}/operator-orchestration-service/delivery-art/work`;
`OOS_ART_WORK_STATE_ROOT` may override that location. Writes are atomic, secrets
and absolute worktree paths are prohibited, and the state survives process
restart, context compaction, worktree relocation, and disposable-worktree
cleanup. ART, owner-repo Git, WGCF artifacts, and Review Packets remain the
canonical sources.

The logical Landing Unit is also stable across recovery. Recovery closes one
attempt, increments the session generation, requires a new branch, and carries
the exact `supersedes_recoveries` chain; it does not invent a new Landing Unit
or revise the delivery architecture.

Before assigning an implementation delta to any source-backed Landing Unit,
architecture preflight compares the accepted-base contract, code, and active
runtime truth and records exactly one disposition: `reuse`, `extend`,
`replace`, or `new`. `Reuse` means there is no new source delta and the plan
must not invent a branch or implementation task for that capability. `Extend`,
`replace`, and `new` must name the exact missing behavior and its owner repo;
`new` is valid only after the existing owner and control search finds no fit.
Any contradiction between the planned claim and those three truth layers
blocks `architecture-ready` until the plan is reconciled.

The machine contract inventories evidence-profile activation for every active
owner repo. An activated owner must carry
`contracts/delivery-art-work-session/evidence-profile.json` on the exact
fetched base before architecture preflight or source creation can succeed. A
repo without an activated profile must be explicitly listed as nonactivated;
silence is not acceptance. Cross-repo validation fails when an active repo is
missing from that inventory or an activated profile is absent, malformed, or
owned by another repo.

The fixed core-owner activation and explicit exclusions remain reviewed policy.
With `inventory_derived_source_owner_profiles`, the same coverage check also
includes provider-bound, Intake-promoted source-only owners from current
Inventory whose repo rules are the exact derived source-owner rule. An explicit
exclusion still wins. This avoids a core-policy patch for each new app without
granting shared/control-owner authority or allowing the registration writer to
edit the operator-path contract. The actual owner profile must still exist and
validate; OOS must select and validate its exact fetched-base profile against
the accepted cases, evidence kinds and fidelity before source start. Inventory
membership alone, a template label or bootstrap-only tests are not app evidence.

Architecture preflight must also prove evidence-profile compatibility for
every source-backed Landing Unit in the initiative before the first source
Landing Unit starts. For each owner repository, compare every planned
merge-ready conformance case's evidence kind and fidelity with the accepted-base
profile commands that use `matching-fidelity`, and record the all-owner result.
Do not limit this check to the current child or active front. A gap in any
future Landing Unit blocks the first source start and is repaired as owner-repo
maintenance through the existing profile contract. It does not create another
ART child, and the architecture fidelity must not be weakened to fit a stale
profile.

Every result exposes exactly one next action with a code, command, reason, and
authority. Ambiguity blocks instead of presenting several guessed actions.
Architecture, Landing Unit, exception or risk, PR review, source merge,
Security acceptance, and ART closeout remain human gates. Lifecycle plans and
direct artifact commands are generated compatibility, recovery, or contract
verification surfaces, not the normal operator path.

### Resource Retirement Contract

Resource retirement is active in the `dev-integration` operator path. OOS work
item `968` owns implementation, Security work item `969` owns the trust-boundary
review, WGCF work item `971` owns architecture packet v2 custody, and Workspace
Governance work item `970` owns activation. The terminal cleanup receipt, not
the close command alone, proves which Git and managed temporary resources were
removed or retained.

The close path extends the existing command; it does not add a second cleanup
command or service. After explicit close intent and durable ART/source
evidence are verified, OOS will persist a
[`delivery_art_work_session_resource_manifest`](../contracts/schemas/delivery-art-work-session-resource-manifest.schema.json)
inside the active session directory and process only resources bound to that
session. The allowed resource types are Git worktrees, local branches, remote
branches, and allowlisted managed session state. The manifest and cleanup
receipt preserve the exact Landing Unit ID approved in the Technical Plan,
including named groups and generated change groups.

Every resource records `session-created`, `pre-existing`, or `ambiguous`
provenance. Only a `session-created` resource with the retirement retention
class can be deleted. Pre-existing, ambiguous, explicitly retained, and
policy-retained resources remain in place. Absolute paths, parent traversal,
ownership-marker mismatch, dirty worktrees, head mismatch, unmerged branches,
open or unmerged pull requests, and deletion or receipt-write failure block the
cleanup attempt.

Cleanup order is fixed:

1. verify durable close evidence
2. persist the cleanup plan
3. retire the worktree
4. retire the local branch
5. retire the remote branch
6. retire allowlisted managed session state
7. persist the terminal cleanup receipt outside the active session directory
8. retire the active session and index entry

A partial failure leaves the session in `cleanup-blocked` with per-resource
state intact. A retry revalidates and processes only pending or blocked
resources; already removed or retained resources are idempotent no-ops. A
terminal
[`delivery_art_work_session_cleanup_receipt`](../contracts/schemas/delivery-art-work-session-cleanup-receipt.schema.json)
is written under `cleanup-receipts/<encoded-session-id>.json` before active
session retirement and records either `complete` or
`complete-with-retained-resources`.

The cleanup boundary never deletes Delivery ART records, Git history, WGCF
artifacts or receipts, Security evidence, Review Packets, or cleanup receipts.
Docker resources and unrelated historical residue are explicitly outside this
Landing Unit and require separate owner decisions.

## Work-Start Gate

Before creating a branch or editing source, the OOS lifecycle path persists a
[`delivery-art-work-start-record`](../contracts/schemas/delivery-art-work-start-record.schema.json)
that records:

- the covered ART items and explicit Landing Unit Decision
- a concrete split reason for `child_isolated_landing_unit`
- owner repos, branch plan, exact base refs, and exact base commits
- the architecture packet ref and digest when preflight applies
- a planned Review Packet ref
- the scoped ART/source snapshot, fingerprint, and invalidation inputs
- the operator decision and resulting implementation readiness

For a source-backed Landing Unit, owner repos, branch-plan repos, and source
snapshot repos must be the same set. Each planned base ref and base commit must
also equal the corresponding captured source revision. Schema shape validation
alone is insufficient for these dynamic cross-record comparisons, so the
contract validator applies the semantic binding as a separate required check.
Durable work-start or blocked records must also record `persisted_at`; durable
custody without a persistence timestamp is invalid.

The invalidation input list is a complete machine set, not an operator-selected
subset. Every work-start record carries all five declared change classes so a
later ART, ownership, source, architecture, validation, or security change
forces reevaluation instead of silently relying on stale readiness.

Freshness is evaluated at the transition that needs it. Initial architecture
persistence requires a fresh scoped snapshot, and every later transition
requires a fresh candidate snapshot. A persisted architecture packet remains
immutable historical evidence; ordinary lifecycle status, percent-complete,
work-note, evidence-reference, repository-revision, owner evidence-profile,
and execution retry or recovery updates do not expire it. Exact commits and
attempt state bind through work-start, Review Packet, and recovery evidence;
they are not architecture decisions. Covered scope or
parent, owner or rollback boundary, work-dependency or source Landing Unit
topology, human-gate binding, architecture or protocol, and validation or
Security-obligation changes are material. Those changes block the transition
and require a new architecture decision instead of rewriting the earlier
packet.

Initial persistence must run the topology comparison even when the fresh ART
snapshot digest already matches the candidate packet. Digest equality is not a
substitute for semantic validation. Under v3, OOS reconstructs required
work-session human gates from the durable architecture packet rather than from
an empty decision default; a missing authority item, affected Landing Unit, or
blocked transition stops advancement. When an architecture packet names a
known next Landing Unit, closing its predecessor also requires a non-mutating
rehearsal of that next transition against fresh ART, source, and gate truth.
The rehearsal proves that the next work can start; it does not create a branch,
merge source, or mark the next item ready.

When architecture is required but its decision is unresolved, the work-start
record remains durable with architecture readiness `blocked` and overall
readiness `blocked`. It must not invent a packet ref or claim
`implementation-ready`. Once the architecture decision is ready, a fresh
work-start evaluation binds its packet ref and digest before source work.
Those refs follow the architecture substate even when a separate blocker keeps
overall work-start readiness blocked: `architecture-ready` requires both refs,
while `blocked` and `not-required` require both to remain null.

Read snapshots may be cached to keep preparation fast. A final mutation must
refresh the target item and dependency subset. The intended cold work-start
budget is five seconds, the warm budget is two seconds, and local schema
validation should remain under 250 milliseconds. These are target budgets until
dogfood turns them into measured operating controls.

## Landing Evidence

Do not treat ART child items, Git branches, and merge evidence as one-to-one.

- ART decomposition tracks delivery state.
- Landing Units track source review, merge, deployment, and rollback state.
- Review Packets bind landed or accepted evidence back to one or more ART
  items.

For source-backed work, choose a Landing Unit before implementation. One
Landing Unit can cover several ART children when they share the same review and
rollback boundary. Several Landing Units can exist under one Feature or Epic
when owner repo, validation, security, deployment, or rollback boundaries
differ.

Before creating a branch or implementing source-backed work, record the
Landing Unit Decision:

- `feature_single_landing_unit`: one branch, one PR, and one Review Packet for
  the active Feature's covered source-backed children.
- `child_isolated_landing_unit`: one child needs an independent source landing;
  record the concrete split reason before branching.
- `non_source_child`: close with non-source evidence and no fake branch or PR.
- `defer_decision_blocked`: stop and gather the missing ART/repo context before
  source work continues.

Default to `feature_single_landing_unit` when same-Feature children share the
same owner repo, rollback boundary, validation surface, deployment timing, and
security posture. A per-child PR is an exception that needs a real split reason,
not the default working model.

Do not mark source-backed ART children `done` just because code exists on a
branch. Keep them open with work notes such as `implemented pending landing`
until the finalized Review Packet provides merged PR evidence, approved
direct-land evidence, or equivalent durable source evidence.

Approved direct landing is an exception path, not timeless authority. Its
`direct-land` exception must carry an expiry and remain valid through the
packet's readiness evaluation and finalization. An expired or non-expiring
exception cannot authorize a finalized direct-land packet, and direct-land
evidence cannot simultaneously claim a pull-request URL.

Before merging source-backed work, create or refresh the local draft Review
Packet. For the normal PR path it uses `open_pr` evidence and includes the PR
URL, changed-surface explanations, applicable tests, mandatory validations,
rollback boundary, and item-level completion mapping. Fetch the PR base and run the local command or
command set that is CI-equivalent for the changed surface. If required CI uses
a base-aware validator, use the same base-ref shape after fetching the base,
such as `--against-ref origin/main`. Every passing result records the exact
repo/head revisions it proves; a stale or partial source-revision set is not
passing evidence. Then run:

```bash
npm run art -- review-packet readiness <packet.json>
```

Passing readiness persists a content-addressed `merge-ready` Review Packet.
That artifact is the immutable reviewed predecessor, not a local file that can
be rewritten after merge. Merge only after it exists. If readiness fails, fix
the same PR or split the Landing Unit; do not merge first and repair the
evidence later. After merge, build the final packet from that predecessor, set
the evidence kind to `merged_pr`, add the merge commit and any later evidence,
and preserve every earlier source, result, mapping, and exception fact.
Finalize only after the operating-readiness receipt resolves, then use the
final packet digest in ART completion evidence.

Review Packet v2 replaces prose result lines with structured evidence. Every
applicable test and every validation records its command, fidelity class,
result, summary, and evidence refs. A validation-only source Landing Unit keeps
an explicit empty `tests` array instead of manufacturing a `not_applicable`
test row; at least one non-failing validation is still mandatory. `fail` blocks
merge readiness. `not_applicable` requires both a
reason and an authority ref. `Attached artifact` is a reference, not a passing
result, and prefixes such as `PASS:`, `FAIL:`, and `CHECK:` are not evidence
types.

The acceptance mapping must contain exactly one mapping for every declared
covered work item. Mapping references must resolve to globally unique evidence
ids in that packet. These are packet-level semantic invariants in addition to
the JSON Schema shape, and partial coverage or unknown references fail
readiness.

For source-backed packets, repository evidence is unique per repo and every
declared changed surface must resolve to a file in that repo's exact
`changed_files` list. This prevents a packet from presenting acceptance
evidence for source outside its declared landing boundary.

Readiness references are not opaque labels. A work-start record resolves its
architecture packet; a Review Packet resolves its work-start record and that
record's architecture packet. The resolved chain must preserve Delivery id,
work-item coverage, Landing Unit decision, owner and branch plan, exact base
revisions, scope fingerprint, and architecture decision. Architecture
conformance cases declare the work-item outcomes they apply to. Under v5+ they
also declare their exact evidence-owner Landing Unit. A Review Packet must
satisfy the cases owned by its Landing Unit at the target readiness phase, with
passing evidence at the planned fidelity. A required conformance plan still
covers every architecture outcome and declared dimension with executable
positive and negative cases; ownership changes who produces proof, not which
outcomes require proof.

A finalized source Review Packet also resolves the durable merge-ready packet
named by `custody.supersedes`. The predecessor must be earlier, durable, of the
same packet and Delivery scope, and its reviewed source/evidence facts must
remain present. The final packet may add merge and operating evidence; it may
not rewrite what was reviewed. Supersession is walked as a complete chain, so
cycles and non-strict persistence order fail even when each immediate ref looks
well formed.

WGCF can issue receipts for all four readiness levels. Architecture,
implementation, and merge receipts bind the exact durable source artifact by
its content digest. Operating readiness is intentionally different: the final
packet's `readiness.subject_digest` is recomputed over packet content excluding
custody, integrity, `finalized_at`, `readiness.evaluated_at`, receipt refs, and
that digest field. The remaining projection binds the final semantic content
before receipt issuance without committing timestamps that do not exist yet.
WGCF then evaluates and persists the receipt, the packet copies the receipt's
evaluation time, finalizes no earlier than receipt persistence, and finally
persists its own content-addressed artifact. The receipt resolver still
requires the exact subject artifact and matching Delivery, covered work,
readiness level, chronology, and digest.

Each receipt referenced by a finalized packet must resolve by URI and content
digest, bind the same packet id and readiness-subject digest, carry a `ready`
outcome that permits mutation, and be durably persisted before the final
packet. This local validation proves receipt structure and subject binding;
trusted WGCF service identity remains target owner work under `803` and the
security gate under `805`.

An architecture decision and its durable WGCF artifact must exist before the
work-start evaluation that consumes it. The durable work-start artifact must
exist before a Review Packet is created. Internally valid future evidence
cannot satisfy an earlier readiness decision.

When an append-only correction declares `custody.supersedes`, that reference
must resolve to an earlier durable artifact of the same type and Delivery
initiative. The complete predecessor reference is included in the replacement
artifact's canonical content digest; only self-referential custody fields such
as the replacement URI and persistence timestamp stay outside that digest. A
self-reference, invented prior digest, or redirected predecessor that retains
the old content digest is not a correction.

Validate any supplied target-contract artifact locally with:

```bash
python3 scripts/validate_delivery_art_artifact.py <artifact.json> --repo-root . \
  --dependency-artifact <referenced-artifact.json>
```

Repeat `--dependency-artifact` until the referenced dependency closure is
complete. Every durable source artifact needs its WGCF custody receipt, and
every custody receipt needs its exact source artifact. A work-start record also
needs its architecture packet. A merge-ready Review Packet needs both earlier
source artifacts. A readiness receipt needs its exact subject artifact plus
that subject's dependency closure. An operating-readiness receipt therefore
needs the final packet, its custody receipt, merge-ready predecessor and
custody receipt, work-start record and custody receipt, and architecture packet
and custody receipt. A finalized source Review Packet needs that same closure
plus its readiness receipt:

```bash
python3 scripts/validate_delivery_art_artifact.py <finalized-packet.json> --repo-root . \
  --dependency-artifact <architecture-packet.json> \
  --dependency-artifact <architecture-custody-receipt.json> \
  --dependency-artifact <work-start-record.json> \
  --dependency-artifact <work-start-custody-receipt.json> \
  --dependency-artifact <merge-ready-packet.json> \
  --dependency-artifact <merge-ready-custody-receipt.json> \
  --dependency-artifact <finalized-custody-receipt.json> \
  --dependency-artifact <readiness-receipt.json>
```

This entrypoint validates schema shape, dynamic repo/graph/acceptance bindings,
exact evidence source heads, resolved cross-artifact continuity, applicable
conformance cases, and content integrity. The active OOS path resolves the same
WGCF registry dependencies before Review Packet v2 can advance.

The normal schema is
[`delivery-art-review-packet.schema.json`](../contracts/schemas/delivery-art-review-packet.schema.json)
version 2. Version 1 remains available only for compatibility with earlier
records; new lifecycle work must not select it as the normal path.

Draft artifacts remain local and reviewable, carry no persistence timestamp or
custody receipt, and do not claim durable custody. OOS authors and validates an
architecture packet, work-start record, or Review Packet, but it does not own
durable evidence storage. It sends the canonical content and digest to the WGCF
artifact registry. WGCF persists the bytes through Platform-owned object
storage, records registry metadata, and returns an opaque artifact reference
plus an immutable custody-receipt reference. The physical bucket, endpoint,
and object key never appear in the Delivery ART artifact contract.

Only after WGCF persistence succeeds may OOS write the artifact reference,
digest, and custody-receipt reference into OpenProject and perform the guarded
ART transition. OpenProject remains work-state and safe-reference projection;
it is not canonical evidence custody. If registry persistence fails, no ART
mutation occurs. If the later OpenProject write fails, the immutable artifact
remains in custody and a retry reuses its digest-bound reference. Workflow
compensation must not delete evidence; retention or deletion is a separate,
explicit lifecycle control.

For Console Technical Plan review, OOS binds approval to the active
OpenProject plan and the observed Work Sessions. It reads the latest WGCF
custody reference for the exact Delivery and architecture packet identity
through `GET /v1/artifacts/delivery-art/architecture-packets/latest`.
Only the configured OOS registry writer can use this lookup. The response
identifies that subject and returns its verified immutable artifact reference
or a null reference for a subject with no generations. An edited retry
supersedes the latest stored generation after fresh review, including a
stored generation that never became active. The optimistic OpenProject
projection still compares the reviewed active reference before writing.

Corrections append a superseding artifact; they do not replace prior evidence.
Every durable architecture, work-start, merge-ready, and finalized Review
Packet records when it was persisted and carries its WGCF custody receipt.
WGCF also stores content-addressed readiness receipts and exact source-artifact
bindings. The same readiness-receipt schema covers architecture,
implementation, merge, and operating readiness; only the operating receipt
uses the cycle-safe Review Packet readiness-subject digest.
The custody-receipt schema is
[`delivery-art-custody-receipt.schema.json`](../contracts/schemas/delivery-art-custody-receipt.schema.json).
The readiness-receipt schema is
[`delivery-art-readiness-receipt.schema.json`](../contracts/schemas/delivery-art-readiness-receipt.schema.json).
Artifact digests use the integer-only RFC 8785 canonical domain and SHA-256
over artifact content. The digest excludes its own field and self-referential
custody values such as the artifact URI and persistence timestamp, but retains
every non-null `custody.supersedes` predecessor reference.

This is still a target contract. Work item `809` corrects contract ownership;
`805` approves the custody boundary; `811` provides profile-scoped object
storage; `810` implements the WGCF registry and custody receipts; and `802`
then integrates OOS with that boundary. Stage and production custody remain
denied until identity, encryption, access, retention, deletion, backup,
restore, and Security approval are proven. Context Governance Gateway remains
the owner of operational-context admission and is not reused as Delivery ART
evidence custody.

The accepted canonical input domain contains unique JSON object keys, Unicode
scalar values, and integral numbers only; duplicate keys, floating-point
spellings such as `1.0`, and lone UTF-16 surrogates are rejected before
hashing. Artifact lifecycle timestamps are chronological:
source capture precedes architecture decisions and work-start evaluation,
packet creation precedes evaluation and finalization, and durable persistence
does not precede the decision it stores.

Generated ART payloads, Review Packets, and completion evidence files must stay
reviewable. Edit them through a patchable diff path such as `apply_patch` or an
equivalent reviewed file patch, then rerun the relevant broker preflight before
using the payload. Do not make final evidence edits through ad hoc heredocs,
raw shell redirection, or one-off overwrites unless the generator itself is the
reviewed control.

If CI-equivalent proof cannot run because it needs operator-side credentials,
package installation, sudo, a GUI action, approval, or account permission,
prompt the operator immediately. Do not use GitHub CI as the first proof unless
the operator explicitly accepts that blocker or exception.

Non-source work, such as risk disposition, live verification, planning, or ART
metadata repair, closes with non-source evidence and should not invent merge
evidence. A `non_source_child` may remain `pending` while its packet is a draft,
but it may finalize only with `non_source_evidence` and no repository, branch,
pull-request, or merge evidence. Source-backed Landing Units cannot use
`non_source_evidence`.

Feature and Epic closeout must verify coverage: every child is either covered
by a finalized Review Packet or explicitly marked as non-source evidence only.

## Optimized Read Hierarchy

Use this order for normal active ART work:

1. `npm run art -- bootstrap`
   - resume the active ART lane and assignable principals at the start of a
     local session
2. `npm run art -- initiative active-session <delivery-id>`
   - resume a known active initiative with bounded front state, quality drift,
     stale-open candidates, closeout readiness, and full-output refs
3. `npm run art -- item continuation <work-item-id>`
   - resume one concrete leaf item before implementation work starts
4. `npm run art -- item evidence-packet <work-item-id>`
   - inspect one work item's evidence posture without rereading raw
     descriptions or the full initiative tree
5. `npm run art -- initiative evidence-packet <delivery-id>`
   - inspect initiative-level evidence posture without reopening raw
     descriptions, PRs, and validation logs
6. `npm run art -- review-packet evidence-packet <packet.json>`
   - inspect one Review Packet's coverage and evidence posture before using it
     for closeout

Use `npm run art -- workflow-health` when roadmap, PM² projection, or broker
health is the question. Use `npm run art -- initiative planning <delivery-id>`
when the active front is unknown or planning state must be repaired. Use
`npm run art -- initiative review-pack <delivery-id>` for initiative review,
stale-open, or final closeout posture.

## 90 Percent Optimized Path

ART #650 records the accepted optimization target for reducing repeated ART
reads, manual evidence reconstruction, and large raw-output projection.

The operator path is now active for the OOS-owned broker surfaces that were
implemented and dogfooded through #650:

- active-session packet: one bounded broker packet for active front, quality
  drift, stale-open candidates, closeout readiness, and full-output refs
- evidence packet: compact work-item, initiative, and Review Packet evidence
  reads without reopening raw descriptions, PRs, and validation logs
- Review Packet workflow: draft, validate, readiness, evidence-packet, and
  finalize commands for source-backed completion evidence
- landing-unit status, dry-run, and submit: one Review Packet driven workflow
  for child completion, parent stale-open readiness, generated-payload
  preflight, WGCF readiness receipts, and projection checkpoint handling
- optional CGG packet refs: `ART_CGG_PACKETING=enabled` can add packet refs and
  digests for oversized ART CLI output while preserving the `.art/outputs`
  local artifact path

First dogfood measurement:

- older active-front evidence read: `npm run art -- initiative
  execution-summary 650 --json` produced 65,648 bytes
- optimized active-front read: `npm run art -- initiative active-session 650
  --json` produced 9,162 bytes
- measured reduction for that read path: 86%
- same dogfood run closed #668 through `landing-unit status`, `landing-unit
  dry-run`, and `landing-unit submit` with generated payload preflight valid,
  WGCF receipt `art-readiness-receipt:f5ae7cd83f2b73fa7b995370`, and clean
  projection state

The target is not complete for every context source yet. The remaining
optimization work is to replace repeated validator discovery with WGCF
validation-plan receipts and make CGG packet projection the normal path for
oversized ART, CI, terminal, and runtime output. Until that lands, raw large
output should stay behind `.art/outputs` refs or CGG packet refs instead of
being copied into operator or model context.

## Guided Write Intents

Normal guided write paths are:

- `npm run art -- item blocker <work-item-id> <payload.json>`
- `npm run art -- initiative planning-repair <delivery-id> <payload.json>`
- `npm run art -- review-packet draft <delivery-id> <output.json> <work-item-id...> [--repo-root <path>...]`
- `npm run art -- review-packet validate <packet.json>`
- `npm run art -- review-packet readiness <packet.json>`
- `npm run art -- review-packet finalize <packet.json>`
- `npm run art -- landing-unit status <packet.json>`
- `npm run art -- landing-unit dry-run <packet.json>`
- `npm run art -- landing-unit submit <packet.json>`
- `npm run art -- item complete <work-item-id> <payload.json>`
- `npm run art -- item stale-open-close <work-item-id> <payload.json>`
- `npm run art -- initiative close <delivery-id> <payload.json>`
- `npm run art -- scaffold item-complete <work-item-id> <output.json> [repo-root...]`
- `npm run art -- scaffold initiative-close <delivery-id> <output.json> [repo-root...]`

These exist so the operator does not have to reconstruct multi-step ART writes
from low-level broker calls.

When the active next step cannot proceed, use the blocker workflow before
continuing adjacent ART mutation:

- state the exact blocker on the affected work item
- open a real `Defect` when the blocker is caused by a live system or workflow
  control bug
- open a `Risk` when the exposure is broader than one blocked item
- clear the blocker only through the bounded blocker path, not by generic
  status edits

When a new defect is discovered while active ART work is already moving,
contain the immediate drift or live issue first, then classify the defect before
implementation:

- `immediate_blocker`: safe continuation is impossible because quality remains
  unhealthy, the next mutation would corrupt state, evidence cannot be trusted,
  the runtime path is down, or an open security/trust exposure exists.
- `deferred_defect`: containment restored safe continuation; record the defect
  or follow-up and continue the active committed front.
- `absorbed_same_slice_fix`: the defect has the same cause, owner, validation,
  review, and rollback boundary as the active Landing Unit.
- `risk`: the exposure is broader than one work item or needs ROAM handling.

Do not context-switch into an unplanned defect fix after containment unless the
classification is `immediate_blocker` or the operator explicitly approves
absorbing the fix into the current slice.

## Fallback Model

Normal rule:

- use broker CLI or broker HTTP routes for ART work
- do not use direct Rails query for normal ART work
- do not use raw pod exec plus ad hoc node one-liners for normal ART work

Fallback is allowed only when the broker runtime or compatible OpenProject
projection is unhealthy.

Do not turn a wrapper or tooling failure into a named root cause until live
truth proves it. A deployment name, pod name, route, work item, owner, or
control name used in an operator update or completion record must come from the
authoritative source for that layer, or be explicitly marked as unverified.

If broker runtime is unavailable:

1. restore the lane through the OpenProject and broker runtime runbooks
2. use the OpenProject platform-admin surface only for runtime, board, or
   projection repair
3. return to the broker path for ART mutation

If roadmap or PM² projection drift is suspected:

1. `npm run art -- workflow-health`
2. `make openproject-check-delivery-art-quality ...`
3. `make openproject-sync-delivery-art-views ...` only when the projection
   itself is the problem

After any ART mutation that returns
`roadmap_version_projection.status=external_reconciler_required`, projection
reconciliation is a broker-visible checkpoint rather than a per-mutation sync
reflex.

Use this sequence:

1. inspect `npm run art -- projection status`
2. batch only related same-burst closeouts while dirty state is visible
3. run `npm run art -- projection sync --pi-names "<known-pis>" --target-epic-id <epic-id> --quality`
   before treating roadmap projection health or scoped quality as final

Do not defer dirty projection sync until the whole Epic is finished. Run it at
parent closeout, final evidence, or roadmap/quality checkpoints.

## Compatibility Boundary

The work-session command family is the active normal path in `dev-integration`.
Lifecycle-plan `status` and `reconcile` are recovery-only and the plan is a
generated compatibility projection. Direct artifact commands remain available
for recovery and contract verification rather than ordinary operator work.
Review Packet v1 remains compatibility-only.

**Archived development reviews.** In dev-integration, a completed session
can retain its history even when detailed final review is unsupported.
This is limited to a finalized review bound through its work start to an
immutable v3 plan with the original four fields on every handoff
(`producer`, `consumer`, `artifact`, `acceptance`). The plan, review and
closed session must predate 2026-09-30T09:10:07Z. The
[original contract](https://github.com/mfshaf7/workspace-governance/commit/8e90eb3)
allowed this shape. [Change 210](https://github.com/mfshaf7/workspace-governance/pull/210)
added six required handoff fields under the same version. Only those
missing fields qualify, with matching identity, coverage, custody, digests
and scope. Other failures remain visible. This exception covers only the
closed review display and its child link summary.

Keep the original evidence. Never reconstruct missing fields or use this
classification for authorization, readiness, closeout or a new start.
The historical read and active session rules above still apply. Remove
this development exception when the associated pre-release history is
retired. Released customer data follows its own compatibility and migration
commitments.

Broker-owned normal ART surfaces:

- session bootstrap and workflow health
- initiative reads, planning, and review readiness
- initiative writes, planning repair, and closeout
- work-item reads, writes, and closeout
- closeout scaffolding helpers

OpenProject platform-admin only:

- bootstrap and schema provisioning
- board and roadmap projection repair
- one-time normalization after contract changes
- service identity provisioning
- clean-start, backup, restore, and uninstall controls

## Success Metrics

The operator path is only considered complete when all of these are true:

- ART lane bootstrap is one command
- active initiative resume is one bounded active-session packet
- workflow health is one command when health is the question
- initiative evidence posture is one bounded evidence packet
- Review Packet readiness and finalization are one command family
- planning repair is one guided write path
- blocker management is one guided write path
- landing-unit child completion, parent closeout candidates, generated payload
  preflight, WGCF receipts, and projection checkpoint are one guided command
  family
- direct item completion and stale-open close remain bounded fallback write
  paths for non-Review Packet closure
- initiative closeout is one guided write path
- one work item can be started, resumed after restart, continued, and closed
  through the work-session command family after activation
- every work-session response returns one exact next action or `work-complete`
- normal ART sessions do not use direct Rails query
- normal ART sessions do not use raw pod exec plus ad hoc node one-liners

## Related References

- [operator-orchestration-service delivery operator surface](https://github.com/mfshaf7/operator-orchestration-service/blob/main/docs/operations/delivery-workflow-operator-surface.md)
- [platform-engineering OpenProject start-delivery-initiative](https://github.com/mfshaf7/platform-engineering/blob/main/products/openproject/runbooks/start-delivery-initiative.md)
- [platform-engineering OpenProject workflow health](https://github.com/mfshaf7/platform-engineering/blob/main/products/openproject/runbooks/check-delivery-art-workflow-health.md)
- [platform-engineering OpenProject admin boundary](https://github.com/mfshaf7/platform-engineering/blob/main/products/openproject/runbooks/openproject-platform-admin-surface.md)
