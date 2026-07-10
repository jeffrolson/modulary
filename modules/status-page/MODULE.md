---
slug: status-page
summary: "Public uptime/status surface plus admin operator dashboard, backed by a synthetic-probe pipeline with auto-detected incidents and subscriber notifications."
category: "Operations"
tags: [status, uptime, monitoring, incidents, reliability, observability, sre, transparency]
version: 0.1.0
author: Modulary examples
status: draft
---

# Module: Status Page

## Identity

- **Slug:** `status-page`
- **Category:** Operations
- **Tags:** status, uptime, monitoring, incidents, reliability, observability, sre, transparency
- **One-line purpose:** Public uptime/status surface plus admin operator dashboard, backed by a synthetic-probe pipeline with auto-detected incidents and subscriber notifications.
- **Related modules:** `system-maintenance` (overlaps ~40% on incident tracking + public status surface + email notifications). **Boundary:** `status-page` is **reality reporting**, probe-driven detection of what the system IS doing right now. `system-maintenance` is **planned enforcement**, scheduled windows, read-only mode, lockdown, allowlist bypass, what the admin TELLS the system to do. They compose: when `system-maintenance` enters a window, it emits `maintenance.started`, which `status-page` displays as a known planned event on its public surface so users see "maintenance in progress" rather than just "service degraded".

---

## What this module provides

### Probe pipeline

- Time-driven probe job (scheduled serverless function or cron task) that ticks on a fixed cadence and runs all configured probes in parallel
- Per-component probe definitions
  - Synthetic active probes (HTTP HEAD/GET, database `SELECT 1`, blob-store `list`, third-party API ping, signed-URL roundtrip)
  - Passive probes (status derived from real production traffic over a window, useful pre-launch or for gated features where synthetic probes would be wasteful)
  - Skip-when-unconfigured behavior (e.g., a probe for the configured payment processor returns `na` when its API key is unset rather than reporting `down`)
- Latency capture per probe with per-component warn / fail thresholds
- Probe outcome states: `ok`, `degraded` (responding but slow), `down` (failed/unreachable), `na` (not applicable / not configured / no recent traffic)
- Probe sample storage as an append-only time series
- Daily retention job that prunes samples past the configured window

### Incident detection & lifecycle

- Rolling per-component state buffer used by the cron tick to detect threshold trips without re-querying the time series
- Auto-detection: N consecutive non-`ok` outcomes open an incident; N consecutive `ok` outcomes close an open incident
- Severity derivation: `down` if any probe in the trip window reported `down`, else `degraded`
- Auto-generated incident titles from component + severity (e.g., "Sign-in degraded", "File delivery down")
- Manual authoring: admins can open incidents for situations probes cannot detect, planned maintenance windows, third-party provider outages, customer-reported issues
- Manual edit: title, severity, affected components, public message, preserved through auto-close events
- Incident lifecycle states: `open → resolved`. Open incidents may be edited; resolved ones become read-only and feed historical reporting
- Overall platform headline derivation (the single sentence that fronts both surfaces) follows: no open incidents → "All systems operational"; one or more `degraded` → "Degraded performance, <title>"; any `down` → "Service disruption, <title>"
- Affected-components view: each incident lists which components were impacted; reverse lookup from a component's row reveals all its recent incidents

### Subscriber notifications

- Email subscription with double-opt-in confirmation (deliverability + CAN-SPAM cleanliness)
- One-click unsubscribe via signed token in every email footer
- Honeypot + per-IP rate-limit on the public subscribe form
- Email triggers
  - Incident opened (auto or manual), one email per active subscriber
  - Incident resolved, one email per active subscriber
  - Subscription confirmation
- Email content includes incident title, severity, affected components, time, link to the public status page, and unsubscribe link
- Optional per-component subscription (subscribe only to events affecting a chosen subset)
- Optional confirmation-resend if no confirmation click within a timeout

### Public status page

- Overall headline card at the top, large, single-sentence status from the headline-derivation rule above; color-coded
- Component uptime grid covering the last N days (default 30); each cell represents one calendar day with a color indicating that day's worst observed status; hover/tap reveals the day's uptime % and sample count
- Public component list is configurable and typically narrower than the admin's, only customer-relevant components (e.g., not internal database probes)
- Subscribe card with confirmation/error messaging
- "Recent incidents" list (optional; off by default to match minimalist style, on by default in projects that prefer hosted-status-page-service-style transparency)
- RSS / Atom feed of incidents (optional)

### Admin operator dashboard

