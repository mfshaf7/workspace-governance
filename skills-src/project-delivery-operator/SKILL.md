---
name: project-delivery-operator
description: Use when work is being delivered through the OpenProject ART and Codex must treat the ART as the primary work-state source, classify uncovered work correctly, and keep PI, stretch, and completion-evidence discipline intact.
---

# Project Delivery Operator

Use this skill when a serious initiative is already running inside
`Workspace Delivery ART`.

## Read First

- `platform-engineering/products/openproject/AGENTS.md`
- `platform-engineering/products/openproject/README.md`
- `platform-engineering/products/openproject/delivery-art-contract.md`
- `platform-engineering/products/openproject/runbooks/start-delivery-initiative.md`
- `platform-engineering/products/openproject/runbooks/check-delivery-art-workflow-health.md`
- `operator-orchestration-service/docs/operations/delivery-workflow-operator-surface.md`
- `platform-engineering/products/openproject/runbooks/check-delivery-art-quality.md`
- `workspace-governance/docs/delivery-art-operator-path.md`
- `workspace-governance/docs/work-home-routing-contract.md`
- `workspace-governance/docs/delegated-execution.md`
- `workspace-governance/docs/self-improvement-escalation.md`

## Workflow

### Initiative Architecture Preflight

#### Context Session Explains The System

When using Console Work Design, Context Session establishes understanding of
the system being built; Build Tree decomposes that understanding into ART work.
Before drafting context, inspect the relevant current contracts, implementation
and runtime evidence through their authorized surfaces. Reuse an accepted
architecture when unchanged and explain the relevant delta. ART fields define
delivery scope and constraints; they do not substitute for system inspection.

Explain current and intended actors, responsibilities, interactions and
boundaries. Cover data ownership, access, failures and recovery where relevant;
distinguish proven facts, proposed behavior and unanswered questions. Non-runtime
work can explain rules, information and handoffs without invented services.
Never claim that the Console advisor inspected code or live state absent from
its admitted context. Supply the needed bounded evidence or ask for it.

Diagrams must concern the target system. Do not copy a Work Design/ART process
diagram unless that process is the actual subject. A runtime interaction such
as user -> interface -> service -> data -> response can explain architecture.
A sequence such as write contracts -> implement -> test -> review belongs in
the work breakdown and is not sufficient architectural context on its own.

