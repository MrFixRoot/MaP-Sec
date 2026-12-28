# Contract deltas — CANDIDATE (not OpenAPI or migration)

Apply only after approval of ADRs and comparison with original 05/08 artifacts. Keep current operation paths; O, A, R, U as defined by 08. These are additions/changes to DTO and schema semantics, not a replacement for OpenAPI. No new endpoint is approved. Proposed additional table count: 48 if the 47 original tables remain unchanged and no other table is added.

| Delta | Existing operation / component | Required change | ADR |
|---|---|---|---|
| D-01 | PUT U/response | Finding enum MET/NOT_MET/UNKNOWN; strict integer score or null; score 0 only on confirmed absence; response justification and current revision precondition. Server evaluates rubric; no score bypass. | 005 |
| D-02 | U/response, target, N/A commands | State and scope invariants; reject unknown fields and illegal transitions. N/A approval separate from request. Target changes invalidate its approval; priority override does not change target score/approval. | 005/007/010 |
| D-03 | POST U/evidence; POST U/evidence-links; POST U/evidence-links/{id}/reviews | Criterion references scoped to unit/instrument; source/version/classification; technical and link-review states separate. Review records append-only. No file may become available without clean scan and verified storage promotion. | 008/016 |
| D-04 | POST/GET U/sufficiency-reviews | Decision and freshness separate; persist exact supporting references, basis_hash and canonicalization policy; server derives currentness, never trusts supplied hash. | 008/009 |
| D-05 | GET R/results, radar, gaps, dashboard; GET O/comparisons | Exact numerators/denominators, decimal strings/null, coverage and source status; radar paired units; null MEI with reason codes for incompatible snapshots. | 006/017 |
| D-06 | PUT U/priority-override | Explicit raise/reset, reason, expected revision; authorized EV; return base/effective priority and GPI unchanged. Proposed DTO field names in example below, not original contract. | 010 |
| D-07 | POST R/recommendations/generate; PUT R/recommendations/{id}; POST R/recommendations/{id}/decision | Complete scope required for reconciliation; logical_key, basis_hash, decision, freshness, provisional and reasons; approval/rejection rules. PUT cannot independently override priority. | 011 |
| D-08 | GET R/closure-check; POST R/finalize | Stable blocker codes, version and contextual references if authorized; finalize repeats all checks inside transaction. | 012/013 |
| D-09 | Critical commands and worker changes | Revision version and idempotency behavior; authorize replay, compare payload hash; no side effect before successful validation. | 013 |
| D-10 | R/reports and O/reports/{id}/download | Snapshot or immutable provisional capture, source revision/version, job state, authorized download; no current-rule recalculation of final results. | 017 |

## Candidate DTO fragments

`PUT U/priority-override` body proposal (raise and reset mutually exclusive):

```json
{"action":"RAISE","requested_priority":"HIGH","reason":"Obligación urgente documentada"}
```

Reset: `{"action":"RESET","reason":"La condición excepcional dejó de aplicar"}`. No requested priority for reset. Reject NONE/unknown base, equal/lower raises and absent justification. Require X-Revision-Version; use audited command. If underlying base changes, effective priority reverts to new base until reapproved.

`GET R/closure-check` candidate response (not permission to finalize):

```json
{"ready":false,"revision_version":25,"blockers":[{"code":"UNBACKED_UNITS"},{"code":"RECOMMENDATIONS_STALE"}]}
```

Use Problem Details on failed commands; 401 unauthenticated, 403 forbidden (404 for hidden resources per 08), 409 conflict, 422 invalid input. Exact error schema ratification pending. Avoid returning unauthorized blocker details.

## Candidate persistence deltas

- `assessment.responses`: state/score CHECK, unique org/revision/unit, version and justification; strict DTO validates types; enforce rubric eligibility and absence/conflict in application service.
- `assessment.targets`: preserve target fields; proposed `priority_override`, `priority_override_reason`, `priority_override_by`, `priority_override_at`, `priority_override_basis_hash`; reset clears active override fields, audit preserves old values. All target/override commands lock revision. Importance remains optional before closure; positive gaps require it at closure. `due_date` existing optional field does not introduce improvement task management; do not expose it as execution plan in v1.0.
- `evidence.evidence_criterion_links` (proposed new table): id, organization_id, revision_id, unit_id, evidence_link_id, criterion_id, created_by, created_at, withdrawn_at/by, reason. Composite scoped FK to link and unit; criterion must belong to pinned instrument and unit; unique active tuple. Immutable binding identity; withdraw/recreate, preserve history; actual DDL design against original schema required. Capture exact criterion-link IDs in each review basis and snapshot.
- `evidence.evidence_reviews`, `evidence.unit_reviews`: append-only review versions, quality dimensions, criterion links and review references, decision, rationale, basis document/hash/policy, reviewer and time. Derive freshness; avoid mutable historical approval flags.
- `analysis.recommendations`: identity unique for automated keys; manual independent ID. `analysis.recommendation_revisions`: append-only decision, version, basis hash/document, content, rule version, priority captured for history, provisional reason and metadata. Current active pointer/state can change transactionally; no destructive replacement. Effective live priority is projected from Gap Analysis.
- `analysis.result_snapshots`, `analysis.aggregate_results`, `analysis.unit_results`: immutable after completion; store exact sums/counts, version identifiers, canonical basis/hash, decision references and captured priorities. Provisional result is not a final snapshot. Archive updates only lifecycle metadata.
- `system.idempotency_keys`, `system.jobs`, `audit.events`: unique intent scope and hash, durable leased jobs and append-only audit. Retention of keys does not remove permanent uniqueness guarantees for finalize. Audit and snapshot integrity require separate privileged retention controls.

## Authorization conditions

All tenant operations require authenticated active membership, authorized role, target organization and scoped resource; state and classification add conditions. EV with full scope required to generate/reconcile and finalize. CO may contribute only in assigned scope, never score or approve. OA administrative role alone grants no raw evidence access. SA global role never implies tenant data access. AU read authorized data; EX only authorized consolidated output. Role combinations evaluated server-side. No client flag grants permission. Exact operation-by-role policy still to reconcile against 06/09 and OpenAPI.