- "View public page →" link in the header for quick cross-reference
- Auto-refresh on a short interval (e.g., 30 s)
- Overall headline card (mirrors public, with extra timestamp detail)
- KPI row, short list of operator-meaningful gauges, configurable, typically including: database read latency p50, success-rate for any business-critical pipeline (e.g., checkout, media processing, search indexing) over a window, throughput today, current open incident count
- Full component uptime grid including admin-only internal probes (database, blob storage, message bus, etc.)
- Latency time-series chart per component with 24h / 7d / 30d toggle; rendered as bars/dots colored by warn/fail thresholds; footer shows p50 / p95 / p99 for the selected window
- Recent incidents list, auto + manual, last N days, click-through to detail with full timeline + manual edit + manual close
- "Author incident" button → modal: title, severity, affected components, public message
- Recent deploys list (optional widget), markers for releases of each deployed service, useful for correlating an incident spike with a recent push
- Subscriber count + opt-in / unsubscribe rates (small, unobtrusive)

### States and workflows

- **Incident:** `open → resolved`
- **Subscriber:** `pending_confirmation → active → unsubscribed` (irreversible to unsubscribed via the one-click token; admins can soft-undo via re-subscribe flow)
- **Probe sample:** append-only; no transitions

---

## Public surface

- Dedicated public page at a stable URL (commonly `/status`), anonymously accessible
- Overall headline + uptime grid + optional incident list + subscribe card
- One-click confirmation page (`/status/confirm?token=…`) and unsubscribe page (`/status/unsubscribe?token=…`)
- Optionally embeddable: a small read-only status badge (image or JSON endpoint) other sites can include
- All public surfaces are cacheable at the edge; cache TTL is short (30–60 s) so the page updates promptly after a probe tick

---

## Admin surface

- Dedicated admin page (typically `/admin/status`), part of the admin sidebar
- Page layout: header (eyebrow + title + auto-refresh note + "View public page" link), overall card, KPI row, component grid grouped by "customer-facing" vs "internal", latency chart, two-column row (incidents + deploys)
- Empty state pre-first-tick: components show `na`, headline shows "Awaiting first probe, check back in <cadence>"
- Loading state during initial data fetch: skeleton rows
- Error states: probe job dead (no recent samples for any component for > 2 × cadence) → top banner "Probe pipeline appears stalled, last sample <relative time> ago"; per-component probe errors surface as red cells with hover-detail
- Detail modal for an incident: title, severity, started/ended timestamps, affected components, message, edit + close actions; auto-detected incidents show "auto" badge; manual incidents show authoring admin email
- Manual incident author modal: form with title, severity (degraded / down), multi-select components, optional public message, submit button

---

## Settings

