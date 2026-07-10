---
slug: regulatory-monitor
summary: "Track external regulatory, policy, or industry-rule changes that affect the platform's tenants, with curation, relevance filtering, and per-tenant alerting."
category: "Compliance & Audit"
tags: [regulatory, compliance, policy, monitoring, alerts, jurisdictions]
version: 0.1.0
author: Modulary examples
status: draft
---

# Module: Regulatory Monitor

## Identity

- **Slug:** `regulatory-monitor`
- **Category:** Compliance & Audit
- **Tags:** regulatory, compliance, policy, monitoring, alerts, jurisdictions
- **One-line purpose:** Track external regulatory, policy, or industry-rule changes that affect the platform's tenants, with curation, relevance filtering, and per-tenant alerting.

---

## What this module provides

- Source ingestion
  - Manual entries (admin paste-and-curate)
  - RSS / Atom feeds (regulator news pages, association bulletins)
  - URL scraping (configured per source, with selector or LLM-based extraction)
  - Email-to-inbox parsing (forwarded regulatory bulletins)
  - API integrations (e.g., government open-data endpoints)
  - Scheduled polling intervals per source
- Regulatory change list (admin)
  - Sort by: ingestion date, effective date, jurisdiction, severity, source
  - Filter by: jurisdiction, topic / category, severity, source, status (new / reviewed / published / archived), effective-date window
  - Search across title + body
  - Saved views (e.g., "California new this week", "all federal high-severity unreviewed")
- Change detail view
  - Original title + source URL + ingestion timestamp + source attribution
  - Admin-curated summary (the "what does this mean for us" layer)
  - Effective date, enforcement date if different
  - Jurisdictions affected (multi-select: federal / state / province / municipal / industry-body)
  - Topics / categories (configurable taxonomy per project: data-privacy, financial-reporting, tax, employment, environmental, etc.)
  - Severity assessment (info / advisory / mandatory / breaking-change)
  - Linked tenants (which tenants are affected, derived from tenant attributes)
  - Required actions checklist
  - Admin annotations (internal commentary)
  - Status workflow: `new → reviewed → published → archived`
- Per-tenant relevance
  - Automatic relevance scoring based on tenant attributes (jurisdiction, industry, size, services)
  - Manual relevance override (admin can pin or hide for specific tenants)
  - Tenant-facing feed of relevant changes (optional)
- Tenant subscriptions
  - Tenants can subscribe to topic / jurisdiction combinations
  - Notification delivery: email, in-app, webhook
  - Digest mode (daily / weekly summary)
- Compliance acknowledgments
  - Tenants (or designated tenant admins) acknowledge changes that require action
  - Acknowledgment is audit-logged with timestamp and acknowledger
  - Optional: required-action checklist with completion tracking
- Admin curation workflow
  - Triage queue of unreviewed ingested items
  - Bulk actions: archive, change status, re-tag
  - Duplicate detection / merge
  - Source quality scoring (which sources produce signal vs. noise)
- Reports
  - Changes per jurisdiction / topic / month
  - Tenant acknowledgment rates
  - Time-from-ingestion to publish (admin SLA)
  - Source effectiveness

---

## Public surface