Before finalizing the existing brief, review whether its note/sketch explains
how the target system works and what remains uncertain. Snapshot custody is not
proof of architectural correctness. Match the detail to the work; do not impose
a notation, node count, keyword gate or full-workspace redraw on every change.
Preserve explicit-request-only advisor edits and operator finalization. Use the
[Console Work Design procedure](https://github.com/mfshaf7/governance-operations-console/blob/main/docs/product/work-design-live-integration.md#context-session-understand-the-system).

Before source implementation for an architecture-shaping initiative,
cross-repo protocol, or control-plane change:

1. Read the complete initiative descendant tree from the ART.
2. Read merged contract and implementation truth from every affected owner
   repo.
3. Produce one bounded architecture packet containing:
   - descendant and owner map
   - ART work-readiness dependencies
   - source Landing Units and their landing sequence
   - required human gates and the transitions they block
   - lifecycle and state model
   - authorization, session, scenario, and execution model
   - evidence and owner-receipt handoffs
   - runtime boundaries and prohibited actions
   - rollback, cleanup, and terminal conditions
   - contradictions and unresolved decisions
   - planned positive and negative conformance cases with fidelity classes
4. Discuss the packet with the operator and lock the execution sequence.
5. Record either `architecture-ready` or
   `blocked-pending-architecture-decision` before child source work begins.
6. Reopen the preflight when an owner boundary, protocol, lifecycle, or
   evidence handoff materially changes.

Before assigning any source-backed Landing Unit an implementation delta,
compare the accepted-base contract, code, and active runtime truth for the
claimed capability and record exactly one disposition:

- `reuse`: the required capability already exists; remove the invented source
  delta and use existing evidence or the correct non-source completion path
- `extend`: the existing owner and capability are correct, but an exact missing
  behavior must be added in that owner repo
- `replace`: the existing behavior is active but wrong or obsolete; name the
  exact replacement and rollback boundary in the owning repo
- `new`: no existing owner or control fits after the search; name the evidence
  for that absence and the proposed owner

Do not infer a source delta from stale ART wording alone. A contradiction
between the plan and current contract, code, or runtime truth blocks
`architecture-ready` until reconciled. Apply this comparison to the whole
initiative, not only the active child.

Before recording `architecture-ready` or starting the first source Landing
Unit, run one whole-initiative owner evidence-profile compatibility check:

- enumerate every source-backed Landing Unit, including later children that
  are not yet the active front
- read each owner repository's accepted-base
  `contracts/delivery-art-work-session/evidence-profile.json`
- compare every planned `merge-ready` conformance case's evidence kind and
  fidelity with commands whose `conformance_binding` is `matching-fidelity`
- record an all-owner result; one uncovered future Landing Unit blocks the
  first source start
- repair a stale profile as owner-repo maintenance through its existing
  contract, without creating another ART child and without weakening the
  architecture case to fit the profile

Do not repeat the check one child at a time. Exact work-start preflight remains
the final base-bound enforcement for the selected Landing Unit; it is not a
substitute for this initiative-wide planning check.

For every runtime-activation gate in the plan, name the repository that owns
the gated source field and its observed posture. If that owner must change
source, schedule its Landing Unit after the human authority and before runtime
commissioning; a downstream Platform task cannot satisfy an upstream owner
source change. Use the work-home routing contract to decide whether that
Landing Unit belongs to an existing ART item or owner-repo maintenance. Do not
create another ART child merely to represent maintenance that the accepted
item and rollback boundary already cover.

Do not create or supersede an Architecture Packet for a repository commit,
owner evidence-profile repair, timestamp, retry, or recovery. Those facts
belong to the exact work-start, Review Packet, session-generation, and recovery
evidence. Recovery keeps the logical Landing Unit ID, rotates the branch, and
increments the session generation while preserving the complete recovery
chain. A new Architecture Packet is justified only by a material change to
scope, ownership or rollback boundary, dependency or merge order, protocol,
human gates, conformance obligations, or the approved architecture decision.

### Remaining Work Classification Gate

Before starting any recovery successor, classify the remaining obligation as
exactly one of:

- `source-change`: an exact behavior and the owner-repo files that must change
  are identified
- `operating-evidence-refresh`: merged behavior is current and only fresh
  runtime or owner evidence remains
- `historical-evidence-superseded`: preserved older evidence no longer
  describes the current accepted source but requires no replacement source
- `art-only-completion`: implementation and required proof already satisfy the
  item and only the supported ART completion path remains

Only `source-change` may create a branch, worktree, source credential, pull
request, or successor work session. The other three classifications use their
existing evidence or ART route and must not manufacture source work. After any
fresh proof passes, stop and run this classification again before another
source action. Recovery history remains immutable audit evidence; it does not
by itself prove that a new source delta exists.

Before landing maintenance in a repository whose exact head is pinned by an
active runtime, commissioning verifier, or Security acceptance, enumerate
those exact-revision consumers and record whether each needs no refresh,
reacceptance, or ordered recommissioning. Sequence required consumer updates
before calling the maintenance Landing Unit complete. Do not discover exact-head
coupling for the first time after merge.

Record protocol applicability explicitly in every architecture packet. For
cross-repo protocol work, define an executable conformance plan before
implementation is declared ready and include every mandated dimension. It must cover command acknowledgement,
deterministic identity and idempotency, state-mutation ordering, retry, cancel,
replay and recovery semantics, bounded failure mapping, authorization integrity
and replay resistance, session and scenario-execution binding, complete owner
receipts, immutable baseline and restore evidence, lifecycle-state matrices,
cross-artifact timeline ordering, shared-validator compatibility, and
`positive and negative contract cases`. Bind every case to the work-item
outcomes and dimensions it proves; declare the applicable dimensions for each
work item, and require positive and negative `merge-ready` cases for every
applicable work-item/dimension pair. Under v5 and v6, separately bind each atomic case
to one evidence-owner Landing Unit. Architecture readiness requires the
approved plan, not implementation results that cannot exist yet. Applicable
`merge-ready` cases must pass before merge readiness; owned `operating-ready`
cases pass after merge and before finalization. Use a `real-git` case for
Git-history causality, and declare the exact work items and dimensions whose
claims require that fidelity; a synthetic resolver cannot prove a real commit
sequence.

Read the current and supported architecture packet versions from
`contracts/delivery-art-operator-path.yaml`; do not infer them from an older
activation record or hard-code a remembered version. V6 is the current
authoring version. V1 through v5 are immutable historical compatibility. The
machine contract's v6 activation evidence records the completed OOS, WGCF,
Security, and session-inventory gates; consumer runtime support must still be
verified before persisting a new v6 packet.

V3 introduced the Landing Unit registry, source landing graph, and one
execution plan with start prerequisites, close prerequisites, and emitted
human gates. V4 retained that topology and required capability-id runtime
boundaries. V5 retains both and separates outcome applicability from evidence
production. Each atomic v5+ case uses `applies_to_work_item_ids` for acceptance
scope and exactly one `evidence_owner_landing_unit_id` for accountability. Split
a case when multiple Landing Units must independently prove it. The evidence
owner must causally precede every external applicable outcome; do not infer
ownership from work-item type, repository role, parentage, or applicability.
For every `before_runtime_activation` gate, v6 additionally requires an exact
`runtime_activation_chains` entry. When an owner source change is required,
plan a separate source-owner Landing Unit after the human authority and before
every commissioning Landing Unit; do not assign that source mutation to the
commissioning owner or omit it because the downstream runtime can be deployed.

Keep the four readiness decisions distinct:

- `architecture-ready`: approved design, boundaries, sequence, and conformance plan
- `implementation-ready`: Landing Unit bound to exact ART and repo source truth
- `merge-ready`: exact open-PR or authorized direct-land head has passing
  applicable structured evidence and a durable content-addressed Review Packet
- `operating-ready`: finalized durable evidence satisfies closeout obligations

The active OOS lifecycle path uses a persistent `delivery_art_work_session` in
`dev-integration`. Its capability manifest is source authority and Workspace
Governance validates an exact capability projection. Use:

- `npm run art -- work start <work-item-id>`
- `npm run art -- work status <work-item-id>`
- `npm run art -- work continue <work-item-id>`
- `npm run art -- work merge <work-item-id>`
- `npm run art -- work close <work-item-id>`
- `npm run art -- work --help`

Work-session reconciliation stops at declared human gates. Durable work-start,
Review Packet v2, readiness, finalization, and closeout are normal-path
capabilities. This does not grant stage or production authority.

Lifecycle-plan commands remain available for recovery and compatibility only:

- `npm run art -- lifecycle status <plan.json>`
- `npm run art -- lifecycle reconcile <plan.json>`

Treat lifecycle-plan and direct artifact commands as generated compatibility,
recovery, or contract-verification surfaces. Review Packet v1 is
compatibility-only. Work-session state is reconstructable coordination under
`${XDG_STATE_HOME:-${HOME}/.local/state}/operator-orchestration-service/delivery-art/work`
unless `OOS_ART_WORK_STATE_ROOT` overrides it. It is not canonical ART, Git,
WGCF, or Review Packet truth and must not contain secrets or absolute worktree
paths.

Work-session resource retirement is active in `dev-integration` through OOS
implementation `968`, Security review `969`, WGCF custody projection `971`, and
Workspace Governance activation `970`. The same `work close` command must:

- require explicit close intent and durable completion evidence
- delete only resources marked `session-created` in the session manifest
- retain pre-existing, ambiguous, operator-retained, and policy-retained state
- fail closed on dirty state, ownership or head mismatch, unmerged work, unsafe
  paths, or deletion and receipt-write failures
- preserve ART, Git history, WGCF artifacts and receipts, Security evidence,
  Review Packets, and earlier cleanup receipts
- persist a terminal cleanup receipt before retiring active session state
- leave partial failures retryable from `cleanup-blocked`

Treat the retained terminal cleanup receipt as retirement evidence. A successful
ART mutation or a missing active session alone does not prove that resources
were removed.

Docker resources and unrelated historical residue are not part of this close
path. Do not broaden cleanup with `--force`, broad prune, or ad hoc deletion.

Initial architecture persistence and every new transition candidate require a
fresh scoped snapshot. Historical architecture remains immutable and valid
across ordinary status, percent-complete, work-note, and evidence-reference
updates. A covered-scope, parent, owner, rollback, work-dependency, source
Landing Unit topology, human-gate, protocol, validation, or Security-obligation
change is material and must block for a new architecture decision.

On the v3 owner path, first persistence must compare topology even when
the fresh ART digest already matches. Reconstruct human gates from the durable
architecture packet; never default a required gate list to empty. Before an
architecture-chain predecessor closes, rehearse the next known transition
without mutation against fresh ART, source, and gate truth. A failed rehearsal
blocks closeout instead of transferring a latent defect to the next child.

Under the v3 path, every passing result binds the exact packet repo
heads. Finalized source packets supersede and preserve a durable merge-ready
predecessor. WGCF receipts at architecture, implementation, and merge readiness
bind the exact durable source-artifact content digest; the operating receipt
binds the final packet's cycle-safe canonical readiness-subject digest. Local
contract validation resolves those exact subjects; it does not prove trusted
live WGCF issuer identity before the owner implementation and security
activation items land.

1. Start from the ART, not from chat memory.
   - if the active `Epic` is already known, start with its fast active-front
     read and a scoped ART-quality check for that `Epic`
   - for known initiatives, prefer optimized packet reads:
     `npm run art -- initiative active-session <delivery-id>`,
     `npm run art -- initiative evidence-packet <delivery-id>`, and
     `npm run art -- item evidence-packet <work-item-id>`
   - for oversized ART output, CI logs, terminal output, or sensitive
     operational context, use `context-admission-operator` and CGG packet refs
     instead of pasting raw output into the model context
   - if the target work item is already known, use the broker work-item
     continuation read before scanning the full execution tree
   - use the deep execution read only when the full evidence-grade tree is
     actually needed
   - use the portfolio initiative summary only when the active `Epic` is not
     yet known or when PI/portfolio replanning is happening
   - identify the committed front, stretch work, PI objective state, and ART
     risk state before reading repo code
   - inside local `dev-integration`, default ART reads and writes to the
     broker CLI in `operator-orchestration-service`:
     - `npm run art -- bootstrap`
     - `npm run art -- workflow-health`
     - `npm run art -- initiative planning <delivery-id>`
     - `npm run art -- item continuation <work-item-id>`
   - use `GET /v1/delivery-work-items/{work_item_id}/continuation-context`
     as the default ART resume read for one known item
   - when the active item is not yet known, use
     `GET /v1/delivery-initiatives/{delivery_id}/planning` first to identify
     the active front, then fetch continuation context for the chosen item
   - when planning surfaces a `ready` `PI Objective`, `Feature`, or another
     umbrella item such as a `Feature` or `User story` classified as
     `Enabler`, do not present it as the next executable work from planning
     alone; fetch that item's
     `continuation-context` first
   - if that continuation packet shows `open_child_count=0` and the related
     completed scope already satisfies the item, treat it as a stale-open
     closeout candidate rather than the next active front
   - treat raw `k3s kubectl exec ... node -e ...` broker calls as fallback-only
     debugging paths when the CLI or broker runtime itself is the thing under
     test; they are no longer the normal ART operator entrypoint
   - source `x-oos-caller-id` from the first allowed id in
     `CALLER_ALLOWED_IDS`, and source `x-oos-caller-secret` from
     `CALLER_AUTH_SHARED_SECRET`
   - before `create` or `update` sets `assignee_login` or
     `responsible_login`, read the live assignable-principal list first from
     the active devint broker pod:
     `k3s kubectl -n <active-devint-namespace> exec deploy/operator-orchestration-service -- node scripts/show_delivery_art_assignables.mjs`
   - choose the exact login from that list; do not infer assignee or
     responsible from repo names, board labels, or Rails-admin pages
   - when the active implementation repo is `operator-orchestration-service`
     and the route already exists, use the documented broker contract first:
     `docs/api/openapi.json` or
     `npm run api:contract -- <METHOD> <PATH>`
   - before `POST /v1/delivery-work-items/{work_item_id}/complete`, run the
     local completion-evidence preflight in
     `operator-orchestration-service`:
     `npm run validate:completion-evidence -- <payload.json>`
   - do not let the live broker completion write be the first place malformed
     completion evidence fails
   - completion-evidence preflight is necessary but not sufficient for done
     work; the broker now also fail-closes on weak done-state narrative
     structure
   - before `complete`, and before `update` when the work item will remain
     `done`, confirm the description still keeps the required narrative
     headings for that type and a flat `Execution Context` that matches the
     stored owner repo, parent item, delivery team, and iteration values when
     those fields apply
   - use execution-summary `done_narrative_contract_*` fields as the fast read
     model for done-state narrative drift instead of rediscovering it from raw
     OpenProject markdown
   - when the exact next committed step cannot proceed, stop adjacent ART
     mutation first and record the blocker through the bounded blocker path:
     - `npm run art -- item blocker <work-item-id> <payload.json>`
     - use the generic `update` path neither to enter nor to clear `blocked`
   - if the blocker is caused by a live system or workflow control bug, open or
     update a real `Defect` in ART instead of leaving the issue only in chat or
     a self-improvement candidate
   - before creating that Defect, state the expected behavior and exact
     violated contract, prove the observed failure, and complete
     troubleshooting preflight so a missing approval, permission, credential,
     configuration value, feature flag, or operator-side gate is not mislabeled
     as a product defect
   - when an existing ART item already owns the outcome or was closed with
     incorrect evidence, correct, reopen, or continue that item before creating
     a new Defect; do not create a Defect merely to repair completion truth
   - treat one independently reproduced failure as one defect identity;
     repository, owner, review, Security, activation, Landing Unit, and
     rollback boundaries may split implementation or evidence but do not create
     additional Defects by themselves
   - before creating more than one ART item from one discovery, show the
     operator the proposed subjects, types, violated contracts, and independence
     justification and obtain explicit approval for the batch
   - if the blocker creates exposure broader than one blocked work item, open
     or update a `Risk` with ROAM fields
   - when a new defect is discovered during active ART work, contain immediate
     drift first if needed, then classify it before fixing:
     `immediate_blocker`, `deferred_defect`, `absorbed_same_slice_fix`, or
     `risk`
   - classify as `immediate_blocker` only when safe continuation is impossible:
     active quality remains unhealthy, the next mutation would corrupt state,
     evidence cannot be trusted, the runtime path is down, or an open
     security/trust exposure exists
   - if containment restores safe continuation, record the defect or follow-up
     and continue the active committed front instead of context-switching into
     an unplanned fix
   - absorb a discovered defect into the current Landing Unit only when cause,
     owner, validation, review, and rollback boundary match the active slice or
     the operator explicitly approves the absorption
   - if the blocked next step requires operator-side credentials, package
     installation, sudo, a GUI action, approval, or account permission outside
     Codex's safe tool boundary, stop and prompt the operator immediately; do
     not silently substitute CI-only proof, guesswork, or a workaround
   - when live broker truth matters for an existing documented route in
     `operator-orchestration-service`, use
     `npm run api:probe -- <METHOD> <PATH>` before falling back to handler
     tracing
   - before changing an OpenProject mutation surface in
     `operator-orchestration-service`, prove live form writability or read-only
     posture and run `npm run validate:openproject-mutation-contracts` in that
     repo before merge
   - treat `src/app.js` and service code as runtime-confirmation or drift
     sources after the contract read, not as the default first read for an
     existing broker route
   - do not default to Python wrappers, Rails paths, direct OpenProject admin
     paths, or ad hoc background localhost bridges when the broker CLI or a
     documented broker route can do the job
   - use local parsing only after the broker response is captured; parsing is
     not the access path
   - if the broker runtime is unavailable, restore the lane through the
     platform OpenProject or broker runtime runbooks first and return to the
     broker path before ART mutation resumes
   - if roadmap or PM² projection drift is suspected, use:
     1. `npm run art -- workflow-health`
     2. `make openproject-check-delivery-art-quality ...`
     3. `make openproject-sync-delivery-art-views ...` only when the
        compatible view projection itself drifted
   - after any ART mutation that returns
     `roadmap_version_projection.status=external_reconciler_required`, treat
     projection reconciliation as a broker-visible checkpoint, not an immediate
     per-mutation sync reflex:
     1. inspect `npm run art -- projection status`
     2. batch only related same-burst closeouts while the dirty state is known
     3. run `npm run art -- projection sync --pi-names "<known-pis>" --target-epic-id <epic-id> --quality`
        before treating roadmap projection health or scoped quality as final
   - do not defer dirty projection sync until the whole Epic is finished; run
     it at parent closeout, final evidence, or roadmap/quality checkpoints
   - when ART delivery work requires an owner-repo change record, start the
     record from that repo's `docs/records/change-records/TEMPLATE.md` and run
     the touched-record preflight before normal ART execution continues
   - before using a deployment name, pod name, route, work item ID, owner,
     control name, gate ID, root-cause label, branch, PR, merge state, or
     completion fact in an operator update or completion record, prove it from
     the authoritative source for that layer; if it has not been proven, mark
     it as unverified
2. Keep the truth split explicit:
   - ART = work-state truth
   - owner repos = implementation and design truth
   - `workspace-governance` = workspace-control truth
3. If the request is not already covered by the active ART, classify it before
   doing the work:
   - use `workspace-governance/docs/work-home-routing-contract.md` as the
     primary classification surface
   - apply the contract's classification order before execution:
     `active_incident_or_blocker`, `active_art_slice`,
     `meaningful_same_initiative_expansion`, `owner_repo_maintenance`,
     `new_business_or_architecture_idea`,
     `late_discovered_unclassified_work`
   - tiny same-slice patch: absorb it into the active work item
   - meaningful work in the same initiative: first use or correct the existing
     item that owns the outcome; add a new item under the active `Epic` only
     when independently scoped work remains
   - if the operator asks for a broad stage/prod rehearsal, temporary prod
     activation, or restore-to-baseline exercise, classify the scope as a
     governed drill before assuming product scope:
     - `product-runtime-drill` for one governed product lane
     - `active-stack-runtime-drill` for multi-product or shared-component
       mixed-lane bring-up plus restore
     - `environment-complete-runtime-drill` only when every admitted lane and
       product environment in scope is actually exercised
     - `lifecycle-control-drill` for lifecycle-state exercises without full
       runtime bring-up
   - route broad runtime drills through the shared platform workflow in
     `platform-engineering/docs/runbooks/active-stack-runtime-drill.md`
     instead of defaulting to the most mature product-only path
   - do not treat a broad platform rehearsal as OpenClaw-only just because
     OpenClaw already has the most mature governed promotion path
   - before creating a new item, choose the smallest ART structure that still
     preserves real owner, review, and validation boundaries
   - one task is only acceptable when the work is genuinely one execution slice
     with one primary owner path and one materially shared done boundary
   - if the work changes a shared control plane, introduces a new operator
     workflow, or spans multiple repos with distinct deliverables, do not
     compress it into one task
   - represent that class of work as a parent `Feature` plus
     child tasks for the concrete owner slices such as:
     - workflow model or design decision
     - platform or source implementation
     - security review
     - governance closure or skill/routing updates
   - when the slice is enabling or runway-focused, express that through the
     real machine metadata:
     - structural delivery types are:
       `Epic`, `PI Objective`, `Feature`, `User story`, `Defect`, `Task`,
       `Milestone`, and `Risk`
     - use structural `Feature` or `User story`
     - set `Execution Classification = Enabler`
     - use structural `Defect` for true defect work instead of title-only
       tagging it as a `Task`
     - let visible subject prefixes be derived from machine metadata:
       `Risk:` from type `Risk`, `Defect:` from type `Defect`,
       `Enabler:` or `Improvement:` from `Execution Classification`
     - do not invent a structural `Enabler` type or rely on title-only prefixes
   - if a stopgap placeholder item was created just to avoid leaving the work
     untracked, replace or retire it before normal implementation continues
   - different business outcome: route it through `Workspace Proposals`
   - repeated process or control miss: record or update an improvement
     candidate
   - security or trust-boundary judgment: route it through
     `security-architecture` and reflect any blocking impact back in the ART
   - pure owner-repo maintenance outside the initiative: track it in the owner
     repo only
   - if important work already happened without this classification, reconcile
     it through the same work-home contract instead of discarding the work or
     leaving the skipped classification invisible
   - before creating a branch, opening a PR, or implementing source-backed ART
     work, run the Landing Unit Decision Gate and name one decision:
     `feature_single_landing_unit`, `child_isolated_landing_unit`,
     `non_source_child`, or `defer_decision_blocked`
   - choose `feature_single_landing_unit` when same-Feature children share the
     same owner repo, review path, validation surface, deployment timing,
     security posture, and rollback boundary; use one branch, one PR, and one
     Review Packet that maps all covered children
   - choose `child_isolated_landing_unit` only when a child has a real split
     reason such as different owner repo, independent rollback or deployment,
     distinct security/trust boundary, materially different validation, urgent
     blocker, unreviewable diff size, or explicit operator-approved split
   - choose `non_source_child` for planning, risk disposition, live
     verification, metadata repair, or other non-source evidence work; do not
     create fake merge evidence for it
   - choose `defer_decision_blocked` when sibling scope, owner boundaries,
     validation surface, or rollback boundary is not understood well enough;
     stop source work and read the needed ART/repo context before continuing
   - branch by Landing Unit, not by ART child and not automatically by Epic
   - treat a Landing Unit as the smallest source change that should be reviewed,
     merged, deployed, and rolled back together
   - use a Review Packet to bind landed or explicitly accepted evidence back to
     one or more ART items
   - for the normal source-backed PR path, create or refresh the local draft
     Review Packet while the PR is still open and set
     `landing_unit.evidence_kind` to `open_pr`; use
     `approved_direct_land` only with current explicit exception authority
   - before merge, the packet must include the PR URL when applicable, changed
     surfaces with explanations, test results, validation results, rollback
     boundary, and one `acceptance_mapping` entry per covered work item
   - for changed behavior or tests, apply “Check changed behavior and tests”
     in `source-implementation-operator` to the reviewed revision. Record
     outcomes, relevant failure evidence, coverage removed and limits in
     existing validation evidence. Preserve non-source evidence paths.
   - before merge, fetch the PR base and run the local command or command set
     that is CI-equivalent for the changed surface; when required CI uses a
     base-aware validator, use the same base-ref shape after fetching the base,
     such as `--against-ref origin/main`
   - record the CI-equivalent command, base ref, result, and exact repo/head
     revisions in Review Packet validation evidence; if the proof needs
     operator-side action outside Codex's safe tool boundary, prompt
     immediately and record the blocker or operator-approved exception instead
     of relying on GitHub CI as the first proof
   - after the PR is open and before it is merged, run:
     `npm run art -- review-packet readiness <packet.json>`
   - treat the resulting content-addressed merge-ready Review Packet as durable
     immutable predecessor evidence; do not rewrite it after merge
   - do not merge while readiness fails; fix the same PR or explicitly split the
     Landing Unit instead of planning a corrective PR after merge
   - when editing generated ART payloads, Review Packets, or completion
     evidence files, use `apply_patch` or an equivalent reviewed file patch and
     rerun the relevant local preflight before broker submission; do not make
     final evidence edits with heredocs, raw redirection, or one-off overwrites
     unless the generator itself is the reviewed control
   - after merge, build the final Review Packet from that predecessor, update
     it to `merged_pr`, preserve the reviewed evidence, and acquire every
     `operating-ready` conformance case owned by that Landing Unit at its
     planned fidelity before finalization; outcome applicability does not make
     other Landing Units evidence producers
   - only after that explicit post-merge evidence step, add the merge commit
     and later evidence, resolve the matching WGCF readiness receipt, finalize
     the packet, and use the finalized digest in ART completion evidence
   - do not mark source-backed ART children `done` until a finalized Review
     Packet covers them with merged PR evidence, approved direct-land evidence,
     or equivalent durable source evidence
   - allow one Review Packet to close several ART children when they share the
     same Landing Unit and rollback boundary
   - close non-source ART items with non-source evidence, such as live
     verification, planning decision, risk disposition, or metadata repair proof
   - require Feature and Epic closeout to prove every child is covered by a
     finalized Review Packet or explicitly marked as non-source evidence only
   - backfill is selective and evidence-driven; do not recreate all historical
     work as ART items just because the rule now exists
   - urgent human/operator bypass can be treated as containment only; reconcile
     it before adjacent planned ART mutation continues when it affects scope,
     blocker state, risk state, security posture, or completion evidence
   - reconciliation must record the discovered change, authoritative evidence,
     selected resolution path, owner repo, any ART/proposal/candidate refs, and
     operator acceptance when required
4. Keep PI honesty explicit.
   - do not leave work marked committed when it is really stretch or deferred
   - replan the PI when the active front changes materially
   - when new accepted work enters ART, do not skip straight to deep execution
     structure
   - for the first accepted-idea shaping decision, start with
     `platform-engineering/products/openproject/runbooks/start-delivery-initiative.md`
   - the default planning path is:
     1. consume into one `Epic` shell
     2. frame the initiative while it stays backlog-shaped
     3. create PI objectives and committed features during PI planning
     4. elaborate user stories only for committed features
     5. create tasks only under active user stories or defects
     6. review carryover and decommit work deliberately at PI boundaries
   - use `platform-engineering/products/openproject/runbooks/plan-delivery-art.md`
     as the detailed checklist surface for those six phases after the initial
     entry-shape decision is made
   - treat
     `platform-engineering/products/openproject/delivery-art-planning-workflow.json`
     as the canonical machine-readable gate inventory
   - when planning drift appears, name the exact gate id that failed instead of
     describing it only as a generic planning problem
   - treat backlog as mostly `Epic` + `Feature`
   - do not create `User story` or `Task` forests before PI commitment
   - a top-level `Epic` may stay unclassified only while it remains the new
     `Initiating` shell with blank `Target PI`
   - once a top-level `Epic` leaves that shell posture, it must carry
     `Initiative Family` and `Lineage Role`
   - follow-on top-level epics must also carry `Architecture Anchor Ref` and
     `Required Upstream Ref` when their lineage role requires them
   - a PI-committed initiative must include at least one `PI Objective`
   - a backlog `Feature` may stay umbrella-only, but a PI-committed or active
     `Feature` must keep an open `User story` or `Defect` child as its leaf
     front
   - `PI Objective`, `User story`, `Task`, and `Milestone` work must carry
     `Target PI`
   - `Milestone` is an `Epic`-level checkpoint only; it does not replace a
     `PI Objective` or a `Feature` leaf front
   - PI-committed non-`Epic` work must also carry non-backlog `Iteration`
   - backlog `Feature` work may exist without `Target PI`, but it must stay
     umbrella-shaped until commitment
5. Update the ART when work-state changes:
   - status
   - blocker or risk state
   - PI commitment
   - PM² phase and initiative-review evidence
    - completion evidence
   - initiative closeout now has a governed review sequence:
     1. record `System Demo Evidence`
     2. move the initiative `Epic` into PM² `Closing` only after the execution
        tree is clean
     3. record `Inspect & Adapt Actions`
     4. mark the initiative `done` only from PM² `Closing`
   - initiative `retired` is a separate terminal path, not a PM² phase
     - use initiative governance to set `status = retired`
     - only do that after all descendants are already `done` or `retired`
   - use
     `platform-engineering/products/openproject/runbooks/review-delivery-initiative.md`
     as the primary checklist surface for that closeout path
   - treat
     `platform-engineering/products/openproject/delivery-art-initiative-review-workflow.json`
     as the canonical machine-readable initiative-review gate inventory
   - when PM² closing drift appears, name the exact gate id instead of calling
     it only a generic closeout problem
   - use
     `platform-engineering/products/openproject/runbooks/manage-delivery-blockers.md`
     as the primary checklist surface for blocker trigger, recording, and clear
     doctrine
6. Close work only through the supported evidence-backed completion path.
7. Raise active-slice narrative weakness explicitly.
   - if the ART-quality check reports `rewrite-required` or
     `discussion-required` findings on active or next-up work, bring that to
     the operator before continuing that item
   - propose the rewrite shape clearly instead of silently working around weak
     content
8. If active work becomes half-finished or the operator explicitly calls out a
   repeated mistake, half-baked state, or missed catch:
   - run `python3 /home/mfshaf7/projects/workspace-governance/scripts/check_self_improvement_escalation.py ...`
   - record the candidate before continuing normal execution when the signal is
     in the fail-closed set
9. When using delegated execution for ART-backed work:
   - keep ART mutation, live proof, security closure, and final completion
     with the main agent
   - create a bounded packet before spawn
   - keep delegated write scopes disjoint
   - record the delegated run in the delegation journal when delegated write is
     used
   - classify any newly discovered scope through the ART before treating it as
     accepted work

## Guardrails

- Do not let meaningful uncovered work live only in chat.
- Do not multiply one failure into peer Defects because its repair crosses
  repositories, reviewers, Security gates, activation steps, or Landing Units.
- Do not reconstruct the work queue from handoff prose when the ART already
  exists.
- Do not hide a cross-repo control-plane or workflow change inside one coarse
  ART task when the real work has distinct owner, review, or validation slices.
- Do not leave a temporary placeholder item as the lasting execution model once
  the proper parent-plus-children structure is clear.
- Do not reconstruct prior-done sibling context by manually scanning a giant
  execution-summary payload when the continuation-context read is available.
- Do not present a `ready` umbrella item as the next ART front from planning
  alone; confirm it still has open execution scope through its own
  continuation-context first.
- Do not treat repo code or contracts as the work queue; they are the
  implementation truth, not the planning truth.
- Do not turn raw broker access into the normal workflow. Use the documented
  `npm run art -- ...` broker CLI, optimized active-session/evidence packets,
  Review Packet commands, and landing-unit closeout commands first. Raw
  `k3s kubectl exec ... node -e ...` broker calls are fallback-only debugging
  paths when the CLI or broker runtime itself is under test.
- Do not guess broker caller auth headers during delivery work; reuse the
  broker pod's own allowed caller id and shared secret from environment.
- Do not guess ART assignee or responsible values; read the live assignable
  principal list first and use the exact login it returns.
- Do not leave stretch work looking committed just because it still exists in
  the same PI.
- Do not silently continue on active work whose narrative contract is too weak
  to operate safely.
- Do not continue active delivery work normally after a fail-closed
  self-improvement signal.
- Do not let delegated workers mutate the ART, live environments, security
  closure, or final proof surfaces.
- Do not assume valid completion-evidence bullets mean the done record is
  acceptable; the done-state narrative contract is a separate hard gate now.