- Toggle: enable auto-incident detection (default: on)
- Toggle: enable subscriber emails (default: on)
- Toggle: enable double-opt-in for subscribers (default: on; off compresses the flow at the cost of some deliverability and abuse exposure)
- Toggle: show "Recent incidents" list on the public page (default: off, matches a minimalist status-page style)
- Toggle: expose an embeddable status badge (default: off)
- Toggle: emit an RSS / Atom feed of incidents (default: off)
- Configurable: probe cadence (default: 5 minutes; lower bound determined by the cost profile of the project and the platform's probe-execution model)
- Configurable: auto-incident threshold, `N` consecutive non-`ok` results to open an incident (default: 3)
- Configurable: auto-resolve threshold, `N` consecutive `ok` results to close (default: 3)
- Configurable: retention windows (probe samples: 30 days; resolved incidents: 90 days)
- Configurable: per-component warn / fail latency thresholds
- Configurable: list of probed components, with cadence override per component (probes that exercise expensive third-party or compute-heavy operations often run at a lower cadence to control cost)
- Configurable: which components appear on the public page vs admin-only
- Configurable: subscriber rate-limit (default: 5 subscribe attempts per hour per IP)
- Configurable: honeypot field name on the subscribe form

---

## Roles & permissions

- **Anonymous public visitor:** read the public status page; subscribe; confirm subscription; unsubscribe
- **End user (signed-in):** same as anonymous, plus optionally see "your subscription status" tile in their account settings
- **Admin:** full read of admin dashboard; author + edit + close incidents; view all subscribers; trigger a manual probe tick (operational debugging); cannot delete past incidents (immutable post-close)
- **Operator / SRE (optional sub-role):** same as admin but does not need access to other admin-only modules; useful in platforms with a distinct ops team
- **Platform owner:** the only role permitted to delete subscribers en masse or rotate the unsubscribe-token signing key

---

## Platform interactions

### Events emitted
- `status.probe_failed`, one ProbeResult crossed the warn or fail threshold. Payload: component, status, latency, error message, timestamp.
- `status.incident_opened`, fired when an incident opens (auto OR manual). Payload: incident id, source (auto/manual), severity, affected components, title.
- `status.incident_updated`, fired when an admin edits an open incident. Payload: incident id, changed fields.
- `status.incident_resolved`, fired when an incident closes. Payload: incident id, duration, affected components.
- `subscriber.confirmed`, a status-page subscriber completed double-opt-in. Payload: subscriber id, email.
- `subscriber.unsubscribed`, a status-page subscriber clicked unsubscribe. Payload: subscriber id.

### Events consumed
- Optional: any module that emits a `deploy.*` style event (e.g., `worker.deployed`, `release.published`), `status-page` listens and renders deploy markers on the admin dashboard. Without such events, the deploys widget is empty.
- Optional: platform-wide `provider.outage_announced` events from third-party integrations, surfaces them as auto-incidents without needing a probe to trip.

### Hard dependencies
- None. `status-page` is self-contained: probes call out to whatever they need to call (services internal to the platform, external APIs, the platform's own DB), and its own storage layer is sized for low-volume time-series.

### Soft dependencies
- `audit-log`, strongly recommended. Manual incident author/close, subscriber bulk operations, settings changes should all emit audit events. Without it, incident changes are still recorded in the incident row itself, but cross-module forensic tracing is lost.
- `admin-dashboard`, if present, `status-page` contributes a "system status" widget (overall headline + open-incident count) to the admin landing dashboard.
- `marketing-campaigns`, if present, status-page subscribers can optionally be cross-referenced (with explicit opt-in) so a subscriber who is already on the marketing list isn't double-subscribed.
- A mailer provider, required for subscriber emails to function. Without it, subscription flow degrades gracefully (subscriber stored, no email sent, admin warned in settings).

### Shared entities
- Owns the `probe_sample` entity (the time-series record of one probe outcome).
- Owns the `incident` entity.
- Owns the `status_subscriber` entity, intentionally separate from any general-purpose `subscriber` entity owned by `subscribers` or `marketing-campaigns`. The same person may be on both lists; status notifications and marketing emails have different consent shapes and rate expectations.
- References no entities owned by other modules in the canonical install. In a project with a `user-management` module, the manual-incident author can be linked to the user record by email for richer attribution.

---

## Considerations & edge cases

### Other considerations

- **Operating cost shape:** the most surprising cost driver is usually NOT compute, it's **probe-fixture storage** plus **synthetic third-party API calls**. Document explicitly: synthetic probes against paid third-party APIs can be the dominant cost line; reduce cadence on those probes or switch to passive derivation.
- **Probe execution constraints:** any serverless cron environment has a per-invocation CPU/wall-time budget. Running the probes concurrently within one tick is usually fine, but if a single tick exceeds the budget, split components across multiple staggered cron schedules.
- **Probe-fixture provisioning:** probes that exercise a delivery pipeline often need a seeded artifact (a tiny PNG, a known DB row, a fixture document). Document this clearly at integration time; it's the most common cause of "the probe says down but I think the service is up".
- **Auto-incident noise:** consecutive-failure thresholds too low cause flapping (open / close / open / close on a noisy network). Default to 3; tune up if alerts get noisy.
- **Severity dampening:** an incident that started as `down` and then becomes `degraded` (partial recovery) should generally NOT auto-resolve and reopen as `degraded`. Prefer in-place severity update with a single resolution at the end.
- **Multi-tenant isolation:** in multi-tenant platforms, probes can be tenant-scoped (each tenant's instance probed independently) or platform-scoped (one set of probes describing platform health, displayed to all tenants). Decide at install time; mixing creates confusion.
- **Embedded badge cache poisoning:** if exposing an embeddable status badge image, cache it edge-side with a short TTL and a stable hash-per-state (rather than a timestamp) to prevent state-poisoning via cache.
- **Subscriber abuse:** the subscribe endpoint must be rate-limited per IP and honeypot-protected, and the confirmation email itself should be sent through a domain you control with proper SPF/DKIM/DMARC. Otherwise the public form becomes a spam vector.
- **Email deliverability:** during a real incident emails go out to every subscriber simultaneously, batch-send and respect the mailer's per-second / per-recipient limits to avoid throttling delaying notifications.
- **Concurrency on incident open:** if two ticks race (rare but possible under retries), the per-component rolling state must use compare-and-swap on the open-incident reference so two incidents do not open for the same trip.
- **Data privacy:** subscriber emails are PII. GDPR delete: deleting a status subscriber means hard-delete (no audit retention of the email itself; unsubscribe-token may remain hashed for replay protection but no plaintext PII).
- **Time-zone normalization:** uptime cells are computed in UTC by default. Document the timezone of the cells visibly on the public page if displaying in admin-local time.
- **Accessibility:** color-coded cells must also encode state via `aria-label` (e.g., "May 24, 99.8% uptime, 1 degraded sample") so screen readers convey the same information.
- **Internationalization:** the page is mostly numeric and visual; the headline string and incident titles are the i18n surface. Auto-generated titles should use locale-aware templates.
- **Auditability:** manual incident author/edit/close events should emit to `audit-log` if present; auto incidents emit `status.incident_opened` but typically do not need to be in the audit log (the incident row itself is the record).
- **Probe-config drift:** if probes are configured per-environment (different URLs in staging vs prod), document where the canonical list lives and how environments diverge. Drift is a frequent cause of "the prod status page is wrong" bugs.
- **Cost-optimized minimal install:** in resource-constrained projects (free-tier cloud, pre-revenue), the entire pipeline can run on a serverless free-tier quota with the DB acting as both time series and incident store. Daily retention prune keeps storage small. Document this path as a first-class option; it is the most common starting point.

---

## Configuration variables

- **Probe execution model**, scheduled serverless job, dedicated VM, an external uptime-monitoring service, or hybrid (synthetic external + internal admin probes).
- **Time-series storage backend**, same DB as the app (cheap, fine for ≤ 1M samples), a write-optimized append-only analytics store (cheap at scale but query-limited), or a dedicated time-series store.
- **State backend for rolling probe results**, KV store, an in-memory data store, or a small row in the time-series DB. Hot-path read/write, sub-millisecond ideal.
- **Mailer provider**, transactional email service that supports per-recipient send and bounce/complaint webhooks for unsubscribe hygiene.
- **Subscribe rate-limit store**, typically the same KV / an in-memory data store the platform already uses.
- **Signed-URL HMAC key**, for confirmation + unsubscribe tokens; reuse an existing platform secret or provision a dedicated one. Rotation procedure documented.
- **Auth provider**, only for the admin surface; the public surface is anonymous.
- **Tenant resolution strategy**, how the module knows which tenant's status to render in multi-tenant platforms.
- **Component list**, the named set of probes (their identifiers, public-facing labels, admin labels, probe action, thresholds, cadence). Lives in code or config, document the path.
- **Probe-fixture provisioning**, what artifacts must exist in storage for delivery / pipeline probes to succeed (e.g., a known file at a known key, a known DB row), and the operator procedure to seed them.
- **Deploy-marker source**, which event(s) the admin dashboard should treat as deploy markers, or `none` to leave that widget empty.

---

## Out of scope

- Full APM / distributed tracing, `status-page` reports up/down/degraded, not request-level traces. Pair with a real APM / observability backend for that.
- On-call rotation / paging, incident events are emitted but not routed to an incident-alerting service or team chat. That belongs in a notifications-routing module the integrating project can wire up.
- SLA / SLO computation beyond simple uptime percentage, error budgets, burn rates, multi-window SLO math are a dedicated discipline; integrate a dedicated SLO tool or build a separate SLO module rather than overloading `status-page`.
- Synthetic transaction monitoring (login flows, checkout, multi-step probes), `status-page` probes are single-shot per component. Pair with a transaction-monitoring tool for multi-step flows.
- Geographic / per-region probe topology, single-origin probes only. Multi-region requires a more elaborate execution model and is left to dedicated monitoring vendors.
- Public postmortems / RCA write-ups, `status-page` records incidents with a short message; long-form postmortems belong on the project's blog / content-management surface.
- Custom user-defined uptime widgets / dashboards beyond the canonical admin page, for ad-hoc operator views, contribute to `admin-dashboard`.
- Direct integration with billing for SLA credit calculation, the incident record provides the raw evidence; computing credits is a billing concern.
- Pre-launch waitlist / coming-soon email capture, that's a separate concern; the status-page subscribe is purely for incident notifications.

---

## Implementation Readiness

**Sufficient for an AI coding tool at project kickoff?** Yes. The feature list, public + admin surfaces, platform interactions, settings, and edge cases above, paired with the project's chosen execution model and storage backend, are enough for an AI coding tool to produce a v1 build.

**Clarifying questions the AI coding tool should ask before starting:**
1. What probe execution model is preferred (scheduled serverless job, external monitor, hybrid)? This is the highest-leverage decision and shapes everything downstream.
2. Where does probe-sample data live (same DB, an append-only analytics store, or a dedicated time-series store)? Coupled with retention requirements and operating-cost target.
3. Single-tenant or multi-tenant probe topology, and if multi-tenant, are probes per-tenant or platform-wide?
4. Which mailer is wired in for subscriber notifications, and does the same domain handle marketing email (deliverability isolation may be desirable)?
5. What's the canonical list of components to probe at v1, and which are public-facing vs admin-only?
6. Is double-opt-in required by the target jurisdictions (Germany, France, others) or can the v1 use single-tap subscribe?

**What this MODULE.md intentionally leaves to the AI coding tool (because they're stack-dependent):** database schema specifics, API endpoint paths and shapes, file/directory placement within the project, UI library / component choices, exact wireframes, exact CSS / brand application, secrets management mechanism. The Configuration Variables section above lists the named decisions the AI coding tool must surface; this section flags the open questions to resolve before generation.
