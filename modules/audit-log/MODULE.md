---
slug: audit-log
summary: "Immutable, queryable activity log of every meaningful action across the platform, the system of record for 'who did what, when, and why'."
category: "Compliance & Audit"
tags: [audit, activity, compliance, immutable, forensics, soc2, hipaa, gdpr]
version: 0.1.0
author: Modulary examples
status: draft
---

# Module: Audit Log

## Identity

- **Slug:** `audit-log`
- **Category:** Compliance & Audit
- **Tags:** audit, activity, compliance, immutable, forensics, soc2, hipaa, gdpr
- **One-line purpose:** Immutable, queryable activity log of every meaningful action across the platform, the system of record for "who did what, when, and why".

---

## What this module provides

- Append-only event store
  - Every event is immutable once written
  - Optional hash-chain for tamper detection (each event references the previous event's hash)
  - Optional cryptographic signing per event (when compliance requires non-repudiation)
- Event categorization
  - Severity levels: `info`, `notice`, `warning`, `critical`
  - Compliance flags: `gdpr-relevant`, `hipaa-relevant`, `sox-relevant`, `pci-relevant`, `security`
  - Source module (every event tagged with the slug of the emitting module)
- Admin list view
  - Paginated, default sort `timestamp DESC`
  - Sort by: timestamp, severity, source module, actor
  - Filter by: actor (user / system / cron / integration), target entity type, source module, event type, severity, compliance flag, time range, IP address, success/failure
  - Full-text search across: event payload, actor email/name, target entity ID
  - Saved views (e.g., "all GDPR-relevant events last 30 days", "all failed logins")
- Event detail view
  - Full event payload (structured JSON-style rendering, expandable)
  - Before / after snapshot for change events (the diff highlights what changed)
  - Context: IP, user agent, geographic hint, correlation ID, session ID
  - Related events (same correlation ID, useful for tracing a multi-step admin workflow)
  - Linked entity quick-jumps (to the user record, the subscription, etc.)
- Bulk actions
  - Export filtered set to CSV, JSON, or NDJSON
  - Generate compliance report (filtered by compliance flag, time-bounded, with chain-of-custody metadata)
- End-user "your activity" view (optional, configurable)
  - Read-only view of events scoped to the requesting user
  - Useful for transparency / GDPR access requests
- Retention management
  - Per-event-type retention windows (some events must live 7 years for SOX, others 30 days for performance)
  - Archive-to-cold-storage policy for events past hot-retention but within compliance retention
  - "Wipe" action exists but is itself logged, requires platform-owner role + reason
- Correlation
  - Every request the platform handles is assigned a correlation ID; all events emitted during that request share it
  - Lets admins reconstruct multi-step workflows (e.g., "the import job created 47 users, show me all events with this correlation ID")
- Anomaly highlighting
  - Built-in highlights: failed-login spikes, impersonation sessions, after-hours admin activity, mass-deletion events
  - Surfaced as banners on the list view, dismissible per admin

---

## Public surface

Typically none. Optionally: a "your activity" page where end users can see their own events (logins, profile changes, consent toggles), useful for transparency and trust signals.

---

## Admin surface

- Primary screen: filterable, searchable timeline of events
- Detail view: full event payload, related events, context
- Banner area at top of list: anomaly highlights and dismissable warnings
- Compliance-export modal: pick flag, time range, format → generate downloadable archive with manifest
- Empty state: only seen pre-launch, message: "No events yet. Audit Log captures activity as it happens across other modules."
- Loading state: skeleton rows; large-result paginations show a "≈N matching events" estimate before exact count finishes
- Error states: surface storage-write failures as critical banners (audit log is the wrong place for silent failures)

---

## Settings

- Toggle: enable hash-chain tamper detection (default: off, adds write overhead, on for compliance-heavy projects)
- Toggle: enable per-event cryptographic signing (default: off)
- Toggle: enable end-user "your activity" view (default: on)
- Toggle: anomaly highlighting (default: on)
- Configurable: per-event-type retention windows
- Configurable: hot vs. cold storage threshold (default: 90 days hot)
- Configurable: anomaly thresholds (failed-login spike count, after-hours window, mass-deletion count)
- Configurable: PII redaction rules, fields to redact in payloads at write time vs. at read time

---

## Roles & permissions

- **Admin:** read all events within their tenant scope; export; trigger compliance reports
- **Auditor (read-only):** introduced by this module, can read all events, including those redacted from regular admin view, cannot mutate
- **Platform owner:** cross-tenant visibility; the only role permitted to invoke the (audit-logged) "wipe" action
- **End user:** read-only access to their own events if the "your activity" view is enabled
- **No one** can edit or delete individual events, immutability is the core guarantee

---

## Platform interactions

### Events emitted
- `audit.exported`, fired when an admin runs an export; payload includes filter criteria, row count, requester.
- `audit.compliance_report_generated`, fired when a compliance report is generated; payload includes flag, time range, requester.
- `audit.wipe_executed`, extremely rare; itself an audit event.
- `audit.anomaly_detected`, fired when an anomaly is auto-flagged.

### Events consumed
This module listens to events from **every other module**. Every module in the library declares which of its events should be persisted to `audit-log`. The integrating project wires emitting modules to this module via the event bus (in-process pub/sub, message queue, etc.), the wiring shape is project-specific.

### Hard dependencies
- None. `audit-log` is foundational; it should be one of the first modules installed in any project, before there's much to audit.

### Soft dependencies
- `user-management`, strongly recommended so actor IDs resolve to human-readable names. Without it, actors show as raw IDs.
- `tenant-management`, for tenant-scoped queries in multi-tenant projects.
- `notifications` (future module), for delivering anomaly alerts as real-time pages instead of just dashboard banners.

### Shared entities
- Owns the `event` entity (the audit event itself).
- References every other entity in the platform by ID + type, `audit-log` is the universal observer.

---

## Considerations & edge cases

### Other considerations

- **Write performance:** audit writes must not block the originating action. The MODULE assumes async write (queue, fire-and-forget, write-behind), the integrating project chooses the mechanism.
- **Storage volume:** at scale, audit events dwarf all other data. Plan for partitioned storage, hot/cold tiering, and aggressive indexing on (timestamp, actor, target).
- **PII in payloads:** events naturally contain PII (emails, IPs, sometimes content). Configurable redaction rules apply at write time for fields the project never wants stored, and at read time for fields visible only to elevated roles.
- **Immutability tension with right-to-deletion:** GDPR requires deletion, immutability forbids it. Reconcile by storing identifying fields by reference, then anonymizing the reference target on user deletion, the audit entry remains but the linked PII is gone. Document this pattern explicitly in the integrating project.
- **Tamper detection cost:** hash-chaining adds latency to every write (each event depends on the previous). Only enable when compliance demands it.
- **Multi-tenant isolation:** events scoped to a tenant must never bleed across; verified at the query layer.
- **Time-zone normalization:** all timestamps stored UTC; display converts to admin's locale.
- **Correlation ID propagation:** depends on the project's web framework propagating the ID through middleware. The MODULE describes the contract.
- **System-actor attribution:** when a cron job, background worker, or webhook handler emits an event, the actor is `system:<job-name>` or `integration:<source>`, never null.
- **Failed-event handling:** if a write to `audit-log` fails, the originating action should typically NOT roll back (audit is auxiliary). The failure itself must be logged to an out-of-band error channel and counted in operational metrics, but if `audit-log` fails for a security-critical event (login, permission change), the project may opt to fail the originating action; this is configurable per event type.
- **Wipe action governance:** the "wipe" action requires platform-owner role, explicit reason, and a confirmation step. It is itself logged to a separate meta-audit (so the wipe event survives the wipe).

---

## Configuration variables

- **Event store backend**, same DB as the application, separate DB, or external (e.g., a search index, a log-analytics platform, or an observability backend)
- **Async write mechanism**, in-process queue, an in-memory data store, a streaming log, a managed message queue, etc.
- **Hot retention window**, how long events stay in the primary (queryable) store
- **Cold retention window**, how long events are kept in archival storage before final deletion
- **PII redaction rules**, list of field paths to redact at write time
- **Tenant resolution strategy**, how the module knows which tenant an event belongs to
- **Correlation ID source**, header name or middleware contract for propagating the ID

---

## Out of scope

- Application-level logging (debug logs, error traces), `audit-log` is for *business / security events*, not operational logs. Use a separate logging stack for application logs.
- Real-time alerting, `audit-log` detects anomalies and emits events; delivering pages or team-chat messages is the job of a notifications module.
- Performance metrics, APM, not what this module is for.
- Log analysis dashboards beyond the admin list view, for advanced analytics, export to a dedicated BI/SIEM tool.
- Storage of the original request/response bodies for every HTTP call, that's request logging, a different concern with very different volume characteristics.
- The event bus / message queue itself, `audit-log` is a consumer; the project's existing pub/sub or queue infrastructure is the substrate.


---

## Implementation Readiness

**Sufficient for an AI coding tool at project kickoff?** Yes. The feature list, admin/public surfaces, platform interactions, settings, and edge cases above, paired with the project's chosen stack, are enough for an AI coding tool to produce a v1 build of this module.

**Clarifying questions the AI coding tool should ask before starting:**
1. What event-bus mechanism does the project use (in-process pub/sub, an in-memory data store, a streaming log, a managed message queue, none)?
2. Where do audit events persist, same DB as the app, a separate DB, or an external log/event store (e.g., a search index, a log-analytics platform, or an observability backend)?
3. Are tamper-evidence features needed (hash-chain, cryptographic signing) or is append-only sufficient at v1?

**What this MODULE.md intentionally leaves to the AI coding tool (because they're stack-dependent):** database schema specifics, API endpoint paths and shapes, file/directory placement within the project, UI library / component choices, exact wireframes. The Configuration Variables section above lists the named decisions the AI coding tool must surface; the answers above clarify the more open questions.