- Optional: public-facing "regulatory updates" page filterable by jurisdiction / topic (depends on platform's business model)
- Tenant-facing relevance feed (typically authenticated, scoped to tenant)
- Notification emails to subscribed tenants

---

## Admin surface

- Curation queue (paginated table with filter sidebar)
- Detail view with annotation editor and tenant relevance preview
- Source configuration panel (manage ingestion sources, schedules, parsers)
- Taxonomy editor (jurisdictions, topics, severity definitions)
- Compliance acknowledgment dashboard (which tenants have acknowledged what)
- Reports

---

## Settings

- Configurable: jurisdictions tracked
- Configurable: topic taxonomy
- Configurable: severity definitions
- Configurable: sources (URL, parser, schedule)
- Toggle: tenant-facing feed enabled (default: depends on business)
- Configurable: notification digest frequencies offered to tenants
- Toggle: require admin review before publishing to tenants (default: on)
- Toggle: auto-publish from trusted sources (default: off)
- Configurable: relevance-scoring weights (jurisdiction match, topic match, severity)

---

## Roles & permissions

- **Compliance officer / curator:** full access to triage, annotate, publish
- **Admin:** all of the above + settings
- **Tenant admin:** view changes relevant to their tenant, manage their subscription preferences, acknowledge
- **Tenant member:** view changes if tenant admin enables; cannot acknowledge on behalf of tenant
- **Read-only:** view all but no mutations

---

## Platform interactions

### Events emitted
- `regulatory_change.ingested`, payload includes source, raw title, fetched timestamp.
- `regulatory_change.published`, published to tenants.
- `regulatory_change.archived`
- `regulatory_change.severity_changed`
- `regulatory_change.acknowledged`, payload includes tenant ID, acknowledger, completion status.
- `regulatory_change.action_completed`
- `regulatory_change.source_failed`, when an ingestion source errors repeatedly.

### Events consumed
- `tenant.created` (from `tenant-management`), initialize default subscriptions based on tenant attributes.
- `tenant.settings_changed`, re-evaluate relevance if jurisdiction / industry changed.
- `tenant.deleted`, purge subscriptions and acknowledgment records per retention policy.

### Hard dependencies
- None to function in admin-only mode (manual ingestion).

### Soft dependencies
- `tenant-management`, strongly recommended; without it, "per-tenant relevance" is meaningless.
- `marketing-campaigns` / mailer, for notification delivery.
- `audit-log`, for forensic trail of publications and acknowledgments (often itself a compliance requirement).
- `content-management`, for richer published summaries with cross-links.

### Shared entities
- Owns `regulatory_change`, `regulatory_source`, `tenant_subscription`, `acknowledgment`.

---

## Considerations & edge cases

### Other considerations

- **Authority and accuracy:** publishing wrong information about regulations is worse than publishing nothing. Default to require admin review; the auto-publish-from-trusted-sources toggle should be used sparingly.
- **Legal liability:** if the platform claims to alert tenants to regulatory changes and misses one with consequence, who's liable? Coordinate with legal counsel; surface clear disclaimers ("informational, not legal advice").
- **Source rot:** regulator websites change URLs, restructure, sunset RSS feeds. Source quality scoring with auto-alert on repeated failures is essential.
- **Taxonomy drift:** the topic and jurisdiction taxonomies will need regular grooming. Build editing tools that handle merges (when two topics become equivalent) and splits (when one topic should become two).
- **Relevance false positives:** annoying tenants with irrelevant alerts erodes the value of the module. Weight relevance scoring conservatively; let tenants tune.
- **Effective date vs. enforcement date:** some regulations are published years before they take effect. Surface both clearly so tenants don't panic prematurely or relax too late.
- **Cross-jurisdiction conflicts:** sometimes federal and state rules contradict; the module should surface the conflict rather than pick a side.
- **Internationalization:** for global platforms, regulatory content may need translation. Auto-translation with human review; flag translation-pending state.
- **Acknowledgment timing:** if a regulation requires acknowledgment within N days of effective date, surface the countdown clearly per tenant.
- **Audit trail of acknowledgments:** the acknowledgment record is itself the compliance artifact. Treat it as immutable (via `audit-log`).
- **Public-facing display:** if the platform publishes a "regulatory updates" page publicly, search-engine indexing strategy matters (you may want this discoverable for marketing, but not necessarily every change).
- **PII in regulatory sources:** rare but possible (e.g., a regulator publishes an enforcement action naming an individual). Have a redaction workflow.

---

## Configuration variables

- **Mailer provider**
- **Source list**, URLs, parsers, schedules
- **Jurisdiction taxonomy**
- **Topic taxonomy**
- **Severity definitions**
- **Relevance-scoring weights**
- **Tenant-facing feed enabled / disabled**

---

## Out of scope

- Legal advice, disclaimers must be visible; this module surfaces information, not legal counsel.
- Tax filing or form-generation, different category.
- Contract management, different module.
- Lobbying / advocacy workflows, different category.
- The actual compliance work tenants do, this module is the monitor, not the workflow tool for completing the compliance task.
- News aggregation broader than regulatory (general industry news), out of scope; could be a sister module.
- Real-time enforcement tracking (fines, penalties as they happen), possibly v2.


---

## Implementation Readiness

**Sufficient for an AI coding tool at project kickoff?** Yes. The feature list, admin/public surfaces, platform interactions, settings, and edge cases above, paired with the project's chosen stack, are enough for an AI coding tool to produce a v1 build of this module.

**Clarifying questions the AI coding tool should ask before starting:**
1. Which initial ingestion sources should be wired (specific RSS feeds, URLs, manual-only)?
2. What jurisdiction taxonomy applies (federal+state US, EU member states, industry bodies, custom)?
3. Is the tenant-facing relevance feed enabled at v1, or admin-only curation?
4. Publishing policy, admin review required for every change, or auto-publish from trusted sources allowed?

**What this MODULE.md intentionally leaves to the AI coding tool (because they're stack-dependent):** database schema specifics, API endpoint paths and shapes, file/directory placement within the project, UI library / component choices, exact wireframes. The Configuration Variables section above lists the named decisions the AI coding tool must surface; the answers above clarify the more open questions.
